# ludus_caldera_server

Installs MITRE Caldera 5.2.0 on a Debian 12 red-cell VM inside a cyber training exercise slot.

## What it does

- Installs Python 3 venv, Go (for Sandcat payload compilation), and `qemu-guest-agent` (for LUX out-of-band guest-agent relay in air-gapped slots).
- Clones `mitre/caldera` at `ludus_caldera_version` (`5.2.0`) with submodules (`stockpile`, `sandcat`, `atomic`, `response`, `debrief`).
- Writes `/opt/caldera/conf/local.yml` with `api_key_red` and `api_key_blue` and starts `caldera.service` on port `8888`.
- Waits until `GET /api/v2/agents` returns HTTP 200.

## Key variables

| Variable | Default | Purpose |
|---|---|---|
| `ludus_caldera_version` | `5.2.0` | Git tag/branch of `mitre/caldera` |
| `ludus_caldera_port` | `8888` | HTTP listen port |
| `ludus_caldera_api_key_red` | `LUX-CALDERA-RED-KEY-CHANGE-ME` | REST API key (`KEY` header) configured in LUX slot settings |
| `ludus_caldera_api_key_blue` | `LUX-CALDERA-BLUE-KEY-CHANGE-ME` | Blue API key |
