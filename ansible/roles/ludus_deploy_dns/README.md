# ludus_deploy_dns (1.0.0)

Points a domain controller's DNS forwarder at the Ludus router while a deploy runs.

## Why this role exists

After the first deploy the DC forwards to the Fake Internet, so a redeploy cannot download anything from the real internet.

## Blueprint wiring

List this role first on the DC and `ludus_fake_internet_client` last. If a deploy fails in between, the DC keeps using the router until the next successful deploy.

| Variable | Default | Purpose |
|---|---|---|
| `ludus_deploy_dns_forwarder` | `ludus_dns_server` | Forwarder used during the deploy |
