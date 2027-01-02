import os
import struct
import sys
import unittest
import uuid

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "files"))
import cert_audit as ca  # noqa: E402


def sid(text):
    parts = [int(p) for p in text.split("-")[2:]]
    return bytes([1, len(parts) - 1]) + parts[0].to_bytes(6, "big") + b"".join(struct.pack("<I", p) for p in parts[1:])


def ace(who, mask, obj=None):
    if obj:
        body = struct.pack("<II", mask, 1) + uuid.UUID(obj).bytes_le + sid(who)
        return struct.pack("<BBH", 5, 0, 4 + len(body)) + body
    body = struct.pack("<I", mask) + sid(who)
    return struct.pack("<BBH", 0, 0, 4 + len(body)) + body


def template(*aces, **kw):
    acl = b"".join(aces)
    sd = struct.pack("<BBHIIII", 1, 0, 0x8004, 0, 0, 0, 20) + struct.pack("<BBHHH", 4, 0, 8 + len(acl), len(aces), 0) + acl
    t = {"name": "t", "name_flag": 1, "enroll_flag": 0, "signatures": 0, "ekus": ["1.3.6.1.5.5.7.3.2"], "sd": sd}
    t.update(kw)
    return t


USERS = "S-1-5-21-1-2-3-513"
ADMINS = "S-1-5-21-1-2-3-512"


class CertAuditTest(unittest.TestCase):
    def test_esc1(self):
        self.assertEqual(ca.findings(template(ace(USERS, 0x100, ca.ENROLL))), ["ESC1"])
        self.assertEqual(ca.findings(template(ace("S-1-5-11", 0x100))), ["ESC1"])

    def test_safe(self):
        self.assertEqual(ca.findings(template(ace(ADMINS, ca.FULL))), [])
        self.assertEqual(ca.findings(template(ace(USERS, 0x20094))), [])
        self.assertEqual(ca.findings(template(ace(USERS, 0x100, ca.ENROLL), enroll_flag=2)), [])
        self.assertEqual(ca.findings(template(ace(USERS, 0x100, ca.ENROLL), ekus=["1.3.6.1.5.5.7.3.1"])), [])
        self.assertEqual(ca.findings(template(ace(USERS, 0x100, ca.ENROLL), name_flag=0)), [])

    def test_esc4(self):
        self.assertEqual(ca.findings(template(ace(USERS, ca.FULL), name_flag=0)), ["ESC4"])
        self.assertEqual(ca.findings(template(ace(USERS, 0x40000))), ["ESC4"])


if __name__ == "__main__":
    unittest.main()
