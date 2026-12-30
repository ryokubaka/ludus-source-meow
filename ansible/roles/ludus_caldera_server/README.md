# ludus_caldera_server

Installs MITRE Caldera 5.2.0 on a Debian 12 VM. Training-range slots put that VM on VLAN 99 of the same range. The `training-control-zone` blueprint puts it on a dedicated out-of-scope Control Zone range so Blue Team recon never finds Caldera inside a blue network.

## What it does

- Installs Python 3 venv, Go (for Sandcat payload compilation), Node.js/npm (for the Magma UI), and `qemu-guest-agent` (for LUX out-of-band guest-agent relay in air-gapped slots).
- Clones `mitre/caldera` at `ludus_caldera_version` (`5.2.0`) with submodules (`stockpile`, `sandcat`, `atomic`, `response`, `debrief`).
- Writes `/opt/caldera/conf/local.yml` with `api_key_red` and `api_key_blue`, builds the Magma frontend, and starts `caldera.service` on port `8888`.
- Flushes the restart handler, then waits until `GET /api/v2/agents` returns HTTP 200.

## Key variables

| Variable | Default | Purpose |
|---|---|---|
| `ludus_caldera_version` | `5.2.0` | Git tag/branch of `mitre/caldera` |
| `ludus_caldera_port` | `8888` | HTTP listen port |
| `ludus_caldera_api_key_red` | `LUX-CALDERA-RED-KEY-CHANGE-ME` | REST API key (`KEY` header) configured in LUX slot settings |
| `ludus_caldera_api_key_blue` | `LUX-CALDERA-BLUE-KEY-CHANGE-ME` | Blue API key |
| `ludus_caldera_red_password` | `MeowRedPassword123!` | Caldera UI password for user `red` |
| `ludus_caldera_blue_password` | `MeowBluePassword123!` | Caldera UI password for user `blue` |
