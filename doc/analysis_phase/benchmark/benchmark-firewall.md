
# Firewall PfSense vs OpenSense #
## Benchmark comparatif – OPNsense vs pfSense ##

### 1. Modèle de distribution et gouvernance ###
| Critère                       | pfSense CE      | OPNsense |
| ----------------------------- | --------------- | -------- |
| Licence                       | Apache 2.0 (CE) | BSD      |
| Éditeur                       | Netgate         | Deciso   |
| Dépendance éditeur            | Forte           | Faible   |
| Transparence du développement | Moyenne         | Élevée   |
| Politique open-source         | Ambiguë         | Claire   |

### 2. Gratuité et mises à jour ###
| Critère                            | pfSense CE              | OPNsense  |
| ---------------------------------- | ----------------------- | --------- |
| Version gratuite                   | Oui (Community Edition) | Oui       |
| Fréquence des mises à jour         | Faible à moyenne        | Élevée    |
| Correctifs de sécurité             | Variables               | Réguliers |
| Rétrocompatibilité                 | Bonne                   | Bonne     |
| Risque de fonctionnalités payantes | Élevé                   | Faible    |

### 3. Sécurité et bonnes pratiques ###
| Critère                     | pfSense CE        | OPNsense           |
| --------------------------- | ----------------- | ------------------ |
| Firewall stateful           | Oui               | Oui                |
| IDS / IPS intégré           | Suricata (manuel) | Suricata (intégré) |
| MFA / 2FA                   | Limité            | Natif              |
| Durcissement système        | Moyen             | Élevé              |
| Politique secure-by-default | Moyenne           | Élevée             |

### 4. VPN (contexte WireGuard recommandé) ###
| Critère                  | pfSense CE       | OPNsense      |
| ------------------------ | ---------------- | ------------- |
| OpenVPN                  | Oui              | Oui           |
| WireGuard                | Support variable | Support natif |
| Intégration UI WireGuard | Limitée          | Excellente    |
| Gestion multi-sites      | Complexe         | Simple        |
| Maintenance tunnels      | Lourde           | Légère        |

### 5. Intégration Proxmox / Virtualisation ###
| Critère               | pfSense CE | OPNsense   |
| --------------------- | ---------- | ---------- |
| Compatibilité Proxmox | Excellente | Excellente |
| Déploiement VM        | Stable     | Stable     |
| Templates disponibles | Oui        | Oui        |
| Support VirtIO        | Oui        | Oui        |
| Performance en VM     | Bonne      | Très bonne |

### 6. Administration et exploitation ###
| Critère                       | pfSense CE    | OPNsense   |
| ----------------------------- | ------------- | ---------- |
| Interface web                 | Fonctionnelle | Moderne    |
| Ergonomie                     | Correcte      | Très bonne |
| Courbe d’apprentissage        | Moyenne       | Moyenne    |
| Logs centralisables (Elastic) | Oui           | Oui        |
| API exploitable               | Limitée       | Complète   |

### 7. Observabilité et logging ###
| Critère                | pfSense CE | OPNsense   |
| ---------------------- | ---------- | ---------- |
| Export syslog          | Oui        | Oui        |
| Format structuré       | Moyen      | Bon        |
| Intégration Elastic    | Manuelle   | Facilitée  |
| Traçabilité des règles | Moyenne    | Excellente |
| Audit sécurité         | Moyen      | Élevé      |

### 8. Scalabilité multi-sites (S1 / S2 / S3) ###
| Cas d’usage projet             | pfSense CE | OPNsense    |
| ------------------------------ | ---------- | ----------- |
| VPN mesh WireGuard             | Complexe   | Natif       |
| Ajout d’un nouveau site        | Lent       | Rapide      |
| Segmentation LAN / DMZ / Admin | Oui        | Oui         |
| Bastion centralisé             | Oui        | Oui         |
| Kill switch par site           | Possible   | Plus simple |

### Synthèse décisionnelle projet ###
| Critère clé             | Solution la plus adaptée |
| ----------------------- | ------------------------ |
| Gratuité long terme     | OPNsense                 |
| Mises à jour régulières | OPNsense                 |
| WireGuard multi-sites   | OPNsense                 |
| Sécurité par défaut     | OPNsense                 |
| API / automatisation    | OPNsense                 |
| Pérennité open-source   | OPNsense                 |

## Conclusion projet ##

    Dans le cadre d’une infrastructure Proxmox multi-sites orientée résilience, automatisation et sécurité, OPNsense présente des avantages significatifs par rapport à pfSense Community Edition. Son support natif de WireGuard, sa politique de mises à jour régulières et son modèle de gouvernance open-source en font une solution plus adaptée à un projet pédagogique et évolutif, sans dépendance forte à un éditeur.