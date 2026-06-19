# 2. Deployment with Ansible

The Bastion is deployed by the Ansible role `config/ansible/roles/bastion/` on
`vm1-1`. It runs inside Docker with `network_mode: host` so SSH can bind to
port `22222` on the VM.

## 2.1 Prerequisites

| Requirement | Detail |
|-------------|--------|
| Docker on `vm1-1` | Installed by the `docker` role (runs before `bastion`) |
| pfSense base config | VLAN 99, DHCP static lease, firewall rules, WAN NAT `:22222` |
| SSH access to `vm1-1` | Ansible connects via `5.196.51.229:2222` (inventory `bastion_hosts`) |

Play order in `config/ansible/site.yml`:

```text
1. pfsense          (firewall, VLAN 99, NAT :22222)
2. docker           (Docker on all VMs, including vm1-1)
3. vault / nginx    (master chief services)
4. pfsense_api      (API key for WireGuard)
5. wireguard        (inter-site tunnel - bastion reaches slave site via this)
6. bastion          ← The Bastion on vm1-1
7. elasticsearch / kibana / netbox / filebeat
```

The bastion can reach machines on the slave site (`10.2.0.0/16`) because
WireGuard S2S is already up and pfSense allows SSH from the bastion VLAN.

## 2.2 Role structure

```text
roles/bastion/
├── defaults/main.yml           # groups, users, ports, policies
├── tasks/
│   ├── main.yml                # Docker deploy, admin account, orchestration
│   ├── setup_groups.yml        # groups, ACLs, egress key deployment
│   ├── setup_users.yml         # test users (demo only)
│   └── deploy_egress_keys.yml  # standalone egress key task (included from setup_groups)
├── templates/
│   ├── bastion.conf.j2         # The Bastion JSON config
│   └── docker-compose.yml.j2   # ovhcom/the-bastion container
└── handlers/main.yml           # restart container, wait for sshd
```

## 2.3 Step 1 - Container deployment (`main.yml`)

| # | Step | Detail |
|---|------|--------|
| 1 | Create directories | `/opt/services/bastion/` (data, logs, config) |
| 2 | Render templates | `bastion.conf`, `docker-compose.yml` |
| 3 | Start container | `docker compose up -d` |
| 4 | Wait for sshd | Poll until `sshd` is running inside the container |
| 5 | Configure SSH port | Set `Port 22222` in container `sshd_config` |
| 6 | Initialize bastion | `/opt/bastion/bin/admin/install --minimal` |
| 7 | First admin | Create `bastionadmin` (or `bastion_first_admin_name`) |

On first run, if no admin public key is provided (`bastion_admin_ssh_pubkey_path`),
the role generates an ed25519 key pair and prints connection instructions.

## 2.4 Step 2 - Groups and egress keys (`setup_groups.yml`)

For each group defined in `bastion_groups`:

1. Create the group (if missing) via `--osh` plugin.
2. Add servers to the group ACL.
3. Fetch the group's egress public key from the bastion container.
4. Deploy the key to each target VM's `authorized_keys` (via `delegate_to`).

Keys are matched by regexp (`<group>@bastion`) so re-runs replace stale keys
without touching unrelated entries.

## 2.5 Step 3 - Test users (`setup_users.yml`)

If `bastion_users` is non-empty, the role creates demo accounts, adds them to
their groups, and pauses with copy-paste connection commands.

> These users are for **testing and demonstrations**. Remove or restrict them in
> production.

## 2.6 Run the deployment

From `config/ansible/`:

```bash
# Full deployment (includes bastion)
./run.sh

# Bastion only
./run.sh --limit vm1-1 --tags bastion

# Bastion + Docker prerequisite
./run.sh --limit vm1-1 --tags docker,bastion
```

With Ansible Vault:

```bash
./run.sh --limit vm1-1 --tags bastion --ask-vault-pass
```

## 2.7 Idempotence

- Container config is templated; changes trigger a handler restart.
- Admin account creation is skipped if the account already exists.
- Group and user setup checks existence before creating.
- Egress keys are updated in place via `lineinfile`.

Re-running the role is safe and brings the bastion back to the declared state.

For group/user variables and key management, see
[Groups, users and keys](03-groups-users-and-keys.md).
