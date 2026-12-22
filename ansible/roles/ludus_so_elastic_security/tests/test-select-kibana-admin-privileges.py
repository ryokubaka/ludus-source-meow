#!/usr/bin/env python3
"""SOC admin grant accepts SO 2.4 Security privileges and still wants 9.4 Alerts/Rules."""

from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "files" / "select-kibana-admin-privileges.sh"


def fail(msg: str) -> int:
    print(f"FAIL: {msg}", file=sys.stderr)
    return 1


def catalog(names: list[str]) -> str:
    return json.dumps({"kibana-.kibana": {name: {} for name in names}})


def run_selector(payload: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(SCRIPT)],
        input=payload,
        capture_output=True,
        text=True,
        check=False,
    )


def selected(proc: subprocess.CompletedProcess[str]) -> list[str]:
    return json.loads(proc.stdout)


# Names taken from the issue #10 SO 2.4 privilege dump, plus the Security
# feature Elastic 9.0 advertises as feature_siemV3.
SO24_PRIVILEGES = [
    "all",
    "feature_discover.all",
    "feature_siemV3.all",
    "feature_siemV3.read",
    "feature_securitySolutionAssistant.all",
    "feature_securitySolutionAssistant.minimal_all",
    "feature_securitySolutionAssistant.minimal_read",
    "feature_securitySolutionAssistant.read",
    "feature_securitySolutionAttackDiscovery.all",
    "feature_securitySolutionAttackDiscovery.minimal_all",
    "feature_securitySolutionAttackDiscovery.minimal_read",
    "feature_securitySolutionAttackDiscovery.read",
    "feature_securitySolutionCases.all",
    "feature_securitySolutionCases.minimal_all",
    "feature_securitySolutionCases.minimal_read",
    "feature_securitySolutionCases.read",
    "feature_securitySolutionCasesV2.all",
    "feature_securitySolutionCasesV2.minimal_all",
    "feature_securitySolutionCasesV2.minimal_read",
    "feature_securitySolutionCasesV2.read",
    "feature_securitySolutionCasesV3.all",
    "feature_securitySolutionCasesV3.minimal_all",
    "feature_securitySolutionCasesV3.minimal_read",
    "feature_securitySolutionCasesV3.read",
    "feature_securitySolutionNotes.all",
    "feature_securitySolutionNotes.minimal_all",
    "feature_securitySolutionNotes.minimal_read",
    "feature_securitySolutionNotes.read",
    "feature_securitySolutionSiemMigrations.all",
    "feature_securitySolutionSiemMigrations.minimal_all",
    "feature_securitySolutionSiemMigrations.minimal_read",
    "feature_securitySolutionSiemMigrations.read",
    "feature_securitySolutionTimeline.all",
    "feature_securitySolutionTimeline.minimal_all",
    "feature_securitySolutionTimeline.minimal_read",
    "feature_securitySolutionTimeline.read",
    "reserved_security.all",
]

SO33_PRIVILEGES = SO24_PRIVILEGES + [
    "feature_siemV5.all",
    "feature_securitySolutionAlertsV1.all",
    "feature_securitySolutionAlertsV1.read",
    "feature_securitySolutionRulesV4.all",
    "feature_securitySolutionRulesV4.read",
]


def test_shebang() -> int:
    raw = SCRIPT.read_bytes()
    if b"\r" in raw:
        return fail("script contains CR")
    if not raw.startswith(b"#!/bin/bash\n"):
        return fail(f"shebang {raw.splitlines()[0]!r}")
    print("PASS: privilege selector shebang")
    return 0


def test_so24_catalog_grants_security_feature() -> int:
    proc = run_selector(catalog(SO24_PRIVILEGES))
    if proc.returncode != 0:
        return fail(f"SO 2.4 catalog rc={proc.returncode} err={proc.stderr!r}")
    privs = selected(proc)
    if "feature_siemV3.all" not in privs:
        return fail(f"SO 2.4 grant missed Security .all: {privs}")
    if "feature_securitySolutionCases.all" not in privs:
        return fail(f"SO 2.4 grant missed Cases .all: {privs}")
    if "all" in privs or "reserved_security.all" in privs:
        return fail(f"base or reserved privilege leaked: {privs}")
    if any(name.endswith(".read") for name in privs):
        return fail(f".read privilege leaked: {privs}")
    print("PASS: SO 2.4 catalog grants Security .all without Alerts/Rules features")
    return 0


