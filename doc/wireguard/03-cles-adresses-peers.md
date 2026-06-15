# 3. Clés, adresses de tunnel et peers

Cette page explique **où** et **comment** sont définis les trois éléments
indispensables au tunnel : les clés de chiffrement, les adresses de tunnel, et
les peers.

## 3.1 Vue d'ensemble des variables

La configuration WireGuard est répartie entre trois endroits :

| Quoi | Fichier | Contenu |
|------|---------|---------|
| Clés privées/publiques (secrets) | `host_vars/<pare-feu>/secret.yml` (chiffré Vault) | `wireguard_s2s_private_key`, `wireguard_s2s_public_key` |
| Adresses de tunnel + peers | `host_vars/<pare-feu>/vars.yml` | dictionnaire `wireguard` + `wireguard_remote_lan_cidr` |
| Règles de pare-feu | `group_vars/all/wireguard.yml` | `pfsense_firewall_wireguard_rules`, etc. |

Chaque pare-feu (`pfsense-vm1` et `pfsense-vm001`) a donc **son propre couple de
fichiers** `vars.yml` + `secret.yml`.

## 3.2 Création des clés WireGuard

WireGuard utilise un couple **clé privée / clé publique** par extrémité :

- La **clé privée** reste secrète sur le pare-feu et sert à déchiffrer.
- La **clé publique** est dérivée de la privée et est partagée avec le peer
  d'en face (qui s'en sert pour chiffrer ce qu'il nous envoie).

### Comment générer une paire de clés

WireGuard fournit deux commandes (`wg genkey` et `wg pubkey`). Pour générer une
paire :

```bash
# Génère une clé privée, et en dérive la clé publique
wg genkey | tee privatekey | wg pubkey > publickey

cat privatekey   # → à mettre dans wireguard_s2s_private_key
cat publickey    # → à mettre dans wireguard_s2s_public_key
```

> Le même schéma de génération est visible (en commentaires, pour le futur accès
> utilisateur) dans `roles/wireguard/tasks/user_access.yml` : `wg genkey` puis
> `echo <clé> | wg pubkey`, avec un éventuel stockage dans Vault. Pour le tunnel
> site-à-site actuel, les clés sont générées une fois puis placées dans les
> fichiers `secret.yml`.

Il faut générer **une paire par pare-feu** :

- une paire pour `pfsense-vm1`,
- une paire pour `pfsense-vm001`.

### Où mettre les clés

Dans `host_vars/<pare-feu>/secret.yml` :

```yaml
wireguard_s2s_private_key: "<clé privée de CE pare-feu>"
wireguard_s2s_public_key:  "<clé publique de CE pare-feu>"
```

### Comment les clés sont utilisées

Dans `host_vars/<pare-feu>/vars.yml`, le dictionnaire `wireguard` référence ces
variables :

```yaml
wireguard:
  private_key: "{{ wireguard_s2s_private_key }}"   # clé privée locale
  public_key:  "{{ wireguard_s2s_public_key }}"    # clé publique locale
```

Le point important pour un tunnel : **chaque pare-feu doit connaître la clé
publique de l'autre**. C'est fait grâce à `hostvars`, qui permet d'aller lire
une variable d'un autre hôte de l'inventaire :

```yaml
# vars.yml de pfsense-vm1, dans la liste des peers
peers:
  - name: "pfsense-vm001"
    public_key: "{{ hostvars['pfsense-vm001']['wireguard_s2s_public_key'] }}"
```

Ainsi `pfsense-vm1` récupère automatiquement la clé publique de
`pfsense-vm001`, et inversement. Pas besoin de copier-coller les clés
manuellement d'un fichier à l'autre.

### Chiffrement des secrets (Ansible Vault)

Les clés privées **ne doivent jamais être en clair** dans le dépôt. Les fichiers
`secret.yml` sont chiffrés avec Ansible Vault :

```bash
# Chiffrer un fichier de secrets
ansible-vault encrypt config/ansible/host_vars/pfsense-vm1/secret.yml
ansible-vault encrypt config/ansible/host_vars/pfsense-vm001/secret.yml

# L'éditer plus tard
ansible-vault edit config/ansible/host_vars/pfsense-vm1/secret.yml
```

Un fichier chiffré commence par `$ANSIBLE_VAULT;1.1;AES256` (c'est le cas dans
le dépôt). Au déploiement, on déverrouille avec `--ask-vault-pass` (ou un
`vault-password-file`).

## 3.3 Adresses de tunnel

Chaque extrémité possède une adresse **interne au tunnel**, dans le réseau
`10.100.0.0/24`. Elle est définie dans `host_vars/<pare-feu>/vars.yml` :

**`pfsense-vm1`** (`host_vars/pfsense-vm1/vars.yml`) :

```yaml
wireguard:
  address: "10.100.0.1"   # IP de ce pare-feu DANS le tunnel
  mask: 30
```

