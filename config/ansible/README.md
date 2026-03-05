# Ansible Configuration

## What

Ansible configuration to deploy services via Docker Compose on Ubuntu servers.

Currently deployed services:
- **Vault** (HashiCorp) - secrets management

### Structure

```
config/ansible/
├── ansible.cfg                     # core settings
├── site.yml                        # entrypoint playbook
├── inventory/                      # static host list
│   └── hosts.yml
├── group_vars/                     # group‑level variables
│   ├── all.yml                     # globals
│   ├── master_management_hosts.yml # specific to master_management_hosts
│   └── …
├── host_vars/                      # per‑host vars (including secrets)
│   └── <hostname>/
│       ├── vars.yml
│       └── secret.yml
├── roles/                          # reusable roles
│   ├── docker/                     # docker install
│   └── vault/                      # vault service
└── run.sh                          # ansible launcher
```

## How to get started

### Prerequisites

- **Ansible** installed on your local machine :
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



### Run

```bash
cd config/ansible
./run.sh
```

> NOTE: Limit the host that will be configured with `--limit`
>
> - Example:
>   to configure only hosts on the Proxmox vm1 :
>
>   ```bash
>     cd config/ansible
>     ./run.sh --limit vm1-1,vm1-2
>   ```
>   Other hosts (vm001-1, etc.) will be ignored

### Adding a new service

1. Create a new role under `roles/<service_name>/`
2. Add a `tasks/main.yml` with a `docker-compose.yml.j2` template
3. Add the role to `site.yml`
