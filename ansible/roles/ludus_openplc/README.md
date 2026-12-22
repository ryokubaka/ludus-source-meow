# ludus_openplc (1.0.0)

Clones OpenPLC Runtime v4 and runs the official `install.sh`, which builds the runtime and starts the `openplc-runtime` systemd service.

## Why this role exists

The training-range OT VLAN needs a real PLC runtime. OpenPLC v3 is archived. This role pins Autonomy Logic's v4 tag and uses their installer.

## Variables

| Variable | Default | Purpose |
|---|---|---|
| `ludus_openplc_version` | `v4.0.4` | Git tag |
| `ludus_openplc_dir` | `/opt/openplc-runtime` | Install path |

The editor listens on tcp/8443 after the service starts.
