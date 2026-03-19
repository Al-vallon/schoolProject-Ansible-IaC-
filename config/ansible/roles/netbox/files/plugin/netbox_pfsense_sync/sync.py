"""Sync logic: read pfSense API data and upsert into NetBox models."""

import logging

logger = logging.getLogger("netbox_pfsense_sync")


def run_sync(instance: dict) -> None:
    """Run a full sync for one pfSense instance."""
    from netbox_pfsense_sync.pfsense_api import PfSenseClient

    client = PfSenseClient(host=instance["host"], api_key=instance["api_key"])

    _ensure_site(instance["name"])
    _sync_vlans(client, instance["name"])
    _sync_interfaces(client, instance["name"])
    _sync_dhcp_leases(client, instance["name"])
    _sync_arp_table(client, instance["name"])


def _ensure_site(name: str):
    """Create or get the NetBox Site for this pfSense instance."""
    from dcim.models import Site

    Site.objects.get_or_create(
        name=name,
        defaults={"slug": name.lower().replace(" ", "-")},
    )


def _ensure_device(site_name: str, device_name: str):
    """Create or get the pfSense device under its site."""
    from dcim.models import Device, DeviceRole, DeviceType, Manufacturer, Site

    site = Site.objects.get(name=site_name)

    manufacturer, _ = Manufacturer.objects.get_or_create(
        name="Netgate", defaults={"slug": "netgate"}
    )
    device_type, _ = DeviceType.objects.get_or_create(
        model="pfSense",
        manufacturer=manufacturer,
        defaults={"slug": "pfsense"},
    )
    role, _ = DeviceRole.objects.get_or_create(
        name="Firewall", defaults={"slug": "firewall"}
    )
    device, _ = Device.objects.get_or_create(
        name=device_name,
        site=site,
        defaults={"device_type": device_type, "role": role},
    )
    return device


def _sync_vlans(client, site_name: str) -> None:
    """Sync pfSense VLANs into NetBox."""
    from dcim.models import Site
    from ipam.models import VLAN

    site = Site.objects.get(name=site_name)

    try:
        vlans = client.get_vlans()
    except Exception as exc:
        logger.warning("Could not fetch VLANs from %s: %s", site_name, exc)
        return

    for vlan_data in vlans:
        tag = vlan_data.get("tag")
        descr = vlan_data.get("descr", "")

        if not tag:
            continue

        vid = int(tag)
        name = descr if descr else f"VLAN{vid}"

        VLAN.objects.update_or_create(
            vid=vid,
            site=site,
            defaults={"name": name, "status": "active"},
        )


def _sync_interfaces(client, site_name: str) -> None:
    """Sync pfSense interfaces into NetBox."""
    from dcim.models import Interface, Site
    from ipam.models import VLAN

    device = _ensure_device(site_name, f"pfsense-{site_name}")
    site = Site.objects.get(name=site_name)

    try:
        interfaces = client.get_interfaces()
    except Exception as exc:
        logger.warning("Could not fetch interfaces from %s: %s", site_name, exc)
        return

    for iface in interfaces:
        iface_name = iface.get("descr") or iface.get("if") or iface.get("name", "unknown")
        phys_name = iface.get("if", "")

        defaults = {"type": "other"}

        # Link VLAN sub-interfaces (e.g. vtnet1.10) to their VLAN object
        if "." in phys_name:
            try:
                vid = int(phys_name.rsplit(".", 1)[1])
                vlan = VLAN.objects.get(vid=vid, site=site)
                defaults["mode"] = "access"
                defaults["untagged_vlan"] = vlan
            except (ValueError, VLAN.DoesNotExist):
                pass

        Interface.objects.update_or_create(
            device=device,
            name=iface_name,
            defaults=defaults,
        )


def _sync_dhcp_leases(client, site_name: str) -> None:
    """Sync DHCP leases as IP addresses in NetBox."""
    from ipam.models import IPAddress

    _ensure_device(site_name, f"pfsense-{site_name}")

    try:
        leases = client.get_dhcp_leases()
    except Exception as exc:
        logger.warning("Could not fetch DHCP leases from %s: %s", site_name, exc)
        return

    for lease in leases:
        ip_str = lease.get("ip")
        mac = lease.get("mac", "")
        hostname = lease.get("hostname", "")
        lease_type = lease.get("type", "dynamic")

        if not ip_str:
            continue

        address = f"{ip_str}/32"
        description = f"DHCP {lease_type} - {hostname} ({mac})" if hostname else f"DHCP {lease_type} ({mac})"

        ip_obj, created = IPAddress.objects.update_or_create(
            address=address,
            defaults={
                "description": description[:200],
            },
        )


def _sync_arp_table(client, site_name: str) -> None:
    """Sync ARP table entries as IP addresses in NetBox."""
    from ipam.models import IPAddress

    try:
        arp_entries = client.get_arp_table()
    except Exception as exc:
        logger.warning("Could not fetch ARP table from %s: %s", site_name, exc)
        return

    for entry in arp_entries:
        ip_str = entry.get("ip")
        mac = entry.get("mac", "")
        iface_name = entry.get("interface", "")

        if not ip_str:
            continue

        address = f"{ip_str}/32"
        description = f"ARP - {mac} on {iface_name}"

        IPAddress.objects.update_or_create(
            address=address,
            defaults={
                "description": description[:200],
            },
        )
