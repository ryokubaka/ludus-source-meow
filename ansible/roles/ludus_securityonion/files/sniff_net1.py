#!/usr/bin/env python3
"""Build and compare the Proxmox sniff net1 spec.

A numeric ludus_so_sniff_tag becomes tag=N on the NIC. An empty value omits
the tag so the guest sees every VLAN on the range bridge. Missing values are
not this helper's job; the role default remains 10.
"""

from __future__ import annotations

import argparse
import json
import sys

BAD_MTUS = {"9000", "9216"}


def normalize_tag(value: object) -> str:
    """Return a VLAN id, or empty when the sniff NIC should stay untagged."""
    if value is None:
        return ""
    text = str(value).strip()
    if text == "":
        return ""
    if not text.isdigit():
        raise SystemExit(f"invalid sniff VLAN tag: {value!r}")
    vlan = int(text)
    if vlan < 1 or vlan > 4094:
        raise SystemExit(f"invalid sniff VLAN tag: {value!r}")
    return str(vlan)


def normalize_mtu(value: object) -> str:
    if value is None:
        return ""
    return str(value).strip()


def parse_net1(spec: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    for part in spec.split(","):
        item = part.strip()
        if not item or "=" not in item:
            continue
        key, raw = item.split("=", 1)
        fields[key.strip()] = raw.strip()
    tag = fields.get("tag", "")
    if tag:
        try:
            tag = normalize_tag(tag)
        except SystemExit:
            tag = tag
    return {
        "bridge": fields.get("bridge", ""),
        "tag": tag,
        "mtu": fields.get("mtu", ""),
    }


def build_spec(bridge: str, tag: object, mtu: object = "") -> str:
    bridge_name = str(bridge).strip()
    if not bridge_name:
        raise SystemExit("sniff net1 needs a bridge name")
    parts = ["virtio", f"bridge={bridge_name}"]
    vlan = normalize_tag(tag)
    if vlan:
        parts.append(f"tag={vlan}")
    parts.append("firewall=0")
    mtu_text = normalize_mtu(mtu)
    if mtu_text:
        parts.append(f"mtu={mtu_text}")
    return ",".join(parts)


def inspect_net1(existing: str, bridge: str, tag: object, mtu: object = "") -> dict[str, object]:
    desired_tag = normalize_tag(tag)
    desired_mtu = normalize_mtu(mtu)
    existing_spec = existing.strip()
    parsed = parse_net1(existing_spec) if existing_spec else {"bridge": "", "tag": "", "mtu": ""}
    present = bool(existing_spec)
    bridge_matches = present and parsed["bridge"] == str(bridge).strip()
    tag_matches = present and parsed["tag"] == desired_tag
    has_bad_mtu = present and parsed["mtu"] in BAD_MTUS
    return {
        "spec": build_spec(bridge, desired_tag, desired_mtu),
        "desired_tag": desired_tag,
        "existing_bridge": parsed["bridge"],
        "existing_tag": parsed["tag"],
        "existing_mtu": parsed["mtu"],
        "missing": not present,
        "bridge_matches": bridge_matches,
        "tag_matches": tag_matches,
        "unrelated": present and (not bridge_matches) and (not tag_matches),
        "needs_bridge_fix": present and (not bridge_matches) and tag_matches,
        "needs_tag_fix": present and bridge_matches and (not tag_matches),
        "has_bad_mtu": has_bad_mtu,
        "needs_spec_update": (
            present
            and bridge_matches
            and tag_matches
            and bool(desired_mtu)
            and parsed["mtu"] != desired_mtu
            and not has_bad_mtu
        ),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    spec_cmd = sub.add_parser("spec", help="print the Proxmox net1 spec")
    spec_cmd.add_argument("--bridge", required=True)
    spec_cmd.add_argument("--tag", default="")
    spec_cmd.add_argument("--mtu", default="")

    inspect_cmd = sub.add_parser("inspect", help="compare an existing net1 value")
    inspect_cmd.add_argument("--existing", default="")
    inspect_cmd.add_argument("--bridge", required=True)
    inspect_cmd.add_argument("--tag", default="")
    inspect_cmd.add_argument("--mtu", default="")

    args = parser.parse_args(argv)
    if args.command == "spec":
        print(build_spec(args.bridge, args.tag, args.mtu))
        return 0
    if args.command == "inspect":
        print(json.dumps(inspect_net1(args.existing, args.bridge, args.tag, args.mtu)))
        return 0
    raise SystemExit(f"unknown command: {args.command}")


if __name__ == "__main__":
    sys.exit(main())
