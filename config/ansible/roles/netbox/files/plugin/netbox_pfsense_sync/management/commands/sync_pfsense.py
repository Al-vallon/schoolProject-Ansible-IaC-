"""Django management command to sync pfSense data into NetBox."""

import json
import logging
import os
import urllib.error
import urllib.request

from django.core.management.base import BaseCommand

logger = logging.getLogger("netbox_pfsense_sync")


class Command(BaseCommand):
    help = "Synchronize DHCP leases, ARP table and interfaces from pfSense into NetBox"

    def _vault_request(self, url: str, token: str | None, method: str, body: dict | None) -> dict:
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header("Accept", "application/json")
        if token:
            req.add_header("X-Vault-Token", token)
        if body is not None:
            req.add_header("Content-Type", "application/json")

        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode())

    def _vault_login(self, addr: str, username: str, password: str) -> str:
        payload = {"password": password}
        data = self._vault_request(
            f"{addr}/v1/auth/userpass/login/{username}",
            token=None,
            method="POST",
            body=payload,
        )
        return data.get("auth", {}).get("client_token", "")

    def _vault_read_pfsense_key(self, addr: str, token: str, mount: str, path: str, name: str) -> str:
        data = self._vault_request(
            f"{addr}/v1/{mount}/data/{path}/{name}",
            token=token,
            method="GET",
            body=None,
        )
        return data.get("data", {}).get("data", {}).get("api_key", "")

    def _get_api_key_from_vault(self, name: str) -> str:
        addr = os.environ.get("VAULT_ADDR", "")
        mount = os.environ.get("VAULT_KV_MOUNT", "secret")
        path = os.environ.get("VAULT_PFSENSE_SECRET_PATH", "pfsense")
        token = os.environ.get("VAULT_TOKEN", "")
        username = os.environ.get("VAULT_USERNAME", "")
        password = os.environ.get("VAULT_PASSWORD", "")

        if not addr:
            return ""

        try:
            if not token and username and password:
                token = self._vault_login(addr, username, password)
            if not token:
                return ""
            return self._vault_read_pfsense_key(addr, token, mount, path, name)
        except (urllib.error.HTTPError, urllib.error.URLError, ValueError) as exc:
            logger.warning("Vault lookup failed: %s", exc)
            return ""

    def handle(self, *args, **options):
        from netbox_pfsense_sync.sync import run_sync

        name = os.environ.get("PFSENSE_NAME", "")
        host = os.environ.get("PFSENSE_HOST", "")
        api_key = os.environ.get("PFSENSE_API_KEY", "")

        if name and not api_key:
            api_key = self._get_api_key_from_vault(name)

        if not name or not host or not api_key:
            self.stderr.write(
                "PFSENSE_NAME and PFSENSE_HOST must be set, and a pfSense API key must be provided via PFSENSE_API_KEY or Vault."
            )
            return

        instance = {"name": name, "host": host, "api_key": api_key}
        self.stdout.write(f"Syncing from {name} ({host})...")
        try:
            run_sync(instance)
            self.stdout.write(self.style.SUCCESS(f"  {name}: OK"))
        except Exception as exc:
            self.stderr.write(self.style.ERROR(f"  {name}: {exc}"))
            logger.exception("Sync failed for %s", name)
