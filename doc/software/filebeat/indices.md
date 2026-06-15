# Index Elasticsearch produits par Filebeat

| Index | Source | Contenu |
|---|---|---|
| `filebeat-7.10.2-*` | vm001-1 + vm001-2 | logs système (`auth.log`, `syslog`, `fields.service: system`) et logs Docker (`fields.host`, `container.*` via `add_docker_metadata`) |
| `pfsense-logs-*` | vm001-2 (input syslog UDP 514) | logs syslog des pare-feux pfsense-vm1 et pfsense-vm001 (`fields.service: pfsense`) |

## Champs utiles pour filtrer

- `fields.service` : `system` ou `pfsense`
- `fields.host` : nom de l'hôte source (vm001-1, vm001-2)
- `container.name` : nom du conteneur Docker (ex : `netbox`, `vault`, `kibana`)
- `container.image.name` : image du conteneur

## Exemples de requêtes Kibana (KQL)

```
fields.service : "pfsense"
container.name : "netbox"
message : *Failed password*
```

## Templates / ILM

- `setup.ilm.enabled: false` — pas de gestion de cycle de vie des index,
  ils s'accumulent (un index par jour, format `%{+yyyy.MM.dd}`).
- `setup.template.name/pattern: filebeat-7.10.2*`

Voir [elasticsearch/troubleshooting.md](../elasticsearch/troubleshooting.md)
pour le nettoyage des vieux index.
