# Cyber Training Exercise Range (Lite)

Slim 3-VM Blue Team subset of [`training-range`](../training-range/) for fast cross-OS deploys, Windows + Linux red/blue testing, and smaller Ludus hosts (~8 GB RAM, 6 vCPUs).

There is **no** Caldera server and **no** Red VM in this range. Sandcat agents on `target01` (Debian 13) and `ws01` (Windows Server 2019) enroll to a shared [`training-control-zone`](../training-control-zone/) Caldera (`http://10.CTRL.99.10:8888`) under group `{{ range_id }}-blue` so Blue Team recon never discovers a Caldera server inside their network.

## Quick Start

```bash
ludus source add https://github.com/ryokubaka/ludus-source-meow --all
ludus templates build -n debian-13-x64-server-template,win2019-server-x64-template
ludus blueprint apply ryokubaka-ludus-source-meow/training-range-lite
# Replace CTRL in ludus_caldera_server_url with your training-control-zone range number
ludus range deploy
```

## VM Details

| VM Name | Template | IP | Role |
|---|---|---|---|
| `{{ range_id }}-target01` | debian-13-x64-server-template | 10.X.10.10 | Blue IT Linux Sandcat agent (`{{ range_id }}-blue`) + qemu-guest-agent + exercise wallpaper |
| `{{ range_id }}-analyst01` | debian-13-x64-server-template | 10.X.10.11 | Blue analyst host + exercise wallpaper |
| `{{ range_id }}-ws01` | win2019-server-x64-template | 10.X.10.12 | Blue IT Windows Sandcat agent (`{{ range_id }}-blue`) + qemu-guest-agent + exercise wallpaper |

**RAM required:** ~8 GB  
**vCPUs:** 6

## Requirements

- Ludus v2.0+
- Templates: `debian-13-x64-server-template`, `win2019-server-x64-template`
- Deployed [`training-control-zone`](../training-control-zone/) range for shared Caldera orchestration
- Source roles: `ryokubaka.ludus_caldera_agent`, `ryokubaka.ludus_exercise_wallpaper`
