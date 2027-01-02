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

Meow ships a **Security Onion lab stack** for Ludus: Packer golden images, blueprints that wire AD targets + SO + Kali, and Ansible roles that make `so-setup`, Fleet enrollment, Elastic Security, Sysmon, and Adaptix C2 survive real Ludus/Proxmox quirks. It also ships a **cyber training exercise range** (`training-range`), a slim **training-range-lite** 3-VM Linux + Windows Blue range for fast cross-OS deploys and smaller hosts, and a **training-control-zone** shared Caldera range so Blue recon never finds Caldera inside any Blue Team range.

Upstream Security Onion is not meant for unattended installs. These roles automate the CI `TESTING` path for labs, then heal the failure modes that leave the SOC grid on **Fault**, agents unenrolled, or Adaptix unable to build.

## Blueprints

| Blueprint ID | Name | VMs | Description |
|---|---|---|---|
| [`starter-lab`](./blueprints/starter-lab/) | Starter Lab | 2 | Minimal Kali + Debian target — skeleton for new blueprints |
| [`securityonion-lab`](./blueprints/securityonion-lab/) | Security Onion 2.4 Lab | 4 | Standalone SO 2.4 + `meow.local` DC/Win11 + Kali Adaptix |
| [`securityonion3-lab`](./blueprints/securityonion3-lab/) | Security Onion 3 Lab | 4 | Standalone SO 3.3.0 + same topology as above |
| [`securityonion35-lab`](./blueprints/securityonion35-lab/) | Security Onion 3.5 Lab | 4 | Standalone SO 3.5.0 + same topology as above |
| [`training-range`](./blueprints/training-range/) | Cyber Training Exercise Range | 14 | One range per Blue Team slot: enriched IT AD (350+ BadBlood users, groups, and GPOs, ADCS ESC1/ESC4/ESC8, GHOSTS user emulation, Velociraptor, OpenVAS, analyst, Sandcat), SO 3.5, OT HMI/OpenPLC/sim, VLAN 50 Hollownet Fake Internet (400+ HTTPS sites), and Red Kali + Adaptix. Pairs with `training-control-zone` for shared out-of-scope Caldera |
| [`training-range-lite`](./blueprints/training-range-lite/) | Cyber Training Exercise Range (Lite) | 3 | Slim Blue Team Linux + Windows range on VLAN 10: Debian 13 Sandcat target + Windows Server 2019 Sandcat target + Debian 13 analyst (~8 GB RAM, 6 vCPUs). No local Caldera; pairs with `training-control-zone` |
| [`training-control-zone`](./blueprints/training-control-zone/) | Cyber Training Control Zone | 1 | Out-of-scope shared Caldera 5.2.0 on VLAN 99 (`10.X.99.10:8888`) for all `training-range` and `training-range-lite` Blue slots |

The SO labs use the same VLAN layout: **10** = sniffed AD targets, **20** = SO/SOC, **99** = Kali. `training-range` adds VLAN **40** for OT and VLAN **50** for the Hollownet Fake Internet. Neither `training-range` nor `training-range-lite` places a Caldera VM inside the Blue range — Sandcat agents enroll out to `training-control-zone` (`10.CTRL.99.10:8888`) under group `{{ range_id }}-blue`. See each blueprint README for diagrams, credentials, and RAM.

### `training-range` deploys

- VLAN 99: two Kali attack boxes; Adaptix C2 on `kali01` (no local Caldera — Caldera runs in `training-control-zone`)
- VLAN 10: `meow.local` DC (350+ BadBlood users, nested groups, seeded corporate GPOs, vulnerable ADCS `ESC1`/`ESC4`/`ESC8`), two Win11 workstations with CMU SEI GHOSTS constant user emulation (domain AutoLogon, Fake Internet browsing, Word/PowerPoint activity), analyst desktop, Velociraptor, OpenVAS; Sandcat agents on `dc01` / `ws01` / `ws02` enrolled to `training-control-zone`
- VLAN 20: Security Onion 3.5 standalone
- VLAN 40: FUXA HMI, OpenPLC Runtime v4, Modbus process simulator; Sandcat agent on `hmi` enrolled to `training-control-zone`
- VLAN 50: Hollownet offline Fake Internet (`inet`, `10.X.50.10`) serving catch-all DNS, per-site HTTPS certificates, and 400+ predefined websites + custom scenario overlays while Ludus testing mode blocks external Internet
- Inter-VLAN DROP, Sysmon, and Fleet agents on the Windows hosts

- BloodHound CE and certificate audit tools on `velo`, tool bookmarks on the analyst desktop, and up to six analyst seats
- The PLC runs a read-only supervisor program that raises alarms from the simulator's values

