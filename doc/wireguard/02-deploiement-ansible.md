# 2. Déploiement avec Ansible

Tout WireGuard est déployé automatiquement via le rôle Ansible
`config/ansible/roles/wireguard/`, qui pilote pfSense **à distance via son API
REST/GraphQL** (pfSense 2.8.1+). Aucune configuration manuelle dans l'interface
web n'est nécessaire.

## 2.1 Pré-requis : la clé d'API pfSense

Le rôle WireGuard a besoin d'une **clé d'API pfSense** pour parler à
l'API. Cette clé est générée par le rôle `pfsense_api`, qui s'exécute **avant**
WireGuard dans le playbook, et qui dépose la clé sur le pare-feu dans le fichier
`/var/db/pfsense_api_key`.

C'est visible dans l'ordre des plays de `config/ansible/site.yml` :

```text
1. pfsense       (configuration de base du pare-feu)
2. docker        (VMs)
3. vault         (coffre à secrets)
4. pfsense_api   ← génère la clé d'API et la dépose sur le pfSense
5. wireguard     ← utilise cette clé pour monter le tunnel
6. kibana / elasticsearch / netbox
```

La toute première tâche du rôle WireGuard lit cette clé :

```yaml
- name: Read pfSense API key from host
  ansible.builtin.raw: cat /var/db/pfsense_api_key
  register: wireguard_pfsense_api_key_raw
```

## 2.2 Structure du rôle

```text
roles/wireguard/
├── defaults/main.yml        # variables par défaut du rôle
├── tasks/
│   ├── main.yml             # orchestration (appelle install puis site_to_site)
│   ├── install.yml          # installe le paquet pfSense-pkg-WireGuard
│   ├── site_to_site.yml     # toute la configuration du tunnel S2S (cœur du rôle)
│   └── user_access.yml      # accès "utilisateur" (wg1) — désactivé pour l'instant
└── README-wireguard.md
```

`tasks/main.yml` enchaîne deux étapes :

```yaml
- include_tasks: install.yml          # 1. installer le paquet
- include_tasks: site_to_site.yml     # 2. configurer le tunnel
```

## 2.3 Étape 1 — Installation du paquet (`install.yml`)

Sur chaque pfSense, le paquet WireGuard est (ré)installé proprement :

1. Suppression éventuelle du paquet existant (`pkg delete pfSense-pkg-WireGuard`).
2. Installation : `pkg install -y pfSense-pkg-WireGuard`.
3. Vérification que le binaire `wg` est disponible.

## 2.4 Étape 2 — Configuration du tunnel (`site_to_site.yml`)

C'est le cœur du rôle. Il fonctionne en mode « **on nettoie tout, puis on
recrée tout** », ce qui le rend rejouable (idempotent du point de vue du
résultat). Les opérations sont faites via l'API pfSense (REST pour la création,
GraphQL pour les lectures et certaines suppressions/mises à jour que REST
n'expose pas).

Déroulé complet :

| # | Étape | Comment |
|---|-------|---------|
| 0 | Lecture de la clé d'API | `cat /var/db/pfsense_api_key` |
| 1 | Inventaire de l'existant | GraphQL : liste les tunnels, peers, interfaces |
| 2 | Nettoyage | Supprime peers → interface `tun_wg0` → tunnels → gateways `WG_GW_*` → routes statiques « WireGuard peer » |
| 3 | Création du tunnel | REST `POST /vpn/wireguard/tunnel/` (clé privée, port, adresse, masque) |
| 4 | Activation de WireGuard | GraphQL `updateVpnWireguardSettings(enable: true, apply: true)` |
| 5 | Création des peers | REST `POST /vpn/wireguard/peer/` pour chaque peer (clé publique, endpoint, port, `allowed_ips`, keepalive 25s) |
| 6 | Application | REST `POST /vpn/wireguard/apply/` |
| 7 | Assignation de l'interface | GraphQL `createInterface(...)` → crée l'interface `S2S_WireGuard` avec l'IP du tunnel |
| 8 | Règles de pare-feu | Autorise le trafic sur l'interface tunnel + l'UDP 51820 entrant sur le WAN |
| 9 | Routes statiques | `route add` vers l'IP /32 du peer et vers le LAN distant |
| 10 | Vérification | `POST /diagnostics/ping/` vers l'IP de tunnel du peer, puis `assert` que le ping répond |

> **Pourquoi un mélange REST + GraphQL ?** Certaines opérations ne sont pas
> exposées (ou sont boguées) en REST sur pfSense : par exemple `GET /tunnels`
> renvoie vide quand l'interface est assignée, NGINX interdit la route `PATCH`,
> et REST n'expose pas les interfaces de tunnel. GraphQL est donc utilisé pour
> ces cas. Ces choix sont documentés en commentaires dans le fichier.

### Détail de la création du tunnel

```yaml
- name: Create WireGuard tunnel
  ansible.builtin.uri:
    url: "https://{{ pfsense_wan_ip }}/api/v2/vpn/wireguard/tunnel/"
    method: POST
    body:
      enabled: true
      descr: "{{ wireguard.description }}"
      listenport: "{{ wireguard.listen_port | string }}"
      privatekey: "{{ wireguard.private_key }}"
      addresses:
        - address: "{{ wireguard.address }}"   # ex : 10.100.0.1
          mask: "{{ wireguard.mask | int }}"   # ex : 30
```

### Détail de la création des peers

```yaml
- name: Create WireGuard site-to-site peers
  ansible.builtin.uri:
    url: "https://{{ pfsense_wan_ip }}/api/v2/vpn/wireguard/peer/"
    method: POST
    body:
      enabled: true
      tun: "{{ wireguard_new_tunnel.name }}"
      endpoint: "{{ item.endpoint }}"          # IP WAN du pare-feu distant
      port: "{{ item.port | string }}"         # 51820
      publickey: "{{ item.public_key }}"       # clé publique du peer distant
      allowedips: "{{ item.allowed_ips }}"     # réseaux routés dans le tunnel
      persistentkeepalive: 25
  loop: "{{ wireguard.peers }}"
```

## 2.5 Lancer le déploiement

Depuis le dossier `config/ansible/` :

```bash
# Déployer uniquement WireGuard sur les deux pare-feux
ansible-playbook site.yml --limit firewalls --tags wireguard
```

Le tag `S2S_wireguard` est équivalent pour cibler spécifiquement le tunnel
site-à-site. Le rôle `pfsense_api` partage ces tags, donc la clé d'API est
régénérée si besoin avant WireGuard.

Si les fichiers de secrets sont chiffrés avec Ansible Vault (recommandé, voir la
page suivante), ajouter de quoi déverrouiller le coffre :

```bash
ansible-playbook site.yml --limit firewalls --tags wireguard --ask-vault-pass
```

## 2.6 Idempotence et ré-exécution

Le rôle nettoie systématiquement avant de recréer : on peut donc le relancer
autant de fois que nécessaire, le résultat final est toujours le même tunnel
proprement configuré. La dernière étape (`assert` sur le ping) **échoue
volontairement** si le tunnel n'est pas monté, ce qui sert de test de
non-régression.

Pour la liste des variables (clés, adresses, peers) utilisées par ces tâches,
voir [Clés, adresses de tunnel et peers](03-cles-adresses-peers.md).
