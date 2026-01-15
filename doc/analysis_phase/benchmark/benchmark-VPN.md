# Benchmark comparatif #

#  VPN– OpenVPN vs WireGuard #
### 1. Architecture et topologie réseau ###

| Critère                                | OpenVPN                   | WireGuard                  |
| -------------------------------------- | ------------------------- | -------------------------- |
| Modèle principal                       | Client / Serveur          | Peer-to-peer               |
| Topologie native                       | Hub-and-spoke             | Full-mesh ou hub-and-spoke |
| Communication directe inter-sites      | Non (via serveur central) | Oui                        |
| Dépendance à un nœud central           | Forte                     | Faible ou optionnelle      |
| Adapté aux infrastructures distribuées | Moyen                     | Excellent                  |

### 2. Résilience et tolérance aux pannes ###
| Scénario                            | OpenVPN                          | WireGuard                      |
| ----------------------------------- | -------------------------------- | ------------------------------ |
| Panne du serveur VPN central        | VPN totalement indisponible      | Sans impact si tunnels directs |
| Panne du bastion d’administration   | Perte totale d’accès inter-sites | Flux infra maintenus           |
| Continuité des réplications Proxmox | Non                              | Oui                            |
| Continuité des backups inter-sites  | Non                              | Oui                            |
| Séparation flux admin / flux infra  | Complexe                         | Native                         |

### 3. Performances réseau ###
| Critère                         | OpenVPN          | WireGuard   |
| ------------------------------- | ---------------- | ----------- |
| Protocole                       | TLS (TCP/UDP)    | UDP         |
| Latence                         | Moyenne à élevée | Très faible |
| Débit                           | Moyen            | Élevé       |
| Overhead                        | Important        | Très faible |
| Performance sur liens instables | Moyenne          | Excellente  |

### 4. Sécurité cryptographique ###
| Critère                          | OpenVPN           | WireGuard          |
| -------------------------------- | ----------------- | ------------------ |
| Algorithmes                      | Configurables     | Imposés (modernes) |
| Surface d’attaque                | Large             | Très réduite       |
| Gestion des clés                 | Certificats X.509 | Clés publiques     |
| Audit du code                    | Partiel           | Complet            |
| Risque de mauvaise configuration | Élevé             | Faible             |


### 5. Administration et exploitation ###
| Critère                      | OpenVPN   | WireGuard  |
| ---------------------------- | --------- | ---------- |
| Complexité de configuration  | Élevée    | Faible     |
| Nombre de fichiers de config | Important | Minimal    |
| Maintenance long terme       | Lourde    | Légère     |
| Lisibilité des règles réseau | Moyenne   | Excellente |
| Intégration firewall         | Moyenne   | Excellente |

### 6. Adaptation à un projet Proxmox multi-sites ###
| Cas d’usage                      | OpenVPN        | WireGuard  |
| -------------------------------- | -------------- | ---------- |
| Accès administrateur via bastion | Oui            | Oui        |
| Réplication ZFS inter-sites      | Non recommandé | Recommandé |
| Cluster étendu / stockage        | Limité         | Adapté     |
| Backup inter-sites               | Fragile        | Robuste    |
| Scalabilité (ajout d’un site)    | Complexe       | Simple     |

### 7. Impact en cas d’indisponibilité du Proxmox admin / bastion ###
| Situation                         | OpenVPN         | WireGuard            |
| --------------------------------- | --------------- | -------------------- |
| Bastion indisponible              | Tout est bloqué | Flux infra maintenus |
| Administration impossible         | Oui             | Oui                  |
| Données toujours synchronisées    | Non             | Oui                  |
| Infra partiellement fonctionnelle | Non             | Oui                  |

### Synthèse décisionnelle ###
| Critère clé du projet             | Solution la plus adaptée |
| --------------------------------- | ------------------------ |
| Résilience inter-sites            | WireGuard                |
| Simplicité opérationnelle         | WireGuard                |
| Sécurité par défaut               | WireGuard                |
| Continuité de service             | WireGuard                |
| Architecture moderne              | WireGuard                |
| Environnement Proxmox multi-sites | WireGuard                |


## Conclusion projet ##

    Dans le cadre d’une infrastructure Proxmox multi-sites nécessitant une forte résilience, une continuité des flux inter-hyperviseurs et une dissociation claire entre administration et exploitation, WireGuard s’impose comme une solution VPN plus adaptée qu’OpenVPN. Son modèle peer-to-peer permet de maintenir les communications critiques même en cas d’indisponibilité du bastion ou d’un nœud central, réduisant significativement les points de défaillance uniques.
