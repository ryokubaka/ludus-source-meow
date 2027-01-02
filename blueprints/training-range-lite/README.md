# Cyber Training Exercise Range (Lite)

Slim 3-VM Blue Team subset of [`training-range`](../training-range/) for fast cross-OS deploys, Windows + Linux red/blue testing, and smaller Ludus hosts (~8 GB RAM, 6 vCPUs).

There is **no** Caldera server and **no** Red VM in this range. Sandcat agents on `target01` (Debian 13) and `ws01` (Windows Server 2019) enroll to a shared [`training-control-zone`](../training-control-zone/) Caldera (`http://10.CTRL.99.10:8888`) under group `{{ range_id }}-blue` so Blue Team recon never discovers a Caldera server inside their network.

## Quick Start

```bash
ludus source add https://github.com/ryokubaka/ludus-source-meow --all
ludus templates build -n debian-13-x64-server-template,win2019-server-x64-template
ludus blueprint apply ryokubaka-ludus-source-meow/training-range-lite
# Replace CTRL in ludus_caldera_server_url with your training-control-zone range number
# (left as is, agents are installed and wait stopped)
ludus range deploy
```

## VM Details

| VM Name | Template | IP | Role |
|---|---|---|---|
| `{{ range_id }}-target01` | debian-13-x64-server-template | 10.X.10.10 | Blue IT Linux Sandcat agent (`{{ range_id }}-blue`) + qemu-guest-agent + exercise wallpaper |
| `{{ range_id }}-analyst01` | debian-13-x64-server-template | 10.X.10.11 | Blue analyst host + investigation tools + exercise wallpaper |
| `{{ range_id }}-ws01` | win2019-server-x64-template | 10.X.10.12 | Blue IT Windows Sandcat agent (`{{ range_id }}-blue`) + qemu-guest-agent + exercise wallpaper |

**RAM required:** ~8 GB  
**vCPUs:** 6

## Analyst seats

The range ships one analyst seat. For up to six, copy the `analyst01` entry in the range config before deploying. Seat `n` (2 to 6) is `{{ range_id }}-analyst0n` with hostname `analyst0n` and `ip_last_octet` 28 + n (`.30` to `.34`). Each seat adds 2 GB RAM and 2 vCPUs. LUX reads the same rule from `analyst_seats` in `exercise-manifest.yml`.

## Hot Clone

Build the source range from the stock blueprint and leave `10.CTRL.99.10` in place. Agents are installed and stay stopped. After cloning, set the Control Zone address in the clone's range config and run the roles listed under `hotclone.post_clone` in `exercise-manifest.yml` before turning on testing mode:

```bash
ludus range deploy -r <clone> --tags user-defined-roles --only-roles <comma-separated roles>
```

## Requirements

- Ludus v2.0+
- Templates: `debian-13-x64-server-template`, `win2019-server-x64-template`
- A [`training-control-zone`](../training-control-zone/) range for shared Caldera orchestration
- Source roles listed in `requirements.yml`
