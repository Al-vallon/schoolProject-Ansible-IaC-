# Ansible Configuration

## What

Ansible configuration to deploy services via Docker Compose on Ubuntu servers.

Currently deployed services:
- **Vault** (HashiCorp) - secrets management

### Structure

```
config/ansible/
├── ansible.cfg                         # Ansible settings
├── site.yml                            # Main playbook
├── inventory/
│   └── hosts.yml                       # Target hosts
├── group_vars/
│   └── docker_hosts.yml                # Variables (versions, ports, paths)
└── roles/
    ├── docker/
    │   └── tasks/main.yml              # Docker & Compose installation
    └── vault/
        ├── tasks/main.yml              # Vault deployment
        ├── handlers/main.yml           # Restart handler
        └── templates/
            ├── docker-compose.yml.j2   # Compose template
            └── vault-config.hcl.j2     # Vault server config
```

## How to get started

### Prerequisites

- Ansible installed on your local machine
  - on macOS: `brew install ansible` or `pip install ansible`
  - on Ubuntu: `sudo apt update && sudo apt install ansible`
  - verify with `ansible --version` and `ansible-playbook --version`
- SSH access to the target Ubuntu server
- The target user must have `sudo` privileges


### Run

```bash
cd config/ansible
./run.sh
```

> Limit the host that will be configured with `--limit`
> Example, to configure only hosts on Proxmox vm1 :
> ```bash
> cd config/ansible
> ./run.sh --limit vm1-1,vm1-2
> ```

### Adding a new service

1. Create a new role under `roles/<service_name>/`
2. Add a `tasks/main.yml` with a `docker-compose.yml.j2` template
3. Add the role to `site.yml`
