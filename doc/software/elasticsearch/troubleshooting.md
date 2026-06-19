# Elasticsearch - Troubleshooting

## Cluster in YELLOW or RED state

An ElastAlert2 alert (Discord) is triggered automatically in these cases (see `config/ansible/roles/kibana/tasks/main.yml`). In single-node mode, **YELLOW** is normal (replica shards cannot be assigned without a second node); **RED** indicates potential data loss and requires immediate action.

Diagnosis:

```sh
curl -s http://10.2.20.100:9200/_cluster/health?pretty
curl -s http://10.2.20.100:9200/_cat/shards?v | grep -v STARTED
```

## `vm.max_map_count too low`

Elasticsearch refuses to start if `vm.max_map_count < 262144`. The Ansible role configures this via `ansible.posix.sysctl`, but if the container was started manually:

```sh
sudo sysctl -w vm.max_map_count=262144
```

## Disk full

The `esdata` volume can grow indefinitely (no ILM configured, `setup.ilm.enabled: false` on the Filebeat side). Check:

```sh
docker system df -v | grep esdata
curl -s http://10.2.20.100:9200/_cat/indices?v\&s=store.size:desc
```

Delete old indices if needed:

```sh
curl -X DELETE "http://10.2.20.100:9200/filebeat-7.10.2-2025.01.*"
```

## Container not restarting

```sh
cd /opt/elasticsearch
docker compose logs -f elasticsearch
docker compose up -d --force-recreate
```
