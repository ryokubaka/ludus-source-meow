# Cyber Training Exercise Range

One Ludus range for a cyber training exercise slot. IT, SOC, OT, Fake Internet, and Red Kali/Adaptix sit on separate VLANs with inter-VLAN DROP. MITRE Caldera lives in a separate shared [`training-control-zone`](../training-control-zone/) range so Blue Team recon inside their own network never discovers a Caldera server. Sandcat agents on `dc01`, `ws01`, `ws02`, and `hmi` enroll to `http://10.CTRL.99.10:8888` under group `{{ range_id }}-blue` (replace `CTRL` with your Control Zone range number). VLAN 50 also hosts a red-cell HTTPS redirector (`cdn01`) with a Hollownet-issued certificate so Red can expose Adaptix `BeaconHTTP` listeners and payloads through a plausible Fake Internet domain.

## Monitoring coverage

Security Onion's sensor covers **VLAN 10 only**, by design (`ludus_so_sniff_tag: 10`). Zeek and Suricata see all traffic to, from, and inside IT, including IT-to-OT sessions. They do not see traffic inside VLAN 40, VLAN 20, VLAN 50, or VLAN 99. Defenders watch OT from its own hosts: the simulator logs every Modbus write with its source in `/var/log/ludus-process-sim/modbus-writes.log`, and the Linux hosts keep `/var/log/auth.log` and `/var/log/syslog`.

An untagged sensor (`ludus_so_sniff_tag: ""`) would cover every VLAN, but it would also show defenders red's internal traffic and change what the exercise teaches.

## Quick Start

```bash
ludus source add https://github.com/ryokubaka/ludus-source-meow --all
ludus templates build -n securityonion-3.5-x64-template,win2019-server-x64-template,win11-25h2-x64-enterprise-template,kali-x64-desktop-template,debian-13-x64-server-template
ludus blueprint apply ryokubaka-ludus-source-meow/training-range
ludus range deploy
```

Testing Mode blocks guest internet after deploy. Leave Testing Mode off until Security Onion, Velociraptor, OpenVAS, OpenPLC, FUXA, the process simulator, and Adaptix have finished their first install. Pair this range with [`training-control-zone`](../training-control-zone/) and replace `CTRL` in `ludus_caldera_server_url`. The deploy succeeds either way: with the placeholder left in, agents wait stopped, and with a real address they retry until Caldera is up.

## Network Diagram

```mermaid
graph TB
    subgraph VLAN99["VLAN 99 - Red"]
        KALI1["kali01 + Adaptix<br/>10.X.99.1"]
        KALI2["kali02<br/>10.X.99.2"]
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
    subgraph VLAN50["VLAN 50 - Fake Internet"]
        INET["inet Hollownet<br/>10.X.50.10"]
        CDN["cdn01 redirector<br/>10.X.50.20"]
    end
    WS1 -->|HTTPS beacon| CDN
    CDN -->|Adaptix listener 8080-8099| KALI1
    KALI1 -.-> DC
    KALI1 -.-> WS1
    KALI2 -.-> PLC
    ANALYST -->|SOC HTTPS| SO
    DC --- SNIFF
    WS1 --- SNIFF
    HMI --- PLC
    HMI --- SIM
    PLC -->|reads| SIM
```

> Replace `X` with your range's second octet (`ludus range list`).

## VM Details

| VM Name | Template | IP | Role |
|---|---|---|---|
| `{{ range_id }}-kali01` | kali-x64-desktop-template | 10.X.99.1 | Attack box + Adaptix C2 + Reflectra loader |
| `{{ range_id }}-kali02` | kali-x64-desktop-template | 10.X.99.2 | Attack box |
| `{{ range_id }}-inet` | debian-13-x64-server-template | 10.X.50.10 | Offline Fake Internet (Hollownet, 400+ predefined HTTPS websites + catch-all DNS + lab CA) |
| `{{ range_id }}-cdn01` | debian-13-x64-server-template | 10.X.50.20 | Red-cell HTTPS redirector (nginx, Hollownet TLS, Adaptix beacon proxy, decoy pages, payload hosting) |
| `{{ range_id }}-dc01` | win2019-server-x64-template | 10.X.10.10 | primary-dc `meow.local` + 350+ BadBlood users, groups, and GPOs + ADCS (`ESC1`/`ESC4`/`ESC8`) + DNS forwarder to Hollownet + Sysmon + Fleet + Velociraptor + Sandcat |
| `{{ range_id }}-ws01` | win11-25h2-x64-enterprise-template | 10.X.10.11 | domain member workstation + GHOSTS user emulation (`MEOW\jsmith`, browser + Word/PowerPoint) + Hollownet trust + Sysmon + Fleet + Velociraptor + Sandcat |
| `{{ range_id }}-ws02` | win11-25h2-x64-enterprise-template | 10.X.10.12 | domain member workstation + GHOSTS user emulation (`MEOW\mgarcia`, executive profile) + Hollownet trust + Sysmon + Fleet + Velociraptor + Sandcat |
| `{{ range_id }}-analyst01` | win11-25h2-x64-enterprise-template | 10.X.10.13 | analyst desktop with tool bookmarks + Hollownet trust + Sysmon + Fleet + Velociraptor client |
| `{{ range_id }}-velo` | debian-13-x64-server-template | 10.X.10.20 | Velociraptor server + BloodHound CE + `ad-collect` and `cert-audit` |
| `{{ range_id }}-openvas` | debian-13-x64-server-template | 10.X.10.21 | Greenbone / OpenVAS |
| `{{ range_id }}-so` | securityonion-3.5-x64-template | 10.X.20.20 | Standalone Security Onion 3.5 |
| `{{ range_id }}-hmi` | debian-13-x64-server-template | 10.X.40.10 | FUXA HMI + Sandcat + qemu-guest-agent |
| `{{ range_id }}-plc` | debian-13-x64-server-template | 10.X.40.20 | OpenPLC Runtime v4 running the plant supervisor program |
| `{{ range_id }}-sim` | debian-13-x64-server-template | 10.X.40.30 | Modbus tank/pump simulator |

