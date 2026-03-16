"""Django management command to sync pfSense data into NetBox."""

import logging
import os

from django.core.management.base import BaseCommand

logger = logging.getLogger("netbox_pfsense_sync")


class Command(BaseCommand):
    help = "Synchronize DHCP leases, ARP table and interfaces from pfSense into NetBox"

    def handle(self, *args, **options):
        from netbox_pfsense_sync.sync import run_sync

        name = os.environ.get("PFSENSE_NAME", "")
        host = os.environ.get("PFSENSE_HOST", "")
        api_key = os.environ.get("PFSENSE_API_KEY", "")

        if not name or not host or not api_key:
            self.stderr.write(
                "PFSENSE_NAME, PFSENSE_HOST, and PFSENSE_API_KEY must all be set."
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
