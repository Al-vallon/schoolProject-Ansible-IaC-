# Choix Techniques - Infrastructure Multi-Sites Proxmox

## Stack Retenu

- **VPN** : WireGuard
- **Firewall** : OPNsense
- **Monitoring** : ?

---

## WireGuard - Avantages et Inconvénients

### Avantages
- **Architecture peer-to-peer** : Communication directe entre sites sans serveur central
- **Résilience exceptionnelle** : Trafic d'infrastructure continue même si le bastion est indisponible
- **Performance supérieure** : Très faible latence, haut débit, overhead minimal
- **Sécurité moderne** : Algorithmes fixes et auditables, surface d'attaque réduite
- **Opérations simplifiées** : Configuration minimaliste, maintenance légère, Infrastructure As Code
- **Scalabilité multi-sites** : Ajout de sites rapide et simple

### Inconvénient
- Moins de flexibilité de configuration (mais inutile pour ce projet)
- Écosystème moins mature historiquement (impact négligeable aujourd'hui)

---

## OPNsense - Avantages et Inconvénients

### Avantages
- **Governance open-source durable** : Licence BSD claire, pas de dépendance commerciale
- **Freemium sans limite** : Aucune fonctionnalité payante contrairement à pfSense
- **Mise à jour régulière** : Correctifs de sécurité prédictibles
- **Support WireGuard natif** : Interface intégrée, gestion multi-sites simplifiée
- **Sécurité par défaut** : Hardening natif, Suricata IDS/IPS intégré (detection/prévention d'intrusion), MFA natif (multifactor auth)
- **Administration moderne** : Interface web ergonomique, API complète
    > Vérifier que la configuration peut être faite IaC (as code)
- **Proxmox-friendly** : Déploiement stable en VM, performances optimales

### Inconvénients
- Moins de plugins tiers que pfSense (impact mineur pour les besoins courants)
- Moins de documentation tierce externe (mais documentation officielle excellente)

---

## Justification du Choix

**WireGuard + OPNsense** offre la meilleure adéquation pour une infrastructure multi-sites Proxmox :

1. **Résilience** : Élimine les points uniques de défaillance grâce à la topologie peer-to-peer
2. **Continuité de service** : ZFS replication et backups persistent même sans bastion
3. **Sécurité** : Approche moderne et auditable (WireGuard) + hardening natif (OPNsense)
4. **Opérations** : Configuration légère et maintenable à long terme
5. **Pérennité** : Open-source durable, sans risque de monétisation ou verrouillage
6. **Synergie** : Intégration WireGuard/OPNsense native = déploiement simplifié

Ce duo garantit une infrastructure **résiliente, performante, sécurisée et maintenable**.
