# ludus_ad_audit_tools (1.0.0)

Hosts BloodHound Community Edition and two read-only commands for reviewing Active Directory.

## Why this role exists

Defenders are asked to baseline the directory and its certificate templates. Hosting the tools once per range serves every analyst seat.

## Task flow

1. Installs Docker and starts BloodHound with its PostgreSQL graph store on port 8080.
2. Installs the `bloodhound-ce` collector in a virtualenv and removes unrelated command-line tools that come with its dependencies.
3. Maps the domain controller's name in `/etc/hosts`.
4. Installs `ad-collect` and `cert-audit`.

## Use

- `ad-collect [user]` writes a zip to `~/ad-audit`. Upload it in BloodHound under Administration > File Ingest.
- `cert-audit [-u user]` lists published templates with ESC1 or ESC4 exposure to broad groups and reports plain-HTTP web enrollment (ESC8).

## Variables

| Variable | Default | Purpose |
|---|---|---|
| `ludus_ad_audit_port` | `8080` | BloodHound UI port |
| `ludus_ad_audit_bloodhound_image` | `specterops/bloodhound:9.11.0` | Image pin |
| `ludus_ad_audit_collector_version` | `1.10.0` | Collector pin |
| `ludus_ad_audit_admin_user` / `_password` | `admin` / `MeowMeow123!Audit` | BloodHound login. BloodHound expires it after 90 days |
| `ludus_ad_audit_domain_user` / `_password` | `domainuser` / `password` | Account the collectors use. Empty prompts at run time |

The range needs a VM with `domain.role: primary-dc`. Allow about 2 GB of RAM for this role.
