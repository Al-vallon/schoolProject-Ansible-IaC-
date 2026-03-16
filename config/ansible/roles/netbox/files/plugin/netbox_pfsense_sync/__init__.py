"""NetBox plugin that syncs live data from pfSense firewalls."""

from netbox.plugins import PluginConfig


class NetBoxPfSenseSyncConfig(PluginConfig):
    """Plugin configuration."""

    name = "netbox_pfsense_sync"
    verbose_name = "pfSense Sync"
    description = "Synchronizes DHCP leases, ARP table, and interfaces from pfSense firewalls into NetBox."
    version = "0.1.0"
    base_url = "pfsense-sync"
    min_version = "4.0.0"


config = NetBoxPfSenseSyncConfig
