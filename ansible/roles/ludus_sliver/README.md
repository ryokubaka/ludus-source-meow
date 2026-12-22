# ludus_sliver (1.0.0)

Installs Sliver C2 from the official Linux release binaries, runs `sliver-server daemon` under systemd, and writes operator configs for root and local users.

## Why this role exists

The CPT range needs a real Sliver install on Kali. Building Sliver from source needs about 15 GB of scratch space and a long compile. The public `netpenguins.ludus_sliver` role also references an unset `sliver_binaries_present` fact and looks for `go.mod` under `/tmp/sliver-src`. This role downloads the pinned GitHub release on the Ansible controller, copies the binaries to the guest, and follows the official Linux install layout.

It does **not** generate implants.

## Task flow

1. Download `sliver-server_linux-amd64` and `sliver-client_linux-amd64` for `ludus_sliver_version`
2. Install `/root/sliver-server` and `/usr/local/bin/sliver`
3. Unpack server assets and start the `sliver` systemd unit
4. Write operator configs under `~/.sliver-client/configs/`

## Variables

| Variable | Default | Purpose |
|---|---|---|
| `ludus_sliver_version` | `v1.7.9` | GitHub release tag |
| `ludus_sliver_operator_lhost` | `localhost` | Operator config listener host |

## Blueprint wiring

```yaml
roles:
  - name: ryokubaka.ludus_sliver
```
