# ludus_openvas (1.0.0)

Installs Docker Engine and the Greenbone Community Edition containers, publishes the scanner UI on tcp/443, and sets the admin password.

## Why this role exists

Debian 12 no longer ships a simple `openvas` apt stack. Greenbone documents Community Containers for Debian. The official compose file binds nginx to `127.0.0.1`; this role vendors that file with `0.0.0.0` so analysts on the range can open GSA.

Feed load continues after the UI answers. The first scan may wait until gvmd finishes loading SCAP/NVT data.

## Variables

| Variable | Default | Purpose |
|---|---|---|
| `ludus_openvas_admin_user` | `admin` | GSA user |
| `ludus_openvas_admin_password` | `MeowMeow123` | GSA password |
| `ludus_openvas_dir` | `/opt/greenbone-community-edition` | Compose directory |
