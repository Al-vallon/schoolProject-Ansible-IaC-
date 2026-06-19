# Bastion Ansible Role

Deploys [The Bastion](https://github.com/ovh/the-bastion) on `vm1-1` (master
site, VLAN 99) via Docker Compose.

**Full documentation:** [doc/bastion/README.md](../../../doc/bastion/README.md)

## Quick reference

| Item | Value |
|------|--------|
| Target host | `vm1-1` (`bastion_hosts`) |
| External SSH | `5.196.51.229:22222` (pfSense NAT) |
| Playbook tag | `bastion` |
| Defaults | `defaults/main.yml` (groups, users, port) |
| Host overrides | `host_vars/vm1-1/vars.yml` |

## Deploy

```bash
cd config/ansible
./run.sh --limit vm1-1 --tags bastion
```

## Connect through the bastion

```bash
ssh -i <USER_KEY> -p 22222 -t \
    <BASTION_USER>@5.196.51.229 \
    -- <TARGET_USER>@<TARGET_IP>
```

Example:

```bash
ssh -i testmgmt_key -p 22222 -t \
    testmgmt@5.196.51.229 -- ubuntu2@10.2.20.100
```

See [doc/bastion/](../../../doc/bastion/) for architecture, groups, keys and
troubleshooting.
