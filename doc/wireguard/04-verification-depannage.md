# 4. Vérification et dépannage

## 4.1 Vérification automatique (intégrée au déploiement)

À la fin du rôle, `site_to_site.yml` teste lui-même le tunnel :

1. Il envoie un **ping** depuis pfSense vers l'IP de tunnel du peer
   (`POST /api/v2/diagnostics/ping/`, sur l'interface `tun_wg0`).
2. Il vérifie avec un `assert` que le ping a réussi :

```yaml
- name: Assert tunnel is reachable
  ansible.builtin.assert:
    that:
      - item.json.data.result_code == 0
    fail_msg: "WireGuard tunnel to {{ item.item.name }} is DOWN ..."
    success_msg: "WireGuard tunnel to {{ item.item.name }} is UP"
```

Si le playbook se termine sans erreur, le tunnel est monté. S'il échoue sur
cette tâche, le tunnel ne répond pas → voir le dépannage ci-dessous.

## 4.2 Vérifications manuelles

### Côté pfSense (interface web)

- **VPN → WireGuard → Tunnels** : le tunnel `tun_wg0` doit être *enabled*.
- **VPN → WireGuard → Peers** : le peer doit montrer un *handshake* récent et
  des compteurs **RX/TX qui augmentent**.
- **Status → Interfaces** : l'interface `S2S_WireGuard` (`opt6`) doit être *up*
  avec l'IP `10.100.0.x`.

### En ligne de commande (sur le pfSense)

```bash
# État du tunnel et des peers (handshake, transfert)
wg show

# Vérifier l'interface
ifconfig tun_wg0
```

Un **dernier handshake récent** et des octets transférés des deux côtés
indiquent un tunnel fonctionnel.

### Test de bout en bout (inter-sites)

Depuis une machine du LAN maître (`10.1.0.0/16`), joindre une machine du LAN
esclave (`10.2.0.0/16`) :

```bash
ping 10.2.<vlan>.<x>
# ou tester un service
ssh user@10.2.<vlan>.<x>
```

## 4.3 Idempotence

Relancer le déploiement une deuxième fois doit aboutir au **même résultat** (le
rôle nettoie puis recrée à chaque exécution) :

```bash
ansible-playbook site.yml --limit firewalls --tags wireguard
```

## 4.4 Problèmes fréquents

| Symptôme | Cause probable | Solution |
|----------|----------------|----------|
| Le playbook échoue sur la lecture de `/var/db/pfsense_api_key` | Le rôle `pfsense_api` n'a pas tourné | Relancer en incluant `pfsense_api` (mêmes tags), vérifier que l'API REST pfSense est activée |
| Erreur de déchiffrement Vault | Secret chiffré sans mot de passe fourni | Ajouter `--ask-vault-pass` (ou un `vault-password-file`) |
| Placeholder `<...>` dans une clé | `secret.yml` non renseigné | Générer les clés (`wg genkey`/`wg pubkey`) et compléter `wireguard_s2s_*` |
| Peer jamais établi (pas de handshake) | Mauvais `endpoint` (IP WAN) ou clé publique distante erronée | Vérifier `pfsense_*_wan_ip` et la clé publique du peer (via `hostvars`) |
| Handshake OK mais pas de ping | Règle WAN UDP/51820 absente ou bloquée | Vérifier la règle `Allow WireGuard UDP inbound` sur le WAN |
| Tunnel OK mais LAN distant injoignable | `allowed_ips` ou règles VLAN incomplètes | Vérifier le `/16` du LAN distant dans `allowed_ips` et les règles `Allow to remote LAN via WireGuard` |
| Trafic bloqué vers le LAN distant depuis un VLAN | Règle de blocage des réseaux privés prioritaire | La règle WireGuard doit être **avant** `... block private networks` (option `before:`) |

## 4.5 Points d'attention sur les ports et adresses

- **UDP 51820** doit être ouvert sur le WAN des **deux** pare-feux.
- Les **IP WAN** publiques (`pfsense_vm1_wan_ip`, `pfsense_vm001_wan_ip`) sont
  définies dans `group_vars/all/vars.yml` et servent d'`endpoint`. Si une IP WAN
  change, il faut la mettre à jour là.
- Les adresses `10.100.0.x` sont internes au tunnel : ne pas les confondre avec
  les LAN `10.1.0.0/16` / `10.2.0.0/16`.

## 4.6 Évolution prévue : accès utilisateur (wg1)

Le fichier `roles/wireguard/tasks/user_access.yml` contient (en commentaires)
une seconde phase : un tunnel d'**accès utilisateur** (`wg1` / `tun_wg1`,
interface `opt7`), distinct du site-à-site, avec :

- un port dédié par pare-feu (`51821` pour le maître, `51822` pour l'esclave),
- son propre réseau de tunnel (`10.101.0.0/24` / `10.102.0.0/24`),
- une génération de clés automatisée avec stockage dans **Vault**.

Cette phase n'est **pas active** actuellement : seul le tunnel site-à-site est
déployé. La documentation ci-dessus couvre uniquement la phase site-à-site.
