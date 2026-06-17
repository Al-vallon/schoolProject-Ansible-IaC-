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
| `killswitch-ui` | Interface web pour couper/rétablir le WAN de pf001 (port `8080`) |

## Déploiement

- Hôte : `vm001-2`
- Image Kibana : `docker.elastic.co/kibana/kibana-oss:7.10.2`
- Connexion à Elasticsearch : `http://{{ elasticsearch_host }}:{{ elasticsearch_port }}`
- X-Pack désactivé (security, reporting, ml, graph, watcher)

Fichiers Ansible :
- Rôle : `config/ansible/roles/kibana/`
- Tâches : `config/ansible/roles/kibana/tasks/main.yml`
- Compose : `config/ansible/roles/kibana/templates/docker-compose.yml.j2`

## Accès

Kibana n'est **pas exposé directement** — il est accessible uniquement via le
reverse proxy nginx (`kibana.arpa`, port `80`) qui impose une
**authentification HTTP Basic Auth**.

Identifiants : `vault_kibana_user` / `vault_kibana_password` (définis dans les
`secret.yml` chiffrés via Ansible Vault).

**Via tunnel SSH :**
```bash
ssh -L 8080:localhost:80 vm1-2
# puis http://kibana.arpa:8080 (ajouter 127.0.0.1 kibana.arpa dans /etc/hosts)
```

**Via proxy SOCKS :**
```bash
ssh -ND 9999 vm1-2
# configurer le navigateur en SOCKS5 localhost:9999, puis http://kibana.arpa
```

## Voir aussi

- [filebeat](../filebeat/overview.md) pour la collecte des logs
- [elasticsearch](../elasticsearch/overview.md) pour le stockage
- [killswitch.md](killswitch.md) pour l'outil de coupure WAN
- [elastalert.md](elastalert.md) pour les alertes Discord
