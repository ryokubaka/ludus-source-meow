#!/usr/bin/env python3
"""Validate and apply LUX red-cell redirector state to nginx.

State lives at /opt/lux-redirector/state.json:
{
  "domains": [
    {
      "domain": "cdn-updates.com",
      "mode": "https-terminate" | "redirect",
      "upstream_scheme": "https",
      "upstream_host": "10.1.99.1",
      "upstream_port": 8443,
      "allowed_paths": ["/api/v1/status", "/updates/check.php"],
      "tls_cert_pem": "-----BEGIN CERTIFICATE-----...",
      "tls_key_pem": "-----BEGIN PRIVATE KEY-----...",
      "decoy": {"title": "...", "headline": "...", "body": "..."},
      "redirect_url": "https://example.com/"
    }
  ]
}
"""
from __future__ import annotations

import argparse
import html
import json
import os
import pathlib
import re
import subprocess
import sys

STATE_DIR = pathlib.Path("/opt/lux-redirector")
STATE_FILE = STATE_DIR / "state.json"
ARTIFACTS_DIR = STATE_DIR / "artifacts"
CERT_ROOT = pathlib.Path("/etc/nginx/lux-redirector")
DEFAULT_CERT_DIR = CERT_ROOT / "_default"
CONF_DIR = pathlib.Path("/etc/nginx/conf.d")
CONF_FILE = CONF_DIR / "lux-redirector.conf"

DOMAIN_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)+$")
UPSTREAM_HOST_RE = re.compile(r"^[a-zA-Z0-9](?:[a-zA-Z0-9.-]*[a-zA-Z0-9])?$")
URI_RE = re.compile(r"^/[a-zA-Z0-9.=\-]+(/[a-zA-Z0-9.=\-]+)*$")
REDIRECT_RE = re.compile(r"^https?://[^\s\"'<>{};]+$")


def fail(message: str) -> None:
    print(json.dumps({"ok": False, "error": message}), file=sys.stderr)
    raise SystemExit(1)


def normalize_domain_entry(raw: object) -> dict:
    if not isinstance(raw, dict):
        raise ValueError("each domain entry must be an object")
    domain = str(raw.get("domain") or "").strip().strip(".").lower()
    if not DOMAIN_RE.match(domain):
        raise ValueError(f"invalid domain: {domain!r}")
    mode = str(raw.get("mode") or "https-terminate").strip().lower()
    if mode not in ("https-terminate", "redirect"):
        raise ValueError(f"invalid mode for {domain}: {mode!r}")
    cert = str(raw.get("tls_cert_pem") or "")
    key = str(raw.get("tls_key_pem") or "")
    if "BEGIN CERTIFICATE" not in cert or "PRIVATE KEY" not in key:
        raise ValueError(f"domain {domain} requires tls_cert_pem and tls_key_pem")

    entry: dict = {
        "domain": domain,
        "mode": mode,
        "tls_cert_pem": cert,
        "tls_key_pem": key,
    }
    if mode == "redirect":
        redirect_url = str(raw.get("redirect_url") or "").strip()
        if not REDIRECT_RE.match(redirect_url):
            raise ValueError(f"domain {domain} redirect mode requires a valid redirect_url")
        entry["redirect_url"] = redirect_url
        return entry

    scheme = str(raw.get("upstream_scheme") or "https").strip().lower()
    if scheme not in ("http", "https"):
        raise ValueError(f"domain {domain} has invalid upstream_scheme")
    host = str(raw.get("upstream_host") or "").strip()
    if not UPSTREAM_HOST_RE.match(host):
        raise ValueError(f"domain {domain} has invalid upstream_host")
    try:
        port = int(raw.get("upstream_port") or 8443)
    except (TypeError, ValueError):
        raise ValueError(f"domain {domain} has invalid upstream_port")
    if port < 1 or port > 65535:
        raise ValueError(f"domain {domain} upstream_port must be 1-65535")
    paths_raw = raw.get("allowed_paths")
    if not isinstance(paths_raw, list):
        raise ValueError(f"domain {domain} allowed_paths must be a list")
    paths: list[str] = []
    for item in paths_raw:
        p = str(item or "").strip()
        if not p:
            continue
        if not URI_RE.match(p):
            raise ValueError(f"domain {domain} has invalid allowed path: {p!r}")
        if p == "/_dl" or p.startswith("/_dl/"):
            raise ValueError(f"domain {domain} allowed path collides with /_dl/: {p!r}")
        if p == "/favicon.ico":
            raise ValueError(f"domain {domain} allowed path collides with the decoy /favicon.ico location: {p!r}")
        if p not in paths:
            paths.append(p)
    if not paths:
        raise ValueError(f"domain {domain} requires at least one allowed path")
    decoy = raw.get("decoy") if isinstance(raw.get("decoy"), dict) else {}
    entry.update(
        {
            "upstream_scheme": scheme,
            "upstream_host": host,
            "upstream_port": port,
            "allowed_paths": paths,
            "decoy": {
                "title": str(decoy.get("title") or "").strip()[:140],
                "headline": str(decoy.get("headline") or "").strip()[:220],
                "body": str(decoy.get("body") or "").strip()[:8000],
            },
        }
    )
    return entry


