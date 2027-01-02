# ludus_fuxa_hmi (1.2.0)

Installs Docker and runs the FUXA web HMI/SCADA editor on tcp/1881.

## Why this role exists

FUXA is a real Modbus-capable HMI. The role starts the official container with persistent volumes. FUXA downloads its Modbus driver from npm, which testing mode blocks, so the role installs it during the deploy and keeps it on a volume.

When the range has a `ludus_process_sim` VM, the role also connects to it and adds a **Plant** screen with the tank level, pump, inlet valve, and an editable setpoint. A `ludus_openplc` VM adds a read-only **PLC** screen. It only does this while the FUXA project is empty, so a redeploy keeps what operators built. A redeploy does refresh the address of those two devices.

## Variables

| Variable | Default | Purpose |
|---|---|---|
| `ludus_fuxa_image` | `frangoteam/fuxa:1.3.7` | Container image |
| `ludus_fuxa_port` | `1881` | Host port |
| `ludus_fuxa_sim_address` | *(empty)* | Process simulator address. Empty finds the VM with the `ludus_process_sim` role |
| `ludus_fuxa_sim_port` | `ludus_process_sim_port` → `502` | Process simulator Modbus port |
| `ludus_fuxa_use_dns_name` | `true` | Store `<hostname>.home.arpa` in the project and map it inside the container |
| `ludus_fuxa_add_plc` | `true` | Add the PLC screen when a PLC exists |
