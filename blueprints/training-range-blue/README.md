# Cyber Training Exercise Range (Blue)

Blue-only training range: two Debian 12 VMs on VLAN 10, about 4 GB RAM. There is **no** Caldera server and **no** Red VM in this range. `target01` runs Sandcat pointed at a shared [`training-control-zone`](../training-control-zone/) Caldera so Blue Team recon inside this network never discovers a Caldera box.

Use [`training-range`](../training-range/) or [`training-range-lite`](../training-range-lite/) when Caldera should stay inside the same range.

## Quick Start

```bash
ludus source add https://github.com/ryokubaka/ludus-source-meow --all
ludus templates build -n debian-12-x64-server-template
# Deploy training-control-zone first and note its range number.
ludus blueprint apply ryokubaka-ludus-source-meow/training-range-blue
# Edit range-config.yml: replace CTRL in ludus_caldera_server_url
# with the Control Zone range number, for example http://10.1.99.10:8888
ludus range config set -f range-config.yml
ludus range deploy
```

`ludus_caldera_server_url` ships as the placeholder `http://10.CTRL.99.10:8888`. Deploy fails Sandcat download until `CTRL` is replaced with the Control Zone second octet from `ludus range list`.

Testing Mode blocks guest internet after deploy. Leave Testing Mode off until Sandcat has finished its first install. Testing Mode also blocks the Sandcat beacon unless TCP `8888` to the Control Zone is allowed.

## Network Diagram

```mermaid
graph TB
    subgraph VLAN10["VLAN 10 - Blue IT"]
        TARGET["target01 Sandcat<br/>10.X.10.10"]
        ANALYST["analyst01<br/>10.X.10.11"]
    end
    subgraph CTRL["Shared Control Zone - other range"]
        CALDERA["caldera 5.2.0<br/>10.CTRL.99.10:8888"]
    end
    TARGET -->|Sandcat beacon TCP 8888| CALDERA
    ANALYST -.-> TARGET
```

> Replace `X` with this Blue range's second octet. Replace `CTRL` with the Control Zone range number (`ludus range list`).

## VM Details

| VM Name | Template | IP | Role |
|---|---|---|---|
| `{{ range_id }}-target01` | debian-12-x64-server-template | 10.X.10.10 | Blue IT Sandcat agent (`{{ range_id }}-blue`) + qemu-guest-agent |
| `{{ range_id }}-analyst01` | debian-12-x64-server-template | 10.X.10.11 | Blue analyst host |

**RAM required:** ~4 GB (target 2 GB + analyst 2 GB)  
**vCPUs:** 4

This range has no VLAN 99, no `{{ range_id }}-caldera`, and no Red Kali.

## Shared Caldera URL and group

```yaml
role_vars:
  ludus_caldera_server_url: "http://10.CTRL.99.10:8888"
  ludus_caldera_agent_group: "{{ range_id }}-blue"
```

- `ludus_caldera_server_url` is required. The agent role does not look up a local `caldera` host when this URL is set.
- `ludus_caldera_agent_group` defaults to `{{ range_id | lower }}-blue` in the role. This blueprint sets `{{ range_id }}-blue` so Ludus range-id substitution still works. One Control Zone then shows `ex1-blue` vs `ex2-blue`.

This range allows VLAN 10 to open TCP `8888` toward the Control Zone address. The Control Zone blueprint admits that port on its router WAN. Attach the Control Zone range as the Shared Control Range in LUX as described in the Control Zone README.

## Credentials

| Account | Username | Password | Scope |
|---|---|---|---|
| Debian | debian | debian | target01 / analyst01 |

Caldera UI and API credentials live on the Control Zone range, not here.

## Requirements

- Ludus v2.0+
- Template: `debian-12-x64-server-template`
- Source roles listed in `requirements.yml`
- A deployed [`training-control-zone`](../training-control-zone/) range
- `ludus_caldera_server_url` edited to `http://10.<ctrl_range_num>.99.10:8888`
- Control Zone router WAN TCP `8888` admit from that blueprint
- Testing Mode off (or install hosts allowlisted) for first-time package downloads
