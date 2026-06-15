# Ansible Configuration

## What

Ansible configuration to deploy services via Docker Compose on Ubuntu servers.

Currently deployed services:
- **Vault** (HashiCorp) - secrets management
- **Netbox** - network infrastructure management (IPAM/DCIM)

### Structure

```
config/ansible/
├── ansible.cfg                     # core settings
├── site.yml                        # entrypoint playbook
├── inventory/                      # static host list
│   └── hosts.yml
├── group_vars/                     # group‑level variables
│   ├── all.yml                     # globals
│   └── …
├── host_vars/                      # per‑host vars (including secrets)
│   └── <hostname>/
│       ├── vars.yml
│       └── secret.yml
├── roles/                          # reusable roles
│   ├── docker/                     # docker install
│   ├── netbox/                     # IPAM service
│   ├── pfsense/                    # Firewall Configuration
│   └── vault/                      # vault service
└── run.sh                          # ansible launcher
```

## How to get started

-

### Prerequisites

- **Ansible** installed on your local machine :
> [!NOTE] Ansible version > 2.20 is required
  - on macOS:
    ```sh
    brew install ansible
    ```
  - on Ubuntu:
    ```sh
    sudo apt update && sudo apt install ansible
    ```
  > NOTE: verify with
  > ```sh
  > ansible --version
  > ansible-playbook --version
  > ```

- **pfsensible** :
  ```sh
  cd config/ansible
  ansible-galaxy collection install -r requirements.yml
  ```

### SSH key

By default the project uses local ssh files via the shared `ssh_private_key_file` variable.
You can override the key used by the launcher with the `ANSIBLE_SSH_KEY` environment variable.



### Run

```bash
cd config/ansible
./run.sh
```

> [!NOTE] 
> Limit the host that will be configured with `--limit`
>
> - Example:
>   to configure only hosts on the Proxmox vm1 :
>
>   ```bash
>     cd config/ansible
>     ./run.sh --limit vm1-1,vm1-2
>   ```
>   Other hosts (vm001-1, etc.) will be ignored

> [!TIP]
> You can also disable the default ssh-agent behavior
> using the option `--ssh-agent`


### Adding a new service

1. Create a new role under `roles/<service_name>/`
2. Add a `tasks/main.yml` with a `docker-compose.yml.j2` template
3. Add the role to `site.yml`

> NOTE :
> So all the credentials that are NOT useful at runtime should NOT be in HashiCorp Vault. Ansible should NOT need the vault to configure apps, secrets should be in Ansible vault. Though, secrets that are useful at runtime should be in the HashiCorp vault.
>
> When Adding an application that other services/users will need secret for,
> The best move is to have this new service add its secrets to HashiCorp
> Vault automatically, and have other services access HashiCorp Vault to get those.
