# Elasticsearch - Overview

## Role

Elasticsearch is the central log storage and search engine for the project. It receives and indexes:

- system logs (`auth.log`, `syslog`) from the VMs,
- Docker container logs (vm001-1, vm1-2),
- syslog from both pfSense firewalls (pfsense-vm1 and pfsense-vm001),

shipped by the three **Filebeat** agents (vm001-1, vm001-2, vm1-2), and serves as the data source for **Kibana** and **ElastAlert2**.

## Deployment

- Host: `vm001-2` (ELK master node).
- Image: `docker.elastic.co/elasticsearch/elasticsearch-oss:7.10.2`
- Mode: `discovery.type=single-node` (no multi-node cluster)
- Exposed port: `9200` (HTTP API)
- Volume: `esdata` (named Docker volume, persistent)

Ansible files:
- Role: `config/ansible/roles/elasticsearch/`
- Compose: `config/ansible/roles/elasticsearch/files/docker-compose.yml`
- Tasks: `config/ansible/roles/elasticsearch/tasks/main.yml`

## Main variables

| Variable | Default | Description |
|---|---|---|
| `elasticsearch_project_path` | `/opt/elasticsearch` | Deployment directory on the VM |
| `elasticsearch_es_heap_size` | `256m` | JVM heap (`-Xms`/`-Xmx`) |
| `elasticsearch_host` | `10.2.20.100` | IP used by other services to connect |
| `elasticsearch_port` | `9200` | API port |

## Network access

Elasticsearch is not publicly exposed. It is reachable from:

| Source | Path | Note |
|--------|------|------|
| vm001-2 (same host) | `172.17.0.1:9200` (Docker gateway) or `localhost:9200` | - |
| vm001-1 (CRITICAL VLAN `10.2.98.100`) | `10.2.20.100:9200` | Requires pfSense rule `CRITICAL allow vm1 to Elasticsearch` |
| vm1-2 (site 1, `10.1.98.100`) | `10.2.20.100:9200` via WireGuard S2S | Covered by VLAN rule `Allow to remote LAN via WireGuard (MGMT)` |

## Security / Vault

At each deployment, the role checks for `vault_elasticsearch_password` and writes credentials to Vault (silent warning if Vault is unreachable).
