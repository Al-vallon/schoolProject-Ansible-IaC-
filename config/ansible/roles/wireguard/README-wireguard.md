# WireGuard sur pfSense via Ansible

## 1. Ce que fait le rôle
- Installe le package WireGuard sur pfSense.
- Configure le tunnel WireGuard et les peers site-to-site.
- Configure aussi le tunnel WireGuard d'acces utilisateur pour chaque site pfSense.
- Ajoute les règles firewall WAN (UDP/51820), WireGuard et VLAN nécessaires.

## 2. Variables à renseigner
- Secrets par firewall:
	- `config/ansible/host_vars/pfsense-vm1/wireguard_secret.yml`
	- `config/ansible/host_vars/pfsense-vm001/wireguard_secret.yml`
- Paramètres globaux site-to-site:
	- `config/ansible/group_vars/all/wireguard.yml`
- Adresse tunnel locale par firewall:
	- `config/ansible/host_vars/pfsense-vm1/vars.yml` (`wireguard_local_tunnel_address`)
	- `config/ansible/host_vars/pfsense-vm001/vars.yml` (`wireguard_local_tunnel_address`)

## 3. Modèle de configuration actuel
- Tunnel logique: `wg_tun`.
- Port d'écoute: `51820`.
- Réseau tunnel: `10.100.0.0/24`.
- Adresses locales:
	- `pfsense-vm1`: `10.100.0.1/24`
	- `pfsense-vm001`: `10.100.0.2/24`
- LAN annoncés en site-to-site:
	- site 1: `10.1.0.0/16`
	- site 2: `10.2.0.0/16`
- Endpoint peer: FQDN/DDNS si `wireguard_endpoint_fqdn` existe, sinon IP WAN.

## 3bis. Acces utilisateur WireGuard
- pfsennse-vm1: port `51821`, tunnel `10.101.0.0/24`, interface `opt7` / `tun_wg1`.
- pfsense-vm001: port `51822`, tunnel `10.102.0.0/24`, interface `opt7` / `tun_wg1`.
- Les peers et les regles firewall sont definis dans les `host_vars` du firewall.
- Le deploiement utilise aussi la REST API pfSense via la cle API deja generee et stockee pour le role `pfsense_api`.
- Le deploiement passe par un second fichier de taches dedie a la phase utilisateur.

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
	- vérifier endpoint WAN/FQDN
	- vérifier clé publique distante
	- vérifier règle WAN UDP/51820
- Pas d’accès LAN distant:
	- vérifier `allowed_ips`
	- vérifier règles WireGuard et VLAN dans le firewall pfSense.
