# Cyber Training Control Zone

Dedicated out-of-scope Ludus range that hosts one shared MITRE Caldera 5.2.0 server. Blue Team ranges enroll Sandcat against this server so recon inside a blue-team network never discovers a Caldera box on VLAN 99 of their own range.

Pair this blueprint with [`training-range`](../training-range/) or [`training-range-lite`](../training-range-lite/). Neither Blue range embeds a Caldera VM.

## Quick Start

```bash
ludus source add https://github.com/ryokubaka/ludus-source-meow --all
ludus templates build -n debian-12-x64-server-template
ludus blueprint apply ryokubaka-ludus-source-meow/training-control-zone
ludus range deploy
```

Testing Mode blocks guest internet after deploy. Leave Testing Mode off until Caldera has finished its first install.

Note this range's number from `ludus range list`. Blue ranges and LUX use `10.<ctrl_range_num>.99.10:8888`.

## Network Diagram

```mermaid
graph TB
    subgraph CTRL["Control Zone range - VLAN 99"]
        CALDERA["caldera 5.2.0<br/>10.CTRL.99.10:8888"]
    end
    subgraph BLUE1["Blue Team range ex1 - VLAN 10"]
        T1["target01 Sandcat<br/>group ex1-blue"]
    end
    subgraph BLUE2["Blue Team range ex2 - VLAN 10"]
        T2["target01 Sandcat<br/>group ex2-blue"]
    end
    T1 -->|Sandcat beacon TCP 8888| CALDERA
    T2 -->|Sandcat beacon TCP 8888| CALDERA
```

> Replace `CTRL` with this Control Zone range's second octet (`ludus range list`).

## VM Details

| VM Name | Template | IP | Role |
|---|---|---|---|
| `{{ range_id }}-caldera` | debian-12-x64-server-template | 10.X.99.10 | Shared MITRE Caldera 5.2.0 server (`:8888`) |

**RAM required:** ~3 GB  
**vCPUs:** 2

Caldera is 3 GB because `ludus_caldera_server` compiles the Magma Vue UI with `npm run build` during deploy, and a 2 GiB guest hits the memory cap during that build.

Ansible groups: `exercise_cell_red`, `exercise_zone_control`.

## Network rules

- `inter_vlan_default: DROP`
- WireGuard may open Caldera REST/UI on TCP `8888` and SSH on TCP `22`
- The Control Zone router admits TCP `8888` from other Ludus ranges (`10.0.0.0/8`) to `10.X.99.10`. To admit known teams only, replace that source in `router.iptables_commands` with one rule per team range
- nginx on `8888` gives team ranges only the agent endpoints. The UI and API answer on the VM itself, from the Ludus host, and over WireGuard
- No Blue or IT VLANs live in this range

Ludus range routers reject other inbound WAN traffic by default. This blueprint inserts an allow for TCP `8888` to Caldera above that WAN deny. Blue-range agents reach `10.<ctrl_range_num>.99.10:8888` over the Ludus host routes between range `/16` networks. WireGuard operators still use the rules above.

## Connect a Blue range

1. Deploy this Control Zone and record `<ctrl_range_num>`.
2. On each [`training-range`](../training-range/) or [`training-range-lite`](../training-range-lite/) range, set:

```yaml
role_vars:
  ludus_caldera_server_url: "http://10.<ctrl_range_num>.99.10:8888"
  ludus_caldera_agent_group: "{{ range_id }}-blue"
```

3. Deploy the Blue range, or re-run `ludus_caldera_agent` on it. Agents retry until Caldera answers and beacon as `ex1-blue`, `ex2-blue`, and so on.
4. Confirm agents on the Control Zone UI, filtered by group.

Do not put a Caldera VM in the Blue range. `ludus_caldera_agent` uses the explicit URL and does not look up a local `caldera` host.

## Attach as the Shared Control Range in LUX

1. Deploy this blueprint on a dedicated Ludus range that is not assigned to a Blue Team slot.
2. In LUX, open the exercise and attach that range as the **Shared Control Range**.
3. LUX reads the red API key from `/opt/caldera/conf/local.yml` over the guest agent. After redeploying a Control Zone built before blueprint 0.2.0, attach it again so LUX picks up the new key.
4. Use the guest-agent or SSH tunnel transport. Direct HTTP works only when LUX runs on the Ludus host or over WireGuard, or when its source is added to `ludus_caldera_admin_cidrs`.
5. White Cell / exercise control approve Caldera steps against agents grouped by Blue range (`ex1-blue`, `ex2-blue`, …).

## Credentials

| Account | Username | Password | Scope |
|---|---|---|---|
| Debian | debian | debian | caldera |
| Caldera red | red | generated | UI `http://10.X.99.10:8888` over WireGuard |
| Caldera blue | blue | generated | UI `http://10.X.99.10:8888` over WireGuard |
| Caldera REST | `KEY` header | generated | `/api/v2/` |

Read the generated values with `sudo cat /etc/caldera/credentials.json` on `caldera`. They survive redeploys. The `debian` account can read them, so keep WireGuard access to this range with operators.

## Requirements

- Ludus v2.0+
- Template: `debian-12-x64-server-template`
- Source roles listed in `requirements.yml`
- Testing Mode off (or install hosts allowlisted) for first-time package downloads
- Blue-range egress TCP `8888` to `10.<ctrl_range_num>.99.10`
