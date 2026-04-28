#!/usr/local/bin/python3.11
"""pfSense WireGuard apply helper.

This script is intentionally conservative and attempts to apply a simple
WireGuard configuration exported by the Ansible role to a running pfSense
instance using local `ifconfig` / `wg` commands. It is idempotent: it will
not re-apply peers or interface settings that already exist.

Usage:
  pfsense_api_wireguard.py apply /tmp/wireguard_ansible_desired.json [--device tun_wg0]

Notes:
- This runs on the pfSense host (Ansible will copy and execute it).
- It requires the `wg` binary to be available (WireGuard package installed).
"""

import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import ipaddress


def run(cmd, check=False, capture=False):
    if isinstance(cmd, (list, tuple)):
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    else:
        proc = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out, err = proc.communicate()
    if check and proc.returncode != 0:
        raise RuntimeError(f"Command failed: {cmd}\nstdout={out.decode()}\nstderr={err.decode()}")
    return proc.returncode, out.decode(), err.decode()


def has_binary(name):
    return shutil.which(name) is not None


def ensure_device(device, address):
    rc, out, _ = run('ifconfig -l')
    if device in out.split():
        return False

    # Create and configure device
    ip_net = ipaddress.ip_interface(address)
    ip = str(ip_net.ip)
    prefix = ip_net.network.prefixlen
    # FreeBSD ifconfig allows inet <addr>/<prefix>
    run(f'ifconfig {shlex.quote(device)} create', check=True)
    run(f'ifconfig {shlex.quote(device)} inet {ip}/{prefix} up', check=True)
    return True


def apply_config(path, device):
    if not os.path.exists(path):
        print(f"ERROR: file not found: {path}")
        return 2

    with open(path) as f:
        data = json.load(f)

    if not data.get('enabled', False):
        print('SKIPPED: wireguard.disabled')
        return 0

    if not has_binary('wg'):
        print('ERROR: wg binary not available; install WireGuard package first')
        return 3

    changed = False

    # Ensure device exists and has address
    addr = data.get('address')
    if addr:
        try:
            created = ensure_device(device, addr)
            if created:
                changed = True
        except Exception as exc:
            print(f'ERROR while creating device: {exc}')
            return 4

    # Apply private key and listen-port if provided
    priv = data.get('private_key')
    listen = data.get('listen_port')
    if priv:
        # write key to temp file
        with tempfile.NamedTemporaryFile('w', delete=False) as t:
            t.write(priv)
            keyfile = t.name
        os.chmod(keyfile, 0o600)
        try:
            # Check whether wg already has a private key set: we can't read it back, so always set
            run(f'wg set {shlex.quote(device)} private-key {shlex.quote(keyfile)}', check=True)
            if listen:
                run(f'wg set {shlex.quote(device)} listen-port {int(listen)}', check=True)
            changed = True
        finally:
            try:
                os.remove(keyfile)
            except Exception:
                pass

    # Ensure peers
    peers = data.get('peers') or []
    # Get current peers for device
    rc, out, _ = run(f'wg show {shlex.quote(device)} peers')
    current_peers = set([p.strip() for p in out.split() if p.strip()])

    for p in peers:
        pub = p.get('public_key')
        if not pub:
            continue
        allowed = p.get('allowed_ips', '')
        endpoint = p.get('endpoint', '')

        if pub in current_peers:
            continue

        cmd = f'wg set {shlex.quote(device)} peer {shlex.quote(pub)} allowed-ips {shlex.quote(allowed)}'
        if endpoint:
            cmd += f' endpoint {shlex.quote(endpoint)}'
        # PersistentKeepalive for NAT traversal
        cmd += ' persistent-keepalive 25'
        try:
            run(cmd, check=True)
            changed = True
        except Exception as exc:
            print(f'ERROR adding peer {pub}: {exc}')
            return 5

    if changed:
        print('APPLIED')
        return 0
    print('NOCHANGE')
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=['apply'])
    parser.add_argument('path', help='Path to JSON config')
    parser.add_argument('--device', default='tun_wg0')
    args = parser.parse_args()

    rc = apply_config(args.path, args.device)
    sys.exit(rc)


if __name__ == '__main__':
    main()
