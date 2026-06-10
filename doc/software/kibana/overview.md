# Kibana — Vue d'ensemble

## Rôle

Kibana fournit l'interface de visualisation des logs stockés dans
Elasticsearch (dashboards, recherches, exploration des index
`filebeat-7.10.2-*` et `pfsense-logs-*`).

Le rôle Ansible `kibana` déploie en réalité une **stack complète** sur
`vm001-2` via un seul `docker-compose.yml` :

| Conteneur | Rôle |
|---|---|
| `kibana` | Interface web (port `5601`) |
| `elastalert2` | Alerting basé sur Elasticsearch (Discord) |
| `filebeat` | Réception syslog (port `514/udp`) + logs système locaux |
| `killswitch-ui` | Interface web pour couper/rétablir le WAN des pfSense (port `8080`) |

## Déploiement

- Hôte : `vm001-2`
- Image Kibana : `docker.elastic.co/kibana/kibana-oss:7.10.2`
- Connexion à Elasticsearch : `http://{{ elasticsearch_host }}:{{ elasticsearch_port }}`
- X-Pack désactivé (security, reporting, ml, graph, watcher) — pas
  d'authentification sur Kibana

Fichiers Ansible :
- Rôle : `config/ansible/roles/kibana/`
- Tâches : `config/ansible/roles/kibana/tasks/main.yml`
- Compose : `config/ansible/roles/kibana/templates/docker-compose.yml.j2`

## Accès

```
http://10.2.20.100:5601
```

## Voir aussi

- [filebeat](../filebeat/overview.md) pour la collecte des logs
- [elasticsearch](../elasticsearch/overview.md) pour le stockage
- [killswitch.md](killswitch.md) pour l'outil de coupure WAN
- [elastalert.md](elastalert.md) pour les alertes Discord
