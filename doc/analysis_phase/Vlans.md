# VLAN SETUP

This is the first defined VLAN segmentation.
Unfortunately, as most of the project, this is not do-able.
The reason ? Not enough VMs available. To see the final addressing plan,
with a lot of tradeoffs we would not see in industrial infrastructure, see
[VLANs specifications](../specifications/Vlans.md)

## Objectif

Définir une architecture VLAN cohérente, simple et scalable pour :
- Site On-Premise
- Site Remote
- Site 3 (éventuel)

L’architecture doit garantir :
- Isolation des environnements
- Sécurisation du VLAN Management
- Évolutivité sans refonte majeure

---

# 1. Principes de Conception

- Segmentation minimale mais sécurisée
- Isolation stricte du VLAN Management
- Routage inter-VLAN uniquement via pfSense
- Principe du moindre privilège
- VPN inter-site transportant uniquement les subnets nécessaires

---

# 2. Définition des VLAN

| VLAN ID | Nom        | Rôle |
|----------|------------|------|
| 10       | Users      | Postes employés + accès aux applications internes |
| 98       | Security   | Security infrastructure |
| 99       | Management | Administration infrastructure |
| 200      | Guest      | Réseau isolé visiteurs |

---

# 3. Justification

## VLAN 10 - Users

Contient :
- Postes employés
- Services applicatifs internes

Les flux sont restreints vers :
- VLAN Management (interdit)
- Autres VLAN uniquement si autorisés par firewall

---

## VLAN 98 - Security

Contient :
- Bastion
- Vault

Objectif :
- Isoler totalement les composants critiques
- Empêcher tout accès direct depuis VLAN Users ou Guest

---

## VLAN 99 - Management

Contient :
- pfSense
- Proxmox
- NetBox
- Outils d’administration

Objectif :
- Isoler totalement les composants de management
- Empêcher tout accès direct depuis VLAN Users ou Guest

---

## VLAN 200 - Guest

Réseau totalement isolé :

- Aucun accès aux VLAN internes
- Accès Internet uniquement
- Filtrage strict via pfSense

Le choix du VLAN 200 améliore la lisibilité et la séparation logique des environnements.

# 4. Plan d'adressage

Le plan d’adressage est structuré selon le modèle :

10.<SiteID>.<VLANID>.0/24

## Site 1 - On-Prem

| VLAN | Subnet |
|------|--------|
| 10   | 10.1.10.0/24 |
| 98   | 10.1.98.0/24 |
| 99   | 10.1.99.0/24 |
| 200  | 10.1.200.0/24 |

## Site 2 - Remote

| VLAN | Subnet |
|------|--------|
| 10   | 10.2.10.0/24 |
| 98   | 10.2.98.0/24 |
| 99   | 10.2.99.0/24 |
| 200  | 10.2.200.0/24 |

## Site 3 - Futur

| VLAN | Subnet |
|------|--------|
| 10   | 10.3.10.0/24 |
| 98   | 10.3.98.0/24 |
| 99   | 10.3.99.0/24 |
| 200  | 10.3.200.0/24 |


## LLD overview

![LLD Network](./LLD-Network.drawio.svg)