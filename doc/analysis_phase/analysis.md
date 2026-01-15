# First Analysis

> NOTE : This document is internal and records the team thoughts, some thoughts
> might be written in French, and some information might be wrong
> **It is not a documentation** as it own as any information in here can be
> outdated. The goal is to keep track of most of what happened in the
> project lifetime.

This document aims to collect the thoughts and analysis of the team.
It is the base of all other documents.



### [NDE 14/01/2026]

Bastion ? Où ? sur un seul site ("site responsable sécurité") ? Sur tous les
sites (aucune différence entre les site) ?

> **Réponse avec Mathis** : Dans site "master", c'est uniquement pour l'accès
> Externe.


### [BRAINSTO 14 janvier]

![architecture schematic](architecture.drawio.svg)


Il faut faire une gestion des DNS. Est-ce qu'on fait un serveur DNS, avec DHCP ?
Est-ce qu'on utilise les options d'Open VPN ?

Sur le site d'open vpn, c'est pas hyper recommandé :
https://openvpn.net/community-docs/pushing-dhcp-options-to-clients.html

donc plutôt dnsmasq ? (serveur dns + dhcp extrêmement simple à configuré, tout
en fichier de config headless)


**OPEN VPN VS Wireguard**
=
globalement wireguard fait du peer to peer, pas de master. Un noeud pète, les
autres survivent

OPEn VPN à priori (par défault en tout cas), c'est master slave. Un slave pète,
tout le monde survit, le master pète, plus personne communique.

**IPAM vs DNS Server**
IPAM = source of truth, ne modifie rien, mais fait l'inventaire de l'info
chat dit :
création d’un subnet dans NetBox → génération de la conf DHCP + enregistrements DNS correspondants.