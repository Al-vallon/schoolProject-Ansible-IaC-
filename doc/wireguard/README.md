# Documentation WireGuard

Cette documentation décrit comment WireGuard est utilisé, déployé et configuré
dans le projet (tunnel **site-à-site** entre les deux pfSense).

## Vue d'ensemble (en une minute)

Le projet relie **deux sites** distants, chacun protégé par un pare-feu pfSense :

- **Site maître** : `pfsense-vm1` — LAN `10.1.0.0/16`
- **Site esclave** : `pfsense-vm001` — LAN `10.2.0.0/16`

Pour que les machines d'un site puissent communiquer **de façon chiffrée** avec
les machines de l'autre site en passant par Internet, on monte un **tunnel VPN
WireGuard de pfSense à pfSense** (« site-à-site »).

```
   Site maître (10.1.0.0/16)                Site esclave (10.2.0.0/16)
   ┌──────────────────────┐                 ┌──────────────────────┐
   │   pfsense-vm1         │   tunnel chiffré │   pfsense-vm001       │
   │   WAN 5.196.51.229    │◀═══════════════▶│   WAN 5.39.122.41     │
   │   tunnel 10.100.0.1   │   UDP 51820     │   tunnel 10.100.0.2   │
   └──────────────────────┘   10.100.0.0/24  └──────────────────────┘
```

Tout est **automatisé via Ansible** : installation du paquet WireGuard,
création du tunnel, des peers, de l'interface, des règles de pare-feu et des
routes, puis vérification que le tunnel est bien monté.

## Sommaire

1. [Architecture et fonctionnement](01-architecture-fonctionnement.md)
   — ce qui se passe, en termes simples.
2. [Déploiement avec Ansible](02-deploiement-ansible.md)
   — rôle, playbook, ordre des opérations, commandes.
3. [Clés, adresses de tunnel et peers](03-cles-adresses-peers.md)
   — génération des clés, où sont définies les adresses et les peers.
4. [Vérification et dépannage](04-verification-depannage.md)
   — comment vérifier que ça marche et résoudre les problèmes courants.

## Où se trouvent les fichiers

| Élément | Chemin |
|---------|--------|
| Rôle Ansible WireGuard | `config/ansible/roles/wireguard/` |
| Tâches site-à-site | `config/ansible/roles/wireguard/tasks/site_to_site.yml` |
| Installation du paquet | `config/ansible/roles/wireguard/tasks/install.yml` |
| Règles de pare-feu liées | `config/ansible/group_vars/all/wireguard.yml` |
| Variables par pare-feu | `config/ansible/host_vars/pfsense-vm1/vars.yml` et `.../pfsense-vm001/vars.yml` |
| Clés privées/publiques (chiffrées) | `config/ansible/host_vars/<pare-feu>/secret.yml` |
| Playbook principal | `config/ansible/site.yml` |
