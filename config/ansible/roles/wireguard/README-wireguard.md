# WireGuard sur pfSense via Ansible

## 1. Ce que fait le rôle
- Installe le package WireGuard sur pfSense.
- Configure le tunnel **site-à-site** (`wg0` / `tun_wg0`, interface `opt6`) entre les deux pfSense.
<!-- - Configure le tunnel **accès utilisateurs / réseaux autorisés** (`wg1` / `tun_wg1`, interface `opt7`) sur chaque site (ports distincts). -->
- Réapplique les règles firewall agrégées du rôle `pfsense` (WAN UDP, tunnel, accès distant).

## 1bis. Correspondance avec l’architecture (schéma Proxmox / VLANs)
| Élément du schéma | Implémentation Ansible |
|-------------------|-------------------------|
| WireGuard site-à-site (liaison bleue inter-sites) | `wg0`, UDP **51820**, réseau `10.100.0.0/24`, peers avec `allowed_ips` incluant le LAN distant (`10.1.0.0/16` ↔ `10.2.0.0/16`, aligné sur `proxmox_site_lan` dans l’inventory). |
<!-- | WireGuard « réseaux autorisés » / admin | **Deux** tunnels d’accès (un par pfSense), pas une VM hub séparée : `wg1` sur **pfsense-vm1** (UDP **51821**, `10.101.0.0/24`) et sur **pfsense-vm001** (UDP **51822**, `10.102.0.0/24`). Les règles `wireguard_remote_access_firewall_rules` autorisent le client vers le LAN local et l’autre site **via** le tunnel site-à-site. | -->
| pfSense + VLANs 98 / 99 | Routage / pare-feu côté rôle `pfsense` ; les flux VPN aboutissent aux réseaux `10.1.0.0/16` et `10.2.0.0/16` selon le site. |

## 2. Variables à renseigner
- Secrets par firewall:
	- `config/ansible/host_vars/pfsense-vm1/wireguard_secret.yml`
	- `config/ansible/host_vars/pfsense-vm001/wireguard_secret.yml`
- Paramètres globaux site-to-site:
	- `config/ansible/group_vars/all/wireguard.yml`
- Adresse tunnel locale par firewall:
	- `config/ansible/host_vars/pfsense-vm1/vars.yml` (`wireguard_local_tunnel_address`)
	- `config/ansible/host_vars/pfsense-vm001/vars.yml` (`wireguard_local_tunnel_address`)

## 3. Modèle de configuration actuel (site-à-site)
- Tunnels pfSense: **`wg0`** (site-à-site), **`wg1`** (accès utilisateur).
- Port d’écoute site-à-site: **51820** (UDP).
- Réseau tunnel site-à-site: `10.100.0.0/24`.
- Adresses **/32** sur le tunnel (une adresse par extrémité):
	- `pfsense-vm1`: `10.100.0.1/32`
	- `pfsense-vm001`: `10.100.0.2/32`
- LAN annoncés aux peers site-à-site:
	- site maître: `10.1.0.0/16`
	- site esclave: `10.2.0.0/16`
- Endpoint des peers: **IP WAN** de l’autre firewall (`pfsense_wan_ip` / hostvars), telle que définie dans les variables d’inventory.

<!--
## 3bis. Accès utilisateur WireGuard
- **pfsense-vm1**: port **51821**, tunnel `10.101.0.0/24`, interface `opt7` / `tun_wg1`.
- **pfsense-vm001**: port **51822**, tunnel `10.102.0.0/24`, interface `opt7` / `tun_wg1`.
- Les peers et les règles firewall sont définis dans les `host_vars` du firewall.
- Déploiement via la REST API pfSense et la clé API générée par le rôle `pfsense_api` (playbook `site.yml`: `pfsense_api` avant `wireguard`).
- Tâches dédiées: `roles/wireguard/tasks/user_access.yml`.
-->


## 4. Chiffrement des clés (Vault)
Ne pas laisser les clés privées en clair. Chiffrer au minimum les fichiers:
- `config/ansible/host_vars/pfsense-vm1/wireguard_secret.yml`
- `config/ansible/host_vars/pfsense-vm001/wireguard_secret.yml`

Exemple:

```bash
ansible-vault encrypt config/ansible/host_vars/pfsense-vm1/wireguard_secret.yml
ansible-vault encrypt config/ansible/host_vars/pfsense-vm001/wireguard_secret.yml
```

## 5. Déploiement

```bash
cd config/ansible
ansible-playbook site.yml --limit firewalls --tags wireguard
```

## 6. Validation
- Relancer la même commande une deuxième fois (idempotence: pas de changement attendu).
- Vérifier côté pfSense:
	- package WireGuard installé
	- tunnel actif
	- peer établi
	- compteurs RX/TX qui augmentent
- Tester la connectivité inter-sites (ping/SSH) entre `10.1.0.0/16` et `10.2.0.0/16`.

## 7. Dépannage rapide
- Erreur placeholder (`<...>`) dans les clés: compléter `wireguard_secret.yml`.
- Peer non établi:
	- vérifier les IP WAN utilisées comme endpoint (`pfsense_*_wan_ip`)
	- vérifier clé publique distante
	- vérifier règle WAN UDP/51820
- Pas d’accès LAN distant:
	- vérifier `allowed_ips`
	- vérifier règles WireGuard et VLAN dans le firewall pfSense.
