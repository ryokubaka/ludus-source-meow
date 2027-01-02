# Docs

Dummy-friendly notes for Ludus sources. Official product docs stay at [docs.ludus.cloud](https://docs.ludus.cloud) — this folder is the “what does that actually mean?” layer.

| Doc | Read it when… |
|---|---|
| [Root README](../README.md) | You want the high-level map of blueprints, templates, and roles |
| [Ansible catalog](../ansible/README.md) | You need the role list, versions, and stack wiring |
| [Templates & Packer for dummies](./templates-for-dummies.md) | You want the ISO → golden VM → range clone story, or a build just ate your VM |
| [Templates README](../templates/README.md) | You need this source’s ISO pins, inventory notes, and shared-storage caveats |
| [Exercise manifest](./exercise-manifest.md) | You change an exercise blueprint and need to know what LUX reads from it |
| [Contributing](../CONTRIBUTING.md) | You are adding a blueprint, role, or template |
| [Changelog](../CHANGELOG.md) | You are writing release notes — put them under `[Unreleased]` |

## Role deep-dives

| Role | README |
|---|---|
| Security Onion setup + heal | [`ludus_securityonion`](../ansible/roles/ludus_securityonion/README.md) |
| Fleet agents on endpoints | [`ludus_so_elastic_agent`](../ansible/roles/ludus_so_elastic_agent/README.md) |
| Trial / Defend / Kibana rules | [`ludus_so_elastic_security`](../ansible/roles/ludus_so_elastic_security/README.md) |
| Sysmon on Windows | [`ludus_sysmon`](../ansible/roles/ludus_sysmon/README.md) |
| Adaptix Qt deps | [`ludus_adaptix_deps`](../ansible/roles/ludus_adaptix_deps/README.md) |
| Adaptix v1.2 runtime fix | [`ludus_adaptix_c2_fix`](../ansible/roles/ludus_adaptix_c2_fix/README.md) |
| Velociraptor server | [`ludus_velociraptor_server`](../ansible/roles/ludus_velociraptor_server/README.md) |
| Velociraptor client | [`ludus_velociraptor_client`](../ansible/roles/ludus_velociraptor_client/README.md) |
| OpenVAS / Greenbone | [`ludus_openvas`](../ansible/roles/ludus_openvas/README.md) |
| OpenPLC | [`ludus_openplc`](../ansible/roles/ludus_openplc/README.md) |
| FUXA HMI | [`ludus_fuxa_hmi`](../ansible/roles/ludus_fuxa_hmi/README.md) |
| Process simulator | [`ludus_process_sim`](../ansible/roles/ludus_process_sim/README.md) |
| Caldera server | [`ludus_caldera_server`](../ansible/roles/ludus_caldera_server/README.md) |
| Caldera Sandcat agent | [`ludus_caldera_agent`](../ansible/roles/ludus_caldera_agent/README.md) |
| Reflectra UDRL loader | [`ludus_reflectra_loader`](../ansible/roles/ludus_reflectra_loader/README.md) |
| HTTPS redirector | [`ludus_redirector`](../ansible/roles/ludus_redirector/README.md) |
| AD BadBlood enrichment | [`ludus_ad_badblood`](../ansible/roles/ludus_ad_badblood/README.md) |
| Hollownet Fake Internet | [`ludus_fake_internet`](../ansible/roles/ludus_fake_internet/README.md) |
| Fake Internet client / DC DNS | [`ludus_fake_internet_client`](../ansible/roles/ludus_fake_internet_client/README.md) |
| GHOSTS user emulation | [`ludus_ghosts_client`](../ansible/roles/ludus_ghosts_client/README.md) |
| Exercise wallpaper | [`ludus_exercise_wallpaper`](../ansible/roles/ludus_exercise_wallpaper/README.md) |
| Exercise telemetry | [`ludus_exercise_telemetry`](../ansible/roles/ludus_exercise_telemetry/README.md) |
| Analyst desktop | [`ludus_analyst_desktop`](../ansible/roles/ludus_analyst_desktop/README.md) |
| AD audit tools | [`ludus_ad_audit_tools`](../ansible/roles/ludus_ad_audit_tools/README.md) |
| Deploy-time DNS | [`ludus_deploy_dns`](../ansible/roles/ludus_deploy_dns/README.md) |

## Official Ludus (go deeper)

- [Templates](https://docs.ludus.cloud/docs/using-ludus/templates)
- [Sources](https://docs.ludus.cloud/docs/using-ludus/sources)
- [Networking / packet capture](https://docs.ludus.cloud/docs/networking#packet-capture)
