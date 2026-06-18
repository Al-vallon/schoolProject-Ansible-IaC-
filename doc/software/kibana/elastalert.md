# ElastAlert2 — Discord Alerts

ElastAlert2 runs in a dedicated container (`elastalert2`), connected to Elasticsearch at `172.17.0.1:9200` (Docker bridge gateway, reachable from all containers in the Kibana stack). It evaluates rules every minute (`run_every: 1m`) with a `buffer_time` of 15 minutes, and sends alerts to Discord via webhook (`discord_webhook_url`, `discord_username`).

Files deployed to `/opt/kibana/elastalert/`.

## Configured rules

| File | Trigger | Index |
|---|---|---|
| `ssh_brute_force.yml` | ≥ 5 occurrences of `"Failed password"` in 2 min | `filebeat-*` |
| `pfsense_blocks.yml` | ≥ 20 blocked packets in 5 min (`message:*block*`) | `pfsense-logs-*` |
| `es_cluster_red.yml` | Elasticsearch cluster state `red` (re-alert 10 min) | `.monitoring-es-*` |
| `es_cluster_yellow.yml` | Elasticsearch cluster state `yellow` (re-alert 30 min) | `.monitoring-es-*` |
| `wireguard_down.yml` | WireGuard `wg0` link down message | `pfsense-logs-*` |

## Global config (`config.yaml`)

```yaml
es_host: 172.17.0.1
es_port: 9200
use_ssl: false
verify_certs: false
rules_folder: /opt/elastalert/rules
run_every:
  minutes: 1
buffer_time:
  minutes: 15
writeback_index: elastalert
alert_time_limit:
  days: 2
```

## Adding a rule

1. Add a `Copy rule — ...` task in `config/ansible/roles/kibana/tasks/main.yml`, writing a file to `/opt/kibana/elastalert/rules/`.
2. Redeploy: `./run.sh --tags kibana`.
3. Check it is picked up:
   ```sh
   docker logs -f elastalert2
   ```

## Required variables

- `discord_webhook_url`
- `discord_username`

(stored in encrypted `secret.yml` via Ansible Vault)
