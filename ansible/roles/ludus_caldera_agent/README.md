# ludus_caldera_agent

Enrolls a Windows or Linux exercise target VM into MITRE Caldera using the Sandcat agent so LUX can run White Cell-approved steps. On Linux targets the role also installs and starts `qemu-guest-agent` so LUX out-of-band Proxmox guest-agent grading works.

The Caldera server can live in the same range (`{{ range_id }}-caldera`) or in a dedicated out-of-scope Control Zone range. Set `ludus_caldera_server_url` when the server is not in this range's Ansible inventory.

## Why this role exists

A team range should deploy even while the Control Zone is still building or has no address yet. The role fetches the pinned upstream Sandcat binary on the controller, and the agent keeps retrying until Caldera answers.

## What it does

- Resolves the Caldera URL from `ludus_caldera_server_url`, then the local inventory host `ludus_caldera_server`.
- Defaults the Sandcat group to `{{ range_id | lower }}-blue` so one shared server can separate teams.
- Downloads the prebuilt Sandcat for Caldera 5.2.0 on the controller and checks its SHA-256.
- Linux: installs `curl`, `python3`, and `qemu-guest-agent`, adds the dummy `exercise-marker` service, maps `exercise-sim` to the range's process simulator, and runs the agent as `caldera-sandcat`.
- Windows: adds a Windows Defender exclusion for `C:\ProgramData\Caldera`, ensures `QEMU-GA` is running, and registers the `CalderaSandcatAgent` scheduled task.
- While the URL still contains `10.CTRL.99.10`, the agent is installed and left stopped. Set the real address and run the role again to enroll.

Running the role again rewrites the URL and group. A changed value restarts the agent, which then enrolls under a new agent ID.

## Key variables

| Variable | Default | Purpose |
|---|---|---|
| `ludus_caldera_server_url` | unset | Explicit Caldera base URL, e.g. `http://10.1.99.10:8888`. Wins over inventory lookup. |
| `ludus_caldera_server` | `{{ range_id }}-caldera` | Inventory hostname of a Caldera server in **this** range |
| `ludus_caldera_port` | `8888` | Caldera HTTP port used only for inventory lookup |
| `ludus_caldera_agent_group` | `{{ range_id \| lower }}-blue` | Caldera agent group |
| `ludus_caldera_agent_download_from_server` | `false` | Fetch the agent from the Caldera server, which must then be running |
| `ludus_caldera_agent_commit` | `0a35cd5…` | Pinned `mitre/sandcat` commit. Change the two checksums with it |
| `ludus_caldera_agent_marker_service` | `exercise-marker` | Dummy Linux service used by a marker ability |
| `ludus_caldera_agent_sim_alias` | `exercise-sim` | Hosts entry for the process simulator |

## Shared Control Zone

```yaml
roles:
  - name: ryokubaka.ludus_caldera_agent
role_vars:
  ludus_caldera_server_url: "http://10.CTRL.99.10:8888"
  ludus_caldera_agent_group: "{{ range_id }}-blue"
```

Replace `CTRL` with the Control Zone range number. Do not add a `depends_on` for a local Caldera VM when the server lives in another range, and do not make other roles depend on this one, because LUX removes it when an exercise does not use Caldera.
