# Filebeat — Overview

## Role

Filebeat collects logs from the various VMs and containers and ships them to Elasticsearch (`vm001-2`, `10.2.20.100:9200`), where they are indexed and made available in Kibana.

Three Filebeat instances are deployed:

| Instance | Host | Collects | Ships to |
|----------|------|----------|----------|
| **Filebeat vm001-2** | `vm001-2` (VLAN 20) | System logs + UDP syslog from both pfSense firewalls | `172.17.0.1:9200` (local Elasticsearch) |
| **Filebeat vm001-1** | `vm001-1` (VLAN 98) | System logs + Docker container logs (Netbox, workers…) | `10.2.20.100:9200` |
| **Filebeat vm1-2** | `vm1-2` (VLAN 98, site 1) | System logs + Docker container logs (Vault, Netbox…) | `10.2.20.100:9200` via WireGuard |

> **Network note:** vm001-1 (CRITICAL VLAN) requires a dedicated pfSense rule to reach Elasticsearch at `10.2.20.100:9200` — rule `CRITICAL allow vm1 to Elasticsearch` in `roles/pfsense/defaults/main.yml`. vm1-2 routes through the WireGuard S2S tunnel.

## See also

- [vm001-1.md](vm001-1.md) — system + Docker log collection (site 2)
- [vm001-2.md](vm001-2.md) — pfSense syslog reception
- [vm1-2.md](vm1-2.md) — system + Docker log collection (site 1)
- [indices.md](indices.md) — Elasticsearch indices produced
