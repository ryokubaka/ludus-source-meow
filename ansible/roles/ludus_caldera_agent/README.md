# ludus_caldera_agent

Enrolls a Windows or Linux exercise target VM into MITRE Caldera using the Sandcat agent so LUX can run White Cell-approved ATT&CK steps. On Linux targets the role also installs and starts `qemu-guest-agent` so LUX out-of-band Proxmox guest-agent grading works.

The Caldera server can live in the same range (`{{ range_id }}-caldera`) or in a dedicated out-of-scope Control Zone range. Set `ludus_caldera_server_url` when the server is not in this range's Ansible inventory.

## What it does

- Resolve the Caldera URL from `ludus_caldera_server_url` (preferred), then `ludus_caldera_url`, then the local inventory host `ludus_caldera_server`. An explicit URL skips the local `caldera` lookup, so a Blue-only range with no Caldera VM still enrolls.
- Default the Sandcat group to `{{ range_id | lower }}-blue` so one shared server can separate Blue Team 1 (`ex1-blue`) from Blue Team 2 (`ex2-blue`). Blueprints may still set `blue-it` / `blue-ot`.
- Linux: install `curl` and `qemu-guest-agent`, start the guest agent, download Sandcat from the resolved Caldera URL, and run it as `caldera-sandcat`.
- Windows: add a Windows Defender exclusion for `C:\ProgramData\Caldera`, ensure `QEMU-GA` is running, download Sandcat, and register the `CalderaSandcatAgent` scheduled task.

## Key variables

| Variable | Default | Purpose |
|---|---|---|
| `ludus_caldera_server_url` | unset | Explicit Caldera base URL, e.g. `http://10.1.99.10:8888` for a shared Control Zone. Wins over inventory lookup. |
| `ludus_caldera_url` | unset | Older alias for the same explicit URL override |
| `ludus_caldera_server` | `{{ range_id }}-caldera` | Inventory hostname of a Caldera server in **this** range. Ignored when an explicit URL is set. |
| `ludus_caldera_port` | `8888` | Caldera HTTP port used only for inventory lookup |
| `ludus_caldera_agent_group` | `{{ range_id \| lower }}-blue` | Caldera agent group. Use a per-range value on a shared server. |

## Shared Control Zone

```yaml
roles:
  - name: ryokubaka.ludus_caldera_agent
role_vars:
  ludus_caldera_server_url: "http://10.CTRL.99.10:8888"
  ludus_caldera_agent_group: "{{ range_id }}-blue"
```

Replace `CTRL` with the Control Zone range number. Do not add a `depends_on` for a local Caldera VM when the server lives in another range.