Security Onion deliberately sniffs VLAN 10 only. Defenders watch OT from its own hosts, where the simulator logs every Modbus write. Each exercise blueprint ships an [`exercise-manifest.yml`](./docs/exercise-manifest.md) for LUX.

### `training-range-lite` deploys

- 3 VMs (2 Debian 13 + 1 Windows Server 2019), ~8 GB RAM, 6 vCPUs
- VLAN 10: Linux Sandcat target `target01` (`10.X.10.10`), analyst host `analyst01` (`10.X.10.11`), and Windows Server 2019 Sandcat target `ws01` (`10.X.10.12`)
- No local Caldera VM and no Red VLAN. `target01` and `ws01` use `ludus_caldera_server_url` (`http://10.CTRL.99.10:8888`) and group `{{ range_id }}-blue`

### `training-control-zone` deploys

- 1 Debian 12 VM, ~3 GB RAM, 2 vCPUs
- VLAN 99: shared MITRE Caldera 5.2.0 on `caldera` (`10.X.99.10:8888`)
- `exercise_cell_red` / `exercise_zone_control`; WireGuard TCP 8888 and SSH 22; `inter_vlan_default: DROP`; router admits TCP 8888 from other Ludus ranges; a proxy limits those ranges to agent endpoints, and credentials are generated per install

## Templates

| Template | Description |
|---|---|
| `securityonion-2.4-x64-template` | SO 2.4 Packer base — see [`templates/README.md`](./templates/README.md) |
| `securityonion-3.3-x64-template` | SO 3.3.0 Packer base |
| `securityonion-3.5-x64-template` | SO 3.5.0 Packer base |

```bash
ludus templates build -n securityonion-2.4-x64-template
ludus templates build -n securityonion-3.3-x64-template
ludus templates build -n securityonion-3.5-x64-template
```

