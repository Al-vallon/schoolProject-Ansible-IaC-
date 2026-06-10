# ElastAlert2 — Alertes Discord

ElastAlert2 tourne dans un conteneur dédié (`elastalert2`), branché sur
Elasticsearch (`172.17.0.1:9200` — IP de la passerelle Docker, accessible
depuis tous les conteneurs de la stack Kibana). Il évalue les règles
toutes les minutes (`run_every: 1m`) avec un `buffer_time` de 15 minutes,
et envoie les alertes vers Discord via webhook
(`discord_webhook_url`, `discord_username`).

Fichiers déployés dans `/opt/kibana/elastalert/`.

## Règles configurées

| Fichier | Déclencheur | Index |
|---|---|---|
| `ssh_brute_force.yml` | ≥ 5 occurrences de `"Failed password"` en 2 min | `filebeat-*` |
| `pfsense_blocks.yml` | ≥ 20 paquets bloqués en 5 min (`message:*block*`) | `pfsense-logs-*` |
| `es_cluster_red.yml` | Cluster Elasticsearch en état `red` (réalerte 10 min) | `.monitoring-es-*` |
| `es_cluster_yellow.yml` | Cluster Elasticsearch en état `yellow` (réalerte 30 min) | `.monitoring-es-*` |

## Configuration globale (`config.yaml`)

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

## Ajouter une règle

1. Ajouter une tâche `Copy rule — ...` dans
   `config/ansible/roles/kibana/tasks/main.yml`, déposant un fichier dans
   `/opt/kibana/elastalert/rules/`.
2. Redéployer : `./run.sh --tags kibana`.
3. Vérifier la prise en compte :
   ```sh
   docker logs -f elastalert2
   ```

## Variables requises

- `discord_webhook_url`
- `discord_username`

(stockées dans les `secret.yml` chiffrés via Ansible Vault)
