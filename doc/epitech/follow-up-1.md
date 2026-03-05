

# A montrer
- Partie gestion de projet (issue, gantt, conventions)
- architecture du projet
- benchmark dss technologies
- choix des techno choisis + justification

-> la page web à afficher est Kibana exposé qu'en interne.

# Questions à poser

- Comment on valide le IaC (et infra_scalability) et reprise sur erreur (incident_recovery) CAR :
    - Pas de création/suppression/modif de VM possible
        - pas d'iso pre configuré
        - pas de reprise sur erreur
        - Seulement du ansible -> on doit configurer et installer à la main ansible dans une machine
        - PFSense doit avoir une première config de base pour pouvoir discuter avec via ansible

-> Ansible à l'exterieur avec règle temporaire dans pfsense
-> Firewall IaC = Api mais pas ansible | script python ok --> A voir
-> scalability & reprise sur erreur = archi schéma
-> reprise sur erreur = qscenario esxemple monitoring dit "remote est tombé" -> déclenchement d'une action



- Comment on chosit le bridge proxmox (ex: vmb125) ? Il y en a plein de dispo et j'ai cru
comprendre qu'on a accès au bridge d'autres groupes - 0 + 125

- VLAN : On a une discussion ouverte sur le VLAN management et la segmentation des services
    Est-ce qu'un Netbox (ex d'applicatif) doit être séparé sur cette couche dans un VLAN différent de services critiques
    type Firewall, bastion, etc.

- pas de kubernetes (pas necessaire): docker compose à la main. dokploy : gestion environnement -> A faire veille tehcno



début d'un peu tout
vault - pas 100% mais début mise en place
netbox - pas 100% mais début mise en place
elk - pas 100% mais début mise en place


CG:
rke2
minikube
k3s

