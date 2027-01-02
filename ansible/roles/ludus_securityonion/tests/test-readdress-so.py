#!/usr/bin/env python3
"""A cloned Security Onion moves to the new range prefix; anything else is left alone."""
import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "files"))
import readdress_so  # noqa: E402

PILLAR = readdress_so.PILLARS[0]


class ReaddressTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.put(PILLAR, "global:\n  managerip: '10.1.20.20'\n  url_base: '10.1.20.20'\n")
        self.put("/opt/so/saltstack/local/pillar/firewall/soc_firewall.sls", "- 10.1.0.0/16\n- 10.0.0.0/8\n")
        self.put("/opt/so/conf/soc/sensoroni.json", '{"u":"https://10.1.20.20:5601","v":"110.1.2.3 1.10.1.2.3 10.11.2.3"}')
        self.put("/etc/hosts", "10.1.20.20 manager\n")
        self.put("/usr/sbin/so-elastic-fleet-urls-update", 'NEW_LIST=("https://10.1.20.20:8220")\n')

    def put(self, rel, text):
        path = self.root + rel
        os.makedirs(os.path.dirname(path), exist_ok=True)
        Path(path).write_text(text)

    def get(self, rel):
        return Path(self.root + rel).read_text()

    def run_tool(self, ip):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            readdress_so.main([ip, "--root", self.root])
        return out.getvalue().strip().splitlines()[-1]

    def test_moves_clone(self):
        self.assertEqual(self.run_tool("10.7.20.20"), "moved 10.1.20.20 10.7.20.20")
        self.assertIn("managerip: '10.7.20.20'", self.get(PILLAR))
        self.assertEqual(self.get("/opt/so/saltstack/local/pillar/firewall/soc_firewall.sls"), "- 10.7.0.0/16\n- 10.0.0.0/8\n")
        self.assertEqual(self.get("/opt/so/conf/soc/sensoroni.json"), '{"u":"https://10.7.20.20:5601","v":"110.1.2.3 1.10.1.2.3 10.11.2.3"}')
        self.assertEqual(self.get("/etc/hosts"), "10.7.20.20 manager\n")
        self.assertIn("10.7.20.20:8220", self.get("/usr/sbin/so-elastic-fleet-urls-update"))
        self.assertEqual(self.run_tool("10.7.20.20"), "unchanged")

    def test_leaves_other_addresses(self):
        for ip in ("10.1.20.20", "10.7.30.20", "192.168.1.5", "so"):
            self.assertEqual(self.run_tool(ip), "unchanged")
        self.assertIn("10.1.20.20", self.get(PILLAR))


if __name__ == "__main__":
    unittest.main()
