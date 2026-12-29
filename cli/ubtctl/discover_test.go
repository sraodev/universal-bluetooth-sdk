package main

import (
	"net"
	"path/filepath"
	"strings"
	"testing"

	"github.com/sraodev/bluetooth-service-rfcomm-python/sdk/go/pkg/protocol"
)

func TestDiscover(t *testing.T) {
	socket := filepath.Join(t.TempDir(), "s")
	device := map[string]any{"address": "stub", "name": "peer", "rssi": -42, "transport": "ble"}
	bad := map[string]any{"rssi": "invalid"}
	const header = "ADDRESS              NAME                   RSSI     TRANSPORT\n"
	const row = "stub                 peer                   -42      ble\n"

	for _, tc := range []struct {
		name     string
		events   []map[string]any
		wantCode int
		wantOut  string
	}{
		{"clean", []map[string]any{device}, 0, header + row},
		{"empty", nil, 0, header},
		{"malformed", []map[string]any{bad}, 1, header},
		{"mixed", []map[string]any{bad, device}, 1, header + row},
	} {
		t.Run(tc.name, func(t *testing.T) {
			ln, err := net.Listen("unix", socket)
			if err != nil {
				t.Fatal(err)
			}
			done := make(chan error, 1)
			go func() { done <- serveDiscover(ln, tc.events) }()

			code, out, errOut := capture(t, []string{"discover", "--socket", socket})
			ln.Close()
			if err := <-done; err != nil {
				t.Fatal(err)
			}
			if code != tc.wantCode || out != tc.wantOut {
				t.Errorf("code=%d stdout=%q stderr=%q; want code=%d stdout=%q", code, out, errOut, tc.wantCode, tc.wantOut)
			}
			if tc.wantCode == 0 && errOut != "" {
				t.Errorf("clean scan wrote to stderr: %q", errOut)
			}
			if tc.wantCode != 0 && !strings.Contains(errOut, "decode discovery event") {
				t.Errorf("missing decode error on stderr: %q", errOut)
			}
		})
	}
}

func serveDiscover(ln net.Listener, events []map[string]any) error {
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
	return protocol.WriteFrame(conn, &protocol.Envelope{ID: req.ID, Kind: protocol.KindResponse})
}
