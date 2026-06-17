# Filebeat — Vue d'ensemble

## Rôle

Filebeat collecte les logs sur les différentes VMs/conteneurs et les
envoie vers Elasticsearch (`vm001-2`, `10.2.20.100:9200`), où ils sont
indexés et exploités via Kibana.

Trois instances de Filebeat sont déployées :

| Instance | Hôte | Collecte | Envoie à |
|----------|------|----------|----------|
| **Filebeat vm001-2** | `vm001-2` (VLAN 20) | Logs système + syslog UDP des deux pfSense | `172.17.0.1:9200` (Elasticsearch local) |
| **Filebeat vm001-1** | `vm001-1` (VLAN 98) | Logs système + logs Docker (Netbox, workers…) | `10.2.20.100:9200` |
| **Filebeat vm1-2** | `vm1-2` (VLAN 98, site 1) | Logs système + logs Docker (Vault, Netbox…) | `10.2.20.100:9200` via WireGuard |

> **Note réseau :** vm001-1 (CRITICAL VLAN) nécessite une règle pfSense
> spécifique pour joindre Elasticsearch en `10.2.20.100:9200`
> (`CRITICAL allow vm1 to Elasticsearch` dans `roles/pfsense/defaults/main.yml`).
> vm1-2 passe par le tunnel WireGuard S2S.

## Voir aussi

- [vm001-1.md](vm001-1.md) — collecte système + Docker (site 2)
- [vm001-2.md](vm001-2.md) — réception syslog pfSense
- [vm1-2.md](vm1-2.md) — collecte système + Docker (site 1)
- [indices.md](indices.md) — index Elasticsearch produits
