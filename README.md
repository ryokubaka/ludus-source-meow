# Ludus Source - Meow

Custom [Ludus](https://docs.ludus.cloud) blueprints, Packer templates, and Ansible roles.
Modeled on the [Bad Sector Labs source layout](https://github.com/badsectorlabs/ludus-source-bsl).

This source ships Security Onion labs and cyber training exercise range blueprints.

Add the source; install the resources; then apply them to your range configurations and deployments.

## Quick Start

```bash
# Add this source to your Ludus server (interactive installer)
ludus source add https://github.com/ryokubaka/ludus-source-meow

# Or install everything non-interactively
ludus source add https://github.com/ryokubaka/ludus-source-meow --all

# Local development (upload from a directory)
ludus source add -d ./ludus-source-meow --id meow
# After edits:
ludus source update meow -d ./ludus-source-meow

# Build any Packer templates this source ships
ludus templates build

# Apply a blueprint and deploy
ludus blueprint apply ryokubaka-ludus-source-meow/securityonion3-lab
ludus range deploy
ludus range logs -f
```

See [Ludus Sources docs](https://docs.ludus.cloud/docs/using-ludus/sources) for flags (`--blueprints`, `--templates`, `--source-roles`, `--ref`, private git, etc.).

New to Packer / Ludus templates? Start with [docs/templates-for-dummies.md](./docs/templates-for-dummies.md).

## What this source is for

Meow ships a **Security Onion lab stack** for Ludus: Packer golden images, blueprints that wire AD targets + SO + Kali, and Ansible roles that make `so-setup`, Fleet enrollment, Elastic Security, Sysmon, and Adaptix C2 survive real Ludus/Proxmox quirks. It also ships a **cyber training exercise range** with per-slot Caldera, Velociraptor, OpenVAS, and OT roles, a slim **training-range-lite** 4-VM Linux + Windows range for fast cross-OS deploys and smaller hosts, a **training-range-blue** Blue-only range, and a **training-control-zone** shared Caldera range so Blue recon never finds Caldera inside the blue network.

Upstream Security Onion is not meant for unattended installs. These roles automate the CI `TESTING` path for labs, then heal the failure modes that leave the SOC grid on **Fault**, agents unenrolled, or Adaptix unable to build.

## Blueprints

| Blueprint ID | Name | VMs | Description |
|---|---|---|---|
| [`starter-lab`](./blueprints/starter-lab/) | Starter Lab | 2 | Minimal Kali + Debian target — skeleton for new blueprints |
| [`securityonion-lab`](./blueprints/securityonion-lab/) | Security Onion 2.4 Lab | 4 | Standalone SO 2.4 + `meow.local` DC/Win11 + Kali Adaptix |
| [`securityonion3-lab`](./blueprints/securityonion3-lab/) | Security Onion 3 Lab | 4 | Standalone SO 3.3.0 + same topology as above |
| [`training-range`](./blueprints/training-range/) | Cyber Training Exercise Range | 14 | One range per slot: red Kali + Adaptix + Caldera 5.2.0, enriched IT AD (350+ BadBlood users/groups/GPOs, ADCS ESC1/ESC4/ESC8, GHOSTS user emulation, Velociraptor, OpenVAS, analyst, Sandcat), SO 3.3, OT HMI/OpenPLC/sim, and VLAN 50 Hollownet Fake Internet (370+ predefined HTTPS websites) |
| [`training-range-lite`](./blueprints/training-range-lite/) | Cyber Training Exercise Range (Lite) | 4 | Slim Linux + Windows range: Caldera 5.2.0 on VLAN 99, Linux Sandcat target + Windows Server 2019 Sandcat target + analyst on VLAN 10 (~11 GB RAM, 8 vCPUs) |
| [`training-range-blue`](./blueprints/training-range-blue/) | Cyber Training Exercise Range (Blue) | 2 | Blue-only Debian 13 range: Sandcat target + analyst on VLAN 10 (~4 GB RAM). No Caldera or Red VMs |
| [`training-control-zone`](./blueprints/training-control-zone/) | Cyber Training Control Zone | 1 | Out-of-scope shared Caldera 5.2.0 on VLAN 99 (`10.X.99.10:8888`) for Blue ranges and LUX |

Both SO labs use the same VLAN layout: **10** = sniffed AD targets, **20** = SO/SOC, **99** = Kali. `training-range` adds VLAN **40** for OT. `training-range-lite` uses VLAN **99** for Caldera and VLAN **10** for the Sandcat target and analyst. On those all-in-one ranges, VLAN 10 reaches VLAN 99 only on TCP **8888**. `training-range-blue` is VLAN **10** only and enrolls Sandcat to `training-control-zone`. See each blueprint README for diagrams, credentials, and RAM.

### `training-range` deploys

- VLAN 99: two Kali attack boxes; Adaptix C2 on `kali01` (same role stack as the SO labs); MITRE Caldera 5.2.0 on `caldera` (`10.X.99.10:8888`)
- VLAN 10: `meow.local` DC (350+ BadBlood users, nested groups, randomized corporate GPOs, vulnerable ADCS `ESC1`/`ESC4`/`ESC8`), two Win11 workstations with CMU SEI GHOSTS constant user emulation (domain AutoLogon, Fake Internet browsing, Word/PowerPoint activity), analyst desktop, Velociraptor, OpenVAS; Sandcat agents on `dc01` / `ws01` / `ws02`
- VLAN 20: Security Onion 3.3 standalone
- VLAN 40: FUXA HMI, OpenPLC Runtime v4, Modbus process simulator; Sandcat agent on `hmi`
- VLAN 50: Hollownet offline Fake Internet (`inet`, `10.X.50.10`) serving catch-all DNS, per-site HTTPS certificates, and 370+ predefined websites + custom scenario overlays while Ludus testing mode blocks external Internet
- Inter-VLAN DROP, Sysmon, and Fleet agents on the Windows hosts

### `training-range` still missing

- Security Onion sniff coverage beyond VLAN 10
- A prebuilt FUXA project wired to the PLC and simulator

### `training-range-lite` deploys

- 4 VMs (1 Debian 12 Caldera + 2 Debian 13 + 1 Windows Server 2019), ~11 GB RAM, 8 vCPUs
- VLAN 99: MITRE Caldera 5.2.0 on `caldera` (`10.X.99.10:8888`)
- VLAN 10: Linux Sandcat target `target01` (`10.X.10.10`), analyst host `analyst01` (`10.X.10.11`), and Windows Server 2019 Sandcat target `ws01` (`10.X.10.12`)
- Inter-VLAN DROP; VLAN 99 reaches VLAN 10; VLAN 10 reaches Caldera only on TCP 8888; Sandcat + qemu-guest-agent on both `target01` and `ws01` for LUX

### `training-range-blue` deploys

- 2 Debian 13 VMs, ~4 GB RAM, 4 vCPUs
- VLAN 10: Sandcat target `target01` and analyst host `analyst01`
- No Caldera VM and no Red VLAN. `target01` uses `ludus_caldera_server_url` (placeholder `http://10.CTRL.99.10:8888`) and group `{{ range_id }}-blue`

### `training-control-zone` deploys

- 1 Debian 12 VM, ~3 GB RAM, 2 vCPUs
- VLAN 99: shared MITRE Caldera 5.2.0 on `caldera` (`10.X.99.10:8888`)
- `exercise_cell_red` / `exercise_zone_control`; WireGuard TCP 8888 and SSH 22; `inter_vlan_default: DROP`; router WAN admits TCP 8888 to Caldera for Blue-range Sandcat

## Templates

| Template | Description |
|---|---|
| `securityonion-2.4-x64-template` | SO 2.4 Packer base — see [`templates/README.md`](./templates/README.md) |
| `securityonion-3.3-x64-template` | SO 3.3.0 Packer base |

```bash
ludus templates build -n securityonion-2.4-x64-template
ludus templates build -n securityonion-3.3-x64-template
```

Ludus clones only **one** NIC at deploy time. `ludus_securityonion` attaches sniff `net1` via the Proxmox API and puts the range bridge in hub mode so Zeek/Suricata see VLAN 10 traffic. Set `ludus_so_sniff_tag: ""` to leave that NIC untagged and capture every VLAN on the range bridge. [LUX](https://github.com/ryokubaka/ludus-ux) may also attach that NIC (idempotent). Official packet-capture notes: [Ludus networking](https://docs.ludus.cloud/docs/networking#packet-capture).

## Ansible roles (high level)

Roles are vendored under [`ansible/roles/`](./ansible/roles/). Full tables and submodule notes live in [`ansible/README.md`](./ansible/README.md). Each role folder has a deeper README (why it exists, task flow, variables, failure modes).

| Role | Version | Runs on | Why it exists |
|---|---|---|---|
| [`ludus_securityonion`](./ansible/roles/ludus_securityonion/) | 1.2.25 | SO manager | Attach sniff NIC, run `so-setup`, heal `/nsm` / containers / Fleet grid so boot highstate does not leave SOC on Fault |
| [`ludus_so_elastic_security`](./ansible/roles/ludus_so_elastic_security/) | 1.0.15 | SO manager | Trial license, Elastic Defend detect mode, prebuilt Kibana rules, SOC/Kibana admin grants + file-realm sync for Hunt |
| [`ludus_so_elastic_agent`](./ansible/roles/ludus_so_elastic_agent/) | 1.0.13 | Endpoints | Enroll Linux/Windows into SO Fleet `endpoints-initial`; Windows uses SO bootstrapper when MSI QuietExec lies and waits out async install |
| [`ludus_sysmon`](./ansible/roles/ludus_sysmon/) | 1.0.5 | Windows | Install Sysmon64 so `windows-endpoints` has the Operational channel SO already collects |
| [`ludus_adaptix_deps`](./ansible/roles/ludus_adaptix_deps/) | 1.0.2 | Kali | Qt6 Svg/Qml/private headers + git safe.directory / Extension-Kit ownership for Adaptix redeploys |
| [`ludus_adaptix_c2_fix`](./ansible/roles/ludus_adaptix_c2_fix/) | 1.0.0 | Kali | After [`badsectorlabs.ludus_adaptix_c2`](https://github.com/badsectorlabs/ludus_adaptix_c2): v1.2 YAML profile + systemd unit Go can run under |
| [`ludus_velociraptor_server`](./ansible/roles/ludus_velociraptor_server/) | 1.0.0 | Debian | Velociraptor server, GUI on 8889, client config export |
| [`ludus_velociraptor_client`](./ansible/roles/ludus_velociraptor_client/) | 1.0.0 | Windows/Debian | Enroll Velociraptor clients from the server config |
| [`ludus_openvas`](./ansible/roles/ludus_openvas/) | 1.0.0 | Debian | Greenbone Community / OpenVAS containers, UI on 443 |
| [`ludus_openplc`](./ansible/roles/ludus_openplc/) | 1.0.0 | Debian | OpenPLC Runtime v4 |
| [`ludus_fuxa_hmi`](./ansible/roles/ludus_fuxa_hmi/) | 1.0.0 | Debian | FUXA web HMI on 1881 |
| [`ludus_process_sim`](./ansible/roles/ludus_process_sim/) | 1.0.0 | Debian | Modbus TCP tank/pump simulator |
| [`ludus_caldera_server`](./ansible/roles/ludus_caldera_server/) | 1.0.0 | Debian | MITRE Caldera 5.2.0 on VLAN 99 (slot red or shared Control Zone), REST on 8888, qemu-guest-agent for LUX |
| [`ludus_caldera_agent`](./ansible/roles/ludus_caldera_agent/) | 1.1.1 | Windows/Debian | Enroll Sandcat against a local Caldera VM or `ludus_caldera_server_url`; default group `{{ range_id }}-blue`; adds Windows Defender exclusion + ensures `qemu-guest-agent` |

### Recommended order on an SO lab

```text
SO manager:     ludus_securityonion → ludus_so_elastic_security
Windows hosts:  ludus_sysmon → ludus_so_elastic_agent  (role-level depends_on SO)
Kali:           ludus_adaptix_deps → badsectorlabs.ludus_adaptix_c2 → ludus_adaptix_c2_fix
```

Pin Adaptix with `ludus_adaptix_c2_version: v1.2` and `ludus_adaptix_c2_go_version: "1.25.4"` (v1.2 `go.mod` requires it). Fleet agents need **role-level** `depends_on` pointing at `ludus_securityonion` — VM-level `depends_on` is ignored by Ludus.

## Layout

```text
ludus-source-meow/
├── source.yml                 # repo-level metadata (required for a clean catalog)
├── docs/                      # dummy-friendly Packer / template notes
├── scripts/                   # changelog release (CI on main)
├── blueprints/<id>/           # blueprint.yml + range-config.yml (+ requirements.yml, README)
├── templates/<name>/          # Packer *.pkr.hcl (+ http/ or Autounattend.xml)
└── ansible/
    ├── roles/<role>/          # or submodule
    └── collections/<coll>/    # directory with galaxy.yml (or submodule)
```

## Contributing

See [docs/](./docs/) for a dummy-friendly Packer / template walkthrough.

See [CONTRIBUTING.md](./CONTRIBUTING.md) for blueprint authoring rules and range-config conventions.

See [CHANGELOG.md](./CHANGELOG.md) for release history.

## License

AGPL-3.0-or-later — See [LICENSE](./LICENSE)
