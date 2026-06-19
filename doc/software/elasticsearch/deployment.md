# Elasticsearch - Deployment

## Prerequisites

- Docker installed on the host (role `docker`)
- `vm.max_map_count >= 262144` (configured automatically by the role via `ansible.posix.sysctl`)

## Procedure

```sh
cd config/ansible
./run.sh --tags elasticsearch
```

The role performs, in order:

1. Start Docker service
2. Set `vm.max_map_count`
3. Create `/opt/elasticsearch` directory
4. Copy `docker-compose.yml`
5. `docker compose up -d`
6. Write credentials to Vault (if reachable)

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

## Verification

```sh
curl -s http://10.2.20.100:9200/_cluster/health?pretty
curl -s http://10.2.20.100:9200/_cat/indices?v
```

Expected indices:
- `filebeat-7.10.2-*` (system / Docker logs)
- `pfsense-logs-*` (pfSense syslog)
