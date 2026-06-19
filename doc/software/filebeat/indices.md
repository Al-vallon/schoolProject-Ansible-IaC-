# Elasticsearch Indices Produced by Filebeat

| Index | Source | Content |
|---|---|---|
| `filebeat-7.10.2-*` | vm001-1, vm001-2, vm1-2 | System logs (`auth.log`, `syslog`, `fields.service: system`) and Docker container logs (`container.*` via `add_docker_metadata`) |
| `pfsense-logs-*` | vm001-2 (syslog UDP input on port 514) | Syslog from both pfSense firewalls - pfsense-vm1 and pfsense-vm001 (`fields.service: pfsense`) |

## Useful fields for filtering

- `fields.service`: `system` or `pfsense`
- `fields.host`: source host name (vm001-1, vm001-2, vm1-2)
- `container.name`: Docker container name (e.g. `netbox`, `vault`, `kibana`)
- `container.image.name`: container image name

## Kibana query examples (KQL)

```
fields.service : "pfsense"
container.name : "netbox"
message : *Failed password*
fields.host : "vm1-2"
```

## Templates / ILM

- `setup.ilm.enabled: false` - no index lifecycle management; indices accumulate one per day (`%{+yyyy.MM.dd}` suffix).
- `setup.template.name/pattern: filebeat-7.10.2*`

See [elasticsearch/troubleshooting.md](../elasticsearch/troubleshooting.md) for cleaning up old indices.
