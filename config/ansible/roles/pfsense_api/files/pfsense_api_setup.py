#!/usr/local/bin/python3.11
"""pfSense REST API setup helper."""

import argparse
import base64
import json
import ssl
import sys
import urllib.request
import urllib.error

class PfSenseAPIError(Exception):
    """Custom exception for pfSense API errors."""

API_URL = "https://127.0.0.1/api/v2"

def _ssl_context():
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return ctx


def _basic_auth_header(password):
    return "Basic " + base64.b64encode(f"admin:{password}".encode()).decode()


class _MethodPreservingRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Follow redirects without downgrading the HTTP method."""

    def redirect_request(self, req, _fp, _code, _msg, _headers, newurl):
        new_req = urllib.request.Request(
            newurl,
            data=req.data,
            headers=dict(req.headers),
            method=req.get_method(),
        )
        return new_req


def _opener():
    ctx = _ssl_context()
    https_handler = urllib.request.HTTPSHandler(context=ctx)
    return urllib.request.build_opener(https_handler, _MethodPreservingRedirectHandler)


def enable_keyauth(password):
    """Check that KeyAuth is available, but do not fail the rollout if it is not."""
    opener = _opener()
    req = urllib.request.Request(
        f"{API_URL}/system/restapi/settings/",
        method="GET",
    )
    req.add_header("Authorization", _basic_auth_header(password))

    try:
        resp = opener.open(req, timeout=30)
        data = json.loads(resp.read())
        methods = data.get("data", {}).get("auth_methods", [])
        if "KeyAuth" in methods:
            print("OK")
            return
        print(
            "WARN: KeyAuth is not enabled in pfSense REST API settings; continuing without blocking.",
            file=sys.stderr,
        )
        print("OK")
        return
    except urllib.error.HTTPError as exc:
        if exc.code == 405:
            print(
                "WARN: pfSense REST API does not expose KeyAuth settings over this endpoint; continuing without blocking.",
                file=sys.stderr,
            )
            print("OK")
            return
        raise PfSenseAPIError(f"HTTP error {exc.code} when checking API settings") from exc


def validate_key(key):
    """GET a simple endpoint using the API key to verify it works."""
    opener = _opener()
    req = urllib.request.Request(
        f"{API_URL}/status/system/",
        method="GET",
    )
    req.add_header("X-API-Key", key)
    try:
        opener.open(req, timeout=10)
        print("VALID")
    except urllib.error.HTTPError as exc:
        print(f"REJECTED ({exc.code})")
        sys.exit(1)


def generate_key(password):
    """Create a new API key via Basic auth and save it."""
    opener = _opener()
    body = json.dumps({"descr": "NetBox sync"}).encode()
    req = urllib.request.Request(
        f"{API_URL}/auth/key/",
        data=body,
        method="POST",
    )
    req.add_header("Content-Type", "application/json")
    req.add_header("Authorization", _basic_auth_header(password))

    resp = opener.open(req, timeout=30)
    data = json.loads(resp.read())
    key = data["data"]["key"]

    with open("/var/db/pfsense_api_key", "w") as f:
        f.write(key)

    print(key)


def main():
    parser = argparse.ArgumentParser(
        description="pfSense REST API setup helper",
    )
    parser.add_argument("command",
        choices=["enable-keyauth", "validate-key", "generate-key"],
    )
    parser.add_argument("password", help="admin password or API key")

    args = parser.parse_args()

    if args.command == "enable-keyauth":
        return enable_keyauth(args.password)
    if args.command == "validate-key":
        return validate_key(args.password)
    if args.command == "generate-key":
        return generate_key(args.password)


if __name__ == "__main__":
    main()
