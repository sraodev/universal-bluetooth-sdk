package ai

import (
	"context"
	"net"
	"path/filepath"
	"testing"

	"github.com/sraodev/bluetooth-service-rfcomm-python/cli/ubtctl/client"
	"github.com/sraodev/bluetooth-service-rfcomm-python/cli/ubtctl/identity"
	"github.com/sraodev/bluetooth-service-rfcomm-python/sdk/go/pkg/protocol"
)

func TestDiscoverDevices(t *testing.T) {
	socket := filepath.Join(t.TempDir(), "s")
	device := map[string]any{"address": "stub", "name": "peer", "rssi": -42, "transport": "ble"}
	bad := map[string]any{"rssi": "invalid"}
	badName := map[string]any{"name": 7}
	scanErr := &protocol.Error{Code: protocol.CodeTransportError, Message: "adapter gone"}
	const row = `{"address":"stub","name":"peer","transport":"ble","rssi":-42}`
	const decodeErr = `decode discovery event: json: cannot unmarshal string into Go struct field Device.rssi of type int`

	for _, tc := range []struct {
		name      string
		events    []map[string]any
		scanErr   *protocol.Error
		wantText  string
		wantError bool
	}{
		{"clean", []map[string]any{device}, nil, `{"count":1,"devices":[` + row + `]}`, false},
		{"empty", nil, nil, `{"count":0,"devices":[]}`, false},
		{"malformed", []map[string]any{bad}, nil, `{"count":0,"devices":[],"error":"` + decodeErr + `"}`, true},
		{"mixed", []map[string]any{bad, device, badName}, nil, `{"count":1,"devices":[` + row + `],"error":"` + decodeErr + `"}`, true},
		{"scan error", []map[string]any{bad, device}, scanErr, `{"error":"transport_error: adapter gone\n` + decodeErr + `"}`, true},
	} {
		t.Run(tc.name, func(t *testing.T) {
			ln, err := net.Listen("unix", socket)
			if err != nil {
				t.Fatal(err)
			}
			defer ln.Close()
			done := make(chan error, 1)
			go func() { done <- serveDiscover(ln, tc.events, tc.scanErr) }()

			c, err := client.Dial(context.Background(), socket)
			if err != nil {
				t.Fatal(err)
			}
			defer c.Close()
			spec, ok := BuildSpecs(identity.Identity{}, c, false).Get("discover_devices")
			if !ok {
				t.Fatal("discover_devices is not registered")
			}
			res, err := spec.Handler(context.Background(), nil)
			if err != nil {
				t.Fatal(err)
			}
			if res.Text != tc.wantText || res.IsError != tc.wantError {
				t.Errorf("got isError=%v text=%s; want isError=%v text=%s", res.IsError, res.Text, tc.wantError, tc.wantText)
			}
			if err := <-done; err != nil {
				t.Errorf("fake daemon: %v", err)
			}
		})
	}
}

func serveDiscover(ln net.Listener, events []map[string]any, scanErr *protocol.Error) error {
	conn, err := ln.Accept()
	if err != nil {
		return err
	}
	defer conn.Close()
	req, err := protocol.ReadFrame(conn)
	if err != nil {
		return err
	}
	for _, params := range events {
		event := &protocol.Envelope{ID: req.ID, Kind: protocol.KindEvent, Params: params}
		if err := protocol.WriteFrame(conn, event); err != nil {
			return err
		}
	}
	return protocol.WriteFrame(conn, &protocol.Envelope{ID: req.ID, Kind: protocol.KindResponse, Error: scanErr})
}
