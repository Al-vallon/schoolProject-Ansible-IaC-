# Follow-up 2

## Ce qu'on doit montrer

- Netbox avec tous les liens pfsense

- Elastik search
> Manque liens autres (vault ? Wireguard ? Bastion ?)


- Wireguard en place POC (pas encore ansible)


TODO:
- Bastion
- Remonté d'infromation Monitoring
- Savoir si un cluster est down via l'autre cluster
- Kill firewall switch
- Plan de reprise sur erreur
- Derisquer le stockage de Kibana + elastic
    > on a réussi à tout faire passer sur 1Go.
    > Solutions identifiées : clean du cache apt, etc.

- Doc : refaire une review et organisé
Bonus :
- CI/CD : ansible
- Templating ??? voir ce que ça veut dire
- Onboarding d'un troisième site
- Monitoring avancé = Dashboard sympa

TODO : snapchost

## Questions à poser


- Jusqu'où va le monitoring ? On doit remonter quoi ? from where ?




## CR


> Jusqu'où va le monitoring ? On doit remonter quoi ? from where ?

Liste non exhaustive :
- logguer certaines règles pfsense
- logger les tentatives d'accès
- netbox ? des choses pertinantes ?
- bastion, pas l'air intérressant
- Vault ?
Globalement alertes liées au réseau et à l'infra

Plus chiant : remonté d'informations liés aux services particulier des VMs
(example systemd, autres journaux)

Pas perdre trop de temps sur cette partie


> Wireguard

Aujourd'hui on créer un réseau peer to peer avec tout le monde sur le même réseau
le tunnel et les machines utilisateurs sont sur le même réseau
ce serait cool de créer 2 tunnels.

> Bridges

Interfaces réseaux : On peut créer des interfaces supplémentaires. Donc savoir
si utile pour nous et surtout si trop de temps ou pas.
ça voudrait dire en gros : remplacer nos vlan par des interfaces

> Par rapport au todo


> Vault

-> Dans role de vault, aller chercher les tockens

-> On peut même imaginer que une machine est définie comme non reconfigurée tout le temps 


