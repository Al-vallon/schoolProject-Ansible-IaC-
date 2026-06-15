# 1. Architecture et fonctionnement

## 1.1 Le problème à résoudre

On a deux sites séparés géographiquement, chacun avec son propre réseau privé :

- **Site maître** (`pfsense-vm1`) : réseau interne `10.1.0.0/16`
- **Site esclave** (`pfsense-vm001`) : réseau interne `10.2.0.0/16`

Ces deux réseaux privés ne peuvent pas se « voir » directement : entre eux, il
n'y a qu'Internet. On veut pourtant que les machines du site maître puissent
parler aux machines du site esclave (et inversement), **sans exposer ce trafic
en clair** sur Internet.

## 1.2 La solution : un tunnel WireGuard site-à-site

WireGuard est un VPN moderne, rapide et simple. Ici, il est installé **sur
chaque pfSense** et crée un **tunnel chiffré** entre les deux pare-feux.

Concrètement, on obtient un « câble virtuel chiffré » entre les deux pfSense.
Tout ce qui entre d'un côté ressort de l'autre, chiffré pendant le trajet sur
Internet.

```
LAN maître                pfsense-vm1 ══════ tunnel ══════ pfsense-vm001                LAN esclave
10.1.0.0/16  ───────────▶ 10.100.0.1                       10.100.0.2 ───────────▶ 10.2.0.0/16
                          (chiffre)                          (déchiffre)
```

C'est un tunnel « **site-à-site** » (par opposition à un accès « utilisateur »
où ce serait un ordinateur portable qui se connecte) : ce sont deux réseaux
entiers qui sont reliés via leurs pare-feux respectifs.

## 1.3 Les éléments clés du tunnel

| Élément | Valeur | Rôle |
|---------|--------|------|
| Nom du tunnel | `wg0` / interface `tun_wg0` | L'interface WireGuard créée sur pfSense |
| Interface assignée | `opt6` (nom `S2S_WireGuard`) | Pour appliquer du routage et des règles de pare-feu |
| Port d'écoute | **UDP 51820** | Le port sur lequel les pfSense s'échangent le trafic chiffré |
| Réseau du tunnel | `10.100.0.0/24` | Le « petit réseau » interne au tunnel |
| Adresse tunnel maître | `10.100.0.1/30` | L'IP de `pfsense-vm1` dans le tunnel |
| Adresse tunnel esclave | `10.100.0.2/30` | L'IP de `pfsense-vm001` dans le tunnel |

> Les adresses `10.100.0.x` ne sont **pas** les réseaux des sites : ce sont des
> adresses internes au tunnel, juste pour que les deux extrémités puissent
> s'identifier. Les vrais réseaux échangés sont `10.1.0.0/16` et `10.2.0.0/16`.

## 1.4 Notion de « peer » (pair) et d'`allowed_ips`

Dans WireGuard, chaque extrémité déclare l'autre extrémité comme un **peer**
(pair). Pour chaque peer, on indique :

- sa **clé publique** (pour le chiffrement et l'authentification),
- son **endpoint** : l'adresse publique (IP WAN) + le port où le joindre,
- ses **`allowed_ips`** : la liste des réseaux que l'on accepte de router *vers*
  ce peer à travers le tunnel.

Les `allowed_ips` jouent **deux rôles** : ce sont à la fois un filtre (quel
trafic est autorisé dans le tunnel) et une table de routage (quel trafic part
dans le tunnel).

Exemple, vu depuis `pfsense-vm1`, le peer `pfsense-vm001` a comme `allowed_ips` :

| Réseau autorisé | Pourquoi |
|-----------------|----------|
| `10.100.0.2/32` | L'IP du peer dans le tunnel |
| `10.100.0.0/16` | Le réseau interne du tunnel (gateway) |
| `10.2.0.0/16` | Le **LAN distant** du site esclave que l'on veut atteindre |

C'est cette ligne `10.2.0.0/16` qui permet, depuis le site maître, d'atteindre
les machines du site esclave via le tunnel (et symétriquement, le site esclave
déclare `10.1.0.0/16` pour atteindre le site maître).

## 1.5 Le chemin complet d'un paquet

Exemple : une machine `10.1.98.x` du site maître veut joindre une machine
`10.2.98.x` du site esclave.

1. La machine envoie son paquet à sa passerelle, le pare-feu `pfsense-vm1`.
2. `pfsense-vm1` voit que `10.2.0.0/16` est dans les `allowed_ips` du peer
   `pfsense-vm001` → il chiffre le paquet et l'encapsule dans WireGuard.
3. Le paquet chiffré part en **UDP 51820** vers l'**IP WAN** de `pfsense-vm001`
   (`5.39.122.41`).
4. `pfsense-vm001` reçoit, déchiffre, et route le paquet vers sa machine
   `10.2.98.x` sur son LAN.
5. La réponse fait le chemin inverse.

Pour que tout cela fonctionne, le déploiement Ansible met aussi en place :

- les **règles de pare-feu** (autoriser l'UDP 51820 entrant sur le WAN +
  autoriser le trafic sur l'interface du tunnel + autoriser les VLAN internes à
  joindre le LAN distant),
- les **routes statiques** vers le LAN distant et l'IP de tunnel du peer.

Tout ceci est détaillé dans la page [Déploiement avec Ansible](02-deploiement-ansible.md).
