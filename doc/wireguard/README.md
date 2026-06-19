# WireGuard Documentation

This documentation describes how WireGuard is used, deployed and configured
in the project (**site-to-site** tunnel between the two pfSense firewalls).

## Overview (in one minute)

The project links **two** remote sites, each protected by a pfSense firewall:

- **Master site**: `pfsense-vm1` - LAN `10.1.0.0/16`
- **Slave site**: `pfsense-vm001` - LAN `10.2.0.0/16`

So that the machines of one site can communicate **in an encrypted way** with
the machines of the other site over the Internet, a **pfSense-to-pfSense
WireGuard VPN tunnel** ("site-to-site") is set up.

```
   Master site (10.1.0.0/16)                Slave site (10.2.0.0/16)
   ┌──────────────────────┐                 ┌──────────────────────┐
   │   pfsense-vm1         │ encrypted tunnel │   pfsense-vm001       │
   │   WAN 5.196.51.229    │◀═══════════════▶│   WAN 5.39.122.41     │
   │   tunnel 10.100.0.1   │   UDP 51820     │   tunnel 10.100.0.2   │
   └──────────────────────┘   10.100.0.0/24  └──────────────────────┘
```

Everything is **automated via Ansible**: installation of the WireGuard package,
creation of the tunnel, peers, interface, firewall rules and routes, then
verification that the tunnel is properly up.

## Contents

1. [Architecture and operation](01-architecture-operation.md)
   - what happens, in simple terms.
2. [Deployment with Ansible](02-ansible-deployment.md)
   - role, playbook, order of operations, commands.
3. [Keys, tunnel addresses and peers](03-keys-addresses-peers.md)
   - key generation, where addresses and peers are defined.
4. [Verification and troubleshooting](04-verification-troubleshooting.md)
   - how to check that it works and resolve common problems.

## Where the files are located

| Element | Path |
|---------|------|
| WireGuard Ansible role | `config/ansible/roles/wireguard/` |
| Site-to-site tasks | `config/ansible/roles/wireguard/tasks/site_to_site.yml` |
| Package installation | `config/ansible/roles/wireguard/tasks/install.yml` |
| Related firewall rules | `config/ansible/group_vars/all/wireguard.yml` |
| Per-firewall variables | `config/ansible/host_vars/pfsense-vm1/vars.yml` and `.../pfsense-vm001/vars.yml` |
| Private/public keys (encrypted) | `config/ansible/host_vars/<firewall>/secret.yml` |
| Main playbook | `config/ansible/site.yml` |
