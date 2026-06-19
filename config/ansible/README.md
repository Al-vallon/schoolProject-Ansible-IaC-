# Ansible Configuration

## What

Ansible configuration to deploy services via Docker Compose on Ubuntu servers.

Currently deployed services:
- **Vault** (HashiCorp) - secrets management
- **Netbox** - network infrastructure management (IPAM/DCIM)
- **Elasticsearch** - log storage and indexing (vm001-2)
- **Kibana** - log visualization and dashboards (vm001-2, auth via nginx Basic Auth)
- **Filebeat** - log collection on vm001-1, vm001-2 and vm1-2
- **ElastAlert2** - alerting on log patterns (Discord notifications)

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
│   ├── nginx_proxy/                # reverse proxy (vault.arpa, kibana.arpa, netbox.arpa…)
│   ├── pfsense/                    # Firewall Configuration
│   ├── pfsense_api/                # pfSense REST API setup & key management
│   ├── wireguard/                  # WireGuard S2S tunnel
│   ├── kibana/                     # Kibana + Elasticsearch + Filebeat + ElastAlert2 + Killswitch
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
  > [!TIP]
  > verify with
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

> [!NOTE]
> So all the credentials that are NOT useful at runtime should NOT be in HashiCorp Vault. Ansible should NOT need the vault to configure apps, secrets should be in Ansible vault. Though, secrets that are useful at runtime should be in the HashiCorp vault.
>
> When Adding an application that other services/users will need secret for,
> The best move is to have this new service add its secrets to HashiCorp
> Vault automatically, and have other services access HashiCorp Vault to get those.

### Testing

To test a hosted website inside the trusted network (example : 
http://vault.arpa), you can issue the following command:
```bash
ssh -ND 9999 <host>
```
`<host>` can be replaced by any host with network access to the websites.
For example `vm1-2` can access most hosted websites. 

Once issued, leave the terminal opened and add in your browser a SOCKS config
(with host `localhost` and port `9999`). Then you can type the local dns in
your browser. Try kibana.arpa