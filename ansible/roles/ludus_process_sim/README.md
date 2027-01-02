# ludus_process_sim (1.0.1)

Runs a Modbus TCP tank-and-pump simulator on port 502.

## Why this role exists

The OT VLAN needs a live process for the HMI and PLC to read. This role installs a pinned pymodbus server that updates holding registers once a second.

Holding registers, 0-based client address:

| Address | Meaning |
|---|---|
| 0 | Tank level percent |
| 1 | Pump state (0/1) |
| 2 | Setpoint percent |
| 3 | Inlet valve (0/1) |

The controller runs the pump to hold the tank level at the setpoint, about one percent per second. Change the setpoint and the level follows it.

## Variables

| Variable | Default | Purpose |
|---|---|---|
| `ludus_process_sim_port` | `502` | Modbus TCP port |
| `ludus_process_sim_pymodbus_version` | `3.8.6` | pymodbus pin |
