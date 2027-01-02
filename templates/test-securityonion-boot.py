"""Kickstart %post scripts for Security Onion 3.3 and 3.5 must be valid bash."""
from pathlib import Path
import re
import subprocess
import unittest


class BootTest(unittest.TestCase):
    def test_kickstart_post_scripts_parse(self):
        for version in ("3.3", "3.5"):
            with self.subTest(version=version):
                ks = (
                    Path(__file__).parent / f"securityonion-{version}" / "http" / "ks.cfg"
                ).read_text()
                blocks = re.findall(r"^%post (.*?)\n(.*?)^%end", ks, re.M | re.S)
                self.assertGreaterEqual(len(blocks), 1)
                for _flags, script in blocks:
                    subprocess.run(["bash", "-n"], input=script, text=True, check=True)


if __name__ == "__main__":
    unittest.main()
