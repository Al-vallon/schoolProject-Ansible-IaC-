# Kill Switch WAN

Application web Python (`killswitch-ui`, port `8080`) permettant de couper /
rétablir l'accès WAN d'un pare-feu pfSense en activant/désactivant la règle
`KILL SWITCH block all WAN`.

Code source : `config/ansible/roles/kibana/files/killswitch/app.py`

## Architecture — deux déploiements indépendants

Le killswitch est déployé **une instance par site** pour éviter de dépendre
du tunnel WireGuard (vm001-2 ne peut pas joindre 10.1.98.1 directement) :

| Instance | Hôte | Contrôle | Port |
|----------|------|----------|------|
| **killswitch vm001-2** | vm001-2 (`/opt/kibana/killswitch/`) | pf001 (`10.2.98.1`) | `8080` |
| **killswitch vm1-2** | vm1-2 (`/opt/killswitch/`) | pf1 (`10.1.98.1`) | `8080` |

Chaque instance n'appelle que le pfSense local — aucun trafic cross-site.

## Fonctionnement

- `GET /` : interface web (statut + bouton)
- `GET /status` : interroge le pfSense local via son API REST
  (`GET /api/v2/firewall/rules`) et renvoie :
  - `active` : règle **désactivée** (`disabled: true`) → trafic WAN normal
  - `inactive` : règle **activée** (`disabled: false`) → WAN bloqué
  - `error` : hôte injoignable ou règle absente
- `POST /activate` / `POST /deactivate` : modifie la règle
  (`PATCH /api/v2/firewall/rule` puis `POST /api/v2/firewall/apply/`).

> **Note sémantique :** « WAN actif » = règle désactivée = trafic normal.
> « WAN coupé » = règle activée = Internet bloqué.

## Configuration / déploiement

Déployé via `config/ansible/roles/kibana/tasks/main.yml` (vm001-2) et
`config/ansible/roles/kibana/tasks/killswitch_vm1-2.yml` (vm1-2).

Variables d'environnement par instance :

```yaml
# vm001-2
PFSENSE_HOSTS: '["10.2.98.1"]'

# vm1-2
PFSENSE_HOSTS: '["10.1.98.1"]'
```

`api_keys.json` généré automatiquement par Ansible (clé récupérée via
`cat /var/db/pfsense_api_key` sur chaque pfSense) :

```json
{ "10.x.98.1": "<clé API>" }
```

## Prérequis pfSense

La règle `KILL SWITCH block all WAN` doit exister sur chaque pfSense.
Elle est créée par le rôle `pfsense` (`roles/pfsense/tasks/firewall.yml`,
tâche `Add kill switch WAN rule to aggregate list`), initialement
désactivée (`disabled: true`).

## Accès

```bash
# Pour pf001 (depuis vm001-2) :
ssh -L 8080:localhost:8080 vm001-2

# Pour pf1 (depuis vm1-2) :
ssh -L 8080:localhost:8080 vm1-2
```

## Dépannage

- **405 sur activate/deactivate** : vérifier dans l'UI pfSense que
  `System > REST API > Settings > Read Only` est désactivé.
- **status renvoie `error`** : le pfSense local est injoignable ou la
  règle `KILL SWITCH block all WAN` n'existe pas → relancer
  `./run.sh --tags pfsense`.

Voir aussi le [plan de reprise sur erreur](../../incident/disaster-recovery-plan.md#appendix-a--pfsense-firewall-interfaces-kill-switch).
