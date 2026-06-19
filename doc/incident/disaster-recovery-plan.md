# Disaster Recovery Plan

> Back to [incident README](README.md) · Requirement `incident_recovery` · [requirements.md](../requirements/requirements.md)

This document describes how to **diagnose**, **recover**, or **rebuild** the multi-site hybrid infrastructure deployed via Ansible. It is derived from the actual behavior of the code (`config/ansible/`) and existing troubleshooting procedures.

**Legend used throughout this document:**

| Marker | Meaning |
|--------|---------|
| `[AUTO]` | Automatic recovery by code (Ansible, Docker, script) |
| `[MANUAL]` | Human intervention required |
| `[ALERT]` | Automatic detection without corrective auto-action |

---

## Part 1 - Summary

### 1.1 Objectives and principles

**Incident**: failure of a service or component (NetBox unreachable, WireGuard tunnel down, Vault sealed…). Most incidents are resolved through partial recovery (restart, targeted Ansible re-deployment).

**Disaster**: loss of one or more VMs, an entire site, or corruption of persistent data (NetBox Postgres, Elasticsearch volume). Requires full or partial reconstruction via `site.yml`.

**Priority order in case of multiple incidents:**

1. Network security (firewall, kill switch)
2. Inter-site connectivity (WireGuard S2S)
3. Secrets management (Vault)
4. Application services (NetBox, Nginx)
5. Observability (Elasticsearch, Kibana, Filebeat, ElastAlert2)

### 1.2 Architecture map and dependencies

Machines and IPs (see [specifications.md](../specifications/specifications.md)):

| Machine | IP | Services |
|---------|-----|----------|
| pf1 (pfSense vm1) | WAN `5.196.51.229` · critical LAN `10.1.98.1` | Firewall, VPN, DNS |
| pf001 (pfSense vm001) | WAN `5.39.122.41` · critical LAN `10.2.98.1` | Firewall, VPN, DNS |
| vm1-1 | `10.1.99.100` (bastion) | SSH bastion |
| vm1-2 | `10.1.98.100` | NetBox, Vault, Nginx |
| vm001-1 | `10.2.98.100` | NetBox |
| vm001-2 | `10.2.20.100` | Kibana, Elasticsearch, Kill Switch |

```mermaid
flowchart TD
    pfSense[pfSense x2] --> pfsenseAPI[pfSense API]
    docker[Docker on VMs] --> vault[Vault vm1-2]
    vault --> nginx[Nginx vm1-2]
    vault --> netbox[NetBox vm1-2 / vm001-1]
    pfsenseAPI --> wireguard[WireGuard S2S]
    pfsenseAPI --> netboxSync[NetBox pfSense sync]
    elasticsearch[Elasticsearch vm001-2] --> kibana[Kibana vm001-2]
    filebeat[Filebeat] --> elasticsearch
    elastalert[ElastAlert2] --> discord[Discord alert]
    killswitch[Kill Switch UI] --> pfSense
```

**Deployment order** enforced by [`config/ansible/site.yml`](../../config/ansible/site.yml):

1. pfSense (firewall)
2. Docker (all VMs)
3. Vault → Nginx
4. pfSense API → WireGuard S2S
5. Elasticsearch + Kibana
6. NetBox
7. Filebeat + Vault audit + pfSense syslog

### 1.3 Global summary table

