# Elasticsearch — Dépannage

## Cluster en état YELLOW ou RED

Une alerte ElastAlert2 (Discord) est déclenchée automatiquement dans ces
cas (voir `config/ansible/roles/kibana/tasks/main.yml`). En mode
single-node, l'état **YELLOW** est normal (les répliques de shards ne
peuvent pas être assignées faute de second nœud) ; **RED** indique une
perte de données potentielle et nécessite une intervention immédiate.

Diagnostic :

```sh
curl -s http://10.2.20.100:9200/_cluster/health?pretty
curl -s http://10.2.20.100:9200/_cat/shards?v | grep -v STARTED
```

## `vm.max_map_count too low`

Elasticsearch refuse de démarrer si `vm.max_map_count < 262144`.
Le rôle Ansible le configure via `ansible.posix.sysctl`, mais si le
conteneur a été lancé manuellement :

```sh
sudo sysctl -w vm.max_map_count=262144
```

## Espace disque plein

Le volume `esdata` peut grossir indéfiniment (pas d'ILM configuré,
`setup.ilm.enabled: false` côté Filebeat). Vérifier :

```sh
docker system df -v | grep esdata
curl -s http://10.2.20.100:9200/_cat/indices?v\&s=store.size:desc
```

Supprimer les vieux index si nécessaire :

```sh
curl -X DELETE "http://10.2.20.100:9200/filebeat-7.10.2-2025.01.*"
```

## Le conteneur ne redémarre pas

```sh
cd /opt/elasticsearch
docker compose logs -f elasticsearch
docker compose up -d --force-recreate
```
