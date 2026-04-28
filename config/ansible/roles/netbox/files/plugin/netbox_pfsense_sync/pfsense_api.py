"""pfSense API client for fetching live network data."""

import json
import logging
import ssl
import urllib.error
import urllib.request
from typing import Any

logger = logging.getLogger("netbox_pfsense_sync")


class PfSenseClient:
    """Interact with the pfSense REST API (pfSense-pkg-API v2)."""

    def __init__(self, host: str, api_key: str, verify_ssl: bool = False):
        self.base_url = f"https://{host}/api/v2"
        self.api_key = api_key
        self.verify_ssl = verify_ssl

    def _request(self, endpoint: str) -> Any:
        """Make a GET request to the pfSense API."""
        url = f"{self.base_url}{endpoint}"
        req = urllib.request.Request(url, method="GET")
        req.add_header("X-API-Key", self.api_key)
        req.add_header("Accept", "application/json")

        ctx = ssl.create_default_context()
        if not self.verify_ssl:
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE

        try:
            with urllib.request.urlopen(req, context=ctx, timeout=30) as resp:
                return json.loads(resp.read().decode())
        except urllib.error.HTTPError as exc:
            logger.error("pfSense API error %s: %s", exc.code, url)
            raise
        except urllib.error.URLError as exc:
            logger.error("pfSense API connection error: %s (%s)", url, exc.reason)
            raise

    def get_dhcp_leases(self) -> list[dict]:
        """Return current DHCP leases."""
        data = self._request("/status/dhcp_server/leases/")
        return data.get("data", [])

    def get_arp_table(self) -> list[dict]:
        """Return ARP table entries."""
        data = self._request("/diagnostics/arp_table/")
        return data.get("data", [])

    def get_interfaces(self) -> list[dict]:
        """Return interface status."""
        data = self._request("/status/interfaces/")
        return data.get("data", [])

    def get_vlans(self) -> list[dict]:
        """Return VLAN configuration."""
        data = self._request("/interface/vlans/")
        return data.get("data", [])

    def get_dns_host_overrides(self) -> list[dict]:
        """Return Unbound DNS host overrides."""
        data = self._request("/services/dns_resolver/host_overrides")
        return data.get("data", [])
