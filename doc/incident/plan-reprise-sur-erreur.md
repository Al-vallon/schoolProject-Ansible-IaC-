# Plan de reprise sur erreur

> Retour au [README incident](README.md) · Exigence `incident_recovery` · [requirements.md](../requirements/requirements.md)

Ce document décrit comment **diagnostiquer**, **récupérer** ou **reconstruire** l'infrastructure hybride multi-sites déployée via Ansible. Il est dérivé du comportement réel du code (`config/ansible/`) et des procédures de dépannage existantes.

**Légende utilisée dans tout le document :**

| Marqueur | Signification |
|----------|---------------|
| `[AUTO]` | Récupération automatique par le code (Ansible, Docker, script) |
| `[MANUEL]` | Intervention humaine requise |
| `[ALERTE]` | Détection automatique sans action corrective auto |

---

## Partie 1 — Synthèse

### 1.1 Objectif et principes

**Incident** : panne d'un service ou d'un composant (NetBox injoignable, tunnel WireGuard down, Vault sealed…). La plupart des incidents se résolvent par une reprise partielle (redémarrage, re-déploiement ciblé Ansible).

**Sinistre** : perte d'une ou plusieurs VMs, d'un site entier, ou corruption des données persistantes (Postgres NetBox, volume Elasticsearch). Nécessite une reconstruction complète ou partielle via `site.yml`.

**Ordre de priorité en cas d'incident multiple :**

1. Sécurité réseau (pare-feu, kill switch)
2. Connectivité inter-sites (WireGuard S2S)
3. Gestion des secrets (Vault)
4. Services applicatifs (NetBox, Nginx)
5. Observabilité (Elasticsearch, Kibana, Filebeat, ElastAlert2)

### 1.2 Carte d'architecture et dépendances

Machines et IPs (cf. [specifications.md](../specifications/specifications.md)) :

| Machine | IP | Services |
|---------|-----|----------|
| pf1 (pfSense vm1) | WAN `5.196.51.229` · LAN critique `10.1.98.1` | Pare-feu, VPN, DNS |
| pf001 (pfSense vm001) | WAN `5.39.122.41` · LAN critique `10.2.98.1` | Pare-feu, VPN, DNS |
| vm1-1 | `10.1.99.100` (bastion) | Bastion SSH |
| vm1-2 | `10.1.98.100` | NetBox, Vault, Nginx |
| vm001-1 | `10.2.98.100` | NetBox |
| vm001-2 | `10.2.20.100` | Kibana, Elasticsearch, Kill Switch |

```mermaid
flowchart TD
    pfSense[pfSense x2] --> pfsenseAPI[API pfSense]
    docker[Docker sur VMs] --> vault[Vault vm1-2]
    vault --> nginx[Nginx vm1-2]
    vault --> netbox[NetBox vm1-2 / vm001-1]
    pfsenseAPI --> wireguard[WireGuard S2S]
    pfsenseAPI --> netboxSync[Sync NetBox pfSense]
    elasticsearch[Elasticsearch vm001-2] --> kibana[Kibana vm001-2]
    filebeat[Filebeat] --> elasticsearch
    elastalert[ElastAlert2] --> discord[Alerte Discord]
    killswitch[Kill Switch UI] --> pfSense
```

**Ordre de déploiement** imposé par [`config/ansible/site.yml`](../../config/ansible/site.yml) :

1. pfSense (pare-feu)
2. Docker (toutes les VMs)
3. Vault → Nginx
4. pfSense API → WireGuard S2S
5. Elasticsearch + Kibana
6. NetBox
7. Filebeat + audit Vault + syslog pfSense

### 1.3 Tableau récapitulatif global

