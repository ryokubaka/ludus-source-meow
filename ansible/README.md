# Ludus Ansible Content

Roles and collections shipped by this source. Role folders include a README with purpose, task flow, variables, and known failure modes. This page is the catalog.

## Roles

Place each role under [`roles/`](./roles/) — either a normal directory or a **git submodule** pinned to a tag.

| Role | Version | Purpose |
|---|---|---|
| [`ludus_securityonion`](./roles/ludus_securityonion/) | 1.3.0 | Attach sniff NIC via Proxmox API; run Security Onion `so-setup` (standalone-net default); heal sniff bond, `/nsm`, containers, and Fleet Server policy so `so-boot-highstate` does not leave the grid Fault |
| [`ludus_so_elastic_security`](./roles/ludus_so_elastic_security/) | 1.0.15 | On SO manager: Elastic trial, Elastic Defend detect-mode on `endpoints-initial`, install/enable Kibana prebuilt rules, grant SOC/Kibana admin and force `so-user sync` so Hunt can `run_as` the SOC email |
| [`ludus_so_elastic_agent`](./roles/ludus_so_elastic_agent/) | 1.0.13 | Deploy SO Elastic Agent to range endpoints (Linux/Windows) via Fleet `endpoints-initial`; reinstalls on each run; maps `manager` → SO IP; Windows falls back to the SO bootstrapper when MSI QuietExec fails and polls past async `bootstrap_rc=1` |
| [`ludus_sysmon`](./roles/ludus_sysmon/) | 1.0.7 | Install Sysmon64 on Windows hosts (SO `windows-endpoints` already collects the Sysmon channel) |
| [`ludus_adaptix_deps`](./roles/ludus_adaptix_deps/) | 1.0.3 | Install Qt6 Svg/Qml/private-dev, expose private Gui headers, and fix Extension-Kit git ownership so Adaptix v1.2 client builds and redeploys |
| [`ludus_adaptix_c2_fix`](./roles/ludus_adaptix_c2_fix/) | 1.2.0 | After `badsectorlabs.ludus_adaptix_c2`: build the Adaptix v1.2 teamserver and extenders, run them under systemd, and compile the Extension-Kit BOFs |
| [`ludus_reflectra_loader`](./roles/ludus_reflectra_loader/) | 1.1.0 | Install Reflectra (Crystal Palace UDRL) and mingw-w64/nasm dependencies on Kali; `/usr/local/bin/lux-reflectra` wraps Adaptix DLLs into `stub.exe` |
| [`ludus_redirector`](./roles/ludus_redirector/) | 1.0.0 | Red-cell HTTPS redirector on VLAN 50: nginx TLS termination with Hollownet certs, allowlisted Adaptix proxy paths, decoy pages, and LUX payload hosting |
| [`ludus_velociraptor_server`](./roles/ludus_velociraptor_server/) | 1.1.0 | Velociraptor server with frontend/GUI bound on all interfaces |
| [`ludus_velociraptor_client`](./roles/ludus_velociraptor_client/) | 1.0.0 | Enroll Windows/Linux Velociraptor clients |
| [`ludus_openvas`](./roles/ludus_openvas/) | 1.0.0 | Greenbone Community Edition / OpenVAS containers |
| [`ludus_openplc`](./roles/ludus_openplc/) | 1.1.0 | OpenPLC Runtime v4 |
| [`ludus_fuxa_hmi`](./roles/ludus_fuxa_hmi/) | 1.2.0 | FUXA web HMI |
| [`ludus_process_sim`](./roles/ludus_process_sim/) | 1.1.0 | Modbus TCP process simulator |
| [`ludus_caldera_server`](./roles/ludus_caldera_server/) | 2.0.0 | MITRE Caldera 5.2.0 server on VLAN 99 (`:8888`) for a slot red range or a shared Control Zone, with qemu-guest-agent for LUX |
| [`ludus_caldera_agent`](./roles/ludus_caldera_agent/) | 1.2.0 | Sandcat enrollment against a local Caldera VM or explicit `ludus_caldera_server_url`; default group `{{ range_id }}-blue`; Windows Defender exclusion + ensures `qemu-guest-agent` |
| [`ludus_ad_badblood`](./roles/ludus_ad_badblood/) | 1.1.0 | Populate AD domain controllers with hundreds of synthetic users, nested groups, OUs, seeded corporate GPOs (via upstream BadBlood archive), and deterministic `OU=EmulatedUsers` accounts |
| [`ludus_fake_internet`](./roles/ludus_fake_internet/) | 1.1.0 | Deploy isolated offline Fake Internet on Debian 13 via upstream Hollownet (catch-all DNS, auto-issued per-site HTTPS certificates, 400+ predefined websites, custom overlays) |
| [`ludus_fake_internet_client`](./roles/ludus_fake_internet_client/) | 1.1.0 | Configure AD DC DNS forwarder to Hollownet, trust Hollownet Root CA on Windows/Linux, and set Chrome/Edge/Firefox trust policies |
| [`ludus_ghosts_client`](./roles/ludus_ghosts_client/) | 1.0.0 | CMU SEI GHOSTS v9.9.2 user emulation on Windows workstations (domain AutoLogon, continuous Fake Internet browsing, MS Office COM / LibreOffice Word & PowerPoint activity) |
| [`ludus_exercise_wallpaper`](./roles/ludus_exercise_wallpaper/) | 1.0.0 | Replace stock Ludus wallpapers on Windows and Linux exercise VMs with a scenario-branded corporate background |
| [`ludus_exercise_telemetry`](./roles/ludus_exercise_telemetry/) | 1.0.0 | Windows audit policy, CA auditing, and Linux syslog and cron for exercise evidence |
| [`ludus_analyst_desktop`](./roles/ludus_analyst_desktop/) | 1.0.0 | Bookmarks for the range's defensive tools on analyst desktops |
| [`ludus_ad_audit_tools`](./roles/ludus_ad_audit_tools/) | 1.0.0 | BloodHound CE on 8080 with read-only directory and certificate audit commands |
| [`ludus_deploy_dns`](./roles/ludus_deploy_dns/) | 1.0.0 | Give a DC real DNS while a deploy runs |

