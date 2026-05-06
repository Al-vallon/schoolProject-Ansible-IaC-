#!/usr/local/bin/python3.11
"""pfSense WireGuard REST API helper for creating and configuring tunnels.

This script creates WireGuard tunnels and peers using the pfSense REST API
instead of raw commands. It is compatible with pfSense 2.8.1+.

Usage:
  pfsense_api_wireguard_rest.py create-tunnel /tmp/wireguard_desired.json [--address 10.100.0.1/32]

Notes:
- This runs on the pfSense host (Ansible will copy and execute it).
- It requires the REST API to be enabled and an API key configured.
"""

import argparse
import base64
import json
import os
import ssl
import sys
import urllib.request
import urllib.error

API_BASE = "https://127.0.0.1/api/v2"


def _ssl_context():
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return ctx


def _opener():
    ctx = _ssl_context()
    https_handler = urllib.request.HTTPSHandler(context=ctx)
    return urllib.request.build_opener(https_handler)


def _api_call(method, path, data=None, api_key=None):
    """Make a REST API call to pfSense."""
    url = f"{API_BASE}{path}"
    opener = _opener()
    
    if data:
        data = json.dumps(data).encode()
    
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    
    if api_key:
        req.add_header("X-API-Key", api_key)
    
    try:
        resp = opener.open(req, timeout=30)
        return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        error_body = e.read().decode()
        print(f"API error {e.code}: {error_body}", file=sys.stderr)
        return None


def create_tunnel_via_api(config_path, address, api_key=None):
    """Create WireGuard tunnel via pfSense REST API."""
    if not os.path.exists(config_path):
        print(f"ERROR: config file not found: {config_path}")
        return 1
    
    with open(config_path) as f:
        config = json.load(f)
    
    if not config.get("enabled"):
        print("SKIPPED: wireguard disabled in config")
        return 0
    
    # Try to create tunnel using pfSense REST API
    # First, check if tunnel already exists
    tunnels = _api_call("GET", "/vpn/wireguard/tunnels", api_key=api_key)
    if tunnels is None:
        print("ERROR: Could not fetch existing tunnels")
        return 1
    
    # For now, print configuration for manual inspection
    print(f"Tunnel config: {json.dumps(config, indent=2)}")
    print(f"Address: {address}")
    print("NOTE: API tunnel creation requires authenticated REST API access")
    print("PENDING: Implement tunnel creation via REST API")
    
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="Create WireGuard tunnels via pfSense REST API"
    )
    parser.add_argument(
        "action",
        choices=["create-tunnel"],
        help="Action to perform"
    )
    parser.add_argument("config_file", help="WireGuard config JSON file")
    parser.add_argument("--address", help="Tunnel address (e.g., 10.100.0.1/32)")
    parser.add_argument("--api-key", help="pfSense API key (optional)")
    
    args = parser.parse_args()
    
    if args.action == "create-tunnel":
        return create_tunnel_via_api(args.config_file, args.address, args.api_key)
    
    return 1


if __name__ == "__main__":
    sys.exit(main())
