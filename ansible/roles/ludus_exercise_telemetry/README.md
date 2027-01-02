# ludus_exercise_telemetry (1.0.0)

Turns on the host logging that exercise scenarios expect defenders to find.

## Why this role exists

Windows does not record scheduled task creation (4698) or certificate issuance (4886, 4887) by default, and the Debian 13 template has neither `/var/log/auth.log` and `/var/log/syslog` nor cron.

## Task flow

Windows:

1. Enables success and failure auditing for logon, account and group management, process creation, object access, and policy changes. Domain controllers also audit Kerberos, directory changes, and certification services.
2. Records command lines in 4688, enables PowerShell script block logging and the Task Scheduler log, and enlarges the Security and System logs.
3. Enables all auditing on an installed certificate authority.

Linux: installs and starts `rsyslog` and `cron`, and keeps the journal on disk.

## Variables

| Variable | Default | Purpose |
|---|---|---|
| `ludus_telemetry_audit_subcategories` | see defaults | Subcategories audited on every Windows host |
| `ludus_telemetry_dc_audit_subcategories` | see defaults | Extra subcategories on domain controllers |
| `ludus_telemetry_security_log_mb` | `512` | Security log size |
| `ludus_telemetry_system_log_mb` | `128` | System log size |
| `ludus_telemetry_linux_packages` | `rsyslog`, `cron`, `logrotate` | Linux packages |

## Blueprint wiring

On a host with AD CS, list this role after `badsectorlabs.ludus_adcs` so the CA exists.
