# Cyber Training Exercise Range

One Ludus range for a cyber training exercise slot. Red, IT, SOC, and OT sit on separate VLANs with inter-VLAN DROP. Includes a per-slot MITRE Caldera 5.2.0 server (`10.X.99.10:8888`) and Sandcat agents on blue IT/OT targets for LUX manual-approval orchestration.

VLAN 10 may open VLAN 99 only on TCP `8888` (Sandcat beacon). Blue IT cannot port-scan the rest of the red VLAN. VLAN 99 still reaches VLAN 10 for Red operations.

For Blue recon that must not find a Caldera VM in the slot range, use [`training-range-blue`](../training-range-blue/) with [`training-control-zone`](../training-control-zone/).

Security Onion sniff `net1` still tags VLAN 10 only, so Zeek/Suricata see IT traffic. OT, SOC, and red are not on that sniff NIC (see source issue `#11`).

## Quick Start

```bash
ludus source add https://github.com/ryokubaka/ludus-source-meow --all
ludus templates build -n securityonion-3.3-x64-template,win2019-server-x64-template,win11-25h2-x64-enterprise-template,kali-x64-desktop-template,debian-13-x64-server-template,debian-12-x64-server-template
ludus blueprint apply ryokubaka-ludus-source-meow/training-range
ludus range deploy
```

Testing Mode blocks guest internet after deploy. Leave Testing Mode off until Security Onion, Velociraptor, OpenVAS, OpenPLC, FUXA, the process simulator, Caldera, and Adaptix have finished their first install.

## Network Diagram

```mermaid
graph TB
    subgraph VLAN99["VLAN 99 - Red"]
        KALI1["kali01 + Adaptix<br/>10.X.99.1"]
        KALI2["kali02<br/>10.X.99.2"]
        CALDERA["caldera 5.2.0<br/>10.X.99.10:8888"]
    end
    subgraph VLAN10["VLAN 10 - IT"]
        DC["dc01 meow.local<br/>10.X.10.10"]
        WS1["ws01<br/>10.X.10.11"]
        WS2["ws02<br/>10.X.10.12"]
        ANALYST["analyst01<br/>10.X.10.13"]
        VELO["velo<br/>10.X.10.20"]
        OVAS["openvas<br/>10.X.10.21"]
        SNIFF["SO net1 sniff"]
    end
    subgraph VLAN20["VLAN 20 - SOC"]
        SO["so<br/>10.X.20.20"]
    end
    subgraph VLAN40["VLAN 40 - OT"]
        HMI["hmi FUXA<br/>10.X.40.10"]
        PLC["plc OpenPLC<br/>10.X.40.20"]
        SIM["sim Modbus<br/>10.X.40.30"]
    end
    KALI1 -.-> DC
    KALI1 -.-> WS1
    KALI2 -.-> PLC
    ANALYST -->|SOC HTTPS| SO
    DC --- SNIFF
    WS1 --- SNIFF
    HMI --- PLC
    HMI --- SIM
```

> Replace `X` with your range's second octet (`ludus range list`).

## VM Details

