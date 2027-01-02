"""Offline regression checks for both Security Onion BIOS installs."""
from pathlib import Path
import re
import subprocess
import unittest


class BootTest(unittest.TestCase):
    def test_install_media(self):
        for version in ("3.3", "3.5"):
            with self.subTest(version=version):
                folder = Path(__file__).parent / f"securityonion-{version}"
                hcl = (folder / f"{folder.name}.pkr.hcl").read_text()
                commands = re.search(r"boot_command\s*=\s*\[(.*?)\]", hcl, re.S)[1]
                keys = "".join(re.findall(r'"([^"]*)"', commands))
                # Starting from the default menu entry inherits its interactive inst.ks.
                self.assertTrue(keys.startswith("<esc>"))
                self.assertNotIn("<tab>", keys)
                self.assertIn(f"inst.stage2=hd:LABEL=Security-Onion-{version}.0 ", keys)
                self.assertEqual(keys.count("inst.ks="), 1)
                label = re.search(r'cd_label\s*=\s*"([^"]+)"', hcl)[1]
                source = re.search(r'cd_files\s*=\s*\[\s*"([^"]+)"', hcl)[1]
                self.assertIn(f"inst.ks=hd:LABEL={label}:/{Path(source).name}", keys)
                self.assertTrue(keys.endswith("<enter>"))
                raw = (folder / source).read_bytes()
                self.assertNotIn(b"\r", raw)
                ks = raw.decode()
                self.assertIn(f'"{version}.0"', ks)
                self.assertIn("ignoredisk --only-use=sda", ks)
                self.assertIn("\nqemu-guest-agent\n", ks)
                self.assertRegex(hcl, r'communicator\s*=\s*"ssh"')
                self.assertNotIn(".bash_profile", ks)
                blocks = re.findall(r"^%post (.*?)\n(.*?)^%end", ks, re.M | re.S)
                self.assertEqual(len(blocks), 2)
                for flags, script in blocks:
                    self.assertIn("--erroronfail", flags)
                    subprocess.run(["bash", "-n"], input=script, text=True, check=True)


if __name__ == "__main__":
    unittest.main()
