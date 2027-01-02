# ryokubaka.ludus_fake_internet_client

Configures Windows Domain Controllers, Windows workstations, and Linux hosts in a Ludus range to use the range's **Hollownet** Fake Internet server (`ryokubaka.ludus_fake_internet`):

- On a Windows Domain Controller: configures the Windows DNS Server forwarder to Hollownet (`-UseRootHint $false`) so internal AD DNS stays authoritative while all external domains resolve to the Fake Internet.
- On Windows hosts: imports Hollownet's Root CA (`http://<inet-ip>/_hn/root.crt`) into `Cert:\LocalMachine\Root` and applies Chrome, Edge, and Firefox enterprise policies disabling DoH and QUIC per Hollownet's `docs/browser-trust.md`.
- On Linux hosts: installs Hollownet's Root CA into `/usr/local/share/ca-certificates/` and runs `update-ca-certificates`.
- On a Domain Controller, `home.arpa` keeps going to the Ludus router through a conditional forwarder, so `<host>.home.arpa` resolves from domain members.

List this role last on a DC and `ludus_deploy_dns` first, so other roles keep real DNS during the deploy.

| Variable | Default | Purpose |
|---|---|---|
| `ludus_fake_internet_ip` | discovered | Hollownet address |
| `ludus_fake_internet_configure_dc_forwarder` | `true` | Set the DC forwarder |
| `ludus_fake_internet_configure_browser_policies` | `true` | Apply browser policies |
| `ludus_fake_internet_range_zone` | `home.arpa` | Zone forwarded to the Ludus router. Empty skips it |
