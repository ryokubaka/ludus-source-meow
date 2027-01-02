#!/usr/bin/env python3
"""Move a cloned Security Onion install to its new Ludus range prefix.

Covers the same files as upstream so-ip-update, plus rendered configuration
and generated tools. Matches whole addresses in the old 10.<n>.0.0/16 only,
so 10.1.20.2 never rewrites 10.1.20.20. Does nothing unless the recorded
manager address and the current one differ only in the range number.

Usage: readdress_so.py <current ip> [--root DIR]
Prints "unchanged" or "moved <old> <new>".
"""
import argparse
import os
import re
import sys

PILLARS = (
    "/opt/so/saltstack/local/pillar/global/soc_global.sls",
    "/opt/so/saltstack/local/pillar/global.sls",
)
TREES = ("/opt/so/saltstack/local", "/opt/so/conf", "/etc")
FILES = ("/opt/so/install.txt",)
SKIP = ("/etc/pki", "/etc/ssl", "/etc/shadow", "/etc/gshadow")
MAX_BYTES = 4 * 1024 * 1024
LUDUS_IP = re.compile(r"^10\.(\d{1,3})\.(\d{1,3}\.\d{1,3})$")
MANAGER = re.compile(r"^\s*managerip:\s*['\"]?([0-9.]+)", re.M)


def recorded_ip(root):
    for rel in PILLARS:
        try:
            with open(root + rel, encoding="utf-8", errors="replace") as fh:
                found = MANAGER.search(fh.read())
        except OSError:
            continue
        if found:
            return found.group(1)
    return ""


def candidates(root):
    for rel in TREES:
        for base, dirs, names in os.walk(root + rel):
            dirs[:] = [d for d in dirs if not (os.path.join(base, d)[len(root):]).startswith(SKIP)]
            for name in names:
                path = os.path.join(base, name)
                if not path[len(root):].startswith(SKIP):
                    yield path
    for rel in FILES:
        yield root + rel
    sbin = root + "/usr/sbin"
    if os.path.isdir(sbin):
        for name in os.listdir(sbin):
            if name.startswith("so-"):
                yield os.path.join(sbin, name)


def rewrite(path, pattern, new):
    try:
        if os.path.islink(path) or not os.path.isfile(path) or os.path.getsize(path) > MAX_BYTES:
            return False
        with open(path, "rb") as fh:
            data = fh.read()
    except OSError:
        return False
    if b"\0" in data:
        return False
    changed = pattern.sub(new + rb"\1", data)
    if changed == data:
        return False
    # In place, so ownership, mode, and SELinux labels stay.
    with open(path, "r+b") as fh:
        fh.write(changed)
        fh.truncate()
    return True


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("current")
    parser.add_argument("--root", default="")
    args = parser.parse_args(argv)
    old = recorded_ip(args.root)
    was, now = LUDUS_IP.match(old), LUDUS_IP.match(args.current)
    if not was or not now or was.group(2) != now.group(2) or was.group(1) == now.group(1):
        print("unchanged")
        return 0
    pattern = re.compile(rb"(?<![0-9.])10\." + was.group(1).encode() + rb"\.(\d{1,3}\.\d{1,3})(?![0-9])")
    new = b"10." + now.group(1).encode() + b"."
    pillars = [args.root + rel for rel in PILLARS]
    # The pillar goes last, so an interrupted run is picked up again.
    for path in [p for p in candidates(args.root) if p not in pillars] + pillars:
        if rewrite(path, pattern, new):
            print("rewrote " + path[len(args.root):])
    print(f"moved {old} {args.current}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
