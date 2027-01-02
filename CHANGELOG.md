# Changelog

All notable changes to [ludus-source-meow](https://github.com/ryokubaka/ludus-source-meow) will be documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
This project follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

Each bullet uses a single tag:

- **[Add]** — New capability
- **[Improve]** — UX polish or refactor without a new feature
- **[Fix]** — Bug fix
- **[Docs]** — Documentation improvement

Write new notes under **[Unreleased]**. After merge to `main`, CI promotes that
section to the next GitHub Release (patch by default). Put
`<!-- release: minor -->` or `<!-- release: major -->` in Unreleased when the
bump is not a patch. Do not invent a version heading on a feature branch.

---

## [Unreleased]

<!-- release: minor -->

- [Add] **Exercise manifests** — Each exercise blueprint ships `exercise-manifest.yml` describing its VMs, Caldera wiring, marker abilities, analyst seats, Hot Clone steps, and component ports and paths. CI checks it against the range config and roles.
- [Add] **Hot Clone support for exercise ranges** — Hollownet, Velociraptor, FUXA, and the PLC no longer pin source-range addresses, and a short list of roles finishes a clone. `ludus_caldera_agent` installs agents stopped while the `10.CTRL.99.10` placeholder remains.
- [Add] **Scalable analyst seats** — `training-range` and `training-range-lite` define how to add up to six analyst seats.
- [Add] **Exercise telemetry and analyst tools** — `ludus_exercise_telemetry` enables Windows and CA auditing and Linux syslog and cron, `ludus_analyst_desktop` adds tool bookmarks, and `ludus_ad_audit_tools` hosts BloodHound CE with read-only directory and certificate audit commands.
- [Add] **Exercise marker abilities** — `ludus_caldera_server` installs six harmless Caldera abilities with fixed IDs that match LUX checks.
- [Add] **`ludus_deploy_dns`** — Gives the DC real DNS during a deploy. `training-range` now switches to Fake Internet DNS last.
- [Improve] **`ludus_securityonion` 1.3.0** — Moves a cloned install to its new range addresses and reboots it.
- [Add] **`training-range` blueprint** — One Ludus range per Blue Team slot (14 VMs, ~67 GB RAM): enriched IT `meow.local` (350+ BadBlood users, groups, and GPOs, seeded so every team matches, `badsectorlabs.ludus_adcs` ESC1/ESC4/ESC8 templates, CMU SEI GHOSTS continuous domain user emulation browsing the Fake Internet and working in Word/PowerPoint, Velociraptor, OpenVAS, analyst desktop, Sandcat agents), Security Onion 3.5, OT FUXA, an OpenPLC supervisor, and a process simulator that logs Modbus writes, VLAN 50 Hollownet offline Fake Internet (400+ predefined HTTPS websites + catch-all DNS + lab CA) plus a red-cell HTTPS redirector (`cdn01`), and Red Kali + Adaptix + Reflectra UDRL loader. Caldera is stripped out into the shared `training-control-zone` range; non-Caldera Linux VMs use Debian 13.
- [Add] **Red-cell redirector & Reflectra loader roles** — `ludus_redirector` 1.0.0 (nginx HTTPS redirector on VLAN 50: Hollownet-issued TLS certificates, allowlisted paths proxied over HTTPS to Adaptix `BeaconHTTP`, decoy pages, payload downloads at `/_dl/<name>`, `nginx -t` rollback) and `ludus_reflectra_loader` 1.0.0 (Reflectra UDRL + Crystal Palace build dependencies on Kali and the serialized `/usr/local/bin/lux-reflectra` wrapper). The blueprint admits VLAN 50 → VLAN 99 TCP `8080:8099` for redirector→Adaptix beacon traffic.
- [Add] **AD enrichment, Fake Internet & User Emulation roles** — `ludus_ad_badblood` 1.1.0 (pinned upstream BadBlood archive without Git + seeded content and corporate GPOs + deterministic `OU=EmulatedUsers`), `ludus_fake_internet` 1.1.0 (upstream `simeononsecurity/Hollownet` + 302 extra predefined sites merged onto Hollownet's 110 built-in domains + scenario overlays), `ludus_fake_internet_client` 1.1.0 (AD DC DNS forwarder + Windows/Linux Root CA & browser policies), and `ludus_ghosts_client` 1.0.0 (CMU SEI GHOSTS v9.9.2 with domain AutoLogon, Chrome browsing, and MS Office COM / LibreOffice Word & PowerPoint activity).
- [Add] **`training-range-lite` blueprint** — Lightweight 3-VM Blue Team Linux + Windows cyber training range (~8 GB RAM, 6 vCPUs) on VLAN 10 with Debian 13 Sandcat target (`target01`), Debian 13 analyst host (`analyst01`), and Windows Server 2019 Sandcat target (`ws01`). No local Caldera VM; agents enroll to `training-control-zone` under group `{{ range_id }}-blue`. Each VM gets the exercise corporate wallpaper.
- [Add] **`training-control-zone` blueprint** — Dedicated out-of-scope Control Zone range with shared MITRE Caldera 5.2.0 on VLAN 99 (`10.X.99.10:8888`) so Blue Teams never find a Caldera server inside their own range. The Control Zone router admits TCP 8888 from other Ludus ranges so paired `training-range` and `training-range-lite` Blue slots can enroll Sandcat. Credentials are generated per install, and a proxy limits team ranges to agent endpoints.
- [Add] **Training-range roles** — `ludus_velociraptor_server`, `ludus_velociraptor_client`, `ludus_openvas`, `ludus_openplc`, `ludus_fuxa_hmi`, `ludus_process_sim`, `ludus_caldera_server`, and `ludus_caldera_agent` 1.2.0. The agent role accepts `ludus_caldera_server_url` with no local Caldera VM, installs without a running server, defaults the Sandcat group to `{{ range_id | lower }}-blue`, adds a Windows Defender exclusion for the Sandcat directory, and ensures `qemu-guest-agent` is running on both Linux and Windows targets.
- [Add] **Linux Sandcat guest agent** — `ludus_caldera_agent` installs and starts `qemu-guest-agent` on Linux targets so LUX out-of-band grading works.
- [Add] **`securityonion-3.5-x64-template` and `securityonion35-lab`** — Packer base for Security Onion **3.5.0** (`securityonion-3.5.0-20261222.iso`) and a matching standalone lab. `training-range` clones this template and pins `ludus_so_expect_version: "3.5"`. `so-setup` still runs at range deploy.
- [Add] **`ludus_exercise_wallpaper` 1.0.0** — Replaces stock Ludus wallpapers on Windows and Linux exercise VMs with the Iron Water corporate background. `training-range-lite` deploys it on every VM.
- [Add] **Adaptix Extension-Kit BOFs** — `ludus_adaptix_c2_fix` 1.2.0 compiles the Adaptix Extension-Kit that the upstream role clones to `/opt/adaptix/Extension-Kit`, so Red operators can load `extension-kit.axs` in the client (AxScript → Script manager) and run its AD, Creds, Elevation, Injection, and lateral-movement BOFs. The build runs at deploy time with `mingw-w64` (the Makefiles only compile local sources), tolerates individual BOFs that fail to compile, and is skipped once built.
- [Improve] **`starter-lab` Debian 13** — The starter target now clones `debian-13-x64-server-template`.
- [Fix] **`ludus_sysmon` 1.0.7** — Microsoft's current `Sysmon.zip` names the installer `sysmon64.exe`. The role looked for `Sysmon64.exe` on the case-sensitive Ludus host, so every Windows host failed with "missing after extracting". It now matches either case.
- [Fix] **Velociraptor on Debian 12** — Linux server and client roles download the official `linux-amd64-musl` 0.77.5 binary. The glibc build needs `GLIBC_2.38`, so `config generate` failed on the Debian 12 template (`glibc` 2.36) and the GUI never started.
- [Fix] **Security Onion 3 unattended builds** — Packer boots a single Kickstart from a temporary CD, so 3.3 and 3.5 skip the interactive disk prompt and defer `so-setup` to range deployment. Ansible connects to the VM identified by its guest agent.
- [Fix] **Training-range Debian roles and controller caches** — Fake Internet and wallpaper Linux tasks now escalate with `become`. GHOSTS controller downloads use a writable `ansible_remote_tmp` and `run_once` so parallel Windows hosts share one cache write. Velociraptor client caches the same way, and a second deploy skips Velociraptor `user add` when `admin` already exists.
- [Fix] **GHOSTS Windows standalone client** — `ludus_ghosts_client` runs on Windows workstations only, from local `timeline.json`. The unused GHOSTS API server role and the Linux client path are gone; LUX drives the standalone client.
- [Fix] **Velociraptor config ports** — Server config generation passes frontend and GUI ports as integers. String ports aborted `config generate` and the range deploy.
- [Fix] **Adaptix v1.2 teamserver build** — `ludus_adaptix_c2_fix` 1.1.0 installs Go, builds the v1.2 server and extenders, and runs them. The server steps of `badsectorlabs.ludus_adaptix_c2` look for a v0.5 folder and stopped the deploy, so every blueprint with Adaptix now sets `ludus_adaptix_c2_install_server: false`.
- [Fix] **`ludus_adaptix_deps` 1.0.3** — The Qt private header lookup no longer needs `dpkg-architecture`, which the Kali template does not have.
- [Fix] **Reflectra payload builds** — `ludus_reflectra_loader` 1.1.0 installs a JRE and recreates `dist/link` as a launcher over the bundled `crystalpalace.jar`. Current Crystal Palace ships no `dist/link`, so the Red Infrastructure payload build failed with "dependencies are not installed". It also inlines string operations in the loader Makefile (`-minline-all-stringops`), because gcc 16 otherwise emits external `memcpy` calls the position-independent loader cannot relocate ("Can't process relocation ... REL32 memcpy").
- [Fix] **FUXA Modbus driver and plant screen** — `ludus_fuxa_hmi` 1.1.0 installs the Modbus driver during the deploy, since testing mode blocks it later, and opens on a plant screen connected to the process simulator. `ludus_process_sim` 1.0.1 makes the tank level follow the setpoint; before, the tank always filled to 100%.
- [Fix] **GHOSTS waits for Hollownet DNS** — `training-range` GHOSTS on `ws01` and `ws02` now depends on the DC `ludus_fake_internet_client` role so domain browsing starts only after the Hollownet DNS forwarder exists.
- [Fix] **Guest-agent start failures** — `ludus_fake_internet`, `ludus_redirector`, `ludus_reflectra_loader`, and Windows `ludus_caldera_agent` fail the play when `qemu-guest-agent` will not start, matching the Linux Sandcat and Caldera server roles.
- [Fix] **BadBlood completion marker** — A terminating `Invoke-BadBlood.ps1` failure fails the populate task and leaves `C:\ProgramData\ludus_ad_badblood.done` unwritten. A rerun skips organizational units that already exist so a partial first run can finish.
- [Fix] **Hollownet health wait** — `ludus_fake_internet` retries `/_hn/health` and `/_hn/root.crt` until both return HTTP 200, so the first deploy does not fail while Hollownet is still binding ports.
- [Fix] **BadBlood group count and service accounts** — Populate passes `-GroupCount` so deploy creates `ludus_badblood_group_count` groups, and CreateUsers keeps upstream random service-account names.
- [Fix] **Caldera agent URL** — `ludus_caldera_agent` accepts the explicit Caldera server URL only as `ludus_caldera_server_url`.
- [Docs] **Range-config authoring** — `CONTRIBUTING.md` allows `router.iptables_commands` when a blueprint must admit traffic Ludus defaults drop, and a cross-range URL placeholder in `role_vars` when the other range number is unknown at authoring time.
- [Docs] **Training-range and SO 3.5 lab catalogs** — Root catalog lists `training-range` as 14 VMs. The training-range README points Caldera at `training-control-zone`. `securityonion35-lab` documents `win11-25h2-x64-enterprise-template`.
- [Docs] **`securityonion35-lab` RAM** — The lab README now sizes the four VMs at 32 GB (`20+4+4+4`), matching `ram_gb` in `range-config.yml`.
- [Docs] **Vendored exercise role catalogs** — Root, `ansible/`, and `docs/` catalogs now list `ludus_ad_badblood`, `ludus_fake_internet`, `ludus_fake_internet_client`, `ludus_ghosts_client`, `ludus_exercise_wallpaper`, `ludus_redirector`, and `ludus_reflectra_loader`.
- [Docs] **Lab and role README facts** — `securityonion-lab` and `securityonion3-lab` document `win11-25h2-x64-enterprise-template` and 32 GB RAM. `ludus_sysmon` README is 1.0.7. `ludus_fake_internet` documents Debian 13 and 400+ sites. `training-range-lite` lists the wallpaper role.
- [Docs] **Training-range FUXA catalog** — The root `training-range` still-missing list no longer claims the Plant HMI project is absent. FUXA opens on that Plant screen connected to the process simulator; PLC wiring remains the remaining gap.
- [Docs] **Reflectra and Adaptix lab notes** — The Reflectra role README documents the bundled Crystal Palace jar, the Tradecraft Garden `libtcg` fetch, and the gcc 16 Makefile inline. SO lab READMEs point Kali Adaptix pins at `ansible/README.md`.

## [1.2.24] - 2026-12-22

- [Add] **`ludus_securityonion` 1.2.25** — Allow `ludus_so_sniff_tag` to be empty so the sniff NIC stays untagged and Security Onion can capture every VLAN on the range bridge. A missing value still defaults to VLAN 10. An existing tagged `net1` is rewritten when the desired tag changes.
- [Add] **Pull request summary** — Opening a pull request fills the title and `## Summary` from `CHANGELOG.md`. Later pushes refresh that text while the `meow-pr-summary` marker is still in the description.
- [Fix] **`ludus_so_elastic_security` 1.0.15** — Grant the SOC admin role on Security Onion 2.4. Elastic 9.0 has no Alerts or Rules Kibana features, so requiring those `.all` privileges failed `grant-admin` with `this stack did not advertise a Security Alerts .all privilege`. The grant still requires Alerts and Rules `.all` on Elastic 9.4.

## [1.2.23] - 2026-11-18

- [Fix] **`ludus_securityonion` 1.2.24** — Enslave the sniff NIC to `bond0` even when the so-setup wait has already failed the play, and keep Salt's `sensor.mtu` at the NIC MTU. so-setup leaves the bond at 9000, the kernel refuses the 1500-byte virtio slave, and Zeek watches an empty bond. A boot unit and a one-minute timer put the slave back after a range reboot or a Salt highstate.

## [1.2.22] - 2026-11-18

- [Fix] **Security Onion labs** — `Allow targets to Red` uses `protocol: all` and `ports: all`, the same shape as `Allow Kali to targets`. `protocol: tcp` with `ports: all` left that path under the inter-VLAN drop.

## [1.2.21] - 2026-11-18

- [Fix] **`ludus_securityonion` 1.2.23** — Open the SOC web ports. so-setup leaves the analyst hostgroup empty, so the host firewall accepts tcp/443 only from the SOC's own address and drops every other client, including the target VLAN. The role adds `0.0.0.0/0` to that group and fails the deploy when `DOCKER-USER` still has no open 443 accept. The range router remains the access control.

## [1.2.20] - 2026-11-04

- [Fix] **`ludus_securityonion` 1.2.22** — Set SDN range-bridge hub mode (`rN` ageing_time 0) through `lux-host bridge-ageing` instead of silently skipping. Without hub mode the sniff NIC only sees L2 broadcasts, so Win11→server unicast never reaches Zeek/Suricata. Fail the deploy when lux-host and root SSH cannot set it; never reload SDN vnets through the network API.

## [1.2.19] - 2026-11-02

- [Fix] **`ludus_so_elastic_security` 1.0.14** — After granting SOC roles, run `FORCE_SYNC=1 so-user sync` so the SOC email lands in the Elasticsearch file realm. Hand-editing `users_roles` (1.0.13) never created the `users` entry, so Hunt/Alerts failed with HTTP 500 (`so_elastic` unauthorized to `run_as` the SOC user).
- [Improve] **`ludus_securityonion` 1.2.21** — Default SOC login is `onion@ludus.local` (was `onionadmin@ludus.local`). Blueprints and elastic_security defaults follow. Existing ranges keep the account created at setup until rebuilt.

## [1.2.18] - 2026-11-02

- [Docs] Document every Meow role (purpose, task flow, variables) in role READMEs; expand the root and `ansible/` catalogs; update SO lab blueprints with the Adaptix v1.2 role stack.
- [Fix] **`ludus_adaptix_deps` 1.0.2** — Before `badsectorlabs.ludus_adaptix_c2` clones Extension-Kit, mark `/opt/adaptix` and `/opt/adaptix/Extension-Kit` as git `safe.directory` and chown Extension-Kit to `ansible_user`. After the Adaptix server step chowns the tree to `adaptix`, redeploy otherwise fails with “dubious ownership” on Extension-Kit.
- [Fix] **`ludus_adaptix_deps` 1.0.1** — Also install `qt6-base-private-dev` and symlink Debian/Kali's versioned `QtGui/<ver>/QtGui/private` tree to `QtGui/private` so KDDockWidgets can include `qtx11extras_p.h`.
- [Fix] **`ludus_adaptix_c2_fix` 1.0.0** — After `badsectorlabs.ludus_adaptix_c2`, write an Adaptix **v1.2** YAML profile (token TTLs + renamed extender paths) and a systemd unit without `MemoryDenyWriteExecute` so the Go teamserver stays up. Blueprints pin `ludus_adaptix_c2_go_version: "1.25.4"`.
- [Fix] **`ludus_so_elastic_agent` 1.0.13** — After the SO Windows bootstrapper prints “Installation initiated…”, keep polling for `.installed`, a non-empty `elastic-agent.exe` (root or under `data\`), or the Elastic Agent service instead of failing on `bootstrap_rc=1`. Treat a 0-byte root stub as absent. Pass `-force` on bootstrapper retries.
- [Fix] **`ludus_so_elastic_agent` 1.0.12** — When the SO Windows MSI QuietExec custom action fails with `ERROR_INVALID_FUNCTION` while msiexec still exits 0, run `so-elastic-agent_windows_amd64.exe -token … -fleet …` directly and treat `.installed` / the Elastic Agent service as success. Looking only for `elastic-agent.exe` after msiexec left the agent unenrolled. Retries the bootstrapper when Windows returns a transient I/O device error while copying agent components.
- [Fix] **`ludus_so_elastic_security` 1.0.13** — After `so-user addrole` succeeds on Security Onion 3, write the `ludus-all` / `superuser` lines into Elasticsearch `users_roles` instead of waiting for so-user to rewrite that file. SO 3 keeps SOC roles in Kratos, so the old wait exited with `users_roles never listed ludus-all`.
- [Fix] **`ludus_securityonion` 1.2.20** — Pin `FleetServer_<hostname>` to the Elasticsearch Fleet output on create. When `so-manager_logstash` is the grid default, creating a Fleet Server policy without an output inherits Logstash and Kibana rejects it. Remount or `xfs_repair -L` `/nsm` before container heal when that volume returns I/O errors, which otherwise leaves Elasticsearch missing and Kibana on 503. Reissue the InfluxDB certificate only when `DNS:manager` is missing from the live cert, so a salt lock from `so-boot-highstate` does not fail the deploy after the state file was patched.
- [Fix] **`ludus_securityonion` 1.2.19** — Create the Fleet Server policy when Kibana's status page stays HTTP 503. That page stays 503 while a plugin is degraded, even after the Fleet API is already answering. If the Fleet API is down as well, the helper restarts `so-kibana` once and keeps waiting.
- [Fix] **`ludus_adaptix_deps` 1.0.0** — Install `qt6-svg-dev` and `qt6-declarative-dev` before the Adaptix client build, and pin Adaptix to `v1.2`. The role default commit is gone from AdaptixC2, so checkout failed and was ignored, then `make client` died on the missing Qt6 Svg component.
- [Fix] **`ludus_so_elastic_security` 1.0.12** — Install Elastic prebuilt rules a chunk at a time, and retry when Kibana closes the connection. The all-at-once install returned `curl: (52) Empty reply from server` right after the `security_detection_engine` package was added, so the Rules page stayed empty.
- [Fix] **`ludus_securityonion` 1.2.18** — The Fleet policy task waits for Kibana the way Security Onion does. It tries `https://127.0.0.1:5601` and `http://127.0.0.1:5601` with the elastic user, and waits up to 10 minutes. The old check used plain HTTP for 2 minutes, so a guest that had just rebooted failed with `kibana=down` before `FleetServer_<hostname>` could be created.
- [Fix] **`ludus_securityonion` 1.2.17** — Hub mode uses the bridge on the VM's sniff NIC. After setup, the role was still guessing `vmbr1004`, and the Proxmox node has no such bridge on an SDN range. An `rN` vnet is not reloaded, because that reload drops live VM taps.
- [Fix] **`ludus_securityonion` 1.2.14** — Controller tasks (`delegate_to: localhost`) pick a temp directory this process can create, and run that helper with `bash`. The Ludus service has `ProtectHome=read-only`, and role install leaves the helper mode `644`, so a direct exec was permission denied and the Proxmox API call never ran. A range user running outside that service still uses their own home. `ludus_so_elastic_agent` 1.0.11 and `ludus_sysmon` 1.0.5 use the same helper.
- [Fix] **`ludus_securityonion` 1.2.15** — Attach the sniff NIC to the same bridge as the management NIC. On an SDN range that bridge is `rN`, not `vmbr10xx`, and hotplug onto the missing `vmbr` failed. A sniff NIC left on the old bridge is moved. Hub mode accepts an `rN` vnet and does not reload every bridge when it cannot write `ageing_time`.
- [Fix] **`ludus_securityonion` 1.2.16** — Do not restart Docker while sanitizing `daemon.json` if the docker unit is not installed yet. The SO template ships a broken `daemon.json` before `so-setup` installs Docker.

## [1.2.17] - 2026-10-28

- [Fix] **`ludus_securityonion` 1.2.11** — Set range-bridge hub mode through the Proxmox API when the Ludus host cannot see the bridge. The task was failing the deploy after sudo and root SSH were unavailable, before the API token was used. A node older than Proxmox 7 is left alone because that reload can drop VM taps.

## [1.2.16] - 2026-10-28

- [Fix] **`ludus_securityonion` 1.2.10** — Create `/etc/systemd/system/so-boot-highstate.service.d` before writing the Fleet policy drop-in. A fresh install has no drop-in directory, and the copy task failed the deploy.

## [1.2.15] - 2026-10-04

- [Fix] **`ludus_so_elastic_security` 1.0.11** — Install and enable every Elastic detection rule. Adding the Fleet package left only the Elastic Defend rule on the Rules page; the role now runs the same "Add Elastic rules" install and still does it when an earlier completion marker exists.

## [1.2.14] - 2026-10-04

- [Fix] **`ludus_so_elastic_security` 1.0.10** — Open Detection & Response, the rule list, and cases for `onionadmin@ludus.local`. The default Kibana space was hiding those features, and a role that also had Kibana's base `all` privilege never received them.

## [1.2.13] - 2026-10-04

- [Fix] **`ludus_so_elastic_security` 1.0.9** — Give `onionadmin@ludus.local` every Kibana `.all` privilege, including Security Alerts and Rules, and read access to restricted indices. Elastic 9.4 otherwise shows "Privileges required" on Detection & Response, the rule list, and cases.

## [1.2.12] - 2026-10-02

- [Fix] **`ludus_securityonion` 1.2.9** — Keep the grid from returning to Fault after the node hostname changes. Telegraf and the console send metrics to `https://manager:8086`. The role adds `manager` to the InfluxDB certificate before boot highstate, and restarts InfluxDB when that certificate is reissued.

## [1.2.11] - 2026-10-02

- [Fix] **`ludus_securityonion` 1.2.8** — Keep a reboot from leaving the SOC grid in Fault. The boot highstate waits for Fleet Server on port 8220, and that process stays at 503 when Kibana has no `FleetServer_<hostname>` policy. The role creates that policy, with the Fleet Server integration on the Elasticsearch output, before the highstate wait. Ingest pipeline loads also keep the Elasticsearch response and retry `logs-pfsense.log-1.25.4` while the cluster is still busy, instead of failing the highstate after five hidden errors.

## [1.2.10] - 2026-10-02

- [Fix] **`ludus_securityonion` 1.2.7** — Keep the sniff bond up across reboot when the virtio NIC is 1500 and `bond0` comes back at 9000. The boot helper no longer aborts when NetworkManager is stopped, lowers the bond to the NIC MTU before enslaving, and a timer re-asserts it after Salt.

## [1.2.9] - 2026-10-02

- [Fix] **`ludus_securityonion` 1.2.6** — Set range-bridge hub mode with the Proxmox API token every Ludus deploy already has. Direct write, passwordless sudo, and root SSH are tried first. The API console stops at a login prompt, and range users are not in sudoers. Before reloading networking, the role records an ifupdown2 keep-taps option on every Linux bridge and `bridge-ageing 0` on the range bridge. The task fails unless that bridge reads `0` and no bridge lost a tap or address.

## [1.2.8] - 2026-10-02

- [Fix] **`ludus_securityonion` 1.2.3** — Stop failing the deploy on hub mode. The Proxmox API console reaches `hostname login:` and cannot set bridge ageing. That work continues on `fix/bridge-hub-mode` and is not on this release.

## [1.2.7] - 2026-10-02

- [Fix] **`ludus_securityonion` 1.2.2** — The hub-mode script is Unix line endings. `1.2.1` was checked in with CRLF, so the Proxmox host tried to execute `python3\r` and the task died before it could set bridge ageing.

## [1.2.6] - 2026-10-02

- [Fix] **`ludus_securityonion` 1.2.1** — Set range-bridge hub mode (`ageing_time 0`) through the Proxmox root API console. The old task sudo'd on the controller, failed with "a password is required", and ignored the error, so a sniff NIC on the target VLAN still missed host-to-host traffic.

## [1.2.5] - 2026-10-02

- [Fix] **`ludus_so_elastic_security` 1.0.8** — Grant the SOC account (`onionadmin@ludus.local`) the SOC `superuser` role and every Kibana privilege. Elastic 9.4 shows "Privileges required" on the Security dashboards when the account only has the stock analyst/`feature_siem.read` set.

## [1.2.4] - 2026-10-02

- [Fix] **`ludus_securityonion` 1.2.0** — Write `/etc/ludus-so-setup-complete` when `/opt/so/state/setup-complete` already exists. Later roles only accept the Ludus marker, so an already-installed guest failed `ludus_so_elastic_security` with a `depends_on` message even though `so-setup` had finished.

## [1.2.3] - 2026-10-02

- [Fix] **`ludus_securityonion` 1.1.10** — Controller tasks (`delegate_to: localhost`) write module files under `~/.goad/ansible-remote`. `~/.ansible/tmp` is owned by the Ludus service account, so the range user cannot create a directory there and the Proxmox API call was unreachable. `ludus_so_elastic_agent` 1.0.8 and `ludus_sysmon` 1.0.2 use the same directory.

## [1.2.2] - 2026-10-02

- [Fix] **`ludus_securityonion` 1.1.9** — Controller tasks (`delegate_to: localhost`) use `/tmp/.ansible-ludus-so` for module files. Ansible was creating that directory as the guest user, which is not writable on the Ludus host, so the Proxmox API call was unreachable. `ludus_so_elastic_agent` 1.0.7 and `ludus_sysmon` 1.0.1 use the same directory.

## [1.2.1] - 2026-10-02

- [Fix] **`ludus_securityonion` 1.1.8** — Proxmox API tasks delegated to localhost use the local connection. GOAD pins `ansible_connection=ssh` on the guest, and Ansible was reusing that to SSH to the controller, so "List Proxmox VMs in cluster" died unreachable.

## [1.2.0] - 2026-10-01

- [Fix] **`ludus_so_elastic_security` 1.0.7** — Enable rules the way GOAD elk does: collect the disabled ids, then one bulk POST per chunk. The run that enabled 1972 rules had been rejected by the detection-engine bulk API and fell back to one HTTP call per rule. Chunk size is 1000, so a full prebuilt set is two calls.
- [Fix] **`ludus_so_elastic_security` 1.0.6** — Install prebuilt rules the way the Rules UI does: Fleet package `security_detection_engine` on `endpoints-initial`. The old prepackaged PUT never showed up as that install. Enable stays one bulk call per batch, so it does not sit on a per-rule loop with no output.
- [Fix] **`ludus_securityonion` 1.1.7** — After a reboot, poll until `so-zeek` and `so-suricata` are running (45 minutes). The old 5 minute `so-*-restart` async cap failed the deploy while the boot highstate was still creating them. `health: starting` counts as up.
- [Fix] **`ludus_securityonion` 1.1.6** — Reboot when so-soc still shows a pending reboot. so-setup installs a newer kernel and leaves `needs-restarting` set; the role now reboots, re-enslaves the sniff NIC, then heals containers.
- [Fix] **`ludus_so_elastic_security` 1.0.5** — Detection-rule enable on Elastic 9.4. `so_elastic` is a superuser, but Kibana still returns "User does not have permission to enable rules" until the `securitySolutionRules` enable/disable privilege is granted. The role grants it, and if bulk enable is still denied, enables the same rules through the alerting API.
- [Fix] **`ludus_so_elastic_security` 1.0.4** — Rule enable no longer uses `${#ids[@]}`. Ansible reads `{#` as a Jinja comment and refuses to load the task.
- [Improve] **`ludus_so_elastic_security` 1.0.3** — On `windows-endpoints`, enable the AppLocker, Packaged app, and Windows Defender winlog toggles next to Sysmon.
- [Fix] **`ludus_so_elastic_security` 1.0.2** — Rule enable on Elastic 9.4 sends `elastic-api-version: 2023-10-31` and counts only rules the bulk-action response actually enabled. The previous loop ignored a rejected bulk call, so the disabled count stayed at 1972 for all 50 batches.
- [Improve] **`ludus_so_elastic_security` 1.0.1** — SO 3.3 (Elastic 9.4.5) `endpoints-initial` already has Elastic Defend 9.4.1, Osquery Manager, System, Windows (Sysmon channel included), and Defender winlog. The role updates only `elastic-defend-endpoints`, and patches protection `.mode` on the existing 9.4 policy objects.
- [Improve] **`ludus_so_elastic_agent` 1.0.6** — Every run uninstalls the existing agent and enrolls again, so a redeploy follows the Security Onion instance that is up (same sequence as the GOAD-mod elk extension). Uses the Fleet uninstall token when Defend tamper protection has issued one.
- [Add] **`ludus_sysmon`** — Install Sysmon64 on Windows hosts. `securityonion-lab` 1.1.2 and `securityonion3-lab` 1.2.2 run it on the DC and Win11 before the Fleet agent. `windows-endpoints` already collects `Microsoft-Windows-Sysmon/Operational`.
- [Fix] **Security Onion sniff bond** — `ludus_securityonion` 1.1.5 lowers `bond0` to the sniff NIC MTU before enslaving it. so-setup leaves the bond at 9000, and a virtio NIC at 1500 makes the enslave write fail with `Invalid argument`.
- [Fix] **Security Onion wait** — `ludus_securityonion` 1.1.4 keeps the guest SSH password when the so-setup poll runs on the Ludus host. `delegate_to: localhost` was clearing `ansible_password`, so the poll used key-only SSH and retried until timeout after setup had finished.
- [Fix] **Security Onion firewall** — The analyst/SOC group is `0.0.0.0/0`. The range router enforces access. SO labs no longer pass the range `/16`.
- [Fix] **Security Onion Fleet grid** — `ludus_securityonion` 1.1.3 retries `elasticfleet.install_agent_grid` after a Salt master sign-in timeout, instead of aborting so-setup. The so-setup wait also caps each poll at 45s and does not treat Salt log text as an SSH flap.

**Templates**
- [Improve] **`securityonion-3.3-x64-template`** — Security Onion **3.3.0** (`securityonion-3.3.0-20260911.iso`, the 3.3.0 hotfix) as its own Packer template (`templates/securityonion-3.3`, `vm_name` `securityonion-3.3-x64-template`). SHA256 from upstream `DOWNLOAD_AND_VERIFY_ISO.md`. `so-setup` still runs at range deploy. `main` keeps `securityonion-3-x64-template` (3.2.0).
- [Improve] **`securityonion3-lab`** — Blueprint version `1.2.2`. SO VM RAM is `ram_min_gb: 20` and `ram_gb: 20`. A 16 GiB VM reports ~15.2 GiB MemTotal, under so-setup's 16 GiB check.
- [Fix] **`securityonion-lab`** — Blueprint version `1.1.2`. SO VM `ram_min_gb` is 20, matching `ram_gb`, for the same MemTotal gap.

**Ansible**
- [Improve] **`ludus_securityonion`** — `securityonion3-lab` sets `ludus_so_expect_version: "3.3"`. The role reads the ISO `VERSION` file and stops when the guest is not Security Onion 3.3. Role `1.1.2`.

## [1.1.5] - 2026-09-30

- [Fix] **Security Onion RAM floor** — SO labs set `ram_min_gb` and `ram_gb` both to 20 (`securityonion-lab` 1.1.1). A 16 GiB VM reports ~15.2 GiB MemTotal, under so-setup's 16 GiB check. The 3.2 lab stays at 24/24.

## [1.1.4] - 2026-09-30

- [Fix] **Security Onion deploy SSH** — Templates create `localuser` and the SO VM joins Ludus's built-in `rhel` group. Range deploy no longer needs a file under `/opt/ludus`. Rebuild the template before the next deploy.
- [Fix] **Security Onion memory** — `ludus_securityonion` 1.0.4 stops and starts the VM from Proxmox when MemTotal is under 16 GiB. A guest reboot leaves QEMU at the old RAM cap, so a 16 GiB VM still reports ~15 GiB and so-setup aborts. Applies to 2.4 and 3.2.
- [Fix] **Security Onion so-setup tree** — `ludus_securityonion` 1.0.5 links the ISO tree into the SSH user's home before `so-setup`. `so-setup` rsyncs `/home/$SUDO_USER/SecurityOnion`, and `localuser` has no copy, so Salt states never installed.

## [1.1.3] - 2026-09-01

- [Add] **Changelog release CI** — On `main`, promote `[Unreleased]` to the next semver, tag `vX.Y.Z`, and publish a GitHub Release (`scripts/release.mjs`). PRs run release-script tests and `bash -n` on shipped `.sh` files.
- [Fix] **Same-run promote** — After tagging or publishing the current version, CI continues and promotes `[Unreleased]` in the same job (do not wait for a later merge).

## [1.1.2] - 2026-09-02

**Templates**
- [Fix] **Packer provision scripts** — Git stored `.sh` as `0644`; Packer `shell-local` exec'd the file and failed, then destroyed the VM. Invoke via `bash {{.Script}}` and mark provision scripts `+x` in git.

**Docs**
- [Docs] **Templates for dummies** — `docs/` walkthrough of ISO → Packer → Proxmox template → range clone, plus the common bake failures.

## [1.1.1] - 2026-08-09

**Ansible**
- [Fix] **`ludus_securityonion` so-setup wait** — Truncate stale `/root/sosetup.log` before start (template TTY cancel leaves `"Setup completed"` + `"User cancelled"`). Require `so-status`/`so-firewall`+`/opt/so` for success; treat User cancelled as failure. Role `1.0.2`.
- [Fix] **`ludus_so_elastic_agent`** — After marker, verify `so-firewall` exists on manager (blocks false-complete markers). Role `1.0.2`.
- [Fix] **Sniff NIC DHCP before DNS** — Sanitize sniff iface immediately after hot-plug (before DNS/copy tasks) so ansible SSH does not die on dual default routes.

**Templates**
- [Fix] **SO Packer prep** — Wipe cancelled `sosetup.log` / `installtmp` leftovers so clones do not carry false "Setup completed" breadcrumbs (2.4 + 3).

## [1.1.0] - 2026-08-09

**Blueprints**
- [Add] **`securityonion-lab` / `securityonion3-lab` AD targets** — Replace Debian target with Win2019 DC (`meow.local` primary-dc) + domain-joined Win11; Fleet agent on both Windows hosts. Version `1.1.0`.
- [Add] **Adaptix C2 on Kali** — `badsectorlabs.ludus_adaptix_c2` (server + client) on the attacker box; WireGuard → `:4321`. No elastic agent on Kali.
- [Fix] **Agent `depends_on` placement** — Nest `depends_on` under the role object (Ludus ignores VM-level `depends_on`); SO role runs before Fleet agents when adding SO to an existing range.
- [Docs] SO lab READMEs — updated topology, templates, Adaptix credentials.

**Ansible**
- [Improve] **`ludus_so_elastic_agent`** — Wait up to 10m for `/etc/ludus-so-setup-complete`; fail with role-level `depends_on` example if missing.

## [1.0.0] - 2026-08-09

**Templates**
- [Add] **`securityonion-2.4-x64-template`** — Packer base for Security Onion **2.4.211** (`securityonion-2.4.211-20260407.iso`). `so-setup` runs at range deploy via `ryokubaka.ludus_securityonion`, not during template build.
- [Add] **`securityonion-3-x64-template`** — Packer base for Security Onion **3.2.0** (`securityonion-3.2.0-20260729.iso`).
- [Add] **SO-specific Packer path** — Stock ISO has no guest-agent during install ([proxmox#91](https://github.com/hashicorp/packer-plugin-proxmox/issues/91)), so templates use `communicator=none` + shell-local DHCP SSH scan (`192.0.2.50–100`) instead of BSL's `communicator=ssh` + packer ansible provisioner. Same ansible playbooks and env as [ludus-source-bsl](https://github.com/badsectorlabs/ludus-source-bsl).
- [Add] **Guest-agent provisioning** — Install `liburing` + `qemu-guest-agent` from ISO-local `/nsm/repo` (Oracle OL9 fallback); `qemu_agent=true` for Proxmox virtio channel; `install-qemu-guest-agent.sh` + ansible playbooks.
- [Docs] **Templates README** — Version pins, OL `group_vars` install helper, shared-storage note for contended CIFS/NFS builds.

**Blueprints**
- [Add] **`securityonion-lab`** — SO 2.4 standalone + target + Kali; `ram_min_gb: 8` + `ram_gb: 24`; `requirements.yml` + `range-config.yml` use `ryokubaka.ludus_securityonion`. Version `1.0.0`.
- [Add] **`securityonion3-lab`** — SO 3.2.0 standalone + target + Kali; `ram_min_gb: 24` + `ram_gb: 24` (so-setup needs ≥16 GiB guest RAM — no balloon under floor). Version `1.0.0`.
- [Add] **`starter-lab`** — Minimal Kali + Debian skeleton. Version `1.0.0`.

**Ansible**
- [Add] **Role display version `1.0.0`** — `meta/version.yml` + `galaxy_info.version` on `ludus_securityonion`, `ludus_so_elastic_agent`, `ludus_so_elastic_security` (Ludus catalog / `ludus ansible` list).
- [Add] **`ludus_securityonion` role** — Attach sniff `net1` via Proxmox API during Ludus deploy (bridge MTU 1500, no jumbo); wait for guest NIC with PCI rescan / udev settle; run `so-setup iso standalone-net`. No LUX required. Shared by SO 2.4 + 3.2.
- [Add] **`ludus_securityonion` sniff bond heal** — After setup (and on redeploy), enslave BNICS to `bond0`, persist via `ludus-so-enslave-sniff.service`, re-assert range bridge `ageing_time=0`. Sensors listen on `bond0`; without slaves zeek/suricata see zero traffic.
- [Add] **`ludus_so_elastic_agent` role** — Enroll Linux/Windows endpoints into SO Fleet (`endpoints-initial`). Opens `elastic_agent_endpoint` hostgroup, fetches enrollment token, copies SO-bundled installers from manager. Maps hostname `manager` → SO IP in guest hosts (Fleet outputs use `manager`). Blueprints wire role on target/kali with `depends_on` SO + inter-VLAN Fleet ports `8220/5055/8443`.
- [Add] **`ludus_so_elastic_security` role** — On SO manager: start Elastic trial license; set Elastic Defend (`endpoints-initial`) to `EDRComplete` with malware/ransomware/memory/behavior in **detect** mode; install/enable all prepackaged Elastic Security detection rules (GOAD-mod `extensions/elk` parity). Rules appear in Kibana (`/kibana/app/security/rules`), not SOC Detections. Apply after `ludus_securityonion`.
- [Add] **`ludus_securityonion` DNS** — Preflight SO repo hostnames; pin NM DNS / `global-dns` to vlan `.254`; `ludus-dns-keeper` + dispatcher re-pin while `so-setup` rewrites networking/bond; pass `MDNS` into setup env.
- [Add] **`ludus_securityonion` TESTING MNIC** — Patch guest `so-setup` so TESTING respects env `MNIC`/`BNICS`/`ALLOW_CIDR`/web creds; exclude `bonding_masters`; prefer iface holding `ansible_host`; sanitize sniff DHCP. Regex fallback for SO 3.x nic_list block.
- [Add] **`ludus_securityonion` docker daemon sanitize** — Strip broken `registry-mirrors` (`https://:5000`) + allow insecure `manager:5000` before image pulls.
- [Add] **`ludus_securityonion` setup wait** — Abort only on terminal patterns (`unrecoverable failure`, `Command continues to fail`, `unknown connection`); ignore transient Curl/dnf `Error:` and bare `giving up.`; prefer live `so-status` after exit; scan `/root/sosetup.log`.
