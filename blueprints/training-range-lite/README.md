# Cyber Training Exercise Range (Lite)

Slim 3-VM subset of [`training-range`](../training-range/) for fast deploys, role testing, and smaller Ludus hosts. Every guest is Debian 12. Red VLAN 99 runs MITRE Caldera 5.2.0. Blue IT VLAN 10 has a Sandcat target with `qemu-guest-agent` and an analyst host. Inter-VLAN default is DROP. VLAN 99 can reach VLAN 10; VLAN 10 can reach VLAN 99 only on TCP `8888` (Sandcat beacon). WireGuard can open Caldera `:8888` and SSH on both VLANs.

For a Blue-only range with no local Caldera VM, use [`training-range-blue`](../training-range-blue/) and [`training-control-zone`](../training-control-zone/).

This lite range keeps the same Caldera server/agent roles, `blue-it` Sandcat group, and exercise cell/zone markers as the full range. It drops Kali, Adaptix, Windows AD, Security Onion, Velociraptor, OpenVAS, and the OT VLAN.

## Quick Start

```bash
ludus source add https://github.com/ryokubaka/ludus-source-meow --all
ludus templates build -n debian-12-x64-server-template
ludus blueprint apply ryokubaka-ludus-source-meow/training-range-lite
ludus range deploy
```

Testing Mode blocks guest internet after deploy. Leave Testing Mode off until Caldera and the Sandcat agent have finished their first install.

## Network Diagram

```mermaid
graph TB
    subgraph VLAN99["VLAN 99 - Red"]
        CALDERA["caldera 5.2.0<br/>10.X.99.10:8888"]
    end
    subgraph VLAN10["VLAN 10 - Blue IT"]
        TARGET["target01 Sandcat<br/>10.X.10.10"]
        ANALYST["analyst01<br/>10.X.10.11"]
    end
    TARGET -->|Sandcat beacon| CALDERA
    ANALYST -.-> TARGET
```

> Replace `X` with your range's second octet (`ludus range list`).

## VM Details

| VM Name | Template | IP | Role |
|---|---|---|---|
| `{{ range_id }}-caldera` | debian-12-x64-server-template | 10.X.99.10 | MITRE Caldera 5.2.0 server (`:8888`, red REST API) |
| `{{ range_id }}-target01` | debian-12-x64-server-template | 10.X.10.10 | Blue IT Sandcat agent (`blue-it`) + qemu-guest-agent |
| `{{ range_id }}-analyst01` | debian-12-x64-server-template | 10.X.10.11 | Blue analyst host |

**RAM required:** ~7 GB (Caldera 3 GB + target 2 GB + analyst 2 GB)  
**vCPUs:** 6

Caldera is 3 GB because `ludus_caldera_server` compiles the Magma Vue UI with `npm run build` during deploy, and a 2 GiB guest hits the memory cap during that build.

## Credentials

| Account | Username | Password | Scope |
|---|---|---|---|
| Debian | debian | debian | caldera / target01 / analyst01 |
| Caldera red | red | `MeowRedPassword123!` | UI `http://10.X.99.10:8888` |
| Caldera blue | blue | `MeowBluePassword123!` | UI `http://10.X.99.10:8888` |
| Caldera REST | `KEY` header | `LUX-CALDERA-RED-KEY-CHANGE-ME` | `/api/v2/` |

## Requirements

- Ludus v2.0+
- Template: `debian-12-x64-server-template`
- Source roles listed in `requirements.yml`
- Testing Mode off (or install hosts allowlisted) for first-time package downloads
