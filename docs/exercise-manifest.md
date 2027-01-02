# Exercise manifest

Every blueprint tagged `exercise` has an `exercise-manifest.yml` beside `range-config.yml`. It states what LUX needs to know about the range, so names, ports, and paths are not copied by hand. Ludus ignores the file. Read it from the source repository at `blueprints/<id>/exercise-manifest.yml`.

`python3 scripts/check-exercise-manifests.py` compares each manifest with its range config and the roles. CI runs it.

## Versioning

`schema_version` is an integer, currently `1`. New optional fields keep the number, so consumers ignore fields they do not know. Removing or changing the meaning of a field raises it, and consumers refuse a number they do not support. `blueprint_version` always equals `version` in `blueprint.yml`.

## Top level

| Field | Required | Meaning |
|---|---|---|
| `schema_version` | yes | Schema version |
| `blueprint` | yes | Blueprint id |
| `blueprint_version` | yes | Blueprint version this manifest describes |
| `kind` | yes | `team_range` or `control_zone` |
| `resources` | yes | `vms`, `ram_gb`, `cpus` for the stock config, without the router |
| `domain` | no | Active Directory domain |
| `vms` | yes | One entry per VM |
| `caldera` | yes | Caldera wiring. Shape depends on `kind` |
| `markers` | yes | Benign marker abilities usable here |
| `analyst_seats` | team | How to add analyst seats |
| `hotclone` | team | Hot Clone support and the post-clone step |
| `monitoring`, `process_sim`, `plc`, `fake_internet`, `user_emulation`, `red_infra` | no | Present only when the range has that component |

## `vms[]`

| Field | Meaning |
|---|---|
| `name` | VM name without the `<range_id>-` prefix |
| `hostname`, `vlan`, `ip_last_octet` | As in the range config. The address is `10.<range number>.<vlan>.<ip_last_octet>` |
| `os` | `windows` or `linux` |
| `cell` | `blue`, `red`, or `control`. Matches `exercise_cell_*` |
| `zone` | `it`, `soc`, `ot`, `inet`, `red`, or `control`. Matches `exercise_zone_*` |
| `role` | Role tag, such as `dc`, `workstation`, `analyst`, `hmi`, `target` |
| `accepts_roles` | Optional. Other scenario target roles this VM can stand in for |
| `targetable` | Whether effects may target it |
| `caldera_agent` | Whether it carries an agent |
| `capabilities` | Optional. `sysmon`, `audit_logs`, `elastic_agent`, `velociraptor_client`, `user_emulation`, `adcs` |
| `services[]` | Optional. `name`, `protocol`, `port` |

## `caldera`

Team range: `control_blueprint`, `agent_role`, `url_var`, `url_placeholder`, `group_var`, `group` (`{range_id}` is replaced, then lowercased when `group_lowercase`), and `agent.linux` (`service`, `path`) and `agent.windows` (`scheduled_task`, `path`).

Control zone: `vm`, `port`, `config_path`, `api_key_field`, `credentials_path`, `service`, `admin_sources`, `agent_endpoints`, `inbound_rule_comment`, `inbound_source`.

## `markers[]`

`key`, `ability_id`, `name`, `technique`, and `checks[]`. Each check uses the field names of a LUX scenario check (`os`, `kind`, `file_path`, `task_name`, `service_name`, `modbus_*`, `expected_baseline_value`) and runs on the same VM as the agent. `requires` names a top-level section the range must have. `value` is the value written. `run_from` names the VM whose agent runs the ability (LUX `caldera.host`). A Modbus check names the simulator VM, which LUX resolves to that team's address.

## `analyst_seats`

Seat 1 is `template_vm`. For seat `n` from 2 to `max`, copy that VM's range config entry and set `vm_name` to `<range_id>-` + `name_pattern`, `hostname` to `hostname_pattern`, and `ip_last_octet` to `extra_ip_last_octet_start + n - 2`. `{nn}` is `n` padded to two digits. `per_seat` is the cost of one seat. `scale_before_deploy` means seats are chosen before the range, or its Hot Clone source, is built.

## `hotclone`

`supported`, `source_build.caldera_url` (`keep_placeholder`: build the source with the placeholder untouched), and `post_clone`: `tags` and `only_roles` for a Ludus deploy of the clone, `requires_internet`, and `before_testing_mode`.

## Components

- `monitoring`: `sensor_vm`, `sniffed_vlans`, `unsniffed_vlans`.
- `process_sim`: `vm`, `port`, `unit_id`, `alias`, `service`, `write_log`, `registers[]` (`address`, `name`, `initial`, `writable`).
- `plc`: `vm`, `port`, `mode`, `registers[]`.
- `fake_internet`: `vm`, `service`, `state_dir`, `custom_dir`.
- `user_emulation`: `dir`, `scheduled_task`.
- `red_infra`: `redirector_vm`, `teamserver_vm`, `teamserver_port`, `teamserver_profile`, `listener_ports` (`min`, `max`, `default`), `listener_rule`, and the paths of the redirector and build helpers.