def normalize_state(raw: object) -> dict:
    if not isinstance(raw, dict):
        raise ValueError("state must be a JSON object")
    domains_raw = raw.get("domains", [])
    if not isinstance(domains_raw, list):
        raise ValueError("domains must be a list")
    domains: list[dict] = []
    seen: set[str] = set()
    for item in domains_raw:
        entry = normalize_domain_entry(item)
        if entry["domain"] in seen:
            raise ValueError(f"duplicate domain: {entry['domain']}")
        seen.add(entry["domain"])
        domains.append(entry)
    return {"domains": domains}


def render_decoy(domain: str, decoy: dict) -> str:
    title = html.escape(decoy.get("title") or domain)
    headline = html.escape(decoy.get("headline") or title)
    body_text = decoy.get("body") or "Nothing to see here."
    paragraphs = [p.strip() for p in re.split(r"\n{2,}", body_text) if p.strip()]
    body = "\n".join(f"<p>{html.escape(p).replace(chr(10), '<br/>')}</p>" for p in paragraphs)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>{title}</title>
  <style>
    body {{ font-family: system-ui, -apple-system, sans-serif; max-width: 820px; margin: 40px auto; padding: 0 20px; color: #111827; line-height: 1.6; background: #f9fafb; }}
    header {{ border-bottom: 2px solid #1e3a8a; padding-bottom: 12px; margin-bottom: 24px; }}
    h1 {{ margin: 6px 0 0; font-size: 28px; color: #0f172a; }}
    article {{ background: #ffffff; border: 1px solid #e5e7eb; border-radius: 8px; padding: 24px; }}
  </style>
</head>
<body>
  <header>
    <div>{html.escape(domain)}</div>
    <h1>{headline}</h1>
  </header>
  <article>
    {body}
  </article>
</body>
</html>
"""


def build_nginx_conf(state: dict) -> str:
    blocks: list[str] = []
    blocks.append(
        """# Managed by lux-redirector-apply. Do not edit by hand.
server {
    listen 80 default_server;
    listen [::]:80 default_server;
    server_name _;
    return 404;
}

server {
    listen 443 ssl default_server;
    listen [::]:443 ssl default_server;
    server_name _;
    ssl_certificate /etc/nginx/lux-redirector/_default/fullchain.pem;
    ssl_certificate_key /etc/nginx/lux-redirector/_default/key.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    return 404;
}
"""
    )

    for domain_entry in state["domains"]:
        domain = domain_entry["domain"]
        cert = f"/etc/nginx/lux-redirector/{domain}/fullchain.pem"
        key = f"/etc/nginx/lux-redirector/{domain}/key.pem"

        if domain_entry["mode"] == "redirect":
            target = domain_entry["redirect_url"]
            blocks.append(
                f"""server {{
    listen 80;
    listen [::]:80;
    server_name {domain};
    return 301 {target};
}}

server {{
    listen 443 ssl;
    listen [::]:443 ssl;
    server_name {domain};
    ssl_certificate {cert};
    ssl_certificate_key {key};
    ssl_protocols TLSv1.2 TLSv1.3;
    return 301 {target};
}}
"""
            )
            continue

        scheme = domain_entry["upstream_scheme"]
        upstream = f"{scheme}://{domain_entry['upstream_host']}:{domain_entry['upstream_port']}"
        locations: list[str] = []
        for path in domain_entry["allowed_paths"]:
            locations.append(
                f"""    location = {path} {{
        proxy_pass {upstream};
        proxy_http_version 1.1;
        proxy_ssl_server_name on;
        proxy_ssl_verify off;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto https;
        proxy_set_header Connection "";
        proxy_read_timeout 300s;
        proxy_send_timeout 300s;
        proxy_buffering off;
        proxy_request_buffering off;
    }}
"""
            )
        locations.append(
            """    location ^~ /_dl/ {
        alias /opt/lux-redirector/artifacts/;
        autoindex off;
        default_type application/octet-stream;
        add_header Cache-Control "no-store";
    }
"""
        )
        locations.append(
            """    location / {
        try_files /index.html =404;
    }
"""
        )
        blocks.append(
            f"""server {{
    listen 80;
    listen [::]:80;
    server_name {domain};
    return 301 https://$host$request_uri;
}}

server {{
    listen 443 ssl;
    listen [::]:443 ssl;
    server_name {domain};
    ssl_certificate {cert};
    ssl_certificate_key {key};
    ssl_protocols TLSv1.2 TLSv1.3;
    client_max_body_size 16m;
    root /etc/nginx/lux-redirector/{domain}/decoy;
    index index.html;
    location = /favicon.ico {{ return 204; }}
{''.join(locations)}}}
"""
        )
    return "\n".join(blocks)


def write_if_changed(path: pathlib.Path, data: bytes, mode: int) -> bool:
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        if path.read_bytes() == data:
            if (path.stat().st_mode & 0o777) != mode:
                os.chmod(path, mode)
            return False
    except OSError:
        pass
    tmp = path.with_name(path.name + ".tmp-lux")
    tmp.write_bytes(data)
    os.chmod(tmp, mode)
    os.replace(tmp, path)
    return True


def ensure_default_cert() -> None:
    cert = DEFAULT_CERT_DIR / "fullchain.pem"
    key = DEFAULT_CERT_DIR / "key.pem"
    if cert.exists() and key.exists():
        return
    DEFAULT_CERT_DIR.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(
        [
            "openssl",
            "req",
            "-x509",
            "-newkey",
            "rsa:2048",
            "-nodes",
            "-days",
            "3650",
            "-subj",
            "/CN=lux-redirector-default",
            "-keyout",
            str(key),
            "-out",
            str(cert),
        ],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"could not generate default TLS certificate: {proc.stderr[:300]}")
    os.chmod(key, 0o600)
    os.chmod(cert, 0o644)


def nginx_status() -> dict:
    try:
        state = normalize_state(json.loads(STATE_FILE.read_text("utf-8")))
    except FileNotFoundError:
        state = {"domains": []}
    except (OSError, ValueError):
        state = {"domains": []}
    active = subprocess.run(["systemctl", "is-active", "--quiet", "nginx"]).returncode == 0
    domains = []
    for entry in state["domains"]:
        summary = {
            "domain": entry["domain"],
            "mode": entry["mode"],
            "allowed_paths": entry.get("allowed_paths", []),
            "upstream_scheme": entry.get("upstream_scheme"),
            "upstream_host": entry.get("upstream_host"),
            "upstream_port": entry.get("upstream_port"),
            "redirect_url": entry.get("redirect_url"),
            "decoy": entry.get("decoy"),
        }
        domains.append(summary)
    artifacts = []
    try:
        for item in sorted(ARTIFACTS_DIR.iterdir(), key=lambda p: p.name):
            if item.is_file():
                artifacts.append({"name": item.name, "size": item.stat().st_size})
    except OSError:
        pass
    return {"ok": True, "nginxActive": active, "domains": domains, "artifacts": artifacts}


def apply_state() -> dict:
    try:
        state = normalize_state(json.loads(STATE_FILE.read_text("utf-8")))
    except FileNotFoundError:
        state = {"domains": []}
    ensure_default_cert()
    changed = False
    for entry in state["domains"]:
        domain = entry["domain"]
        folder = CERT_ROOT / domain
        changed |= write_if_changed(folder / "fullchain.pem", entry["tls_cert_pem"].encode(), 0o644)
        changed |= write_if_changed(folder / "key.pem", entry["tls_key_pem"].encode(), 0o600)
        changed |= write_if_changed(
            folder / "decoy" / "index.html",
            render_decoy(domain, entry.get("decoy") or {}).encode(),
            0o644,
        )

    desired_conf = build_nginx_conf(state).encode()
    previous_conf: bytes | None = None
    try:
        previous_conf = CONF_FILE.read_bytes()
    except OSError:
        previous_conf = None

    conf_changed = write_if_changed(CONF_FILE, desired_conf, 0o644)
    if conf_changed:
        test = subprocess.run(["nginx", "-t"], capture_output=True, text=True)
        if test.returncode != 0:
            try:
                if previous_conf is None:
                    CONF_FILE.unlink(missing_ok=True)
                else:
                    CONF_FILE.write_bytes(previous_conf)
            except OSError:
                pass
            raise RuntimeError(f"nginx configuration test failed: {(test.stderr or test.stdout)[-600:]}")

    reloaded = False
    if conf_changed or changed:
        active = subprocess.run(["systemctl", "is-active", "--quiet", "nginx"]).returncode == 0
        if active:
            reload = subprocess.run(["nginx", "-s", "reload"], capture_output=True, text=True)
            if reload.returncode != 0:
                raise RuntimeError(f"nginx reload failed: {(reload.stderr or reload.stdout)[-400:]}")
            reloaded = True

    status = nginx_status()
    status["changed"] = bool(conf_changed or changed)
    status["reloaded"] = reloaded
    return status


def main() -> int:
    parser = argparse.ArgumentParser(description="Apply LUX redirector state to nginx")
    parser.add_argument("--write", action="store_true", help="read JSON state from stdin before applying")
    parser.add_argument("--status", action="store_true", help="print status without applying")
    args = parser.parse_args()

    try:
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
        if args.status:
            print(json.dumps(nginx_status()))
            return 0
        previous_state: bytes | None = None
        wrote_state = False
        if args.write:
            raw = sys.stdin.read()
            try:
                state = normalize_state(json.loads(raw))
            except ValueError as err:
                fail(f"invalid redirector state: {err}")
            try:
                previous_state = STATE_FILE.read_bytes()
            except OSError:
                previous_state = None
            tmp = STATE_FILE.with_name("state.json.tmp")
            tmp.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
            os.chmod(tmp, 0o644)
            os.replace(tmp, STATE_FILE)
            wrote_state = True
        try:
            print(json.dumps(apply_state()))
        except Exception:
            if wrote_state:
                try:
                    if previous_state is None:
                        STATE_FILE.unlink(missing_ok=True)
                    else:
                        restore = STATE_FILE.with_name("state.json.restore")
                        restore.write_bytes(previous_state)
                        os.chmod(restore, 0o644)
                        os.replace(restore, STATE_FILE)
                except OSError:
                    pass
            raise
        return 0
    except Exception as err:  # noqa: BLE001 - report to LUX as JSON error
        fail(str(err))


if __name__ == "__main__":
    raise SystemExit(main())
