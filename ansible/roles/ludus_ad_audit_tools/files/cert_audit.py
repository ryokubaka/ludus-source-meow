#!/usr/bin/env python3
"""Read-only audit of published AD CS certificate templates.

Reports templates that broad groups can enroll in or change:
  ESC1  the requester chooses the subject and the certificate allows logon
  ESC4  a broad group can change the template
"""
import argparse
import getpass
import json
import struct
import sys
import urllib.error
import urllib.request
import uuid

AUTH_EKUS = {"1.3.6.1.5.5.7.3.2", "1.3.6.1.4.1.311.20.2.2", "1.3.6.1.5.2.3.4", "2.5.29.37.0"}
ENROLL = "0e10c968-78fb-11d2-90d4-00c04f79dc55"
ANY = "00000000-0000-0000-0000-000000000000"
FULL = 0xF01FF
GENERIC_ALL = 0x10000000
CONTROL = 0x100
WRITE = 0x40000000 | 0x40000 | 0x80000 | 0x20  # generic write, write DACL, write owner, write property


def sid_text(raw):
    count = raw[1]
    authority = int.from_bytes(raw[2:8], "big")
    subs = struct.unpack_from(f"<{count}I", raw, 8)
    return "-".join(["S", str(raw[0]), str(authority)] + [str(s) for s in subs])


def broad(sid):
    return sid in ("S-1-1-0", "S-1-5-11") or (sid.startswith("S-1-5-21-") and sid.rsplit("-", 1)[1] in ("513", "515"))


def allow_aces(sd):
    """Yield (sid, mask, object type) for allow ACEs in a security descriptor."""
    offset = struct.unpack_from("<I", sd, 16)[0]
    if not offset:
        return
    count = struct.unpack_from("<H", sd, offset + 4)[0]
    pos = offset + 8
    for _ in range(count):
        kind, _flags, size, mask = struct.unpack_from("<BBHI", sd, pos)
        if kind == 0:
            yield sid_text(sd[pos + 8:pos + size]), mask, ANY
        elif kind == 5:
            present = struct.unpack_from("<I", sd, pos + 8)[0]
            cur, obj = pos + 12, ANY
            if present & 1:
                obj = str(uuid.UUID(bytes_le=bytes(sd[cur:cur + 16])))
                cur += 16
            if present & 2:
                cur += 16
            yield sid_text(sd[cur:pos + size]), mask, obj
        pos += size


def findings(template):
    found = set()
    enrollable = False
    for sid, mask, obj in allow_aces(template["sd"]):
        if not broad(sid):
            continue
        full = bool(mask & GENERIC_ALL) or mask & FULL == FULL
        if full or (mask & CONTROL and obj in (ENROLL, ANY)):
            enrollable = True
        if full or mask & WRITE:
            found.add("ESC4")
    ekus = set(template["ekus"])
    if (enrollable and template["name_flag"] & 1 and not template["enroll_flag"] & 2
            and template["signatures"] == 0 and (not ekus or ekus & AUTH_EKUS)):
        found.add("ESC1")
    return sorted(found)


def number(attrs, key):
    raw = attrs.get(key) or [b"0"]
    return int(raw[0]) & 0xFFFFFFFF


def collect(dc, domain, user, password):
    import ldap3
    from ldap3.protocol.microsoft import security_descriptor_control

    conn = ldap3.Connection(ldap3.Server(dc, connect_timeout=10), user=f"{user}@{domain}", password=password,
                            authentication=ldap3.SIMPLE, auto_bind=True, read_only=True, receive_timeout=30)
    base = "CN=Public Key Services,CN=Services," + conn.server.info.other["configurationNamingContext"][0]

    def search(dn, flt, attrs, controls=None):
        conn.search(dn, flt, attributes=attrs, controls=controls)
        return [e["raw_attributes"] for e in conn.response if e["type"] == "searchResEntry"]

    published = {}
    for ca in search("CN=Enrollment Services," + base, "(objectClass=pKIEnrollmentService)",
                     ["dNSHostName", "certificateTemplates"]):
        host = ca["dNSHostName"][0].decode()
        for name in ca.get("certificateTemplates", []):
            published.setdefault(name.decode().lower(), host)
    templates = []
    for t in search("CN=Certificate Templates," + base, "(objectClass=pKICertificateTemplate)",
                    ["cn", "msPKI-Certificate-Name-Flag", "msPKI-Enrollment-Flag", "msPKI-RA-Signature",
                     "pKIExtendedKeyUsage", "nTSecurityDescriptor"], security_descriptor_control(sdflags=0x04)):
        name = t["cn"][0].decode()
        if name.lower() not in published:
            continue
        templates.append({
            "name": name,
            "name_flag": number(t, "msPKI-Certificate-Name-Flag"),
            "enroll_flag": number(t, "msPKI-Enrollment-Flag"),
            "signatures": number(t, "msPKI-RA-Signature"),
            "ekus": [e.decode() for e in t.get("pKIExtendedKeyUsage", [])],
            "sd": (t.get("nTSecurityDescriptor") or [b"\0" * 20])[0],
        })
    conn.unbind()
    return templates, sorted(set(published.values()))


def web_enrollment(host):
    try:
        urllib.request.urlopen(f"http://{host}/certsrv/", timeout=5)
        return True
    except urllib.error.HTTPError as err:
        return err.code == 401
    except OSError:
        return False


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", default="/opt/ad-audit/config.json")
    parser.add_argument("-u", "--user")
    args = parser.parse_args()
    with open(args.config, encoding="utf-8") as fh:
        cfg = json.load(fh)
    user = args.user or cfg.get("user") or input("Domain user: ")
    password = cfg.get("password") if not args.user else ""
    password = password or getpass.getpass(f"Password for {user}: ")
    templates, hosts = collect(cfg["dc"], cfg["domain"], user, password)
    print(f"{len(templates)} published certificate templates in {cfg['domain']}")
    total = 0
    for t in sorted(templates, key=lambda x: x["name"]):
        found = findings(t)
        if found:
            total += 1
            print(f"  {t['name']}: {', '.join(found)}")
    if not total:
        print("  no ESC1 or ESC4 templates found")
    for host in hosts:
        if web_enrollment(host):
            print(f"  http://{host}/certsrv/ accepts web enrollment over plain HTTP (ESC8)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
