# Kibana — Déploiement

## Procédure

```sh
cd config/ansible
./run.sh --tags kibana
```

Le rôle déploie tout dans `/opt/kibana/` :

```
/opt/kibana/
├── docker-compose.yml
├── elastalert/
│   ├── config.yaml
│   └── rules/*.yml
├── filebeat/
│   └── filebeat.yml
└── killswitch/
    ├── app.py
    └── api_keys.json
```

Puis `docker compose up -d` (avec arrêt préalable des conteneurs
existants).

## docker-compose (résumé)

```yaml
services:
  kibana:
    image: docker.elastic.co/kibana/kibana-oss:7.10.2
    environment:
      - ELASTICSEARCH_HOSTS=http://{{ elasticsearch_host }}:{{ elasticsearch_port }}
      - SERVER_NAME=kibana
      - xpack.security.enabled=false
    ports:
      - "5601:5601"

  elastalert2:
    image: jertel/elastalert2:2.27.0
    volumes:
      - ./elastalert/config.yaml:/opt/elastalert/config.yaml:ro
      - ./elastalert/rules:/opt/elastalert/rules:ro

  filebeat:
    image: docker.elastic.co/beats/filebeat-oss:7.10.2
    ports:
      - "514:514/udp"

  killswitch-ui:
    image: python:3.11-slim
    ports:
      - "8080:8080"
```

## Vérification

```sh
docker compose -f /opt/kibana/docker-compose.yml ps
curl -s http://10.2.20.100:5601/api/status | jq .status.overall.level
```

Accès web : `http://10.2.20.100:5601`
