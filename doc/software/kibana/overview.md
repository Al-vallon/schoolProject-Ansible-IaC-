# Kibana - Overview

## Role

Kibana provides the log visualization interface on top of Elasticsearch - dashboards, search, and exploration of the `filebeat-7.10.2-*` and `pfsense-logs-*` indices.

The Ansible role `kibana` deploys a **full stack** on `vm001-2` via a single `docker-compose.yml`:

| Container | Role |
|---|---|
| `kibana` | Web UI (port `5601`) |
| `elastalert2` | Elasticsearch-based alerting (Discord) |
| `filebeat` | Syslog reception (port `514/udp`) + local system logs |
| `killswitch-ui` | Web UI to cut/restore WAN traffic for pf001 (port `8080`) |

A separate kill switch instance runs on `vm1-2` and controls both pfSense firewalls from a single dual-card interface. See [Kill Switch](#kill-switch) below.

## Deployment

- Host: `vm001-2`
- Kibana image: `docker.elastic.co/kibana/kibana-oss:7.10.2`
- Elasticsearch connection: `http://{{ elasticsearch_host }}:{{ elasticsearch_port }}`
- X-Pack disabled (security, reporting, ml, graph, watcher)

Ansible files:
- Role: `config/ansible/roles/kibana/`
- Tasks: `config/ansible/roles/kibana/tasks/main.yml`
- Compose: `config/ansible/roles/kibana/templates/docker-compose.yml.j2`

## Access

Kibana is **not directly exposed** - it is accessible only through the nginx reverse proxy (`kibana.arpa`, port `80`) which enforces **HTTP Basic Auth**.

Credentials: `vault_kibana_user` / `vault_kibana_password` (defined in encrypted `secret.yml` via Ansible Vault).

**Via SSH tunnel:**
```bash
ssh -L 8080:localhost:80 vm1-2
# then open http://kibana.arpa:8080 (add 127.0.0.1 kibana.arpa to /etc/hosts)
```

**Via SOCKS proxy:**
```bash
ssh -ND 9999 vm1-2
# configure browser as SOCKS5 localhost:9999, then http://kibana.arpa
```

## Kill Switch

The kill switch is a Python web app that activates/deactivates the `KILL SWITCH block all WAN` firewall rule on each pfSense via its REST API (`PATCH /api/v2/firewall/rule`).

Two deployments:

| Instance | Host | Controls | Port |
|----------|------|----------|------|
| **killswitch vm001-2** | `vm001-2` (`/opt/kibana/killswitch/`) | pf001 (`10.2.98.1`) only | `8080` |
| **killswitch vm1-2** | `vm1-2` (`/opt/killswitch/`) | pf1 + pf001 (dual-card UI) | `8080` |

The vm1-2 instance is the **primary interface** - it controls both firewalls from a single page with one card per pfSense. vm001-2 is only for pf001 access from the site 2 network.

**Access:**
```bash
# Primary UI - controls both pfSense (from vm1-2):
ssh -L 8080:localhost:8080 vm1-2

# Site 2 only - controls pf001 (from vm001-2):
ssh -L 8080:localhost:8080 vm001-2
```

Source: `config/ansible/roles/kibana/files/killswitch/app.py`

## See also

- [filebeat](../filebeat/overview.md) - log collection
- [elasticsearch](../elasticsearch/overview.md) - log storage
- [elastalert.md](elastalert.md) - Discord alerts
