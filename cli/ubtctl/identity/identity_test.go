package identity

import "testing"

func TestNewInvalidConfig(t *testing.T) {
	for _, tc := range []struct {
		name   string
		change func(*Config)
	}{
		{"canonical", func(c *Config) { c.Canonical = "" }},
		{"legacy", func(c *Config) { c.Legacy = " " }},
		{"daemon", func(c *Config) { c.Daemon = "" }},
		{"product", func(c *Config) { c.Product = " " }},
		{"support", func(c *Config) { c.SupportThrough = "" }},
		{"alias matches canonical", func(c *Config) { c.Legacy = "UBT.EXE" }},
		{"daemon matches canonical", func(c *Config) { c.Daemon = c.Canonical }},
		{"daemon matches alias", func(c *Config) { c.Daemon = c.Legacy }},
		{"alias path", func(c *Config) { c.Legacy = "bin/old" }},
	} {
		t.Run(tc.name, func(t *testing.T) {
			cfg := Default()
			tc.change(&cfg)
			if _, err := New(cfg); err == nil {
				t.Fatalf("accepted invalid config %+v", cfg)
			}
		})
	}
}
