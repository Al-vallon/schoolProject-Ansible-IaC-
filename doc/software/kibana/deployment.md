# Kibana — Deployment

## Procedure

```sh
cd config/ansible
./run.sh --tags kibana
```

The role deploys everything under `/opt/kibana/`:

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
    └── api_keys.json       # pf001 key only
```

The kill switch for vm1-2 (controls both pfSense) is deployed separately under `/opt/killswitch/` by the task `killswitch_vm1-2.yml`, triggered from `site.yml` on `master_chief_hosts`.

Then `docker compose up -d` is run (with a prior `docker compose down`).

## docker-compose (summary)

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
    environment:
      - PFSENSE_HOSTS=["10.2.98.1"]
      - PFSENSE_LABELS=["pf001 — Site 2"]
```

## Verification

```sh
docker compose -f /opt/kibana/docker-compose.yml ps
curl -s http://10.2.20.100:5601/api/status | jq .status.overall.level
```

Web access: `http://10.2.20.100:5601` (direct) or via nginx proxy at `kibana.arpa`.
