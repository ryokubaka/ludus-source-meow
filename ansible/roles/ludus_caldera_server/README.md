# ludus_caldera_server

Installs MITRE Caldera 5.2.0 on a Debian 12 VM. The `training-control-zone` blueprint puts that VM on a dedicated out-of-scope Control Zone range so Blue Team recon never finds Caldera inside a blue network.

## Why this role exists

One Caldera server drives every team's agents, and its address is visible on each blue host. This role generates credentials per install and puts a proxy in front, so team ranges reach only the endpoints an agent uses.

## What it does

1. Installs Python 3 venv, Go, Node.js/npm, nginx, and `qemu-guest-agent`.
2. Clones `mitre/caldera` at `ludus_caldera_version` with submodules.
3. Generates API keys, UI passwords, and encryption keys once and keeps them in `/etc/caldera/credentials.json` (root only). A redeploy reuses them.
4. Installs the benign exercise marker abilities into `data/abilities/`.
5. Writes `/opt/caldera/conf/local.yml`. Caldera and all its contacts listen on loopback only.
6. Starts nginx on port `8888` and waits until `GET /api/v2/agents` returns HTTP 200.

## Access

| Source | Reaches |
|---|---|
| `127.0.0.0/8` (LUX guest-agent relay), `192.0.2.254` (Ludus host), `198.51.100.0/24` (WireGuard) | UI and full API |
| Everyone else | `/beacon`, `/file/download`, `/file/upload`. Anything else returns 403 |

Read the credentials on the VM with `sudo cat /etc/caldera/credentials.json`.

## Marker abilities

Harmless effects with fixed IDs: two marker text files, a no-op scheduled task, stopping the dummy `exercise-marker` service, and setting the simulator setpoint to 85 or 15. They have no cleanup step, so the marker stays after the operation ends. IDs and matching checks are in `blueprints/training-control-zone/exercise-manifest.yml`.

## Key variables

| Variable | Default | Purpose |
|---|---|---|
| `ludus_caldera_version` | `5.2.0` | Git tag/branch of `mitre/caldera` |
| `ludus_caldera_port` | `8888` | Public HTTP port (nginx) |
| `ludus_caldera_backend_port` | `18888` | Loopback port Caldera listens on |
| `ludus_caldera_agent_backend_port` | `18889` | Loopback port of the agent-only proxy stage |
| `ludus_caldera_admin_cidrs` | loopback, Ludus host, WireGuard | Sources allowed to reach the UI and API |
| `ludus_caldera_api_key_red`, `ludus_caldera_api_key_blue` | generated | REST API keys (`KEY` header) |
| `ludus_caldera_red_password`, `ludus_caldera_blue_password` | generated | UI passwords for `red` and `blue` |
| `ludus_caldera_credentials_file` | `/etc/caldera/credentials.json` | Where generated credentials persist |
| `ludus_caldera_install_markers` | `true` | Install the marker abilities |
