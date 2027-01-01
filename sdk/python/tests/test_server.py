"""Unit tests for the Bluetooth server orchestration."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, List, Optional, Tuple

import pytest

from bluetooth_service.config import ServerSettings
from bluetooth_service.exceptions import BluetoothServerError
from bluetooth_service.server import BluetoothServer


class StubSocketManager:
    """Test double that mimics the SocketManager contract."""

    def __init__(self, payloads: List[bytes]):
        self.payloads = payloads
        self.sent_messages: List[bytes] = []
        self.receive_sizes: List[int] = []
        self.opened = False
        self.bound: Optional[Tuple[str, int, Optional[int]]] = None
        self.advertised: Optional[Tuple[str, str, bool]] = None
        self.accept_timeout: Optional[float] = None
        self.closed = False

    def open_server(self) -> None:
        self.opened = True

    def bind_and_listen(self, host: str, backlog: int, port: Optional[int] = None) -> int:
        self.bound = (host, backlog, port)
        return 3

    def advertise(self, service_name: str, service_id: str, advertise_profile: bool = True) -> None:
        self.advertised = (service_name, service_id, advertise_profile)

    def accept(self, timeout: Optional[float] = None) -> None:
        self.accept_timeout = timeout

    def receive(self, buffer_size: int, timeout: Optional[float] = None) -> bytes:
        if not self.payloads:
            raise AssertionError("No payloads left to return")
        self.receive_sizes.append(buffer_size)
        payload = self.payloads.pop(0)
        if isinstance(payload, Exception):
            raise payload
        return payload

    def send(self, payload: bytes) -> None:
        self.sent_messages.append(payload if isinstance(payload, bytes) else payload.encode("utf-8"))

    def close(self) -> None:
        self.closed = True


@dataclass
class StubDeserializer:
    output: Any

    def deserialize(self, payload: bytes) -> Any:
        return self.output


class StubSink:
    def __init__(self) -> None:
        self.persisted: List[Any] = []

    def persist(self, obj: Any) -> None:
        self.persisted.append(obj)


def test_server_receives_and_persists_payload() -> None:
    payload = b"11:hello worldEXTRA"
    socket_manager = StubSocketManager(payloads=[payload])
    sink = StubSink()
    deserializer = StubDeserializer(output={"message": "hello world"})
    server = BluetoothServer(
        ServerSettings(),
        deserializer=deserializer,
        sink=sink,
        socket_manager=socket_manager,
    )

    server.start()
    result = server.receive_once()
    server.stop()

    assert socket_manager.opened
    assert socket_manager.bound == ("", 1, None)
    assert socket_manager.advertised == ("BluetoothServices", "94f39d29-7d6d-437d-973b-fba39e49d4ee", True)
    assert socket_manager.sent_messages[-1] == b"DataReceived"
    assert sink.persisted == [{"message": "hello world"}]
    assert result == {"message": "hello world"}
    assert socket_manager.closed


@pytest.mark.parametrize(
    "last_read, reason",
    [(b"", "peer closed"), (BluetoothServerError("timeout"), "receive failed")],
)
def test_server_closes_on_incomplete_payload(last_read, reason) -> None:
    socket_manager = StubSocketManager([b"10:short", last_read, b"4:data"])
    sink = StubSink()
    server = BluetoothServer(
        deserializer=StubDeserializer(output=None), sink=sink, socket_manager=socket_manager
    )
    server.start()
    with pytest.raises(BluetoothServerError, match=f"got 5 of 10 bytes; {reason}") as error:
        server.receive_once()
    if isinstance(last_read, BluetoothServerError):
        assert error.value.__cause__ is last_read
    assert socket_manager.closed
    assert socket_manager.sent_messages == []
    assert sink.persisted == []
    with pytest.raises(BluetoothServerError, match="must be started"):
        server.receive_once()


def test_server_rejects_oversized_frame_before_reading_more() -> None:
    socket_manager = StubSocketManager([b"99999999999:"])
    sink = StubSink()
    server = BluetoothServer(
        ServerSettings(max_payload_size=800),
        deserializer=StubDeserializer(output=None),
        sink=sink,
        socket_manager=socket_manager,
    )
    server.start()
    with pytest.raises(BluetoothServerError, match="99999999999 exceeds maximum of 800"):
        server.receive_once()
    assert socket_manager.receive_sizes == [1024]
    assert socket_manager.closed
    assert socket_manager.sent_messages == []
    assert sink.persisted == []


@pytest.mark.parametrize(
    "malformed_frame",
    [
        b"no-delimiter-here",
        b":data",
        b"abc:data",
        b"-1:data",
    ],
)
def test_server_requests_resend_on_invalid_length_prefix(
    malformed_frame: bytes,
) -> None:
    socket_manager = StubSocketManager(
        payloads=[
            malformed_frame,
            b"4:data",
        ]
    )
    sink = StubSink()
    server = BluetoothServer(
        ServerSettings(),
        deserializer=StubDeserializer(output={"message": "data"}),
        sink=sink,
        socket_manager=socket_manager,
    )

    server.start()
    result = server.receive_once()
    server.stop()

    assert socket_manager.sent_messages == [
        b"DelimiterMissingBufferResend",
        b"DataReceived",
    ]
    assert sink.persisted == [{"message": "data"}]
    assert result == {"message": "data"}


def test_server_accumulates_fragmented_payload_at_limit() -> None:
    socket_manager = StubSocketManager([b"800:" + b"x" * 664, b"x" * 136])

    class IdentityDeserializer:
        def deserialize(self, payload: bytes) -> bytes:
            return payload

    server = BluetoothServer(
        ServerSettings(max_payload_size=800),
        deserializer=IdentityDeserializer(),
        sink=StubSink(),
        socket_manager=socket_manager,
    )
    server.start()
    assert server.receive_once() == b"x" * 800
    server.stop()
    assert socket_manager.receive_sizes == [1024, 136]
    assert socket_manager.sent_messages == [b"DataReceived"]


def test_server_stops_after_bounded_resend_attempts() -> None:
    socket_manager = StubSocketManager([b"", b"missing", b"", b"missing"])
    sink = StubSink()
    server = BluetoothServer(
        ServerSettings(max_resend_attempts=3),
        deserializer=StubDeserializer(output={"message": "data"}),
        sink=sink,
        socket_manager=socket_manager,
    )

    server.start()
    with pytest.raises(BluetoothServerError, match="after 3 resend attempts"):
        server.receive_once()
    server.stop()

    assert socket_manager.sent_messages == [
        b"EmptyBufferResend", b"DelimiterMissingBufferResend", b"EmptyBufferResend"
    ]
    assert sink.persisted == []


def test_server_receives_payload_larger_than_buffer_size() -> None:
    body = bytes(range(256)) * 20  # 5120 bytes, five times the default buffer
    frame = f"{len(body)}:".encode() + body
    first_read = frame[:1024]
    rest = frame[1024:]
    socket_manager = StubSocketManager(
        payloads=[first_read] + [rest[i : i + 1024] for i in range(0, len(rest), 1024)]
    )
    received: List[bytes] = []

    class RecordingDeserializer:
        def deserialize(self, payload: bytes) -> Any:
            received.append(payload)
            return {"size": len(payload)}

    server = BluetoothServer(
        ServerSettings(),
        deserializer=RecordingDeserializer(),
        sink=StubSink(),
        socket_manager=socket_manager,
    )

    server.start()
    result = server.receive_once()
    server.stop()

    assert received == [body]
    assert result == {"size": len(body)}
    assert socket_manager.sent_messages == [b"DataReceived"]


def test_server_follow_up_read_requests_only_missing_bytes() -> None:
    socket_manager = StubSocketManager(payloads=[b"10:ab", b"cd", b"efghij"])
    server = BluetoothServer(
        ServerSettings(),
        deserializer=StubDeserializer(output={"message": "data"}),
        sink=StubSink(),
        socket_manager=socket_manager,
    )

    server.start()
    server.receive_once()
    server.stop()

    assert socket_manager.receive_sizes == [1024, 8, 6]