| Component | Detection | Recovery `[AUTO]` | Action `[MANUAL]` | Appendix |
|-----------|-----------|-------------------|---------------------|----------|
| pfSense interfaces | Ansible playbook failure | Purge stale interfaces + retry (`block/rescue`) | Re-run `pfsense` role | [A](#appendix-a--pfsense-firewall-interfaces-kill-switch) |
| Kill switch WAN | UI `error`, WAN cut | - | « Restore WAN » button or `POST /deactivate` | [A](#appendix-a--pfsense-firewall-interfaces-kill-switch) |
| Vault sealed | HTTP 503, playbook blocked | Unseal on deploy if `init.json` present | Provide unseal key or restore `init.json` | [B](#appendix-b--vault-secrets) |
| Vault init lost | `ansible.builtin.fail` | - | Restore from out-of-band backup (not automated) | [B](#appendix-b--vault-secrets) |
| pfSense API | Port 443 unavailable 150 s | Key regeneration if `REJECTED` | Check REST API package, re-run `pfsense_api` | [C](#appendix-c--pfsense-api-and-keys) |
| WireGuard S2S | Ansible assert + `[ALERT]` ElastAlert | - | Tunnel troubleshooting (ping, keys, WAN rules) | [D](#appendix-d--wireguard-site-to-site) |
| NetBox | Health check deploy 30×10 s | Docker container restart | Re-run `netbox` role, check Postgres | [E](#appendix-e--netbox-and-pfsense-sync) |
| NetBox ↔ pfSense sync | `warning` logs | Retry every 300 s (infinite loop) | Fix pfSense API / Vault | [E](#appendix-e--netbox-and-pfsense-sync) |
| Elasticsearch | `[ALERT]` RED/YELLOW Discord | `restart: unless-stopped`, `vm.max_map_count` | See [troubleshooting.md](../software/elasticsearch/troubleshooting.md) | [F](#appendix-f--elasticsearch) |
| Kibana / Filebeat | Kibana API timeout | Container restart | Re-run `kibana` role | [G](#appendix-g--kibana-filebeat-elastalert2) |
| ElastAlert2 | Discord alerts | - | Investigate underlying incident | [G](#appendix-g--kibana-filebeat-elastalert2) · [J](#appendix-j--security-incidents) |
| Nginx proxy | - (non-blocking health check) | Container restart | Manually verify `/nginx-health` | [H](#appendix-h--nginx-reverse-proxy) |
| Ansible playbook | `set -euo pipefail` in `run.sh` | - | Resume by tags `--tags` | [I](#appendix-i--ansible-deployment) |
| SSH brute force / WAN blocks | `[ALERT]` Discord | - | Investigation, kill switch if compromised | [J](#appendix-j--security-incidents) |

### 1.4 Full reconstruction procedure (major disaster)

#### Prerequisites

- SSH access to bastion (`vm1-1`, port `2222` via WAN `5.196.51.229`)
- SSH key: `~/.ssh/id_ed25519_epitech_tnsa810` (see [`run.sh`](../../config/ansible/run.sh))
- Ansible Vault password (`--ask-vault-pass`)
- Vault init file: `/opt/services/vault/init.json` on `vm1-2` (see `vault_init_file` in [`group_vars/all/vars.yml`](../../config/ansible/group_vars/all/vars.yml))
- WireGuard secrets set in `host_vars/*/secret.yml` (no `<...>` placeholder)

#### Reconstruction command

From the control machine (bastion or workstation with SSH access):

```bash
cd config/ansible
./run.sh
# equivalent: ansible-playbook site.yml --ask-vault-pass
```

#### Partial recovery by tags

| Objective | Command |
|-----------|---------|
| Vault only | `./run.sh --tags vault` |
| NetBox | `./run.sh --tags netbox` |
| WireGuard S2S | `./run.sh --limit firewalls --tags wireguard` |
| Elastic + Kibana | `./run.sh --tags kibana,elasticsearch` |
| pfSense API | `./run.sh --tags pfsense_api` |
| Filebeat | `./run.sh --tags filebeat` |

#### Post-reconstruction verification

1. Ansible playbook completed without error
2. WireGuard: inter-site ping (see [04-verification-depannage.md](../wireguard/04-verification-depannage.md))
3. NetBox accessible: `http://10.1.98.100` and `http://10.2.98.100`
4. Kibana: `http://10.2.20.100:5601`
5. Elasticsearch: `curl http://10.2.20.100:9200/_cluster/health?pretty`
6. Kill switch: `http://10.2.20.100:8080` → status `active` (normal WAN)

### 1.5 Known limitations

These points are **not** automatically covered by the current code:

- **No corrective action** after an ElastAlert2 alert (Discord only)
- **No backup/restore** for NetBox Postgres documented in the repository
- **Vault unseal** only during Ansible deployment (no runtime auto-unseal)
- **NetBox sync**: partial state possible (no DB transaction; one section can fail without rolling back others)
- **Remote site down**: no automatic failover to the other cluster
- **Proxmox**: out of scope (unavailable, see [conventions.md](../project_management/conventions.md))
- **WireGuard users** (phase 2): commented code, not deployed

---

## Part 2 - Operational appendices

---

## Appendix A - pfSense (firewall, interfaces, kill switch)

### Role in the infrastructure

Two pfSense firewalls (`pfsense-vm1`, `pfsense-vm001`) provide filtering, inter-VLAN routing, WireGuard S2S tunnel, and the emergency rule `KILL SWITCH block all WAN`.

### Possible errors

| Symptom | Cause (source) | Recovery | Procedure |
|---------|----------------|----------|-----------|
| Playbook fails on interface aggregation (« Port already in use ») | Stale interface | `[AUTO]` Purge WAN+LAN then full retry | [`interfaces.yml`](../../config/ansible/roles/pfsense/tasks/interfaces.yml) L51-85 |
| WAN cut intentionally or by mistake | Kill switch rule enabled | `[MANUAL]` | UI `http://10.2.20.100:8080` → « Restore WAN » (`POST /deactivate`) |
| Kill switch UI shows `error` | One pfSense unreachable or inconsistent states | `[MANUAL]` | Check connectivity to `10.1.98.1` and `10.2.98.1` from vm001-2 |
| `POST /activate` fails (403) | Insufficient API privileges | `[MANUAL]` | System > REST API > Settings on pfSense |
| Syslog GraphQL returns `errors` | pfSense API error | `[MANUAL]` | Re-run `pfsense_syslog`: `./run.sh --tags pfsense_syslog` |

### Kill switch semantics (actual code)

The code in [`killswitch/app.py`](../../config/ansible/roles/kibana/files/killswitch/app.py) uses the `disabled` property of the pfSense rule:

| API `/status` status | UI meaning | Network state |
|----------------------|------------|---------------|
| `active` | « WAN active » | Rule **disabled** (`disabled: true`) → normal traffic |
| `inactive` | « WAN cut » | Rule **enabled** (`disabled: false`) → Internet blocked |
| `error` | « Error or loading » | Host unreachable or desync between the two pfSense instances |

- `POST /activate` → enables the rule (`disabled: false`) → **cuts WAN**
- `POST /deactivate` → disables the rule (`disabled: true`) → **restores WAN**

### Diagnostic commands

```bash
# From vm001-2 - kill switch status
curl -s http://127.0.0.1:8080/status

# From pfSense (SSH or console)
wg show
ifconfig tun_wg0
```

### Recovery commands

```bash
# Reconfigure firewalls
cd config/ansible && ./run.sh --limit firewalls --tags pfsense

# Restore WAN via API (if UI inaccessible)
curl -X POST http://10.2.20.100:8080/deactivate
```

### References

- [`doc/software/kibana/killswitch.md`](../software/kibana/killswitch.md)
- [`config/ansible/roles/pfsense/defaults/main.yml`](../../config/ansible/roles/pfsense/defaults/main.yml) - kill switch rule definition

---

## Appendix B - Vault (secrets)

### Role in the infrastructure

HashiCorp Vault on `vm1-2` (`10.1.98.100:8200`) centralizes secrets for NetBox, Kibana, Elasticsearch, and pfSense API keys.

### Possible errors

| Symptom | Cause (source) | Recovery | Procedure |
|---------|----------------|----------|-----------|
| Vault HTTP 501 (not initialized) | First startup | `[AUTO]` Init on deploy | [`vault/tasks/main.yml`](../../config/ansible/roles/vault/tasks/main.yml) L114-126 |
| Vault HTTP 503 (sealed) | Container restart | `[AUTO]` Unseal if `/opt/services/vault/init.json` present | same L192-225 |
| `Fail if Vault token or unseal key missing` | `init.json` missing or corrupted | `[MANUAL]` | Restore `init.json` from backup or set `vault_root_token` / `vault_unseal_key` |
| `Vault is sealed, unavailable...` after unseal | Incorrect unseal key | `[MANUAL]` | Check `init.json` contents |
| `vault_*_password is not set` | Missing variable in Ansible secrets | `[MANUAL]` | Complete `host_vars/vm1-2/secret.yml` |
| `[WARNING] Vault is not available; skipping ...` | Vault down during secret write | `[AUTO]` Skip (deploy continues) | netbox, kibana, elasticsearch, pfsense_api roles |
| Vault sealed between deploys | No runtime auto-unseal | `[MANUAL]` | Re-run `./run.sh --tags vault` |

### Diagnostic commands

```bash
# On vm1-2
curl -s http://127.0.0.1:8200/v1/sys/health | jq .
docker compose -f /opt/services/vault/docker-compose.yml ps
docker compose -f /opt/services/vault/docker-compose.yml logs vault
ls -la /opt/services/vault/init.json
```

### Recovery commands

```bash
# Unseal via Ansible
cd config/ansible && ./run.sh --tags vault --limit vm1-2

# Container restart
ssh vm1-2 "cd /opt/services/vault && docker compose restart"
```

### References

- Init file: `vault_init_file: /opt/services/vault/init.json` ([`group_vars/all/vars.yml`](../../config/ansible/group_vars/all/vars.yml))

---

## Appendix C - pfSense API and keys

### Role in the infrastructure

The `pfsense_api` role installs the REST API package, generates a key per firewall, and stores it in Vault. This key is used by WireGuard, NetBox sync, and the kill switch.

### Possible errors

| Symptom | Cause (source) | Recovery | Procedure |
|---------|----------------|----------|-----------|
| `pfSense API did not respond after 150 seconds` | Port 443 not open | `[MANUAL]` | Check REST API package, restart pfSense | [`pfsense_api/tasks/main.yml`](../../config/ansible/roles/pfsense_api/tasks/main.yml) L41-55 |
| API key `REJECTED` | Expired or invalid key | `[AUTO]` File deletion + regeneration | same L71-95, [`pfsense_api_setup.py`](../../config/ansible/roles/pfsense_api/files/pfsense_api_setup.py) |
| `PfSenseAPIError` | API HTTP error | `[MANUAL]` | Check script stderr, verify admin password |
| `[WARNING] Vault is not available; skipping pfSense API key write` | Vault unreachable | `[AUTO]` Local key on pfSense retained | [`pfsense_api/tasks/main.yml`](../../config/ansible/roles/pfsense_api/tasks/main.yml) L122-127 |
| `ERROR: config file not found` (WireGuard REST) | Key file missing | `[MANUAL]` | Re-run `pfsense_api` | [`pfsense_api_wireguard_rest.py`](../../config/ansible/roles/pfsense_api/files/pfsense_api_wireguard_rest.py) |

### Diagnostic commands

```bash
# On each pfSense
cat /var/db/pfsense_api_key
echo | nc -w5 127.0.0.1 443 && echo "API port open"
```

### Recovery commands

```bash
cd config/ansible && ./run.sh --limit firewalls --tags pfsense_api
```

---

## Appendix D - WireGuard site-to-site

### Role in the infrastructure

Encrypted UDP 51820 tunnel between `pf1` and `pf001`, enabling inter-site communication (`10.1.0.0/16` ↔ `10.2.0.0/16`).

### Possible errors

| Symptom | Cause (source) | Recovery | Procedure |
|---------|----------------|----------|-----------|
| `WireGuard tunnel to ... is DOWN` | Tunnel not up | `[MANUAL]` | See matrix below | [`site_to_site.yml`](../../config/ansible/roles/wireguard/tasks/site_to_site.yml) L430-438 |
| `[ALERT]` Discord « WireGuard Tunnel Down » | wg0 interface down in pfSense logs | `[MANUAL]` | same | ElastAlert `wireguard_down.yml` |
| Peer without handshake | Wrong endpoint or public key | `[MANUAL]` | Check `secret.yml`, WAN IPs | [04-verification-depannage.md](../wireguard/04-verification-depannage.md) |
| Handshake OK, remote LAN unreachable | `allowed_ips` or VLAN rules | `[MANUAL]` | Check « Allow to remote LAN via WireGuard » rules | same |
| Vault decryption error | Ansible Vault password missing | `[MANUAL]` | `./run.sh` with `--ask-vault-pass` | same L71 |
| `<...>` placeholder in secrets | `secret.yml` not filled in | `[MANUAL]` | `wg genkey` / `wg pubkey` | same L72 |

### Common symptoms matrix

Full content from [doc/wireguard/04-verification-depannage.md](../wireguard/04-verification-depannage.md) §4.4:

| Symptom | Probable cause | Solution |
|---------|----------------|----------|
| Failed read of `/var/db/pfsense_api_key` | `pfsense_api` role not executed | Re-run with tag `pfsense_api` |
| Peer never established | Wrong endpoint or public key | Check `pfsense_*_wan_ip` and keys in `host_vars` |
| Handshake OK, no ping | Missing WAN UDP/51820 rule | Check `Allow WireGuard UDP inbound` |
| Traffic blocked to remote LAN | Private rule takes priority | WireGuard rule **before** `block private networks` |

### Recovery commands

```bash
cd config/ansible && ./run.sh --limit firewalls --tags wireguard

# Manual verification on pfSense
wg show
ping -S 10.100.0.1 10.100.0.2   # from tunnel interface
```

---

## Appendix E - NetBox and pfSense sync

### Role in the infrastructure

NetBox (IPAM) on `vm1-2` and `vm001-1`, automatically synchronized with the local pfSense via the `netbox_pfsense_sync` plugin (VLANs, interfaces, DHCP, DNS, ARP).

### Possible errors

| Symptom | Cause (source) | Recovery | Procedure |
|---------|----------------|----------|-----------|
| `Netbox did not become ready in time` | Service not started within 300 s | `[MANUAL]` | Check Docker logs, Postgres | [`netbox/tasks/main.yml`](../../config/ansible/roles/netbox/tasks/main.yml) L84-98 |
| `Could not fetch VLANs from ...` (warning) | pfSense API down | `[AUTO]` Section skipped, others continue | [`sync.py`](../../config/ansible/roles/netbox/files/plugin/netbox_pfsense_sync/sync.py) |
| Stale NetBox data | Partial sync succeeded | `[AUTO]` Retry every 300 s | [`docker-compose.yml.j2`](../../config/ansible/roles/netbox/templates/docker-compose.yml.j2) L196-200 |
| Vault lookup failed | Vault sealed or invalid credentials | `[MANUAL]` | Unseal Vault, check `vault_netbox_password` | [`sync_pfsense.py`](../../config/ansible/roles/netbox/files/plugin/netbox_pfsense_sync/management/commands/sync_pfsense.py) |
| Postgres crash | Corrupted volume | `[MANUAL]` | Restart container; **no auto restore** | healthcheck `pg_isready` |
| Redis BGSAVE error | Writes blocked | `[AUTO]` `--stop-writes-on-bgsave-error no` | docker-compose L151 |

### Diagnostic commands

```bash
# On vm1-2 or vm001-1
cd /opt/services/netbox   # or netbox_base_dir path
docker compose ps
docker compose logs netbox netbox-pfsense-sync --tail=50
docker compose logs netbox-postgres --tail=20

# Manual sync
docker compose exec netbox /opt/netbox/venv/bin/python /opt/netbox/netbox/manage.py sync_pfsense
```

### Recovery commands

```bash
cd config/ansible && ./run.sh --tags netbox

# Local restart
ssh vm1-2 "cd /opt/services/netbox && docker compose up -d --force-recreate"
```

---

## Appendix F - Elasticsearch

### Role in the infrastructure

Search engine and log storage on `vm001-2` (`10.2.20.100:9200`). Fed by Filebeat from VMs and pfSense syslog.

### Possible errors

| Symptom | Cause (source) | Recovery | Procedure |
|---------|----------------|----------|-----------|
| `[ALERT]` Cluster RED | Unassigned primary shards | `[MANUAL]` | Immediate intervention | ElastAlert `es_cluster_red.yml` |
| `[ALERT]` Cluster YELLOW | Unassigned replicas (normal on single-node) | `[MANUAL]` if persistent | Monitoring | ElastAlert `es_cluster_yellow.yml` |
| Container won't start (`vm.max_map_count`) | Insufficient sysctl | `[AUTO]` on Ansible deploy | `[MANUAL]` if started manually | [`elasticsearch/tasks/main.yml`](../../config/ansible/roles/elasticsearch/tasks/main.yml) L8-13 |
| Disk full | `esdata` volume without ILM | `[MANUAL]` | Delete old indexes | [troubleshooting.md](../software/elasticsearch/troubleshooting.md) |
| Container crash | JVM error / OOM | `[AUTO]` `restart: unless-stopped` | `[MANUAL]` if loop | docker-compose |
| No post-deploy health check | Ansible gap | `[MANUAL]` | Verify manually after deploy | - |

### Detailed procedure

See the existing runbook: **[doc/software/elasticsearch/troubleshooting.md](../software/elasticsearch/troubleshooting.md)**

```bash
curl -s http://10.2.20.100:9200/_cluster/health?pretty
cd /opt/elasticsearch && docker compose logs -f elasticsearch
cd /opt/elasticsearch && docker compose up -d --force-recreate
```

---

## Appendix G - Kibana, Filebeat, ElastAlert2

### Role in the infrastructure

- **Kibana** (`10.2.20.100:5601`): log visualization
- **Filebeat**: collection on `vm001-1`, `vm1-2` (Vault logs), pfSense syslog
- **ElastAlert2**: Discord alerts (SSH brute force, WAN blocks, ES, WireGuard)
- **Kill switch UI**: port `8080` on vm001-2

### Possible errors

| Symptom | Cause (source) | Recovery | Procedure |
|---------|----------------|----------|-----------|
| Kibana API timeout (30×5 s) | Slow or crashed service | `[AUTO]` Ansible retry | [`kibana/tasks/main.yml`](../../config/ansible/roles/kibana/tasks/main.yml) L255-263 |
| Kibana still down after deploy | No explicit `fail` | `[MANUAL]` | Check logs, restart container | - |
| Logs missing in Kibana | Filebeat `ignore_missing: true` | - | `[MANUAL]` Check source log paths | filebeat configs |
| `[ALERT]` SSH brute force | ≥5 « Failed password » / 2 min | - | `[MANUAL]` SSH investigation | `ssh_brute_force.yml` |
| `[ALERT]` pfSense block storm | ≥20 WAN blocks / 5 min | - | `[MANUAL]` Analyze pfSense logs | `pfsense_blocks.yml` |
| Kill switch container crash on startup | Invalid `PFSENSE_HOSTS` or `api_keys.json` | `[MANUAL]` | Check env and key file | [`killswitch/app.py`](../../config/ansible/roles/kibana/files/killswitch/app.py) |
| pfSense errors swallowed | `except Exception: continue` | - | `[MANUAL]` Test API manually | same L185-186 |

### Diagnostic commands

```bash
# On vm001-2
cd /opt/kibana && docker compose ps
docker compose logs kibana elastalert killswitch-ui --tail=30
curl -s http://127.0.0.1:5601/api/status | jq .status.overall.level
```

### Recovery commands

```bash
cd config/ansible && ./run.sh --tags kibana --limit vm001-2
cd config/ansible && ./run.sh --tags filebeat
```

### References

- [elastalert.md](../software/kibana/elastalert.md)
- [killswitch.md](../software/kibana/killswitch.md)

---

## Appendix H - Nginx reverse proxy

### Role in the infrastructure

Reverse proxy on `vm1-2` exposing Vault and NetBox via virtual hosts.

### Possible errors

| Symptom | Cause (source) | Recovery | Procedure |
|---------|----------------|----------|-----------|
| Deploy « successful » but proxy down | `ignore_errors: true` on health check | `[MANUAL]` | Verify manually | [`nginx_proxy/tasks/main.yml`](../../config/ansible/roles/nginx_proxy/tasks/main.yml) L46-54 |
| Backend unreachable | Vault or NetBox down | `[MANUAL]` | Fix backend first | - |

### Diagnostic commands

```bash
# On vm1-2
cd /opt/services/nginx-proxy   # nginx_proxy_base_dir
docker compose ps
curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:<port>/nginx-health
docker compose logs nginx --tail=20
```

### Recovery commands

```bash
cd config/ansible && ./run.sh --tags nginx_proxy --limit vm1-2
```

---

## Appendix I - Ansible deployment

### Role in the infrastructure

The entire infrastructure is deployed via [`config/ansible/site.yml`](../../config/ansible/site.yml) launched by [`run.sh`](../../config/ansible/run.sh).

### Possible errors

| Symptom | Cause (source) | Recovery | Procedure |
|---------|----------------|----------|-----------|
| Playbook stops immediately | `set -euo pipefail` | `[MANUAL]` | Fix error, re-run | [`run.sh`](../../config/ansible/run.sh) L2 |
| Vault decryption error | Incorrect password | `[MANUAL]` | `--ask-vault-pass` with correct password | - |
| Playbook interrupted mid-run | SSH timeout, VM reboot | `[MANUAL]` | Re-run with targeted tags | - |
| No `.retry` file | `retry_files_enabled = False` | - | Re-run manually | [`ansible.cfg`](../../config/ansible/ansible.cfg) |
| SSH agent fails | Missing key | `[MANUAL]` | Check `~/.ssh/id_ed25519_epitech_tnsa810` or `--no-ssh-agent` | [`run.sh`](../../config/ansible/run.sh) |

### Playbook recovery strategy

1. Identify the **first failed task** in Ansible output
2. Consult the corresponding appendix in this document
3. Fix the root cause
4. Re-run with `--tags` and `--limit` to narrow scope:

```bash
# Examples
./run.sh --tags vault --limit vm1-2
./run.sh --limit firewalls --tags pfsense,wireguard
./run.sh --tags netbox --limit vm1-2:vm001-1
```

---

## Appendix J - Security incidents

### Role in the infrastructure

ElastAlert2 detects suspicious behavior and notifies Discord. No corrective action is triggered automatically.

### Scenarios and responses

| Alert | Threshold | Detection | Recommended response |
|-------|-----------|-----------|----------------------|
| SSH Brute Force | ≥5 failures / 2 min | `[ALERT]` | `[MANUAL]` Identify source IP, block via pfSense, check bastion |
| pfSense Block Storm WAN | ≥20 blocks / 5 min | `[ALERT]` | `[MANUAL]` Analyze WAN logs, detect scan/attack |
| Elasticsearch RED | immediate | `[ALERT]` | `[MANUAL]` Appendix F - risk of log loss |
| WireGuard down | wg0 down log | `[ALERT]` | `[MANUAL]` Appendix D |
| Suspected WAN compromise | - | - | `[MANUAL]` Activate kill switch (`POST /activate`), investigate, restore (`POST /deactivate`) |

### Kill switch procedure for security incidents

1. Access `http://10.2.20.100:8080`
2. Click « Cut WAN » → blocks Internet on **both** sites
3. Investigate (Kibana logs, pfSense, bastion)
4. Fix the cause
5. Click « Restore WAN » → restores traffic

> The kill switch is **reversible** by design (requirement `incident_killswitch`).

### References

- ElastAlert rules: [`kibana/tasks/main.yml`](../../config/ansible/roles/kibana/tasks/main.yml) L42-175
- [elastalert.md](../software/kibana/elastalert.md)

---

## Validation checklist

- [x] 10 appendices (A–J) covering all deployed components
- [x] Full rebuild procedure via `site.yml`
- [x] `[AUTO]` / `[MANUAL]` / `[ALERT]` distinction for each scenario
- [x] Links to existing docs (WireGuard, Elasticsearch, killswitch)
- [x] Known limitations section aligned with project technical debt
