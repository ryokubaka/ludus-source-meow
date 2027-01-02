#!/usr/bin/env python3
"""Create or reuse per-install Caldera credentials.

Reads a JSON object of overrides on stdin. Missing values are generated once
and kept in the credentials file, so a redeploy does not rotate them.
Prints "changed" or "unchanged" and never prints a secret.
"""
import json
import os
import secrets
import sys

KEYS = ("api_key_red", "api_key_blue", "red_password", "blue_password", "crypt_salt", "encryption_key")


def generate():
    # A leading letter keeps YAML from reading the value as a number.
    return "k" + secrets.token_hex(20)


def main(path):
    overrides = json.loads(sys.stdin.read() or "{}")
    try:
        with open(path, encoding="utf-8") as fh:
            current = json.load(fh)
    except FileNotFoundError:
        current = {}
    wanted = {}
    for key in KEYS:
        value = str(overrides.get(key) or "").strip() or current.get(key) or generate()
        if "CHANGE-ME" in value or value in ("MeowRedPassword123!", "MeowBluePassword123!"):
            sys.exit(f"{key} uses a published default. Leave it empty to generate one.")
        wanted[key] = value
    if wanted == current:
        os.chmod(path, 0o600)
        print("unchanged")
        return
    tmp = path + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(wanted, fh, indent=2)
    os.replace(tmp, path)
    print("changed")


if __name__ == "__main__":
    main(sys.argv[1])
