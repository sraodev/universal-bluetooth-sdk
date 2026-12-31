// Package identity resolves CLI presentation names independently of socket and wire settings.
package identity

import (
	"fmt"
	"path/filepath"
	"strings"
)

const (
	DefaultCanonical = "ubt"
	DefaultLegacy    = "ubtctl"
	DefaultDaemon    = "ubtd"
	DefaultProduct   = "Universal Bluetooth"
	DefaultSupport   = "0.x"
)

type Config struct {
	Canonical, Legacy, Daemon string
	Product, SupportThrough   string
}

func Default() Config {
	return Config{
		Canonical: DefaultCanonical, Legacy: DefaultLegacy, Daemon: DefaultDaemon,
		Product: DefaultProduct, SupportThrough: DefaultSupport,
	}
}

// Identity is an immutable copy of a validated configuration. Its zero value uses the defaults.
type Identity struct {
	config Config
}

func (i Identity) names() Config {
	if i.config == (Config{}) {
		return Default()
	}
	return i.config
}

// ProgramName treats unknown executable names as canonical.
func (i Identity) ProgramName(argv0 string) string {
	c := i.names()
	if executable(filepath.Base(argv0)) == executable(c.Legacy) {
		return c.Legacy
	}
	return c.Canonical
}

func (i Identity) Daemon() string  { return i.names().Daemon }
func (i Identity) Product() string { return i.names().Product }

func (i Identity) Compatibility(program string) string {
	c := i.names()
	if program != c.Legacy {
		return ""
	}
	return fmt.Sprintf("%s is a legacy alias supported through %s; use %s for new scripts.",
		c.Legacy, c.SupportThrough, c.Canonical)
}

func executable(name string) string {
	return strings.TrimSuffix(strings.ToLower(name), ".exe")
}

func New(c Config) (Identity, error) {
	seen := make(map[string]bool)
	for _, name := range []string{c.Canonical, c.Legacy, c.Daemon} {
		key := executable(name)
		if key == "" || strings.TrimSpace(name) != name || strings.ContainsAny(name, "/\\") {
			return Identity{}, fmt.Errorf("invalid executable name %q", name)
		}
		if seen[key] {
			return Identity{}, fmt.Errorf("conflicting executable name %q", name)
		}
		seen[key] = true
	}
	if strings.TrimSpace(c.Product) == "" || strings.TrimSpace(c.SupportThrough) == "" {
		return Identity{}, fmt.Errorf("product name and legacy support window are required")
	}
	return Identity{config: c}, nil
}
