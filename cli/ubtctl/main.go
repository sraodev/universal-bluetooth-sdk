// Command ubt is the Universal Bluetooth control CLI.
package main

import (
	"context"
	"fmt"
	"os"
	"os/signal"
	"syscall"

	"github.com/sraodev/bluetooth-service-rfcomm-python/cli/ubtctl/identity"
)

// cliVersion can be overridden at link time via -ldflags "-X main.cliVersion=...".
var cliVersion = "0.1.0-dev"

func main() {
	cfg := identity.Default()
	id, err := identity.New(cfg)
	if err != nil {
		fmt.Fprintf(os.Stderr, "%s: %v\n", cfg.Canonical, err)
		os.Exit(1)
	}
	app, err := NewApp(id, os.Args[0], cliVersion, os.Stdin, os.Stdout, os.Stderr)
	if err != nil {
		fmt.Fprintf(os.Stderr, "%s: %v\n", id.ProgramName(os.Args[0]), err)
		os.Exit(1)
	}
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()
	os.Exit(app.Run(ctx, os.Args[1:]))
}
