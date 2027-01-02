# ludus_adaptix_c2_fix (1.2.0)

Build and run the **Adaptix C2 v1.2** teamserver, and compile the **Extension-Kit** BOFs, after [`badsectorlabs.ludus_adaptix_c2`](https://github.com/badsectorlabs/ludus_adaptix_c2) has cloned the source and built the client.

## Why this role exists

The server steps of the upstream role are written for Adaptix v0.5:

- They copy the Gopher source from `Extenders/agent_gopher`, which v1.2 moved to `AdaptixServer/extenders/gopher_agent`, so the deploy stops there
- They run `go` through `sudo`, and Kali's `secure_path` has no `/usr/local/bin`
- They write a JSON profile with the old extender paths
- Their systemd unit enables `MemoryDenyWriteExecute`, which breaks the Go runtime

Set `ludus_adaptix_c2_install_server: false` so the upstream role skips those steps. This role does them for v1.2.

## What it does

1. Install the build packages and the pinned Go in `/usr/local/go`
2. Run `make server` and `make extenders` in `/opt/adaptix`, and stop when an extender is missing
3. Create the `adaptix` service user, a self-signed certificate, and the 404 page
4. Write `/opt/adaptix/profile.yaml` from the v1.2 template (port, endpoint, password, extenders, token TTLs)
5. Install, enable, and start `adaptix-c2.service`, then wait for the teamserver port
6. Build the Gopher agent once per target as `adaptix`, so payload builds work after testing mode blocks the Internet
7. Compile the Adaptix **Extension-Kit** BOFs that the upstream role clones to `/opt/adaptix/Extension-Kit`, so operators can load `extension-kit.axs` in the client (AxScript → Script manager) and run its AD, Creds, Elevation, Injection, and lateral-movement BOFs. The build runs while the Internet is reachable (the Makefiles only compile local sources with `mingw-w64`); a BOF that fails to compile is skipped with a warning instead of failing the deploy.

Finished builds are kept on a redeploy. Variables fall back to the upstream role's `ludus_adaptix_c2_*` values when those are in scope.

## Blueprint usage

```yaml
roles:
  - name: ryokubaka.ludus_adaptix_deps
  - name: badsectorlabs.ludus_adaptix_c2
  - name: ryokubaka.ludus_adaptix_c2_fix
role_vars:
  ludus_adaptix_c2_install_server: false
  ludus_adaptix_c2_install_client: true
  ludus_adaptix_c2_version: v1.2
  ludus_adaptix_c2_go_version: "1.25.4"
  ludus_adaptix_c2_password: pass
```

Connect with `adaptixclient` → `https://127.0.0.1:4321/endpoint` (password from `ludus_adaptix_c2_password` / fix defaults).

## Role variables

| Variable | Default | Purpose |
|---|---|---|
| `ludus_adaptix_c2_fix_port` | `ludus_adaptix_c2_port` → `4321` | Teamserver listen port |
| `ludus_adaptix_c2_fix_endpoint` | `ludus_adaptix_c2_endpoint` → `/endpoint` | HTTPS path |
| `ludus_adaptix_c2_fix_password` | `ludus_adaptix_c2_password` → `pass` | Teamserver password |
| `ludus_adaptix_c2_fix_go_version` | `ludus_adaptix_c2_go_version` → `1.25.4` | Go version for the server build. v1.2 needs 1.25.4 |
| `ludus_adaptix_c2_fix_extenders` | The seven v1.2 extenders | Extenders that must be built and that the profile loads |
| `ludus_adaptix_c2_fix_build_extension_kit` | `true` | Compile the Extension-Kit BOFs after the client is built |
| `ludus_adaptix_c2_fix_extension_kit_dir` | `/opt/adaptix/Extension-Kit` | Where the upstream role clones the Extension-Kit |

## Prerequisites

- The Adaptix v1.2 source in `/opt/adaptix`, cloned by the upstream role
- The Extension-Kit in `/opt/adaptix/Extension-Kit`, cloned by the upstream client install (`ludus_adaptix_c2_install_client: true`), for the BOF build
- Internet access during the deploy for apt, Go, and Go modules
