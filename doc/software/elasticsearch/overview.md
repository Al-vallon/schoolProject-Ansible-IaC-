# Elasticsearch — Vue d'ensemble

## Rôle

Elasticsearch est le moteur de stockage et de recherche centralisé du
projet. Il reçoit et indexe :

- les logs systèmes (`auth.log`, `syslog`) des VMs,
- les logs des conteneurs Docker (vm001-1, vm1-2),
- les logs syslog des deux pare-feux pfSense (pfsense-vm1 et pfsense-vm001),

envoyés par les trois agents **Filebeat** (vm001-1, vm001-2, vm1-2), et sert
de source de données pour **Kibana** et **ElastAlert2**.

## Déploiement

- Hôte : `vm001-2` (master node ELK du cluster).
- Image : `docker.elastic.co/elasticsearch/elasticsearch-oss:7.10.2`
- Mode : `discovery.type=single-node` (nœud unique, pas de cluster multi-nœud)
- Port exposé : `9200` (HTTP API)
- Volume : `esdata` (volume Docker nommé, persistance des données)

Fichiers Ansible :
- Rôle : `config/ansible/roles/elasticsearch/`
- Compose : `config/ansible/roles/elasticsearch/files/docker-compose.yml`
- Tâches : `config/ansible/roles/elasticsearch/tasks/main.yml`

## Variables principales

| Variable | Valeur par défaut | Description |
|---|---|---|
| `elasticsearch_project_path` | `/opt/elasticsearch` | Répertoire de déploiement sur la VM |
| `elasticsearch_es_heap_size` | `256m` | Heap JVM (`-Xms`/`-Xmx`) |
| `elasticsearch_host` | `10.2.20.100` | IP utilisée par les autres services pour s'y connecter |
| `elasticsearch_port` | `9200` | Port API |

## Accès réseau

Elasticsearch n'est pas exposé publiquement. Il est joignable depuis :

| Source | Chemin | Note |
|--------|--------|------|
| vm001-2 (même hôte) | `172.17.0.1:9200` (gateway Docker) ou `localhost:9200` | — |
| vm001-1 (CRITICAL VLAN `10.2.98.100`) | `10.2.20.100:9200` | Règle pfSense `CRITICAL allow vm1 to Elasticsearch` requise |
| vm1-2 (site 1, `10.1.98.100`) | `10.2.20.100:9200` via WireGuard S2S | Règle VLAN `Allow to remote LAN via WireGuard (MGMT)` |

## Sécurité / Vault

À chaque déploiement, le rôle vérifie la présence de
`vault_elasticsearch_password` et écrit les identifiants dans Vault
(échec silencieux avec avertissement si Vault est injoignable).
