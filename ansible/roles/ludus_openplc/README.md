# ludus_openplc (1.1.0)

Clones OpenPLC Runtime v4, runs the official `install.sh`, and loads a plant supervisor program.

## Why this role exists

The training-range OT VLAN needs a real PLC runtime. OpenPLC v4 ships without a program and answers no Modbus traffic until one is loaded.

## Task flow

1. Clone the pinned runtime and run its installer.
2. When the range has a `ludus_process_sim` VM, compile `files/plant_supervisor.c` and enable the Modbus client and server plugins.
3. Create the API user.

## Supervisor program

The program reads the simulator once a second and never writes to it, so it cannot disturb grading or fill the simulator's write log. It serves these holding registers on tcp/502:

| Address | Meaning |
|---|---|
| 0-3 | Copies of the simulator's level, pump, setpoint, and inlet |
| 4 | High level alarm (80 or more) |
| 5 | Low level alarm (20 or less) |
| 6 | Setpoint outside 40-60 |
| 7 | Heartbeat, counts seconds |

The program is C against the runtime's program interface, so it builds without the OpenPLC Editor. A program uploaded later through the API replaces it.

## Variables

| Variable | Default | Purpose |
|---|---|---|
| `ludus_openplc_version` | `v4.0.4` | Git tag |
| `ludus_openplc_dir` | `/opt/openplc-runtime` | Install path |
| `ludus_openplc_load_program` | `true` | Load the supervisor program |
| `ludus_openplc_sim_address` | `<sim hostname>.home.arpa` | Simulator address |
| `ludus_openplc_user` / `_password` | `openplc` / `MeowMeow123` | API user for tcp/8443 |
