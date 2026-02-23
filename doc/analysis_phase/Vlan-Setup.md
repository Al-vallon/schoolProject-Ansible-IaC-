# VLAN SETUP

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
| 99       | Management | Administration infrastructure |
| 200      | Guest      | Réseau isolé visiteurs |

---

# 3. Justification

## VLAN 10 – Users

Contient :
- Postes employés
- Services applicatifs internes

Les flux sont restreints vers :
- VLAN Management (interdit)
- Autres VLAN uniquement si autorisés par firewall

---

## VLAN 99 – Management

Contient :
- pfSense
- Proxmox
- Bastion
- NetBox
- Vault
- Outils d’administration

Objectif :
- Isoler totalement les composants critiques
- Empêcher tout accès direct depuis VLAN Users ou Guest

---

## VLAN 200 – Guest

Réseau totalement isolé :

- Aucun accès aux VLAN internes
- Accès Internet uniquement
- Filtrage strict via pfSense

Le choix du VLAN 200 améliore la lisibilité et la séparation logique des environnements.
