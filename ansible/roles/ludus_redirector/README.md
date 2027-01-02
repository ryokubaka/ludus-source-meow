# ryokubaka.ludus_redirector

Deploys a red-cell **HTTPS redirector** in the Fake Internet (`VLAN 50`) for Adaptix C2 exercises. LUX's Red Infrastructure panel drives it through QEMU guest-agent execution, so the configuration survives console use and stays audited in LUX.

## What it provides

- nginx on port 80/443 with a LUX-managed `/etc/nginx/conf.d/lux-redirector.conf`
- Per-domain TLS certificates issued by Hollownet's lab CA (supplied by LUX from the Fake Internet control panel) and a decoy page for every non-beacon path
- Allowlisted beacon URIs proxied over HTTPS to an Adaptix `BeaconHTTP` listener on VLAN 99 (default port `8443`)
- Payload download hosting at `https://<domain>/_dl/<name>` from `/opt/lux-redirector/artifacts/`
- `redirect` mode (301) for disposable redirect domains
- `/usr/local/sbin/lux-redirector-apply` (state validation, nginx config generation, `nginx -t` rollback, reload)

## State

`/opt/lux-redirector/state.json` holds the domain list (`https-terminate` or `redirect`). LUX writes it via `lux-redirector-apply --write` with JSON on stdin; the script validates domains, paths, upstream values, and writes certs before testing and reloading nginx.

## Requirements

- Debian 13 VM on VLAN 50
- `qemu-guest-agent` (installed and enabled by the role)
- Firewall rule allowing VLAN 50 → VLAN 99 TCP `8080-8099` for the Adaptix listener