| Composant | Détection | Récupération `[AUTO]` | Action `[MANUEL]` | Annexe |
|-----------|-----------|----------------------|-------------------|--------|
| pfSense interfaces | Échec playbook Ansible | Purge interfaces stale + retry (`block/rescue`) | Relancer rôle `pfsense` | [A](#annexe-a--pfsense-pare-feu-interfaces-kill-switch) |
| Kill switch WAN | UI `error`, WAN coupé | — | Bouton « Restaurer le WAN » ou `POST /deactivate` | [A](#annexe-a--pfsense-pare-feu-interfaces-kill-switch) |
| Vault sealed | HTTP 503, playbook bloqué | Unseal au déploiement si `init.json` présent | Fournir clé unseal ou restaurer `init.json` | [B](#annexe-b--vault-secrets) |
| Vault init perdu | `ansible.builtin.fail` | — | Restauration depuis sauvegarde hors bande (non automatisée) | [B](#annexe-b--vault-secrets) |
| pfSense API | Port 443 indisponible 150 s | Régénération clé si `REJECTED` | Vérifier package REST API, relancer `pfsense_api` | [C](#annexe-c--pfsense-api-et-clés) |
| WireGuard S2S | Assert Ansible + `[ALERTE]` ElastAlert | — | Dépannage tunnel (ping, clés, règles WAN) | [D](#annexe-d--wireguard-site-à-site) |
| NetBox | Health check deploy 30×10 s | Redémarrage conteneur Docker | Relancer rôle `netbox`, vérifier Postgres | [E](#annexe-e--netbox-et-sync-pfsense) |
| Sync NetBox ↔ pfSense | Logs `warning` | Retry toutes les 300 s (boucle infinie) | Corriger API pfSense / Vault | [E](#annexe-e--netbox-et-sync-pfsense) |
| Elasticsearch | `[ALERTE]` RED/YELLOW Discord | `restart: unless-stopped`, `vm.max_map_count` | Voir [troubleshooting.md](../software/elasticsearch/troubleshooting.md) | [F](#annexe-f--elasticsearch) |
| Kibana / Filebeat | API Kibana timeout | Redémarrage conteneur | Relancer rôle `kibana` | [G](#annexe-g--kibana-filebeat-elastalert2) |
| ElastAlert2 | Alertes Discord | — | Investiguer l'incident sous-jacent | [G](#annexe-g--kibana-filebeat-elastalert2) · [J](#annexe-j--incidents-sécurité) |
| Nginx proxy | — (health check non bloquant) | Redémarrage conteneur | Vérifier manuellement `/nginx-health` | [H](#annexe-h--nginx-reverse-proxy) |
| Playbook Ansible | `set -euo pipefail` dans `run.sh` | — | Reprise par tags `--tags` | [I](#annexe-i--déploiement-ansible) |
| SSH brute force / blocks WAN | `[ALERTE]` Discord | — | Investigation, kill switch si compromission | [J](#annexe-j--incidents-sécurité) |

### 1.4 Procédure de reconstruction complète (sinistre majeur)

#### Prérequis

- Accès SSH au bastion (`vm1-1`, port `2222` via WAN `5.196.51.229`)
- Clé SSH : `~/.ssh/id_ed25519_epitech_tnsa810` (cf. [`run.sh`](../../config/ansible/run.sh))
- Mot de passe Ansible Vault (`--ask-vault-pass`)
- Fichier Vault init : `/opt/services/vault/init.json` sur `vm1-2` (cf. `vault_init_file` dans [`group_vars/all/vars.yml`](../../config/ansible/group_vars/all/vars.yml))
- Secrets WireGuard renseignés dans les `host_vars/*/secret.yml` (pas de placeholder `<...>`)

#### Commande de reconstruction

Depuis la machine de contrôle (bastion ou poste avec accès SSH) :

```bash
cd config/ansible
./run.sh
# équivalent : ansible-playbook site.yml --ask-vault-pass
```

#### Reprise partielle par tags

| Objectif | Commande |
|----------|----------|
| Vault uniquement | `./run.sh --tags vault` |
| NetBox | `./run.sh --tags netbox` |
| WireGuard S2S | `./run.sh --limit firewalls --tags wireguard` |
| Elastic + Kibana | `./run.sh --tags kibana,elasticsearch` |
| pfSense API | `./run.sh --tags pfsense_api` |
| Filebeat | `./run.sh --tags filebeat` |

#### Vérification post-reconstruction

1. Playbook Ansible terminé sans erreur
2. WireGuard : ping inter-sites (cf. [04-verification-depannage.md](../wireguard/04-verification-depannage.md))
3. NetBox accessible : `http://10.1.98.100` et `http://10.2.98.100`
4. Kibana : `http://10.2.20.100:5601`
5. Elasticsearch : `curl http://10.2.20.100:9200/_cluster/health?pretty`
6. Kill switch : `http://10.2.20.100:8080` → statut `active` (WAN normal)

### 1.5 Limites connues

Ces points ne sont **pas** couverts automatiquement par le code actuel :

- **Pas d'action corrective** après une alerte ElastAlert2 (Discord uniquement)
- **Pas de backup/restore** Postgres NetBox documenté dans le dépôt
- **Vault unseal** uniquement lors du déploiement Ansible (pas d'auto-unseal au runtime)
- **Sync NetBox** : état partiel possible (pas de transaction DB ; une section peut échouer sans annuler les autres)
- **Site distant tombé** : pas de bascule automatique vers l'autre cluster
- **Proxmox** : hors périmètre (non disponible, cf. [conventions.md](../project_management/conventions.md))
- **WireGuard utilisateurs** (phase 2) : code commenté, non déployé

---

## Partie 2 — Annexes opérationnelles

---

## Annexe A — pfSense (pare-feu, interfaces, kill switch)

### Rôle dans l'infra

Deux pare-feux pfSense (`pfsense-vm1`, `pfsense-vm001`) assurent le filtrage, le routage inter-VLAN, le tunnel WireGuard S2S et la règle d'urgence `KILL SWITCH block all WAN`.

### Erreurs possibles

| Symptôme | Cause (source) | Récupération | Procédure |
|----------|----------------|--------------|-----------|
| Playbook échoue sur agrégation interfaces (« Port already in use ») | Interface stale | `[AUTO]` Purge WAN+LAN puis retry complet | [`interfaces.yml`](../../config/ansible/roles/pfsense/tasks/interfaces.yml) L51-85 |
| WAN coupé volontairement ou par erreur | Règle kill switch activée | `[MANUEL]` | UI `http://10.2.20.100:8080` → « Restaurer le WAN » (`POST /deactivate`) |
| Kill switch UI affiche `error` | Un pfSense injoignable ou états incohérents | `[MANUEL]` | Vérifier connectivité vers `10.1.98.1` et `10.2.98.1` depuis vm001-2 |
| `POST /activate` échoue (403) | Privilèges API insuffisants | `[MANUEL]` | System > REST API > Settings sur pfSense |
| Syslog GraphQL renvoie `errors` | Erreur API pfSense | `[MANUEL]` | Relancer `pfsense_syslog` : `./run.sh --tags pfsense_syslog` |

### Sémantique du kill switch (code réel)

Le code dans [`killswitch/app.py`](../../config/ansible/roles/kibana/files/killswitch/app.py) utilise la propriété `disabled` de la règle pfSense :

| Statut API `/status` | Signification UI | État réseau |
|---------------------|------------------|-------------|
| `active` | « WAN actif » | Règle **désactivée** (`disabled: true`) → trafic normal |
| `inactive` | « WAN coupé » | Règle **activée** (`disabled: false`) → Internet bloqué |
| `error` | « Erreur ou chargement » | Hôte injoignable ou désynchronisation entre les deux pfSense |

- `POST /activate` → active la règle (`disabled: false`) → **coupe le WAN**
- `POST /deactivate` → désactive la règle (`disabled: true`) → **restaure le WAN**

### Commandes de diagnostic

```bash
# Depuis vm001-2 — statut kill switch
curl -s http://127.0.0.1:8080/status

# Depuis pfSense (SSH ou console)
wg show
ifconfig tun_wg0
```

### Commandes de reprise

```bash
# Reconfigurer les pare-feux
cd config/ansible && ./run.sh --limit firewalls --tags pfsense

# Restaurer le WAN via API (si UI inaccessible)
curl -X POST http://10.2.20.100:8080/deactivate
```

### Références

- [`doc/software/kibana/killswitch.md`](../software/kibana/killswitch.md)
- [`config/ansible/roles/pfsense/defaults/main.yml`](../../config/ansible/roles/pfsense/defaults/main.yml) — définition règle kill switch

---

## Annexe B — Vault (secrets)

### Rôle dans l'infra

HashiCorp Vault sur `vm1-2` (`10.1.98.100:8200`) centralise les secrets pour NetBox, Kibana, Elasticsearch et les clés API pfSense.

### Erreurs possibles

| Symptôme | Cause (source) | Récupération | Procédure |
|----------|----------------|--------------|-----------|
| Vault HTTP 501 (non initialisé) | Premier démarrage | `[AUTO]` Init au deploy | [`vault/tasks/main.yml`](../../config/ansible/roles/vault/tasks/main.yml) L114-126 |
| Vault HTTP 503 (sealed) | Redémarrage conteneur | `[AUTO]` Unseal si `/opt/services/vault/init.json` présent | idem L192-225 |
| `Fail if Vault token or unseal key missing` | `init.json` absent ou corrompu | `[MANUEL]` | Restaurer `init.json` depuis sauvegarde ou définir `vault_root_token` / `vault_unseal_key` |
| `Vault is sealed, unavailable...` après unseal | Clé unseal incorrecte | `[MANUEL]` | Vérifier contenu de `init.json` |
| `vault_*_password is not set` | Variable manquante dans secrets Ansible | `[MANUEL]` | Compléter `host_vars/vm1-2/secret.yml` |
| `[WARNING] Vault is not available; skipping ...` | Vault down lors écriture secrets | `[AUTO]` Skip (deploy continue) | Rôles netbox, kibana, elasticsearch, pfsense_api |
| Vault sealed entre deux deploys | Pas d'auto-unseal runtime | `[MANUEL]` | Relancer `./run.sh --tags vault` |

### Commandes de diagnostic

```bash
# Sur vm1-2
curl -s http://127.0.0.1:8200/v1/sys/health | jq .
docker compose -f /opt/services/vault/docker-compose.yml ps
docker compose -f /opt/services/vault/docker-compose.yml logs vault
ls -la /opt/services/vault/init.json
```

### Commandes de reprise

```bash
# Unseal via Ansible
cd config/ansible && ./run.sh --tags vault --limit vm1-2

# Redémarrage conteneur
ssh vm1-2 "cd /opt/services/vault && docker compose restart"
```

### Références

- Fichier init : `vault_init_file: /opt/services/vault/init.json` ([`group_vars/all/vars.yml`](../../config/ansible/group_vars/all/vars.yml))

---

## Annexe C — pfSense API et clés

### Rôle dans l'infra

Le rôle `pfsense_api` installe le package REST API, génère une clé par pare-feu et la stocke dans Vault. Cette clé est utilisée par WireGuard, le sync NetBox et le kill switch.

### Erreurs possibles

| Symptôme | Cause (source) | Récupération | Procédure |
|----------|----------------|--------------|-----------|
| `pfSense API did not respond after 150 seconds` | Port 443 non ouvert | `[MANUEL]` | Vérifier package REST API, relancer pfSense | [`pfsense_api/tasks/main.yml`](../../config/ansible/roles/pfsense_api/tasks/main.yml) L41-55 |
| Clé API `REJECTED` | Clé expirée ou invalide | `[AUTO]` Suppression fichier + régénération | idem L71-95, [`pfsense_api_setup.py`](../../config/ansible/roles/pfsense_api/files/pfsense_api_setup.py) |
| `PfSenseAPIError` | Erreur HTTP API | `[MANUEL]` | Consulter stderr du script, vérifier mot de passe admin |
| `[WARNING] Vault is not available; skipping pfSense API key write` | Vault injoignable | `[AUTO]` Clé locale sur pfSense conservée | [`pfsense_api/tasks/main.yml`](../../config/ansible/roles/pfsense_api/tasks/main.yml) L122-127 |
| `ERROR: config file not found` (WireGuard REST) | Fichier clé absent | `[MANUEL]` | Relancer `pfsense_api` | [`pfsense_api_wireguard_rest.py`](../../config/ansible/roles/pfsense_api/files/pfsense_api_wireguard_rest.py) |

### Commandes de diagnostic

```bash
# Sur chaque pfSense
cat /var/db/pfsense_api_key
echo | nc -w5 127.0.0.1 443 && echo "API port open"
```

### Commandes de reprise

```bash
cd config/ansible && ./run.sh --limit firewalls --tags pfsense_api
```

---

## Annexe D — WireGuard site-à-site

### Rôle dans l'infra

Tunnel chiffré UDP 51820 entre `pf1` et `pf001`, permettant la communication inter-sites (`10.1.0.0/16` ↔ `10.2.0.0/16`).

### Erreurs possibles

| Symptôme | Cause (source) | Récupération | Procédure |
|----------|----------------|--------------|-----------|
| `WireGuard tunnel to ... is DOWN` | Tunnel non monté | `[MANUEL]` | Voir matrice ci-dessous | [`site_to_site.yml`](../../config/ansible/roles/wireguard/tasks/site_to_site.yml) L430-438 |
| `[ALERTE]` Discord « WireGuard Tunnel Down » | Interface wg0 down dans logs pfSense | `[MANUEL]` | idem | ElastAlert `wireguard_down.yml` |
| Peer sans handshake | Endpoint ou clé publique erronée | `[MANUEL]` | Vérifier `secret.yml`, IPs WAN | [04-verification-depannage.md](../wireguard/04-verification-depannage.md) |
| Handshake OK, LAN distant injoignable | `allowed_ips` ou règles VLAN | `[MANUEL]` | Vérifier règles « Allow to remote LAN via WireGuard » | idem |
| Erreur déchiffrement Vault | Mot de passe Ansible Vault absent | `[MANUEL]` | `./run.sh` avec `--ask-vault-pass` | idem L71 |
| Placeholder `<...>` dans secrets | `secret.yml` non renseigné | `[MANUEL]` | `wg genkey` / `wg pubkey` | idem L72 |

### Matrice symptômes fréquents

Reprise intégrale de [doc/wireguard/04-verification-depannage.md](../wireguard/04-verification-depannage.md) §4.4 :

| Symptôme | Cause probable | Solution |
|----------|----------------|----------|
| Échec lecture `/var/db/pfsense_api_key` | Rôle `pfsense_api` non exécuté | Relancer avec tag `pfsense_api` |
| Peer jamais établi | Mauvais endpoint ou clé publique | Vérifier `pfsense_*_wan_ip` et clés dans `host_vars` |
| Handshake OK, pas de ping | Règle WAN UDP/51820 absente | Vérifier `Allow WireGuard UDP inbound` |
| Trafic bloqué vers LAN distant | Règle privée prioritaire | Règle WireGuard **avant** `block private networks` |

### Commandes de reprise

```bash
cd config/ansible && ./run.sh --limit firewalls --tags wireguard

# Vérification manuelle sur pfSense
wg show
ping -S 10.100.0.1 10.100.0.2   # depuis interface tunnel
```

---

## Annexe E — NetBox et sync pfSense

### Rôle dans l'infra

NetBox (IPAM) sur `vm1-2` et `vm001-1`, synchronisé automatiquement avec le pfSense local via le plugin `netbox_pfsense_sync` (VLANs, interfaces, DHCP, DNS, ARP).

### Erreurs possibles

| Symptôme | Cause (source) | Récupération | Procédure |
|----------|----------------|--------------|-----------|
| `Netbox did not become ready in time` | Service pas démarré en 300 s | `[MANUEL]` | Vérifier logs Docker, Postgres | [`netbox/tasks/main.yml`](../../config/ansible/roles/netbox/tasks/main.yml) L84-98 |
| `Could not fetch VLANs from ...` (warning) | API pfSense down | `[AUTO]` Section skippée, autres continuent | [`sync.py`](../../config/ansible/roles/netbox/files/plugin/netbox_pfsense_sync/sync.py) |
| Données NetBox obsolètes | Sync partiel réussi | `[AUTO]` Retry toutes les 300 s | [`docker-compose.yml.j2`](../../config/ansible/roles/netbox/templates/docker-compose.yml.j2) L196-200 |
| Vault lookup échoué | Vault sealed ou credentials invalides | `[MANUEL]` | Unseal Vault, vérifier `vault_netbox_password` | [`sync_pfsense.py`](../../config/ansible/roles/netbox/files/plugin/netbox_pfsense_sync/management/commands/sync_pfsense.py) |
| Postgres crash | Volume corrompu | `[MANUEL]` | Redémarrer conteneur ; **pas de restore auto** | healthcheck `pg_isready` |
| Redis erreur BGSAVE | Écritures bloquées | `[AUTO]` `--stop-writes-on-bgsave-error no` | docker-compose L151 |

### Commandes de diagnostic

```bash
# Sur vm1-2 ou vm001-1
cd /opt/services/netbox   # ou chemin netbox_base_dir
docker compose ps
docker compose logs netbox netbox-pfsense-sync --tail=50
docker compose logs netbox-postgres --tail=20

# Sync manuel
docker compose exec netbox /opt/netbox/venv/bin/python /opt/netbox/netbox/manage.py sync_pfsense
```

### Commandes de reprise

```bash
cd config/ansible && ./run.sh --tags netbox

# Redémarrage local
ssh vm1-2 "cd /opt/services/netbox && docker compose up -d --force-recreate"
```

---

## Annexe F — Elasticsearch

### Rôle dans l'infra

Moteur de recherche et stockage des logs sur `vm001-2` (`10.2.20.100:9200`). Alimenté par Filebeat depuis les VMs et syslog pfSense.

### Erreurs possibles

| Symptôme | Cause (source) | Récupération | Procédure |
|----------|----------------|--------------|-----------|
| `[ALERTE]` Cluster RED | Shards primaires non assignés | `[MANUEL]` | Intervention immédiate | ElastAlert `es_cluster_red.yml` |
| `[ALERTE]` Cluster YELLOW | Répliques non assignées (normal en single-node) | `[MANUEL]` si persistant | Surveillance | ElastAlert `es_cluster_yellow.yml` |
| Conteneur ne démarre pas (`vm.max_map_count`) | Sysctl insuffisant | `[AUTO]` au deploy Ansible | `[MANUEL]` si lancé à la main | [`elasticsearch/tasks/main.yml`](../../config/ansible/roles/elasticsearch/tasks/main.yml) L8-13 |
| Disque plein | Volume `esdata` sans ILM | `[MANUEL]` | Supprimer vieux index | [troubleshooting.md](../software/elasticsearch/troubleshooting.md) |
| Conteneur crash | Erreur JVM / OOM | `[AUTO]` `restart: unless-stopped` | `[MANUEL]` si boucle | docker-compose |
| Pas de health check post-deploy | Lacune Ansible | `[MANUEL]` | Vérifier manuellement après deploy | — |

### Procédure détaillée

Voir le runbook existant : **[doc/software/elasticsearch/troubleshooting.md](../software/elasticsearch/troubleshooting.md)**

```bash
curl -s http://10.2.20.100:9200/_cluster/health?pretty
cd /opt/elasticsearch && docker compose logs -f elasticsearch
cd /opt/elasticsearch && docker compose up -d --force-recreate
```

---

## Annexe G — Kibana, Filebeat, ElastAlert2

### Rôle dans l'infra

- **Kibana** (`10.2.20.100:5601`) : visualisation des logs
- **Filebeat** : collecte sur `vm001-1`, `vm1-2` (logs Vault), syslog pfSense
- **ElastAlert2** : alertes Discord (SSH brute force, blocks WAN, ES, WireGuard)
- **Kill switch UI** : port `8080` sur vm001-2

### Erreurs possibles

| Symptôme | Cause (source) | Récupération | Procédure |
|----------|----------------|--------------|-----------|
| Kibana API timeout (30×5 s) | Service lent ou crash | `[AUTO]` Retry Ansible | [`kibana/tasks/main.yml`](../../config/ansible/roles/kibana/tasks/main.yml) L255-263 |
| Kibana toujours down après deploy | Pas de `fail` explicite | `[MANUEL]` | Vérifier logs, relancer conteneur | — |
| Logs absents dans Kibana | Filebeat `ignore_missing: true` | — | `[MANUEL]` Vérifier chemins logs source | filebeat configs |
| `[ALERTE]` SSH brute force | ≥5 « Failed password » / 2 min | — | `[MANUEL]` Investigation SSH | `ssh_brute_force.yml` |
| `[ALERTE]` pfSense block storm | ≥20 blocks WAN / 5 min | — | `[MANUEL]` Analyser logs pfSense | `pfsense_blocks.yml` |
| Kill switch conteneur crash au démarrage | `PFSENSE_HOSTS` ou `api_keys.json` invalides | `[MANUEL]` | Vérifier env et fichier clés | [`killswitch/app.py`](../../config/ansible/roles/kibana/files/killswitch/app.py) |
| Erreurs pfSense avalées | `except Exception: continue` | — | `[MANUEL]` Tester API manuellement | idem L185-186 |

### Commandes de diagnostic

```bash
# Sur vm001-2
cd /opt/kibana && docker compose ps
docker compose logs kibana elastalert killswitch-ui --tail=30
curl -s http://127.0.0.1:5601/api/status | jq .status.overall.level
```

### Commandes de reprise

```bash
cd config/ansible && ./run.sh --tags kibana --limit vm001-2
cd config/ansible && ./run.sh --tags filebeat
```

### Références

- [elastalert.md](../software/kibana/elastalert.md)
- [killswitch.md](../software/kibana/killswitch.md)

---

## Annexe H — Nginx reverse proxy

### Rôle dans l'infra

Reverse proxy sur `vm1-2` exposant Vault et NetBox via des virtual hosts.

### Erreurs possibles

| Symptôme | Cause (source) | Récupération | Procédure |
|----------|----------------|--------------|-----------|
| Deploy « réussi » mais proxy down | `ignore_errors: true` sur health check | `[MANUEL]` | Vérifier manuellement | [`nginx_proxy/tasks/main.yml`](../../config/ansible/roles/nginx_proxy/tasks/main.yml) L46-54 |
| Backend injoignable | Vault ou NetBox down | `[MANUEL]` | Réparer le backend d'abord | — |

### Commandes de diagnostic

```bash
# Sur vm1-2
cd /opt/services/nginx-proxy   # nginx_proxy_base_dir
docker compose ps
curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:<port>/nginx-health
docker compose logs nginx --tail=20
```

### Commandes de reprise

```bash
cd config/ansible && ./run.sh --tags nginx_proxy --limit vm1-2
```

---

## Annexe I — Déploiement Ansible

### Rôle dans l'infra

Toute l'infrastructure est déployée via [`config/ansible/site.yml`](../../config/ansible/site.yml) lancé par [`run.sh`](../../config/ansible/run.sh).

### Erreurs possibles

| Symptôme | Cause (source) | Récupération | Procédure |
|----------|----------------|--------------|-----------|
| Playbook s'arrête immédiatement | `set -euo pipefail` | `[MANUEL]` | Corriger l'erreur, relancer | [`run.sh`](../../config/ansible/run.sh) L2 |
| Erreur déchiffrement Vault | Mot de passe incorrect | `[MANUEL]` | `--ask-vault-pass` avec bon mot de passe | — |
| Playbook interrompu à mi-chemin | Timeout SSH, VM reboot | `[MANUEL]` | Relancer avec tags ciblés | — |
| Pas de fichier `.retry` | `retry_files_enabled = False` | — | Relancer manuellement | [`ansible.cfg`](../../config/ansible/ansible.cfg) |
| SSH agent échoue | Clé absente | `[MANUEL]` | Vérifier `~/.ssh/id_ed25519_epitech_tnsa810` ou `--no-ssh-agent` | [`run.sh`](../../config/ansible/run.sh) |

### Stratégie de reprise playbook

1. Identifier la **première tâche en échec** dans la sortie Ansible
2. Consulter l'annexe correspondante dans ce document
3. Corriger la cause racine
4. Relancer avec `--tags` et `--limit` pour limiter la portée :

```bash
# Exemples
./run.sh --tags vault --limit vm1-2
./run.sh --limit firewalls --tags pfsense,wireguard
./run.sh --tags netbox --limit vm1-2:vm001-1
```

---

## Annexe J — Incidents sécurité

### Rôle dans l'infra

ElastAlert2 détecte les comportements suspects et notifie Discord. Aucune action corrective n'est déclenchée automatiquement.

### Scénarios et réponses

| Alerte | Seuil | Détection | Réponse recommandée |
|--------|-------|-----------|---------------------|
| SSH Brute Force | ≥5 échecs / 2 min | `[ALERTE]` | `[MANUEL]` Identifier IP source, bloquer via pfSense, vérifier bastion |
| pfSense Block Storm WAN | ≥20 blocks / 5 min | `[ALERTE]` | `[MANUEL]` Analyser logs WAN, détecter scan/attaque |
| Elasticsearch RED | immédiat | `[ALERTE]` | `[MANUEL]` Annexe F — risque perte de logs |
| WireGuard down | log wg0 down | `[ALERTE]` | `[MANUEL]` Annexe D |
| Compromission suspectée WAN | — | — | `[MANUEL]` Activer kill switch (`POST /activate`), investiguer, restaurer (`POST /deactivate`) |

### Procédure kill switch en cas d'incident sécurité

1. Accéder à `http://10.2.20.100:8080`
2. Cliquer « Couper le WAN » → bloque Internet sur **les deux** sites
3. Investiguer (logs Kibana, pfSense, bastion)
4. Corriger la cause
5. Cliquer « Restaurer le WAN » → rétablit le trafic

> Le kill switch est **réversible** par conception (exigence `incident_killswitch`).

### Références

- Règles ElastAlert : [`kibana/tasks/main.yml`](../../config/ansible/roles/kibana/tasks/main.yml) L42-175
- [elastalert.md](../software/kibana/elastalert.md)

---

## Checklist de validation

- [x] 10 annexes (A–J) couvrant tous les composants déployés
- [x] Procédure de rebuild complet via `site.yml`
- [x] Distinction `[AUTO]` / `[MANUEL]` / `[ALERTE]` pour chaque scénario
- [x] Liens vers docs existantes (WireGuard, Elasticsearch, killswitch)
- [x] Section limites connues alignée avec la dette technique du projet
