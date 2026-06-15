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
import json
import os
import ssl
import sys
import urllib.request
import urllib.error

API_BASE = "https://127.0.0.1/api/v2"
API_KEY_PATH = "/var/db/pfsense_api_key"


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
        payload = resp.read().decode()
        return json.loads(payload) if payload else {}
    except urllib.error.HTTPError as e:
        error_body = e.read().decode()
        print(f"API error {e.code}: {error_body}", file=sys.stderr)
        return None


def _load_api_key(explicit_key=None):
    if explicit_key:
        return explicit_key.strip()

    env_key = os.environ.get("PFSENSE_API_KEY", "").strip()
    if env_key:
        return env_key

    if os.path.exists(API_KEY_PATH):
        with open(API_KEY_PATH) as f:
            return f.read().strip()

    return ""


def _peer_allowed_ips(peer):
    allowed = peer.get("allowed_ips") or peer.get("allowedips") or []
    if isinstance(allowed, (list, tuple)):
        return ",".join(allowed)
    return str(allowed)


def _ensure_wireguard_enabled(api_key):
    settings = _api_call("GET", "/vpn/wireguard/settings", api_key=api_key)
    if settings is None:
        return False

    current = settings.get("data", settings) if isinstance(settings, dict) else settings
    enabled = False
    if isinstance(current, dict):
        enabled = bool(current.get("enable", False))

    if enabled:
        return True

    if _api_call("PATCH", "/vpn/wireguard/settings", data={"enable": True}, api_key=api_key) is not None:
        _api_call("POST", "/vpn/wireguard/apply", data={}, api_key=api_key)
        return True

    return _api_call("POST", "/vpn/wireguard/settings", data={"enable": True}, api_key=api_key) is not None


def create_tunnel_via_api(config_path, address, device, api_key=None):
    """Create WireGuard tunnel via pfSense REST API."""
    api_key = _load_api_key(api_key)
    if not api_key:
        print("ERROR: pfSense API key not found", file=sys.stderr)
        return 2

    if not os.path.exists(config_path):
        print(f"ERROR: config file not found: {config_path}")
        return 1

    with open(config_path) as f:
        config = json.load(f)

    if not config.get("enabled"):
        print("SKIPPED: wireguard disabled in config")
        return 0

    if not _ensure_wireguard_enabled(api_key):
        print("ERROR: Could not enable WireGuard settings")
        return 1

    tunnel_name = config.get("name") or config.get("device") or device or "tun_wg1"
    tunnel_data = {
        "enabled": "yes",
        "name": tunnel_name,
        "publickey": config.get("public_key"),
        "privatekey": config.get("private_key"),
        "listenport": config.get("listen_port"),
        "address": address or config.get("address"),
        "description": config.get("description", "Ansible managed WireGuard tunnel"),
    }

    if _api_call("POST", "/vpn/wireguard/tunnels", data=tunnel_data, api_key=api_key) is None:
        print(f"ERROR: Could not create tunnel {tunnel_name}")
        return 1

    peers = config.get("peers") or []
    for peer in peers:
        public_key = peer.get("public_key")
        if not public_key:
            continue

        peer_data = {
            "tunnel": tunnel_name,
            "name": peer.get("name") or public_key,
            "publickey": public_key,
            "allowedips": _peer_allowed_ips(peer),
            "endpoint": peer.get("endpoint", ""),
            "persistent_keepalive": peer.get("persistent_keepalive", 25),
            "description": peer.get("description") or f"{peer.get('name') or public_key} (Ansible managed)",
        }

        if _api_call("POST", "/vpn/wireguard/peers", data=peer_data, api_key=api_key) is None:
            print(f"ERROR: Could not add peer {peer_data['name']}")
            return 1

    if _api_call("POST", "/vpn/wireguard/apply", data={}, api_key=api_key) is None:
        print("ERROR: Could not apply WireGuard configuration")
        return 1

    print("APPLIED")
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
    parser.add_argument("--device", default="tun_wg1", help="WireGuard device/tunnel name")
    parser.add_argument("--api-key", help="pfSense API key (optional)")
    
    args = parser.parse_args()
    
    if args.action == "create-tunnel":
        return create_tunnel_via_api(args.config_file, args.address, args.device, args.api_key)
    
    return 1


if __name__ == "__main__":
    sys.exit(main())
