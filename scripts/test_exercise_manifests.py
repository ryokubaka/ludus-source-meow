import copy
import importlib.util
import os
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("checker", os.path.join(HERE, "check-exercise-manifests.py"))
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class ManifestTest(unittest.TestCase):
    def setUp(self):
        d = os.path.join(checker.ROOT, "blueprints", "training-range")
        self.man, self.meta, self.cfg, self.reqs = (
            checker.load(os.path.join(d, f)) for f in ("exercise-manifest.yml", "blueprint.yml", "range-config.yml", "requirements.yml"))

    def errors(self, change):
        man = copy.deepcopy(self.man)
        change(man)
        return "\n".join(checker.check("training-range", man, self.meta, self.cfg, self.reqs))

    def test_clean(self):
        self.assertEqual(self.errors(lambda m: None), "")

    def test_catches_drift(self):
        cases = [
            (lambda m: m["red_infra"]["listener_ports"].update(default=8443), "outside the allowed range"),
            (lambda m: m["red_infra"]["listener_ports"].update(max=9000), "firewall rule"),
            (lambda m: m["vms"][0].update(cell="blue"), ".cell"),
            (lambda m: m["vms"].pop(), "VMs differ"),
            (lambda m: m["analyst_seats"].update(extra_ip_last_octet_start=20), "is taken"),
            (lambda m: m["hotclone"]["post_clone"].update(only_roles=[]), "agent role"),
            (lambda m: m["markers"][0]["checks"][0].update(file_path="C:\\other.txt"), "does not touch"),
            (lambda m: m.update(schema_version=2), "schema_version"),
        ]
        for change, text in cases:
            self.assertIn(text, self.errors(change))


if __name__ == "__main__":
    unittest.main()