Ludus clones only **one** NIC at deploy time. `ludus_securityonion` attaches sniff `net1` via the Proxmox API and puts the range bridge in hub mode so Zeek/Suricata see VLAN 10 traffic. Set `ludus_so_sniff_tag: ""` to leave that NIC untagged and capture every VLAN on the range bridge. [LUX](https://github.com/ryokubaka/ludus-ux) may also attach that NIC (idempotent). Official packet-capture notes: [Ludus networking](https://docs.ludus.cloud/docs/networking#packet-capture).

## Ansible roles (high level)

Roles are vendored under [`ansible/roles/`](./ansible/roles/). Full tables and submodule notes live in [`ansible/README.md`](./ansible/README.md). Each role folder has a deeper README (why it exists, task flow, variables, failure modes).

| Role | Version | Runs on | Why it exists |
|---|---|---|---|
| [`ludus_securityonion`](./ansible/roles/ludus_securityonion/) | 1.3.0 | SO manager | Attach sniff NIC, run `so-setup`, heal `/nsm` / containers / Fleet grid so boot highstate does not leave SOC on Fault |
| [`ludus_so_elastic_security`](./ansible/roles/ludus_so_elastic_security/) | 1.0.15 | SO manager | Trial license, Elastic Defend detect mode, prebuilt Kibana rules, SOC/Kibana admin grants + file-realm sync for Hunt |
| [`ludus_so_elastic_agent`](./ansible/roles/ludus_so_elastic_agent/) | 1.0.13 | Endpoints | Enroll Linux/Windows into SO Fleet `endpoints-initial`; Windows uses SO bootstrapper when MSI QuietExec lies and waits out async install |
| [`ludus_sysmon`](./ansible/roles/ludus_sysmon/) | 1.0.7 | Windows | Install Sysmon64 so `windows-endpoints` has the Operational channel SO already collects |
| [`ludus_adaptix_deps`](./ansible/roles/ludus_adaptix_deps/) | 1.0.3 | Kali | Qt6 Svg/Qml/private headers + git safe.directory / Extension-Kit ownership for Adaptix redeploys |
| [`ludus_adaptix_c2_fix`](./ansible/roles/ludus_adaptix_c2_fix/) | 1.2.0 | Kali | After [`badsectorlabs.ludus_adaptix_c2`](https://github.com/badsectorlabs/ludus_adaptix_c2): build the v1.2 teamserver, extenders, and profile, run them under systemd, and compile the Extension-Kit BOFs |
| [`ludus_reflectra_loader`](./ansible/roles/ludus_reflectra_loader/) | 1.1.0 | Kali | Reflectra UDRL + Crystal Palace dependencies and `/usr/local/bin/lux-reflectra` wrapper for LUX payload generation |
| [`ludus_redirector`](./ansible/roles/ludus_redirector/) | 1.0.0 | Fake Internet (VLAN 50) | Red-cell HTTPS redirector: nginx TLS termination with Hollownet certificates, allowlisted Adaptix proxy paths, decoy pages, payload hosting |
| [`ludus_velociraptor_server`](./ansible/roles/ludus_velociraptor_server/) | 1.1.0 | Debian | Velociraptor server, GUI on 8889, client config export |
| [`ludus_velociraptor_client`](./ansible/roles/ludus_velociraptor_client/) | 1.0.0 | Windows/Debian | Enroll Velociraptor clients from the server config |
| [`ludus_openvas`](./ansible/roles/ludus_openvas/) | 1.0.0 | Debian | Greenbone Community / OpenVAS containers, UI on 443 |
| [`ludus_openplc`](./ansible/roles/ludus_openplc/) | 1.1.0 | Debian | OpenPLC Runtime v4 |
| [`ludus_fuxa_hmi`](./ansible/roles/ludus_fuxa_hmi/) | 1.2.0 | Debian | FUXA web HMI on 1881, connected to the process simulator |
| [`ludus_process_sim`](./ansible/roles/ludus_process_sim/) | 1.1.0 | Debian | Modbus TCP tank/pump simulator |
| [`ludus_caldera_server`](./ansible/roles/ludus_caldera_server/) | 2.0.0 | Debian | MITRE Caldera 5.2.0 on VLAN 99 (slot red or shared Control Zone), REST on 8888, qemu-guest-agent for LUX |
| [`ludus_caldera_agent`](./ansible/roles/ludus_caldera_agent/) | 1.2.0 | Windows/Debian | Enroll Sandcat against a local Caldera VM or `ludus_caldera_server_url`; default group `{{ range_id }}-blue`; adds Windows Defender exclusion + ensures `qemu-guest-agent` |
| [`ludus_ad_badblood`](./ansible/roles/ludus_ad_badblood/) | 1.1.0 | Windows DC | Populate BadBlood users, groups, GPOs, and deterministic GHOSTS emulated-user accounts |
| [`ludus_fake_internet`](./ansible/roles/ludus_fake_internet/) | 1.1.0 | Debian | Hollownet offline Fake Internet with catch-all DNS, per-site HTTPS, and 400+ sites |
| [`ludus_fake_internet_client`](./ansible/roles/ludus_fake_internet_client/) | 1.1.0 | Windows/Debian | Point AD DNS at Hollownet, trust the lab Root CA, and disable browser DoH/QUIC |
| [`ludus_ghosts_client`](./ansible/roles/ludus_ghosts_client/) | 1.0.0 | Windows | CMU SEI GHOSTS user emulation with domain AutoLogon, Fake Internet browsing, and Office activity |
| [`ludus_exercise_wallpaper`](./ansible/roles/ludus_exercise_wallpaper/) | 1.0.0 | Windows/Debian | Replace stock Ludus wallpapers with the exercise corporate background |
| [`ludus_exercise_telemetry`](./ansible/roles/ludus_exercise_telemetry/) | 1.0.0 | Windows/Debian | Windows audit policy, CA auditing, and Linux syslog and cron for exercise evidence |
| [`ludus_analyst_desktop`](./ansible/roles/ludus_analyst_desktop/) | 1.0.0 | Windows/Debian | Bookmarks for the range's defensive tools on analyst desktops |
| [`ludus_ad_audit_tools`](./ansible/roles/ludus_ad_audit_tools/) | 1.0.0 | Debian | BloodHound CE on 8080 with read-only directory and certificate audit commands |
| [`ludus_deploy_dns`](./ansible/roles/ludus_deploy_dns/) | 1.0.0 | Windows DC | Give a DC real DNS while a deploy runs |

### Recommended order on an SO lab

```text
SO manager:     ludus_securityonion → ludus_so_elastic_security
Windows hosts:  ludus_sysmon → ludus_so_elastic_agent  (role-level depends_on SO)
Kali:           ludus_adaptix_deps → badsectorlabs.ludus_adaptix_c2 → ludus_adaptix_c2_fix → ludus_reflectra_loader
Redirector:     ludus_redirector (VLAN 50, reachable from IT over HTTPS)
```

Pin Adaptix with `ludus_adaptix_c2_version: v1.2`, `ludus_adaptix_c2_install_server: false` (`ludus_adaptix_c2_fix` builds the v1.2 server), and `ludus_adaptix_c2_go_version: "1.25.4"` (v1.2 `go.mod` requires it). Fleet agents need **role-level** `depends_on` pointing at `ludus_securityonion` — VM-level `depends_on` is ignored by Ludus.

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
