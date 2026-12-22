#!/usr/bin/env python3
"""Blank ludus_so_sniff_tag leaves net1 untagged; a number still pins one VLAN."""

from __future__ import annotations

import json
import stat
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "files" / "sniff_net1.py"
sys.path.insert(0, str(SCRIPT.parent))

from sniff_net1 import build_spec, inspect_net1, normalize_tag  # noqa: E402


def fail(msg: str) -> int:
    print(f"FAIL: {msg}", file=sys.stderr)
    return 1


def run_helper(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run([str(SCRIPT), *args], capture_output=True, text=True)


def test_shebang() -> int:
    raw = SCRIPT.read_bytes()
    if b"\r" in raw:
        return fail("sniff_net1.py contains CR; the kernel would execute python3\\r")
    if not raw.startswith(b"#!/usr/bin/env python3\n"):
        return fail(f"shebang is {raw.splitlines()[0]!r}")
    mode = SCRIPT.stat().st_mode
    if not (mode & stat.S_IEXEC):
        return fail("sniff_net1.py is not executable")
    proc = run_helper(["spec", "--bridge", "r4", "--tag", "10"])
    if proc.returncode != 0:
        return fail(proc.stderr or "shebang failed")
    print("PASS: shebang executes python3")
    return 0


def test_blank_tag_omits_vlan() -> int:
    for blank in ("", "  ", None):
        if normalize_tag(blank) != "":
            return fail(f"blank {blank!r} did not normalize to untagged")
        spec = build_spec("r4", blank)
        if spec != "virtio,bridge=r4,firewall=0":
            return fail(f"blank tag spec is {spec!r}")
        if "tag=" in spec:
            return fail("untagged spec still has tag=")
    tagged = build_spec("vmbr1001", 10, "1500")
    if tagged != "virtio,bridge=vmbr1001,tag=10,firewall=0,mtu=1500":
        return fail(f"tagged spec is {tagged!r}")
    print("PASS: blank tag omits VLAN; default-style tag 10 stays tagged")
    return 0


def test_inspect_rewrites_tag_on_same_bridge() -> int:
    tagged = "virtio=AA:BB:CC:DD:EE:F0,bridge=r4,tag=10,firewall=0"
    untagged = "virtio=AA:BB:CC:DD:EE:F0,bridge=r4,firewall=0"

    want_all = inspect_net1(tagged, "r4", "")
    if not want_all["needs_tag_fix"] or want_all["unrelated"] or want_all["needs_bridge_fix"]:
        return fail(f"tagged net1 with blank desired tag: {want_all}")
    if want_all["spec"] != "virtio,bridge=r4,firewall=0":
        return fail(f"untagged rewrite spec is {want_all['spec']!r}")

    already_all = inspect_net1(untagged, "r4", "  ")
    if already_all["needs_tag_fix"] or not already_all["tag_matches"]:
        return fail(f"already untagged net1: {already_all}")

    want_vlan = inspect_net1(untagged, "r4", "10")
    if not want_vlan["needs_tag_fix"]:
        return fail(f"untagged net1 with desired tag 10: {want_vlan}")

    wrong_bridge = inspect_net1(tagged, "r9", "10")
    if not wrong_bridge["needs_bridge_fix"] or wrong_bridge["unrelated"]:
        return fail(f"same tag on the wrong bridge: {wrong_bridge}")

    unrelated = inspect_net1(tagged, "r9", "")
    if not unrelated["unrelated"]:
        return fail(f"tagged net1 on another bridge with blank tag: {unrelated}")

    # tag=1 must not match an existing tag=10 NIC
    one_vs_ten = inspect_net1(tagged, "r4", "1")
    if one_vs_ten["tag_matches"] or not one_vs_ten["needs_tag_fix"]:
        return fail(f"tag=1 matched tag=10: {one_vs_ten}")

    print("PASS: inspect rewrites VLAN drift and keeps exact tag matching")
    return 0


def test_cli_inspect_json() -> int:
    proc = run_helper(
        [
            "inspect",
            "--existing",
            "virtio=AA:BB:CC:DD:EE:F0,bridge=r4,tag=10,firewall=0",
            "--bridge",
            "r4",
            "--tag",
            "",
        ]
    )
    if proc.returncode != 0:
        return fail(proc.stderr or "inspect CLI failed")
    data = json.loads(proc.stdout)
    if not data.get("needs_tag_fix"):
        return fail(f"CLI inspect did not request a tag rewrite: {data}")
    bad = run_helper(["spec", "--bridge", "r4", "--tag", "9999"])
    if bad.returncode == 0:
        return fail("invalid VLAN 9999 was accepted")
    print("PASS: CLI inspect JSON and VLAN validation")
    return 0


def main() -> int:
    tests = (
        test_shebang,
        test_blank_tag_omits_vlan,
        test_inspect_rewrites_tag_on_same_bridge,
        test_cli_inspect_json,
    )
    failed = 0
    for test in tests:
        failed += test()
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