def test_so24_siemv2_catalog() -> int:
    names = [
        "feature_siemV2.all" if name == "feature_siemV3.all" else
        "feature_siemV2.read" if name == "feature_siemV3.read" else
        name
        for name in SO24_PRIVILEGES
    ]
    proc = run_selector(catalog(names))
    if proc.returncode != 0:
        return fail(f"siemV2 catalog rc={proc.returncode} err={proc.stderr!r}")
    if "feature_siemV2.all" not in selected(proc):
        return fail(f"siemV2 grant missed Security .all: {proc.stdout!r}")
    print("PASS: Elastic 9.0 siemV2 catalog is accepted")
    return 0


def test_so33_catalog_requires_alerts_and_rules() -> int:
    proc = run_selector(catalog(SO33_PRIVILEGES))
    if proc.returncode != 0:
        return fail(f"SO 3.3 catalog rc={proc.returncode} err={proc.stderr!r}")
    privs = selected(proc)
    if "feature_securitySolutionAlertsV1.all" not in privs:
        return fail(f"SO 3.3 grant missed Alerts .all: {privs}")
    if "feature_securitySolutionRulesV4.all" not in privs:
        return fail(f"SO 3.3 grant missed Rules .all: {privs}")
    print("PASS: SO 3.3 catalog grants Alerts and Rules .all")
    return 0


def test_alerts_feature_without_all_fails() -> int:
    names = [name for name in SO33_PRIVILEGES if name != "feature_securitySolutionAlertsV1.all"]
    proc = run_selector(catalog(names))
    if proc.returncode == 0:
        return fail("Alerts feature without .all succeeded")
    if "Security Alerts .all privilege" not in proc.stderr:
        return fail(f"Alerts failure message {proc.stderr!r}")
    print("PASS: Alerts feature without .all still fails")
    return 0


def test_rules_feature_without_all_fails() -> int:
    names = [name for name in SO33_PRIVILEGES if name != "feature_securitySolutionRulesV4.all"]
    proc = run_selector(catalog(names))
    if proc.returncode == 0:
        return fail("Rules feature without .all succeeded")
    if "Security Rules .all privilege" not in proc.stderr:
        return fail(f"Rules failure message {proc.stderr!r}")
    print("PASS: Rules feature without .all still fails")
    return 0


def test_legacy_catalog_without_security_all_fails() -> int:
    names = [name for name in SO24_PRIVILEGES if name != "feature_siemV3.all"]
    proc = run_selector(catalog(names))
    if proc.returncode == 0:
        return fail("legacy catalog without Security .all succeeded")
    if "Security .all privilege" not in proc.stderr:
        return fail(f"legacy failure message {proc.stderr!r}")
    print("PASS: legacy catalog without Security .all fails")
    return 0


def test_bad_lookup_fails() -> int:
    proc = run_selector('{"error":"nope"}')
    if proc.returncode == 0:
        return fail("bad privilege lookup succeeded")
    if "Kibana privilege lookup failed" not in proc.stderr:
        return fail(f"lookup failure message {proc.stderr!r}")
    print("PASS: privilege lookup failure is reported")
    return 0


def main() -> int:
    if not os.access(SCRIPT, os.X_OK):
        SCRIPT.chmod(SCRIPT.stat().st_mode | stat.S_IEXEC)
    for test in (
        test_shebang,
        test_so24_catalog_grants_security_feature,
        test_so24_siemv2_catalog,
        test_so33_catalog_requires_alerts_and_rules,
        test_alerts_feature_without_all_fails,
        test_rules_feature_without_all_fails,
        test_legacy_catalog_without_security_all_fails,
        test_bad_lookup_fails,
    ):
        rc = test()
        if rc:
            return rc
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
