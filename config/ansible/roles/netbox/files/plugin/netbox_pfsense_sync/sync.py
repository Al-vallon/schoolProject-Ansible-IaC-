"""Sync logic: read pfSense API data and upsert into NetBox models."""

import logging

logger = logging.getLogger("netbox_pfsense_sync")

TAG_DHCP = "DHCP"
TAG_ARP = "ARP"
TAG_DNS = "DNS"


def _ensure_tag(name: str):
    """Create or get a NetBox tag by name."""
    from extras.models import Tag

    tag, _ = Tag.objects.get_or_create(
        name=name,
        defaults={"slug": name.lower()},
    )
    return tag


def _upsert_ip_with_tag(address: str, tag_name: str, defaults: dict):
    """Create or update an IPAddress scoped by address + tag.

    Returns the IPAddress pk so callers can track seen IDs.
    """
    from ipam.models import IPAddress

    tag = _ensure_tag(tag_name)
    existing = IPAddress.objects.filter(address=address, tags=tag).first()

    if existing:
        for key, value in defaults.items():
            setattr(existing, key, value)
        existing.save()
        return existing.pk

    ip_obj = IPAddress.objects.create(address=address, **defaults)
    ip_obj.tags.add(tag)
    return ip_obj.pk


def _cleanup_stale(tag_name: str, seen_pks: set):
    """Delete IPAddress entries with the given tag that are no longer in pfSense."""
    from ipam.models import IPAddress

    tag = _ensure_tag(tag_name)
    stale = IPAddress.objects.filter(tags=tag).exclude(pk__in=seen_pks)
    count = stale.count()
    if count:
        logger.info("Removing %d stale %s entries from NetBox", count, tag_name)
        stale.delete()


def run_sync(instance: dict) -> None:
    """Run a full sync for one pfSense instance."""
    from netbox_pfsense_sync.pfsense_api import PfSenseClient

    client = PfSenseClient(host=instance["host"], api_key=instance["api_key"])

    _ensure_site(instance["name"])
    _sync_vlans(client, instance["name"])
    _sync_interfaces(client, instance["name"])
    _sync_dhcp_leases(client, instance["name"])
    _sync_arp_table(client, instance["name"])
    _sync_dns_host_overrides(client, instance["name"])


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
    _ensure_device(site_name, f"pfsense-{site_name}")

    try:
        leases = client.get_dhcp_leases()
    except Exception as exc:
        logger.warning("Could not fetch DHCP leases from %s: %s", site_name, exc)
        return

    seen_pks = set()
    for lease in leases:
        ip_str = lease.get("ip")
        descr = lease.get("descr", "")

        if not ip_str:
            continue

        address = f"{ip_str}/32"
        description = descr if descr else f"DHCP lease ({ip_str})"

        pk = _upsert_ip_with_tag(address, TAG_DHCP, {
            "description": description[:200],
        })
        seen_pks.add(pk)

    _cleanup_stale(TAG_DHCP, seen_pks)


def _sync_dns_host_overrides(client, site_name: str) -> None:
    """Sync pfSense Unbound DNS host overrides into NetBox."""
    from ipam.models import IPAddress

    tag = _ensure_tag(TAG_DNS)

    try:
        overrides = client.get_dns_host_overrides()
    except Exception as exc:
        logger.warning("Could not fetch DNS host overrides from %s: %s", site_name, exc)
        return

    seen_pks = set()
    for entry in overrides:
        host = entry.get("host", "")
        domain = entry.get("domain", "")
        ip_str = entry.get("ip")
        descr = entry.get("descr", "")

        if not ip_str or not host:
            continue

        if isinstance(ip_str, list):
            ip_str = ip_str[0]

        fqdn = f"{host}.{domain}" if domain else host
        address = f"{ip_str}/32"
        description = descr if descr else f"DNS override: {fqdn}"

        existing = IPAddress.objects.filter(address=address, dns_name=fqdn, tags=tag).first()
        if existing:
            existing.description = description[:200]
            existing.save()
            seen_pks.add(existing.pk)
        else:
            ip_obj = IPAddress.objects.create(
                address=address,
                dns_name=fqdn,
                description=description[:200],
            )
            ip_obj.tags.add(tag)
            seen_pks.add(ip_obj.pk)

    stale = IPAddress.objects.filter(tags=tag).exclude(pk__in=seen_pks)
    count = stale.count()
    if count:
        logger.info("Removing %d stale DNS entries from NetBox", count)
        stale.delete()


def _sync_arp_table(client, site_name: str) -> None:
    """Sync ARP table entries as IP addresses in NetBox."""
    try:
        arp_entries = client.get_arp_table()
    except Exception as exc:
        logger.warning("Could not fetch ARP table from %s: %s", site_name, exc)
        return

    if arp_entries:
        logger.info("ARP sample entry keys: %s", list(arp_entries[0].keys()))

    seen_pks = set()
    for entry in arp_entries:
        ip_str = entry.get("ip") or entry.get("ip_address") or entry.get("ip-address")
        mac = entry.get("mac") or entry.get("mac_address") or entry.get("mac-address", "")
        iface_name = entry.get("interface") or entry.get("if", "")

        if not ip_str:
            continue

        address = f"{ip_str}/32"
        description = f"ARP - {mac} on {iface_name}"

        pk = _upsert_ip_with_tag(address, TAG_ARP, {
            "description": description[:200],
        })
        seen_pks.add(pk)

    _cleanup_stale(TAG_ARP, seen_pks)