**`pfsense-vm001`** (`host_vars/pfsense-vm001/vars.yml`) :

```yaml
wireguard:
  address: "10.100.0.2"   # IP de ce pare-feu DANS le tunnel
  mask: 30
```

Ces valeurs `address` / `mask` sont injectées :

- dans la **création du tunnel** (champ `addresses` de l'API),
- puis dans la **création de l'interface** `S2S_WireGuard` (GraphQL
  `createInterface(..., ipaddr, subnet, ...)`).

> Le port d'écoute est lui aussi dans ce dictionnaire :
> `listen_port: "51820"` (identique des deux côtés).

## 3.4 Définition des peers

Le peer décrit **le pare-feu d'en face**. Il est listé sous `wireguard.peers`
dans le `vars.yml` de chaque pare-feu.

Exemple complet, vu depuis `pfsense-vm1`
(`host_vars/pfsense-vm1/vars.yml`) :

```yaml
wireguard:
  ...
  peers:
    - name: "pfsense-vm001"
      # Clé publique du peer distant, récupérée via hostvars
      public_key: "{{ hostvars['pfsense-vm001']['wireguard_s2s_public_key'] }}"
      allowed_ips:
        - address: 10.100.0.2      # IP du peer dans le tunnel
          mask: 32
          descr: vm001
        - address: "10.100.0.0"    # réseau du tunnel (gateway)
          mask: 16
          descr: gateway
        - address: "10.2.0.0"      # LAN distant à atteindre
          mask: 16
          descr: vm001 LAN
      # Endpoint = IP WAN publique du pare-feu distant
      endpoint: "{{ hostvars['pfsense-vm001']['pfsense_wan_ip'] }}"
      # Port d'écoute du pare-feu distant
      port: "{{ hostvars['pfsense-vm001']['wireguard']['listen_port'] }}"
```

Les champs, un par un :

| Champ | Rôle | Valeur ici |
|-------|------|------------|
| `name` | Libellé du peer | `pfsense-vm001` |
| `public_key` | Clé publique du peer (chiffrement/auth) | lue via `hostvars` |
| `allowed_ips` | Réseaux routés/autorisés dans le tunnel vers ce peer | IP /32 du peer, réseau tunnel, LAN distant |
| `endpoint` | Où joindre le peer sur Internet | son **IP WAN** |
| `port` | Port UDP du peer | `51820` |

### Le couple symétrique

La configuration est **miroir** d'un site à l'autre :

| | `pfsense-vm1` | `pfsense-vm001` |
|-|---------------|------------------|
| IP tunnel locale | `10.100.0.1` | `10.100.0.2` |
| LAN local | `10.1.0.0/16` | `10.2.0.0/16` |
| Peer (`endpoint`) | WAN de vm001 (`5.39.122.41`) | WAN de vm1 (`5.196.51.229`) |
| `allowed_ips` du LAN distant | `10.2.0.0/16` | `10.1.0.0/16` |
| `wireguard_remote_lan_cidr` | `10.2.0.0/16` | `10.1.0.0/16` |

La variable `wireguard_remote_lan_cidr` (dans le même `vars.yml`) sert aux
tâches qui ajoutent la **route statique** vers le LAN distant.

## 3.5 Règles de pare-feu associées

Définies dans `group_vars/all/wireguard.yml`, elles sont appliquées par le rôle
(et agrégées par le rôle `pfsense`) :

- **`Allow WireGuard UDP inbound`** — autorise l'UDP `51820` entrant sur le WAN
  (sinon le peer distant ne peut pas établir le tunnel).
- **`Allow WireGuard tunnel traffic`** — autorise le trafic `10.100.0.0/24` sur
  l'interface du tunnel (`opt6`).
- **`Allow to remote LAN via WireGuard`** (VLAN `critical` et `management`) —
  autorise les VLAN internes à joindre le LAN distant
  (`wireguard_remote_lan_cidr`), **placée avant** les règles de blocage des
  réseaux privés pour ne pas être bloquée.

## 3.6 Récapitulatif : que faut-il renseigner pour un nouveau site ?

1. Générer une paire de clés (`wg genkey | wg pubkey`).
2. Mettre les clés dans `host_vars/<pare-feu>/secret.yml`
   (`wireguard_s2s_private_key`, `wireguard_s2s_public_key`) et chiffrer le
   fichier avec Ansible Vault.
3. Renseigner dans `host_vars/<pare-feu>/vars.yml` :
   - `wireguard.address` / `wireguard.mask` (IP de tunnel),
   - `wireguard.peers` (avec `hostvars` pour la clé publique et l'IP WAN du
     peer),
   - `wireguard_remote_lan_cidr` (le LAN distant).
4. Vérifier que l'IP WAN du peer est bien définie dans
   `group_vars/all/vars.yml` (`pfsense_*_wan_ip`).
5. Déployer (voir [Déploiement avec Ansible](02-deploiement-ansible.md)).
