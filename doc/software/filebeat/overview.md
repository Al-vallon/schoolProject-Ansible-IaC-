# Filebeat — Vue d'ensemble

## Rôle

Filebeat collecte les logs sur les différentes VMs/conteneurs et les
envoie vers Elasticsearch (`vm001-2`, `10.2.20.100:9200`), où ils sont
indexés et exploités via Kibana.

Deux instances de Filebeat sont déployées :

| Instance | Hôte | Rôle |
|---|---|---|
| **Filebeat vm001-1** | `vm001-1` (slave_chief) | logs système + logs Docker (tous les conteneurs, dont NetBox) |
| **Filebeat vm001-2** | `vm001-2` (intégré à la stack Kibana) | logs système locaux + réception **syslog UDP** des deux pfSense |

## Voir aussi

- [vm001-1.md](vm001-1.md) — collecte système + Docker
- [vm001-2.md](vm001-2.md) — réception syslog pfSense
- [indices.md](indices.md) — index Elasticsearch produits
