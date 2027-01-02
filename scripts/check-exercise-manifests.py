#!/usr/bin/env python3
"""Check every blueprints/*/exercise-manifest.yml against its range config and roles."""
import glob
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROLES = os.path.join(ROOT, "ansible", "roles")
SCHEMA_VERSION = 1
CELLS = {"blue", "red", "control"}
ZONES = {"red", "it", "soc", "ot", "inet", "control"}
CHECK_FIELDS = {
    "windows_file_exists": ("windows", "file_path"),
    "windows_scheduled_task_exists": ("windows", "task_name"),
    "windows_service_stopped": ("windows", "service_name"),
    "windows_local_user_exists": ("windows", "username"),
    "linux_file_exists": ("linux", "file_path"),
    "linux_service_stopped": ("linux", "service_name"),
    "linux_user_exists": ("linux", "username"),
    "modbus_register_changed": ("linux", "modbus_register"),
}
AGENT = "ryokubaka.ludus_caldera_agent"


def load(path):
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def role_names(vm):
    return [r["name"] if isinstance(r, dict) else r for r in vm.get("roles") or []]


def short(vm):
    return vm["vm_name"].replace("{{ range_id }}-", "")


def covers(spec, octet):
    if spec is None:
        return True
    lo, _, hi = str(spec).partition("-")
    return int(lo) <= octet <= int(hi or lo)


def role_text(role):
    text = ""
    for base, _, files in os.walk(os.path.join(ROLES, role)):
        for name in files:
            if name.endswith((".yml", ".j2", ".py")):
                with open(os.path.join(base, name), encoding="utf-8", errors="replace") as fh:
                    text += fh.read().replace("\\\\", "\\")
    return text


def abilities():
    found = {}
    for path in glob.glob(os.path.join(ROLES, "ludus_caldera_server", "files", "abilities", "*", "*.yml")):
        for ab in load(path):
            found[ab["id"]] = (ab, os.path.basename(os.path.dirname(path)))
    return found


