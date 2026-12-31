# Cyber Training Exercise Range (Lite)

Slim 4-VM subset of [`training-range`](../training-range/) for fast cross-OS deploys, Windows + Linux red/blue testing, and smaller Ludus hosts. Red VLAN 99 runs MITRE Caldera 5.2.0 on Debian 12. Blue IT VLAN 10 has a Linux Sandcat target (`target01`), a Windows Server 2019 Sandcat target (`ws01`), and a Debian analyst host (`analyst01`). Inter-VLAN default is DROP. VLAN 99 can reach VLAN 10; VLAN 10 can reach VLAN 99 only on TCP `8888` (Sandcat beacon). WireGuard can open Caldera `:8888`, SSH (`22`) on both VLANs, and RDP (`3389`) to VLAN 10.

For a Blue-only range with no local Caldera VM, use [`training-range-blue`](../training-range-blue/) and [`training-control-zone`](../training-control-zone/).

This lite range keeps the same Caldera server/agent roles, `blue-it` Sandcat group, and exercise cell/zone markers as the full range. It drops Kali, Adaptix, Active Directory DC, Security Onion, Velociraptor, OpenVAS, and the OT VLAN.

## Quick Start

```bash
ludus source add https://github.com/ryokubaka/ludus-source-meow --all
ludus templates build -n debian-13-x64-server-template,debian-12-x64-server-template
ludus templates build -n win2019-server-x64-template
ludus blueprint apply ryokubaka-ludus-source-meow/training-range-lite
ludus range deploy
```

Testing Mode blocks guest internet after deploy. Leave Testing Mode off until Caldera and the Sandcat agents have finished their first install.

## Network Diagram

```mermaid
graph TB
    subgraph VLAN99["VLAN 99 - Red"]
        CALDERA["caldera 5.2.0<br/>10.X.99.10:8888"]
    end
    subgraph VLAN10["VLAN 10 - Blue IT"]
        TARGET["target01 Linux Sandcat<br/>10.X.10.10"]
        WS01["ws01 Windows Sandcat<br/>10.X.10.12"]
        ANALYST["analyst01<br/>10.X.10.11"]
    end
    TARGET -->|Sandcat beacon| CALDERA
    WS01 -->|Sandcat beacon| CALDERA
    ANALYST -.-> TARGET
    ANALYST -.-> WS01
```

> Replace `X` with your range's second octet (`ludus range list`).

## VM Details

| VM Name | Template | IP | Role |
|---|---|---|---|
| `{{ range_id }}-caldera` | debian-12-x64-server-template | 10.X.99.10 | MITRE Caldera 5.2.0 server (`:8888`, red REST API) |
| `{{ range_id }}-target01` | debian-13-x64-server-template | 10.X.10.10 | Blue IT Linux Sandcat agent (`blue-it`) + qemu-guest-agent |
| `{{ range_id }}-analyst01` | debian-13-x64-server-template | 10.X.10.11 | Blue analyst host |
| `{{ range_id }}-ws01` | win2019-server-x64-template | 10.X.10.12 | Blue IT Windows Sandcat agent (`blue-it`) + qemu-guest-agent |

**RAM required:** ~11 GB (Caldera 3 GB + target01 2 GB + analyst01 2 GB + ws01 4 GB)  
**vCPUs:** 8

Caldera is 3 GB because `ludus_caldera_server` compiles the Magma Vue UI with `npm run build` during deploy, and a 2 GiB guest hits the memory cap during that build.

## Credentials

| Account | Username | Password | Scope |
|---|---|---|---|
| Debian | debian | debian | caldera / target01 / analyst01 |
| Windows | localuser | password | ws01 (Ludus default Windows template credentials) |
| Caldera red | red | `MeowRedPassword123!` | UI `http://10.X.99.10:8888` |
| Caldera blue | blue | `MeowBluePassword123!` | UI `http://10.X.99.10:8888` |
| Caldera REST | `KEY` header | `LUX-CALDERA-RED-KEY-CHANGE-ME` | `/api/v2/` |

## Requirements

- Ludus v2.0+
- Templates: `debian-13-x64-server-template`, `debian-12-x64-server-template` (Caldera), `win2019-server-x64-template`
- Source roles listed in `requirements.yml`
- Testing Mode off (or install hosts allowlisted) for first-time package downloads
