# ludus_fuxa_hmi (1.0.0)

Installs Docker and runs the FUXA web HMI/SCADA editor on tcp/1881.

## Why this role exists

FUXA is a real Modbus-capable HMI. The role starts the official container with persistent volumes. It does not ship a prebuilt project; operators add Modbus connections to the PLC and process simulator after deploy.

## Variables

| Variable | Default | Purpose |
|---|---|---|
| `ludus_fuxa_image` | `frangoteam/fuxa:latest` | Container image |
| `ludus_fuxa_port` | `1881` | Host port |