| VM Name | Template | IP | Role |
|---|---|---|---|
| `{{ range_id }}-kali01` | kali-x64-desktop-template | 10.X.99.1 | Attack box + Adaptix C2 |
| `{{ range_id }}-kali02` | kali-x64-desktop-template | 10.X.99.2 | Attack box |
| `{{ range_id }}-caldera` | debian-12-x64-server-template | 10.X.99.10 | MITRE Caldera 5.2.0 server (`:8888`, red REST API; pinned to Debian 12 for Python 3.11 wheels) |
| `{{ range_id }}-inet` | debian-13-x64-server-template | 10.X.50.10 | Offline Fake Internet (Hollownet, 400+ predefined HTTPS websites + catch-all DNS + lab CA) |
| `{{ range_id }}-dc01` | win2019-server-x64-template | 10.X.10.10 | primary-dc `meow.local` + 350+ BadBlood users/groups/GPOs + ADCS (`ESC1`/`ESC4`/`ESC8`) + DNS forwarder to Hollownet + Sysmon + Fleet + Velociraptor + Sandcat |
| `{{ range_id }}-ws01` | win11-25h2-x64-enterprise-template | 10.X.10.11 | domain member workstation + GHOSTS user emulation (`MEOW\jsmith`, browser + Word/PowerPoint) + Hollownet trust + Sysmon + Fleet + Velociraptor + Sandcat |
| `{{ range_id }}-ws02` | win11-25h2-x64-enterprise-template | 10.X.10.12 | domain member workstation + GHOSTS user emulation (`MEOW\mgarcia`, executive profile) + Hollownet trust + Sysmon + Fleet + Velociraptor + Sandcat |
| `{{ range_id }}-analyst01` | win11-25h2-x64-enterprise-template | 10.X.10.13 | analyst desktop + Hollownet trust + Sysmon + Fleet + Velociraptor client |
| `{{ range_id }}-velo` | debian-13-x64-server-template | 10.X.10.20 | Velociraptor server |
| `{{ range_id }}-openvas` | debian-13-x64-server-template | 10.X.10.21 | Greenbone / OpenVAS |
| `{{ range_id }}-so` | securityonion-3.3-x64-template | 10.X.20.20 | Standalone Security Onion 3.3 |
| `{{ range_id }}-hmi` | debian-13-x64-server-template | 10.X.40.10 | FUXA HMI + Sandcat + qemu-guest-agent |
| `{{ range_id }}-plc` | debian-13-x64-server-template | 10.X.40.20 | OpenPLC Runtime v4 |
| `{{ range_id }}-sim` | debian-13-x64-server-template | 10.X.40.30 | Modbus tank/pump simulator |

**RAM required:** ~68 GB  
**Domain:** `meow.local`

## Credentials

| Account | Username | Password | Scope |
|---|---|---|---|
| OS | onion | onion | SO SSH |
| SOC | onion@ludus.local | MeowMeow123 | Security Onion Console |
| Velociraptor | admin | MeowMeow123 | GUI `https://10.X.10.20:8889` |
| OpenVAS | admin | MeowMeow123 | GSA `https://10.X.10.21` |
| Domain admin | `MEOW\domainadmin` | `password` | `meow.local` |
| Domain user | `MEOW\domainuser` | `password` | `meow.local` |
| Windows local | `localuser` | `password` | DC / Win11 local admin |
| Kali | kali | kali | attack boxes |
| Debian | debian | debian | velo / openvas / caldera / OT hosts |
| Caldera red | red | MeowRedPassword123! | UI `http://10.X.99.10:8888` |
| Caldera blue | blue | MeowBluePassword123! | UI `http://10.X.99.10:8888` |
| Caldera API red | — | `LUX-CALDERA-RED-KEY-CHANGE-ME` | REST `KEY` header |
| Caldera API blue | — | `LUX-CALDERA-BLUE-KEY-CHANGE-ME` | REST `KEY` header |
| Adaptix | any username | `pass` | teamserver `localhost:4321` /endpoint |

Adaptix: on kali01 run `adaptixclient`, connect to `https://127.0.0.1:4321/endpoint` (password `pass`). WireGuard can reach kali01 `:4321`.

Caldera: `http://10.X.99.10:8888`. WireGuard can reach the REST API on `:8888`.

FUXA: `http://10.X.40.10:1881`. Connect Modbus devices to the PLC and the process simulator after deploy. OpenPLC editor port is tcp/8443. Process simulator holding registers (0-based): 0 tank level, 1 pump, 2 setpoint, 3 inlet valve.

Red VLAN 99 cannot open the SOC UI. VLAN 10 analysts can.

## Still missing

- Security Onion still sniffs only VLAN 10.
- FUXA starts with an empty project; operators add the Modbus connections.

## Requirements

- Ludus v2.0+
- Templates: `securityonion-3.3-x64-template`, `win2019-server-x64-template`, `win11-25h2-x64-enterprise-template`, `kali-x64-desktop-template`, `debian-13-x64-server-template`, `debian-12-x64-server-template` (for Caldera 5.2.0)
- Source roles listed in `requirements.yml`
- Galaxy role: `badsectorlabs.ludus_adaptix_c2` (declared in `requirements.yml`)
- Testing Mode off (or install hosts allowlisted) for first-time package downloads