**RAM required:** ~67 GB  
**Domain:** `meow.local`

## Credentials

| Account | Username | Password | Scope |
|---|---|---|---|
| OS | onion | onion | SO SSH |
| SOC | onion@ludus.local | MeowMeow123 | Security Onion Console |
| Velociraptor | admin | MeowMeow123 | GUI `https://10.X.10.20:8889` |
| BloodHound | admin | `MeowMeow123!Audit` | `http://10.X.10.20:8080` |
| OpenPLC API | openplc | MeowMeow123 | `https://10.X.40.20:8443/api` |
| OpenVAS | admin | MeowMeow123 | GSA `https://10.X.10.21` |
| Domain admin | `MEOW\domainadmin` | `password` | `meow.local` |
| Domain user | `MEOW\domainuser` | `password` | `meow.local` |
| Windows local | `localuser` | `password` | DC / Win11 local admin |
| Kali | kali | kali | attack boxes |
| Debian | debian | debian | velo / openvas / inet / cdn01 / OT hosts |
| Adaptix | any username | `pass` | teamserver `localhost:4321` /endpoint |

Adaptix: on kali01 run `adaptixclient`, connect to `https://127.0.0.1:4321/endpoint` (password `pass`). WireGuard can reach kali01 `:4321`. In LUX, Red Cell members use the **Red Infrastructure** tab to deploy a redirector domain on `cdn01` (Hollownet certificate + DNS pin + nginx), create a matching `BeaconHTTP` listener on a port from `8080` to `8099`, generate an x64 DLL through Adaptix and Reflectra (`stub.exe`), host it at `https://<domain>/_dl/<name>`, or deliver it to an exercise VM.

Caldera runs in the paired [`training-control-zone`](../training-control-zone/) range at `http://10.CTRL.99.10:8888`. Replace `CTRL` with that range number. Control Zone credentials and WireGuard access are documented there.

## OT process

The simulator models one water tank. Holding registers (0-based) on `sim:502`: 0 tank level, 1 drain pump, 2 setpoint (starts at 50), 3 inlet valve (starts open). The built-in controller runs the pump whenever the level is above the setpoint, moving the level 1% per second. The inlet stays where an operator leaves it. There is no pressure or dosing. Details are in the [`ludus_process_sim` README](../../ansible/roles/ludus_process_sim/README.md).

The PLC reads those values and serves them on `plc:502` with alarms in registers 4 to 6 and a heartbeat in 7. It never writes to the simulator, so grade setpoint changes on `sim`. FUXA at `http://10.X.40.10:1881` has a **Plant** screen and a **PLC** screen.

## Evidence and tools

- Windows hosts audit logons, account and group changes, process creation with command lines, scheduled tasks (4698), and PowerShell. The DC also audits Kerberos, directory changes, and certificate issuance (4886, 4887).
- Linux blue hosts have `/var/log/auth.log`, `/var/log/syslog`, and cron.
- On `velo`, `ad-collect` gathers directory data for BloodHound and `cert-audit` reports exposed certificate templates.
- Generated directory content is seeded, so every team gets the same domain.

Red VLAN 99 cannot open the SOC UI. VLAN 10 analysts can.

## Analyst seats

The range ships one analyst seat. For up to six, copy the `analyst01` entry in the range config before deploying. Seat `n` (2 to 6) is `{{ range_id }}-analyst0n` with hostname `ANALYST0n` and `ip_last_octet` 28 + n (`.30` to `.34`). Each seat adds 4 GB RAM and 2 vCPUs. LUX reads the same rule from `analyst_seats` in `exercise-manifest.yml`.

## Hot Clone

Build the source range from the stock blueprint and leave `10.CTRL.99.10` in place. Agents are installed and stay stopped. After cloning, set the Control Zone address in the clone's range config and run the roles listed under `hotclone.post_clone` in `exercise-manifest.yml` before turning on testing mode:

```bash
ludus range deploy -r <clone> --tags user-defined-roles --only-roles <comma-separated roles>
```

Sources built before blueprint 0.7.0 store addresses inside Velociraptor and need rebuilding.

## Requirements

- Ludus v2.0+
- Templates: `securityonion-3.5-x64-template`, `win2019-server-x64-template`, `win11-25h2-x64-enterprise-template`, `kali-x64-desktop-template`, `debian-13-x64-server-template`
- Source roles listed in `requirements.yml`
- Galaxy roles: `badsectorlabs.ludus_adaptix_c2`, `badsectorlabs.ludus_adcs` (declared in `requirements.yml`)
- Testing Mode off (or install hosts allowlisted) for first-time package downloads
