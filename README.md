# Universal Bluetooth SDK

**A Go daemon and CLI for Bluetooth experiments, with AI and MCP integrations.**

Build against one local API. Try it without a radio, send RFCOMM payloads on Linux,
and help build the missing foundations for nearby chat and local AI assistants.

[![CI](https://github.com/sraodev/universal-bluetooth-sdk/actions/workflows/ci.yml/badge.svg)](https://github.com/sraodev/universal-bluetooth-sdk/actions/workflows/ci.yml)
[![MIT license](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE.txt)
[![Status: experimental](https://img.shields.io/badge/status-experimental-orange.svg)](ROADMAP.md)
[![Help wanted](https://img.shields.io/github/issues/sraodev/universal-bluetooth-sdk/help%20wanted)](https://github.com/sraodev/universal-bluetooth-sdk/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22help%20wanted%22)

[Quick start](#quick-start-without-bluetooth-hardware) · [Build chat apps](docs/CHAT_AND_LOCAL_AI.md) · [Contribute](CONTRIBUTING.md) · [Roadmap](ROADMAP.md)

![Universal Bluetooth SDK: one daemon, CLI and agents, Bluetooth experiments](media/social-preview.png)

> **Experimental, not production-ready.** The Go implementation supports a simulated
> driver and Linux RFCOMM sending. It does **not** implement BLE GATT, bidirectional
> chat, mesh routing, end-to-end encryption, or Bitchat interoperability.
> “Universal” describes the project direction, not current platform coverage.

## What can you build?

| Use case | Today | Next prerequisite |
|---|---|---|
| Raspberry Pi / Linux device commands | One-shot RFCOMM send to an existing compatible receiver | Hardware validation and bounded I/O |
| Bluetooth developer tools for agents | CLI, Claude planner, stdio MCP, saved plan replay | Enforced per-tool permissions |
| Local AI message drafts | Optional Ollama example; human reviews before sending | Receive sessions for a complete chat loop |
| Nearby BLE chat apps | Design and contributor backlog | GATT central/peripheral, framing, flow control |
| Bitchat-compatible clients | Not implemented or affiliated | Protocol study, test vectors, security and interoperability review |

The useful shared layer is radio access and messaging primitives. Your app owns
its UI, identity, conversation history, model runtime, and user consent.

## Quick start without Bluetooth hardware

Requires **Go 1.24+**. These POSIX-shell commands target Linux/macOS; Windows
runtime behavior has not been validated. The first build downloads dependencies.
No API key, model download, pairing, or root access is needed for the stub demo.

```bash
git clone https://github.com/sraodev/universal-bluetooth-sdk.git
cd universal-bluetooth-sdk
go build -o bin/ubtd ./cli/ubtd
go build -o bin/ubt ./cli/ubtctl
```

`ubt` is the canonical command. The same source can still be built as `ubtctl`,
which remains a compatibility alias through all `0.x` releases:

```bash
go build -o bin/ubtctl ./cli/ubtctl
```

Terminal 1 — keep this running; stop with Ctrl-C:

```bash
mkdir -p "$HOME/.local/run/ubtd"
chmod 700 "$HOME/.local/run/ubtd"
./bin/ubtd --socket "$HOME/.local/run/ubtd/daemon.sock" --driver stub
```

Terminal 2:

```bash
export UBTD_SOCKET="$HOME/.local/run/ubtd/daemon.sock"
./bin/ubt ping
./bin/ubt status
./bin/ubt discover --scan-timeout 3
./bin/ubt send --address AA:BB:CC:DD:EE:01 --data 'hello'
```

Discovery returns the synthetic `stub-pi` and `stub-esp32` peers. Sending reports
`sent 5 bytes in 1234 µs`: **a simulation, not radio delivery or a benchmark**.
For an automated check that starts and cleans up its own daemon:

```bash
python3 scripts/smoke.py
```

## Real Bluetooth on Linux

The `linuxrfcomm` driver uses BlueZ's `bluetoothctl devices` to list **already
known devices**, not to perform a live scan. It opens a native RFCOMM socket for
sending. Configure pairing, adapter permissions, and a receiver separately.

On Debian/Raspberry Pi OS, install BlueZ with `sudo apt install bluez`. Then stop
the stub daemon and start `ubtd --driver linuxrfcomm` using the same private
socket path. Send using the receiver's actual address and RFCOMM channel (1–30):

```bash
./bin/ubt send --address AA:BB:CC:DD:EE:FF --port 1 --data 'hello'
```

The address is a placeholder. A successful write does not prove the remote app
processed the message. Do not assume raw Go payloads speak the legacy Python
SDK's length/acknowledgement/pickle protocol. Do not run the daemon as root by
default. See [hardware validation](docs/HARDWARE_TESTING.md) and [security](SECURITY.md).

### What happens when you discover and send

1. `ubt` sends one request to `ubtd` over the local socket.
2. `ubtd` passes it to the loaded driver.
3. For `discover`, the driver lists devices BlueZ already knows, and each one comes
   back as an `event`. An empty `response` marks the end.
4. For `send`, the driver checks the address and channel, connects, and writes the
   bytes. `ubt` then prints the byte count and the time taken.

<img alt="Sequence diagram: ubt discover and ubt send pass from the CLI to ubtd, the linuxrfcomm driver and Bluetooth, and the results come back" src="docs/diagrams/3-sequence-discover-send.png" width="900">

## AI, MCP, and replay

- **Local AI:** [draft a short message with Ollama](examples/chat/README.md), review
  the saved text, then explicitly invoke `ubt send`. No automatic radio access.
- **Cloud planner:** `ubt ask --dry-run "check daemon status"` requires
  `ANTHROPIC_API_KEY`. It sends the goal and tool results to Anthropic and can incur
  charges. `--dry-run` suppresses sends; it does not make this an offline command.
- **MCP:** `ubt mcp --socket "$UBTD_SOCKET"` exposes daemon tools over stdio to
  a compatible client. The current server includes a send tool; use only trusted
  clients and their approval controls, preferably against the stub driver.
- **Replay:** `ubt plan run --dry-run plan.json` previews a saved trace without
  the daemon or an LLM. Executing mutating tools requires `--yes` before the path.

The cloud planner's `ask` command currently has **no `--yes` confirmation flag**:
without `--dry-run`, its tool calls can send. Do not confuse that with replay's
`--yes` gate. [CLI details and configuration](cli/ubtctl/README.md).

### How `ubt ask` works

The planner sends your goal and the tool list to Claude. Claude picks a tool, `ubt`
runs it on your machine through `ubtd`, and the result goes back to Claude. This
repeats for up to 8 rounds, then `ubt` prints the answer. `--save` records the tool calls.

<img alt="Sequence diagram: ubt ask sends the goal to the Claude API, runs the chosen tools through ubtd, and returns the answer" src="docs/diagrams/4-sequence-ask.png" width="900">

### What stops an unwanted send

| Way in | Who decides | What stops a send |
|---|---|---|
| `ubt send` | You | Nothing more; typing the command is the decision |
| `ubt plan run` | You, replaying a file | Stops unless you add `--yes` |
| `ubt ask` | Claude | Nothing, unless you add `--dry-run` |
| `ubt mcp` | The MCP client | Nothing here; relies on the client's own approval |

<img alt="The four ways to send a payload, who decides in each case, and what stops the send before it reaches ubtd" src="docs/diagrams/5-send-safety.png" width="900">

## Architecture and current scope

Every way in goes through one local daemon, and only the daemon talks to Bluetooth.
The CLI, the Claude planner, the MCP server and saved plans all send length-prefixed
JSON over a local Unix socket to `ubtd`. It loads one `transport.Driver` per run:
`stub` (simulated) or `linuxrfcomm` (one-shot send on Linux).

<img alt="Architecture diagram: you, an MCP client or a goal start the ubt process, which talks over a Unix socket to the ubtd daemon, its driver, and Linux Bluetooth" src="docs/diagrams/1-architecture.png" width="900">

| Component | Status |
|---|---|
| Go daemon, CLI, protocol | Implemented; automated tests and stub smoke check |
| Linux RFCOMM driver | Implemented; physical-device validation still required |
| macOS / Windows radio backends | Not implemented; macOS can run the stub |
| Python SDK | Legacy PyBluez implementation; unsafe pickle defaults, isolated labs only |
| Rust SDK, REST, gRPC, file-transfer and sensor apps | Placeholder directories, not working products |

The Go module still uses the historical import path
`github.com/sraodev/bluetooth-service-rfcomm-python`. Clone the current repository
URL above; module migration is tracked separately to avoid breaking consumers.
The JSON Go types are implemented in [`sdk/go/pkg/protocol`](sdk/go/pkg/protocol);
[`v1.proto`](common/protocol/v1.proto) is a design counterpart, not generated bindings.

### Go packages

`cli/ubtctl` builds `ubt` and `cli/ubtd` builds the daemon. Both share `sdk/go/pkg`.
A new radio backend implements the `Driver` interface in `transport`. The legacy
Python SDK is separate and does not connect to `ubtd`.

<img alt="Component diagram: the packages in cli/ubtctl, cli/ubtd and sdk/go/pkg and how they depend on each other" src="docs/diagrams/2-components.png" width="900">

### Messages between `ubt` and `ubtd`

Each message is a 4-byte length followed by a JSON body of up to 16 MiB. A request
gets one `response` with the same `id`; `Discover` sends `event` messages first.
If a frame is broken, `ubtd` closes the connection. [Full wire format](common/protocol/framing.md).

<img alt="Wire protocol diagram: the frame layout, a request with one response, and Discover with several events before its response" src="docs/diagrams/6-wire-protocol.png" width="900">

The diagram source is in [`docs/diagrams`](docs/diagrams); run `docs/diagrams/render.sh`
after editing `generate.py`.

## Help build the next milestone

We especially need **Linux/Raspberry Pi testers, Go contributors, BLE engineers,
and developers building chat apps**. Start with the
[good first issues](https://github.com/sraodev/universal-bluetooth-sdk/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22good%20first%20issue%22)
or [help wanted backlog](https://github.com/sraodev/universal-bluetooth-sdk/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22help%20wanted%22).
BLE, cryptography, and protocol work are not beginner tasks.

Read [CONTRIBUTING.md](CONTRIBUTING.md) for setup and a small first PR.
[ROADMAP.md](ROADMAP.md) gives acceptance gates, not promised dates.
If this is useful, star it to bookmark the project; a reproducible bug report,
hardware result, or example app helps even more.

[Documentation](docs/README.md) · [Security](SECURITY.md) · [Code of conduct](CODE_OF_CONDUCT.md) · [MIT license](LICENSE.txt)
