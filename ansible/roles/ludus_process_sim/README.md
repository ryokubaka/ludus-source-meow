# ludus_process_sim (1.1.0)

Runs a Modbus TCP tank-and-pump simulator on port 502 and logs every write.

## Why this role exists

The OT VLAN needs a live process for the HMI and PLC to read, and defenders need to see who changed it.

## What it models

One water storage tank. Holding registers, 0-based client address:

| Address | Meaning | Start | Written by |
|---|---|---|---|
| 0 | Tank level percent | 40 | Simulator |
| 1 | Drain pump (0 off, 1 on) | 0 | Simulator |
| 2 | Level setpoint percent | 50 | Operator |
| 3 | Inlet valve (0 closed, 1 open) | 1 | Operator |

Once a second the open inlet adds 1% and the running pump removes 2%. The built-in controller runs the pump whenever the level is above the setpoint, so the level moves toward the setpoint at 1% per second and then hovers around it. The inlet never moves by itself. Closing it lets the level fall to the setpoint and stop there. There is no pressure, flow, or chemical dosing.

Writes to registers 0 and 1 are accepted and overwritten on the next second. Restarting the service resets every register.

## Write log

Each client write adds a line to `/var/log/ludus-process-sim/modbus-writes.log` and to the journal:

```text
2027-01-02T20:02:33Z modbus write src=10.5.40.10 fc=6 register=2 name=setpoint old=50 new=85
```

## Variables

| Variable | Default | Purpose |
|---|---|---|
| `ludus_process_sim_port` | `502` | Modbus TCP port |
| `ludus_process_sim_pymodbus_version` | `3.8.6` | pymodbus pin |
| `ludus_process_sim_log_dir` | `/var/log/ludus-process-sim` | Write log directory |