def check(bp, man, meta, cfg, reqs):
    errs = []

    def need(ok, msg):
        if not ok:
            errs.append(f"{bp}: {msg}")
        return ok

    need(man.get("schema_version") == SCHEMA_VERSION, f"schema_version must be {SCHEMA_VERSION}")
    need(man.get("blueprint") == meta["id"], "blueprint does not match blueprint.yml id")
    need(str(man.get("blueprint_version")) == str(meta["version"]), "blueprint_version does not match blueprint.yml")
    kind = man.get("kind")
    need(kind in ("team_range", "control_zone"), "kind must be team_range or control_zone")

    vms = {short(v): v for v in cfg["ludus"]}
    listed = {v["name"]: v for v in man.get("vms", [])}
    need(len(listed) == len(man.get("vms", [])), "duplicate VM in manifest")
    need(set(listed) == set(vms), f"VMs differ from range config: {sorted(set(listed) ^ set(vms))}")
    res = man.get("resources", {})
    want = {"vms": len(vms), "ram_gb": sum(v["ram_gb"] for v in vms.values()), "cpus": sum(v["cpus"] for v in vms.values())}
    need(res == want, f"resources should be {want}")

    used = {r for v in vms.values() for r in role_names(v)}
    declared = {r["name"] for r in (reqs or {}).get("roles", [])}
    need(used <= declared, f"roles missing from requirements.yml: {sorted(used - declared)}")
    for r in used:
        if r.startswith("ryokubaka."):
            need(os.path.isdir(os.path.join(ROLES, r.split(".", 1)[1])), f"role {r} does not exist")
    for v in vms.values():
        for r in v.get("roles") or []:
            for dep in (r.get("depends_on") or []) if isinstance(r, dict) else []:
                target = vms.get(dep["vm_name"].replace("{{ range_id }}-", ""))
                need(target is not None and dep["role"] in role_names(target), f"{short(v)} depends on missing {dep}")
                need(dep["role"] != AGENT, f"{short(v)} depends on the agent role, which LUX may remove")

    rules = cfg.get("network", {}).get("rules", [])
    for name in sorted(set(listed) & set(vms)):
        m, v = listed[name], vms[name]
        groups = v.get("ansible_groups", [])
        for key in ("hostname", "vlan", "ip_last_octet"):
            need(m.get(key) == v.get(key), f"{name}.{key} should be {v.get(key)}")
        need(m.get("os") == ("windows" if "windows" in v else "linux"), f"{name}.os is wrong")
        need(m.get("cell") in CELLS and f"exercise_cell_{m.get('cell')}" in groups, f"{name}.cell does not match its group")
        need(m.get("zone") in ZONES and f"exercise_zone_{m.get('zone')}" in groups, f"{name}.zone does not match its group")
        need(bool(m.get("role")), f"{name}.role is missing")
        need(isinstance(m.get("targetable"), bool), f"{name}.targetable must be true or false")
        need(not (m.get("targetable") and m.get("cell") != "blue"), f"{name} is targetable but not blue")
        agent = AGENT in role_names(v)
        need(m.get("caldera_agent") == agent, f"{name}.caldera_agent should be {agent}")
        if agent:
            need(any(r.get("vlan_src") == v["vlan"] and r.get("vlan_dst") == "public" and str(r.get("ports")) == "8888"
                     and r.get("action") == "ACCEPT" and covers(r.get("ip_last_octet_src"), v["ip_last_octet"])
                     for r in rules), f"{name} has no egress rule to Caldera")
            cal = man.get("caldera", {})
            rv = v.get("role_vars", {})
            need(rv.get(cal.get("url_var")) == cal.get("url_placeholder"), f"{name} Caldera URL differs from the manifest")
            need(rv.get(cal.get("group_var")) == str(cal.get("group")).replace("{range_id}", "{{ range_id }}"),
                 f"{name} Caldera group differs from the manifest")

    def ref(name, where):
        need(name in vms, f"{where} names unknown VM {name}")
        return vms.get(name, {})

    cal = man.get("caldera")
    if need(isinstance(cal, dict), "caldera section is missing"):
        if kind == "control_zone":
            ref(cal.get("vm"), "caldera.vm")
            d = load(os.path.join(ROLES, "ludus_caldera_server", "defaults", "main.yml"))
            need(cal.get("port") == d["ludus_caldera_port"], "caldera.port differs from the role")
            need(cal.get("config_path") == d["ludus_caldera_dir"] + "/conf/local.yml", "caldera.config_path differs from the role")
            need(cal.get("credentials_path") == d["ludus_caldera_credentials_file"], "caldera.credentials_path differs from the role")
            need(cal.get("admin_sources") == d["ludus_caldera_admin_cidrs"], "caldera.admin_sources differs from the role")
            proxy = role_text("ludus_caldera_server")
            need(sorted(cal.get("agent_endpoints", [])) == sorted(re.findall(r"location = (\S+)", proxy)),
                 "caldera.agent_endpoints differs from the proxy")
            cmds = " ".join(cfg.get("router", {}).get("iptables_commands", []))
            need(cal.get("inbound_rule_comment", "\0") in cmds and f"-s {cal.get('inbound_source')} " in cmds,
                 "caldera inbound rule differs from router.iptables_commands")
        else:
            need(os.path.isdir(os.path.join(ROOT, "blueprints", str(cal.get("control_blueprint")))), "unknown control_blueprint")
            d = load(os.path.join(ROLES, "ludus_caldera_agent", "defaults", "main.yml"))
            a = cal.get("agent", {})
            need(a.get("linux") == {"service": d["ludus_caldera_linux_service"], "path": d["ludus_caldera_linux_binary"]},
                 "caldera.agent.linux differs from the role")
            need(a.get("windows") == {"scheduled_task": d["ludus_caldera_windows_task"], "path": d["ludus_caldera_windows_binary"]},
                 "caldera.agent.windows differs from the role")
            need(d["ludus_caldera_agent_placeholder"] in str(cal.get("url_placeholder")), "url_placeholder is not one the role defers")

    seats = man.get("analyst_seats")
    if kind == "team_range" and need(isinstance(seats, dict), "analyst_seats is missing"):
        t = ref(seats.get("template_vm"), "analyst_seats.template_vm")
        if t:
            need(seats.get("vlan") == t["vlan"], "analyst_seats.vlan differs from the template VM")
            need(seats.get("per_seat") == {"ram_gb": t["ram_gb"], "cpus": t["cpus"]}, "analyst_seats.per_seat is wrong")
            need(AGENT not in role_names(t), "analyst seat template must not carry an agent")
            need(1 <= seats["min"] <= seats["default"] <= seats["max"], "analyst_seats bounds are inconsistent")
            taken = {(v["vlan"], v["ip_last_octet"]) for v in vms.values()}
            for n in range(2, seats["max"] + 1):
                octet = seats["extra_ip_last_octet_start"] + n - 2
                nn = f"{n:02d}"
                need(octet < 254 and (t["vlan"], octet) not in taken, f"seat {n} address .{octet} is taken")
                need(seats["name_pattern"].replace("{nn}", nn) not in vms, f"seat {n} name is taken")
                need(len(seats["hostname_pattern"].replace("{nn}", nn)) <= 15, f"seat {n} hostname is too long")

    hc = man.get("hotclone")
    if kind == "team_range" and need(isinstance(hc, dict), "hotclone is missing"):
        post = hc.get("post_clone", {})
        only = post.get("only_roles", [])
        need(post.get("tags") == ["user-defined-roles"], "hotclone.post_clone.tags must be [user-defined-roles]")
        need(set(only) <= used, f"post-clone roles not in the range: {sorted(set(only) - used)}")
        need(AGENT not in used or AGENT in only, "post-clone roles must include the agent role")

    known = abilities()
    for mk in man.get("markers", []):
        key = mk.get("key")
        if not need(mk.get("ability_id") in known, f"marker {key} has no ability file"):
            continue
        ab, folder = known[mk["ability_id"]]
        need(ab["tactic"] == folder, f"marker {key} ability is in the wrong tactic folder")
        need(mk.get("name") == ab["name"] and mk.get("technique") == ab["technique"]["attack_id"], f"marker {key} differs from its ability")
        need({c["os"] for c in mk["checks"]} == set(ab["platforms"]), f"marker {key} checks do not cover its platforms")
        if "run_from" in mk:
            need(AGENT in role_names(ref(mk["run_from"], f"marker {key} run_from")), f"marker {key} runs from a VM without an agent")
        if kind == "team_range":
            need("requires" not in mk or mk["requires"] in man, f"marker {key} requires {mk.get('requires')}")
        for c in mk["checks"]:
            if not need(c.get("kind") in CHECK_FIELDS, f"marker {key} has unknown check {c.get('kind')}"):
                continue
            os_name, field = CHECK_FIELDS[c["kind"]]
            need(os_name == c["os"] and field in c, f"marker {key} check needs os {os_name} and {field}")
            cmds = " ".join(e["command"] for e in ab["platforms"].get(c["os"], {}).values())
            if c["kind"] == "modbus_register_changed":
                need(f",{c['modbus_register']},{mk.get('value')})" in cmds, f"marker {key} writes something else")
                # LUX resolves this name to the team's simulator from any VM. The alias exists only beside an agent.
                need(c.get("modbus_host") == man.get("process_sim", {}).get("vm", "sim"),
                     f"marker {key} check must name the simulator VM")
            else:
                need(str(c.get(field)) in cmds, f"marker {key} ability does not touch {c.get(field)}")

    sim = man.get("process_sim")
    if sim:
        ref(sim.get("vm"), "process_sim.vm")
        src = role_text("ludus_process_sim")
        initial = re.search(r"INITIAL = \[(.*?)\]", src)
        need(initial and [int(x) for x in initial.group(1).split(",")] == [r["initial"] for r in sim["registers"]],
             "process_sim initial values differ from the simulator")
        for r in sim["registers"]:
            need(f'{r["address"]}: "{r["name"]}"' in src, f"process_sim register {r['address']} differs")
        need(os.path.dirname(sim["write_log"]) in src and os.path.basename(sim["write_log"]) in src, "process_sim.write_log differs")
        need(sim.get("alias") in role_text("ludus_caldera_agent"), "process_sim.alias differs from the agent role")
    if "plc" in man:
        ref(man["plc"].get("vm"), "plc.vm")
    mon = man.get("monitoring")
    if mon:
        so = ref(mon.get("sensor_vm"), "monitoring.sensor_vm")
        need(mon.get("sniffed_vlans") == [so.get("role_vars", {}).get("ludus_so_sniff_tag")], "monitoring.sniffed_vlans differs")
        rest = sorted({v["vlan"] for v in vms.values()} - set(mon.get("sniffed_vlans", [])))
        need(mon.get("unsniffed_vlans") == rest, f"monitoring.unsniffed_vlans should be {rest}")
    fi = man.get("fake_internet")
    if fi:
        ref(fi.get("vm"), "fake_internet.vm")
        src = role_text("ludus_fake_internet")
        need(fi["state_dir"] in src and fi["custom_dir"] in src, "fake_internet paths differ from the role")
    emu = man.get("user_emulation")
    if emu:
        src = role_text("ludus_ghosts_client")
        need(emu["dir"] in src and emu["scheduled_task"] in src, "user_emulation differs from the role")
    red = man.get("red_infra")
    if red:
        rvm, tvm = ref(red.get("redirector_vm"), "red_infra"), ref(red.get("teamserver_vm"), "red_infra")
        p = red["listener_ports"]
        rule = next((r for r in rules if r.get("name") == red.get("listener_rule")), {})
        need(str(rule.get("ports")) == f"{p['min']}:{p['max']}" and rule.get("action") == "ACCEPT"
             and rule.get("vlan_src") == rvm.get("vlan") and rule.get("vlan_dst") == tvm.get("vlan"),
             "red_infra.listener_ports differs from the firewall rule")
        need(p["min"] <= p["default"] <= p["max"], "red_infra default listener port is outside the allowed range")
        src = role_text("ludus_redirector") + role_text("ludus_reflectra_loader") + role_text("ludus_adaptix_c2_fix")
        for key in ("teamserver_profile", "redirector_apply", "redirector_artifacts", "build_wrapper", "build_artifacts"):
            need(red[key] in src, f"red_infra.{key} differs from the roles")
        need(os.path.dirname(red["redirector_state"]) in src, "red_infra.redirector_state differs from the role")
    return errs


def main():
    errs = []
    for meta_path in sorted(glob.glob(os.path.join(ROOT, "blueprints", "*", "blueprint.yml"))):
        d = os.path.dirname(meta_path)
        meta = load(meta_path)
        path = os.path.join(d, "exercise-manifest.yml")
        if not os.path.exists(path):
            if "exercise" in meta.get("tags", []):
                errs.append(f"{meta['id']}: exercise-manifest.yml is missing")
            continue
        req = os.path.join(d, "requirements.yml")
        try:
            errs += check(meta["id"], load(path), meta, load(os.path.join(d, meta["config"])),
                          load(req) if os.path.exists(req) else {})
        except (KeyError, TypeError, AttributeError, ValueError) as exc:
            errs.append(f"{meta['id']}: malformed manifest ({exc!r})")
    for e in errs:
        print(e, file=sys.stderr)
    if not errs:
        print("exercise manifests OK")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
