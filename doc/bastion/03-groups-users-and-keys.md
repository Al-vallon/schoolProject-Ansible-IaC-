# 3. Groups, users and keys

## 3.1 Key types

| Key | Owner | Purpose | Stored where |
|-----|-------|---------|--------------|
| **Admin key** | `bastionadmin` | Manage bastion accounts and groups (`--osh` commands) | Generated on first deploy under `roles/bastion/../admin_keys/` on `vm1-1`, or supplied via `bastion_admin_ssh_pubkey_path` |
| **User key** | Bastion user (e.g. `testinfra`) | Authenticate *to* the bastion | Generated in `user_keys/` on `vm1-1` during test user setup |
| **Egress key** | Bastion group (e.g. `infra`) | Bastion authenticates *to* target VMs | Private key inside bastion container; public key deployed to target `authorized_keys` |

Users never need the egress private key. They only need their own user key to
reach the bastion.

## 3.2 Default groups

Defined in `config/ansible/roles/bastion/defaults/main.yml`:

### `infra`

Full infrastructure access:

| Target | User | IP |
|--------|------|-----|
| `vm1-1` | `vm1` | `10.1.99.100` |
| `vm1-2` | `vm2` | `10.1.98.100` |
| `vm001-1` | `ubuntu1` | `10.2.98.100` |
| `vm001-2` | `ubuntu2` | `10.2.20.100` |

### `management`

Monitoring access only:

| Target | User | IP |
|--------|------|-----|
| `vm001-2` | `ubuntu2` | `10.2.20.100` |

Each server entry supports:

```yaml
- host: "10.2.20.100"
  user: ubuntu2
  delegate_to: vm001-2    # Ansible inventory host for key deployment
  port: 22              # optional, default 22
```

`delegate_to` is required for automatic egress key deployment.

## 3.3 Default test users

| User | Groups | Typical test target |
|------|--------|---------------------|
| `testinfra` | `infra` | First server in `infra` group |
| `testmgmt` | `management` | `ubuntu2@10.2.20.100` |

After deployment, Ansible pauses and prints the private key and SSH command for
each test user.

## 3.4 Host-specific overrides

`config/ansible/host_vars/vm1-1/vars.yml` overrides role defaults:

| Variable | Value | Effect |
|----------|-------|--------|
| `bastion_allowed_networks` | `10.1.0.0/16`, `10.2.0.0/16`, WireGuard ranges | Restrict bastion egress |
| `bastion_mfa_policy` | `enabled` | MFA required for bastion accounts |
| `bastion_https_proxy_enabled` | `true` | Enable HTTPS proxy for web services |
| `bastion_interactive_mode_timeout` | `300` | Interactive session timeout (seconds) |

## 3.5 Adding a new group

1. Edit `bastion_groups` in `defaults/main.yml` or `host_vars/vm1-1/vars.yml`.
2. List target servers with `host`, `user`, and `delegate_to`.
3. Re-run: `./run.sh --limit vm1-1 --tags bastion`.

## 3.6 Adding a new user

**For testing** — add to `bastion_users` in defaults and re-run the role.

**For production** — connect as admin and use `--osh` commands:

```bash
ssh -i bastionadmin_key -p 22222 bastionadmin@5.196.51.229
# inside bastion interactive shell:
--osh accountCreate --account <name>
--osh groupAddMember --group <group> --account <name>
```

See the [upstream account management guide](https://ovh.github.io/the-bastion/).

## 3.7 Egress key deployment mechanism

When groups are configured, `setup_groups.yml`:

1. Runs `groupInfo` inside the bastion container to extract the egress public key.
2. Delegates to each target VM and writes the key to
   `/home/<user>/.ssh/authorized_keys`.
3. Uses regexp `<groupname>@bastion` so only the matching line is updated.

If `KEY_NOT_FOUND` appears during deployment, the group may not have been
created correctly — re-run the role or check bastion logs.

## 3.8 Network policies

`bastion_allowed_networks` in `bastion.conf` restricts which destination
networks the bastion may connect to. `bastion_forbidden_networks` takes
precedence if set.

This is a **second layer** on top of pfSense firewall rules on VLAN 99.
