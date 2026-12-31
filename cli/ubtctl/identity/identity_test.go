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

func TestDefaultConfigIsValid(t *testing.T) {
	if _, err := New(Default()); err != nil {
		t.Fatal(err)
	}
}

func TestCustomNames(t *testing.T) {
	id, err := New(Config{
		Canonical: "radio", Legacy: "oldctl", Daemon: "radiod",
		Product: "Pocket Radio", SupportThrough: "3.x",
	})
	if err != nil {
		t.Fatal(err)
	}
	for argv0, want := range map[string]string{
		"/usr/bin/radio":  "radio",
		"/opt/OLDCTL.EXE": "oldctl",
		"renamed-binary":  "radio",
		"ubtctl":          "radio",
		"":                "radio",
	} {
		if got := id.ProgramName(argv0); got != want {
			t.Errorf("ProgramName(%q) = %q; want %q", argv0, got, want)
		}
	}
	const note = "oldctl is a legacy alias supported through 3.x; use radio for new scripts."
	for program, want := range map[string]string{"oldctl": note, "radio": ""} {
		if got := id.Compatibility(program); got != want {
			t.Errorf("Compatibility(%q) = %q; want %q", program, got, want)
		}
	}
}
