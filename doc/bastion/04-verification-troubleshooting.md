# 4. Verification and troubleshooting

## 4.1 Automatic verification (built into the deployment)

The role performs several implicit checks:

| Check | When | Expected |
|-------|------|----------|
| Container running | After `docker compose up -d` | `thebastion` container is up |
| sshd ready | Poll up to 60 s | `pgrep -f sshd` succeeds inside container |
| Admin account | First deploy | `bastionadmin` exists |
| Group egress keys | `setup_groups.yml` | Public keys deployed to all `delegate_to` targets |
| Test users | `setup_users.yml` | Pause prompt with working SSH command |

If the playbook finishes without error, the bastion is in the declared state.

## 4.2 Manual verifications

### External connectivity (WAN)

From any machine on the Internet:

```bash
# Bastion SSH port reachable through pfSense NAT
nc -zv 5.196.51.229 22222

# Connect as a test user
ssh -i testmgmt_key -p 22222 -t testmgmt@5.196.51.229 -- ubuntu2@10.2.20.100
```

### On vm1-1 (direct SSH via Ansible path :2222)

```bash
# Container status
cd /opt/services/bastion && docker compose ps

# sshd inside container
docker compose exec bastion pgrep -af sshd

# Bastion logs
docker compose logs --tail=50 bastion
ls -la /opt/services/bastion/logs/
```

### On pfSense (web UI)

- **Firewall → NAT → Port Forward**: rule **Bastion SSH** — WAN `:22222` → `10.1.99.100:22222`.
- **Firewall → Rules → Bastion**: allow SSH to Critical and Management VLANs.
- **Services → DHCP → Static mappings**: `vm1` at `10.1.99.100` on VLAN 99.

### Admin shell

```bash
ssh -i bastionadmin_key -p 22222 bastionadmin@5.196.51.229 -- --osh help
ssh -i bastionadmin_key -p 22222 bastionadmin@5.196.51.229 -- --osh groupInfo --group infra
```

## 4.3 Common issues

### Connection refused on port 22222

| Cause | Fix |
|-------|-----|
| Container not running | `docker compose up -d` in `/opt/services/bastion` |
| sshd not listening on 22222 | Re-run `./run.sh --limit vm1-1 --tags bastion` |
| pfSense NAT missing | Re-run `./run.sh --limit pfsense-vm1 --tags pfsense` |
| Wrong WAN IP | Check `pfsense_vm1_wan_ip` in group vars |

### Authentication succeeds but target connection fails

| Cause | Fix |
|-------|-----|
| User not in group | `--osh groupAddMember` or re-run user setup |
| Egress key not on target | Re-run bastion role; check `authorized_keys` on target |
| WireGuard tunnel down | See [WireGuard troubleshooting](../wireguard/04-verification-troubleshooting.md) |
| pfSense blocks SSH from VLAN 99 | Verify BASTION → CRITICAL/MANAGEMENT rules |
| Target user wrong | Match `user` in `bastion_groups` servers list |

### `Permission denied (publickey)` on bastion itself

| Cause | Fix |
|-------|-----|
| Wrong user key | Use the key printed during deploy or regenerate test user |
| Admin not created | Re-run role; check `docker compose logs bastion` |
| MFA required | Complete MFA setup per [OVH docs](https://ovh.github.io/the-bastion/) |

### Ansible cannot reach vm1-1

Ansible uses port **2222** (not 22222):

```bash
ssh -p 2222 vm1@5.196.51.229
```

Check inventory `bastion_hosts` in `config/ansible/inventory/hosts.yml`.

## 4.4 Recovery

For full infrastructure rebuild, SSH access via the bastion is a prerequisite.
See the [disaster recovery plan](../incident/disaster-recovery-plan.md).

To redeploy only the bastion after an incident on `vm1-1`:

```bash
cd config/ansible
./run.sh --limit vm1-1 --tags docker,bastion --ask-vault-pass
```

For SSH brute-force alerts involving the bastion, see
[Appendix J — Security incidents](../incident/disaster-recovery-plan.md#appendix-j--security-incidents)
in the DRP.

## 4.5 Security notes

- Test users (`testinfra`, `testmgmt`) and auto-generated keys are for
  **demonstration**. Restrict or remove them before production use.
- The bastion is the only VM intentionally exposed for external SSH (via NAT).
- All bastion sessions should appear in Kibana once Filebeat shipping is
  configured for bastion logs.
