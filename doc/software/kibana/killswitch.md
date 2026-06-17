# Kill Switch WAN

Petite application web Python (`killswitch-ui`, port `8080`) qui permet
de couper / rétablir l'accès WAN des deux pare-feux pfSense (pfsense-vm1
et pfsense-vm001) en activant/désactivant une règle de pare-feu nommée
`KILL SWITCH block all WAN`.

Code source : `config/ansible/roles/kibana/files/killswitch/app.py`

## Fonctionnement

- `GET /` : interface web (statut + bouton)
- `GET /status` : interroge les deux pfSense via leur API REST
  (`/api/v2/firewall/rules`) et renvoie :
  - `active` : la règle est **désactivée** (`disabled: true`) sur **les
    deux** pare-feux → trafic WAN normal
  - `inactive` : la règle est **activée** (`disabled: false`) sur les
    deux → WAN bloqué
  - `error` : un hôte injoignable ou état incohérent entre les deux
- `POST /activate` / `POST /deactivate` : modifie la règle sur les
  **deux** pfSense (`PATCH /firewall/rule` puis `POST /firewall/apply/`).
  Échoue si un seul des deux hôtes ne répond pas.

> **Note sémantique :** dans l'interface, « WAN actif » correspond au
> statut API `active` (règle désactivée, trafic normal). « WAN coupé »
> correspond à `inactive` (règle activée, Internet bloqué).

## Configuration / déploiement

Variables d'environnement du conteneur :

```yaml
environment:
  - PFSENSE_HOSTS=["10.1.98.1", "10.2.98.1"]
volumes:
  - ./killswitch/api_keys.json:/app/api_keys.json:ro
```

`api_keys.json` est généré par Ansible
(`config/ansible/roles/kibana/tasks/main.yml`) :

```json
{
  "10.1.98.1": "<clé API pfsense-vm1>",
  "10.2.98.1": "<clé API pfsense-vm001>"
}
```

Les clés sont récupérées sur chaque pfSense via
`cat /var/db/pfsense_api_key` (générées par le rôle `pfsense_api`).

## Accès

```
http://10.2.20.100:8080
```

## Dépannage

- **403 sur activate/deactivate** : problème de privilèges API en
  écriture sur pfSense (System > REST API > Settings, et privilèges du
  compte `admin` dans User Manager).
- **status renvoie `error`** : un des deux hôtes (`10.1.98.1` ou
  `10.2.98.1`) est injoignable depuis `vm001-2`, ou les deux pare-feux
  sont dans un état différent (un actif, l'autre non) → vérifier
  manuellement la règle `KILL SWITCH block all WAN` sur chaque pfSense.

Voir aussi le [plan de reprise sur erreur](../../incident/disaster-recovery-plan.md#appendix-a--pfsense-firewall-interfaces-kill-switch).
