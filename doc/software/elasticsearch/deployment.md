# Elasticsearch — Déploiement

## Prérequis

- Docker installé sur l'hôte (rôle `docker`)
- `vm.max_map_count >= 262144` (configuré automatiquement par le rôle via
  `ansible.posix.sysctl`)

## Procédure

```sh
cd config/ansible
./run.sh --tags elasticsearch
```

Le rôle effectue, dans l'ordre :

1. Démarrage du service Docker
2. Réglage de `vm.max_map_count`
3. Création du répertoire `/opt/elasticsearch`
4. Copie de `docker-compose.yml`
5. `docker compose up -d`
6. Écriture des identifiants dans Vault (si accessible)

## docker-compose.yml

```yaml
services:
  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch-oss:7.10.2
    container_name: elasticsearch
    environment:
      - discovery.type=single-node
      - ES_JAVA_OPTS=-Xms256m -Xmx256m
    ports:
      - "9200:9200"
    volumes:
      - esdata:/usr/share/elasticsearch/data
    restart: always

volumes:
  esdata:
    driver: local
```

## Vérification

```sh
curl -s http://10.2.20.100:9200/_cluster/health?pretty
curl -s http://10.2.20.100:9200/_cat/indices?v
```

Indices attendus :
- `filebeat-7.10.2-*` (logs système / Docker)
- `pfsense-logs-*` (syslog pfSense)
