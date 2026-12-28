# ludus_caldera_agent

Enrolls a Windows or Linux exercise target VM into the slot's MITRE Caldera server (`{{ range_id }}-caldera`) using the Sandcat agent so LUX can run White Cell-approved ATT&CK steps.

## Key variables

| Variable | Default | Purpose |
|---|---|---|
| `ludus_caldera_server` | `{{ range_id }}-caldera` | Inventory hostname of the slot's Caldera server |
| `ludus_caldera_port` | `8888` | Caldera HTTP port |
| `ludus_caldera_agent_group` | `blue` | Caldera agent group (e.g. `blue-it`, `blue-ot`) |
