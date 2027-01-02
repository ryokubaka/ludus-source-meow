import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest

TOOL = os.path.join(os.path.dirname(__file__), "..", "files", "caldera-credentials.py")


def run(path, overrides=None):
    return subprocess.run([sys.executable, TOOL, path], input=json.dumps(overrides or {}), capture_output=True, text=True)


def read(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


class CredentialsTest(unittest.TestCase):
    def test_generated_once_and_private(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = os.path.join(tmp, "a"), os.path.join(tmp, "b")
            first = run(a)
            self.assertEqual(first.stdout.strip(), "changed")
            creds = read(a)
            self.assertEqual(stat.S_IMODE(os.stat(a).st_mode), 0o600)
            self.assertEqual(len(set(creds.values())), 6)
            self.assertTrue(all(v not in first.stdout for v in creds.values()))
            self.assertEqual(run(a, {"api_key_red": ""}).stdout.strip(), "unchanged")
            self.assertEqual(read(a), creds)
            run(b)
            self.assertNotEqual(read(b)["api_key_red"], creds["api_key_red"])
            run(a, {"red_password": "chosen-by-operator"})
            self.assertEqual(read(a), {**creds, "red_password": "chosen-by-operator"})

    def test_rejects_published_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertNotEqual(run(os.path.join(tmp, "a"), {"api_key_red": "LUX-CALDERA-RED-KEY-CHANGE-ME"}).returncode, 0)


if __name__ == "__main__":
    unittest.main()
