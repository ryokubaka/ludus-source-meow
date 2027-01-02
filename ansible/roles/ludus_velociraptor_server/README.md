# ludus_velociraptor_server (1.1.0)

Installs a Velociraptor server from the official Linux release, binds the frontend and GUI on all interfaces, creates the lab admin user, and writes `client.config.yaml` for enrollment.

## Why this role exists

Velociraptor's generated config binds the GUI and frontend to localhost. Range clients and analysts need those services on the VM address. Current releases ship gzip-compressed binaries, and `debian server --output` is a directory. This role handles those details and keeps the server config stable across redeploys.

## Task flow

1. Download and unpack `velociraptor-<version>-linux-amd64-musl.gz` on the controller
2. Generate `server.config.yaml` once, with frontend/GUI bound to `0.0.0.0` and the datastore under `/opt/velociraptor`
3. Build and install the server `.deb`
4. Add the administrator and export `client.config.yaml`

## Variables

| Variable | Default | Purpose |
|---|---|---|
| `ludus_velociraptor_version` | `v0.77.5` | GitHub release tag |
| `ludus_velociraptor_admin_user` | `admin` | GUI user |
| `ludus_velociraptor_admin_password` | `MeowMeow123` | GUI password |
| `ludus_velociraptor_frontend_port` | `8000` | Client frontend |
| `ludus_velociraptor_gui_port` | `8889` | Admin GUI |
| `ludus_velociraptor_server_name` | *(empty)* | DNS name clients use, such as `velo.home.arpa`. Survives cloning. Read only when the config is first generated |

Clients use `ryokubaka.ludus_velociraptor_client` with role-level `depends_on` pointing at this role.