Galaxy / third-party roles used by blueprints (declared in blueprint `requirements.yml`, not vendored here):

| Role | Purpose |
|---|---|
| [`badsectorlabs.ludus_adaptix_c2`](https://github.com/badsectorlabs/ludus_adaptix_c2) | Clone Adaptix and build its client on Kali |
| [`badsectorlabs.ludus_adcs`](https://github.com/badsectorlabs/ludus_adcs) | Install ADCS on Windows Server DC and configure selectable ESC1–ESC16 certificate templates |

### Typical stack wiring

```yaml
# SO manager
roles:
  - name: ryokubaka.ludus_securityonion
  - name: ryokubaka.ludus_so_elastic_security

# Windows endpoint (depends_on must be under the role)
roles:
  - name: ryokubaka.ludus_sysmon
  - name: ryokubaka.ludus_so_elastic_agent
    depends_on:
      - vm_name: "{{ range_id }}-so"
        role: ryokubaka.ludus_securityonion

# Kali Adaptix
roles:
  - name: ryokubaka.ludus_adaptix_deps
  - name: badsectorlabs.ludus_adaptix_c2
  - name: ryokubaka.ludus_adaptix_c2_fix
  - name: ryokubaka.ludus_reflectra_loader
role_vars:
  ludus_adaptix_c2_install_server: false
  ludus_adaptix_c2_install_client: true
  ludus_adaptix_c2_version: v1.2
  ludus_adaptix_c2_go_version: "1.25.4"
```

Example submodule (run from repo root):

```bash
git submodule add https://github.com/you/ludus_example.git ansible/roles/ludus_example
cd ansible/roles/ludus_example && git checkout v1.0.0
```

Then commit `.gitmodules` + the submodule pin.

## Collections

Place each collection under [`collections/`](./collections/). Root of the collection directory must contain `galaxy.yml`.

| Collection | Purpose |
|---|---|
| _(none yet)_ | Add collections here; document them in this table |

## Submodules

BSL pattern: absolute upstream URLs in `.gitmodules`. Ludus clones with `--recurse-submodules` on `source add` / `source sync`. Manual clone:

```bash
git clone --recurse-submodules https://github.com/ryokubaka/ludus-source-meow
```
