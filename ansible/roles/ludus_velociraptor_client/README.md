# ludus_velociraptor_client (1.0.0)

Enrolls Windows or Debian endpoints into the range Velociraptor server.

## Why this role exists

Velociraptor clients need the deployment-specific `client.config.yaml` from the server. Testing Mode later blocks guest internet, so this role downloads the official client binary on the Ansible controller and copies it to the guest.

## Task flow

1. Read `client.config.yaml` from `{{ range_id }}-velo`
2. Windows: copy the `.exe` and config, then run `service install` when the service is missing or the binary or config changed
3. Linux: rebuild and install the client `.deb` when the binary or config changed

## Variables

| Variable | Default | Purpose |
|---|---|---|
| `ludus_velociraptor_server` | `{{ range_id }}-velo` | Server inventory hostname |
| `ludus_velociraptor_version` | `v0.77.5` | Client binary version |

## Blueprint wiring

```yaml
roles:
  - name: ryokubaka.ludus_velociraptor_client
    depends_on:
      - vm_name: "{{ range_id }}-velo"
        role: ryokubaka.ludus_velociraptor_server
```
