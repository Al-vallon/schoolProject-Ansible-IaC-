# Bastion Documentation

This documentation describes how [The Bastion](https://github.com/ovh/the-bastion)
(OVH) is used, deployed and configured in the project: a **secure SSH jump host**
for external access to internal machines.

## Overview (in one minute)

External users cannot SSH directly into internal VMs. They connect to **The
Bastion** on the **master site only** (`vm1-1`, VLAN 99). The bastion
authenticates the user, logs the session, and proxies SSH to the target machine
using group-based egress keys.

```
   Internet                         Master site (10.1.0.0/16)
   ┌──────────┐   WAN :22222    ┌─────────────┐   SSH    ┌──────────────┐
   │  User    │ ──────────────▶ │  vm1-1      │ ───────▶ │  vm1-2       │
   │ (external)│   pfSense NAT  │  Bastion    │  VLAN    │  vm001-1     │
   └──────────┘                 │ 10.1.99.100 │          │  vm001-2 …   │
                                └─────────────┘          └──────────────┘
```

| Element | Value |
|---------|--------|
| Host | `vm1-1` |
| Internal IP | `10.1.99.100` |
| VLAN | 99 (Bastion) |
| External entry | `5.196.51.229:22222` (pfSense NAT → host port `22222`) |
| Software | [The Bastion](https://ovh.github.io/the-bastion/) in Docker (`ovhcom/the-bastion:sandbox`) |

Everything is **automated via Ansible**: Docker deployment, first admin account,
groups, egress keys on target VMs, and test users.

## Contents

1. [Architecture and operation](01-architecture-operation.md)
   — problem solved, network placement, access flow.
2. [Deployment with Ansible](02-ansible-deployment.md)
   — role, playbook order, commands.
3. [Groups, users and keys](03-groups-users-and-keys.md)
   — ACL model, variables, egress key deployment.
4. [Verification and troubleshooting](04-verification-troubleshooting.md)
   — how to test connections and fix common issues.

## Related documents

- [VLAN 99 — network design](../specifications/Vlans.md#vlan-99---bastion)
- [Machine assignment](../specifications/specifications.md) (`vm1-1`)
- [Disaster recovery prerequisites](../incident/disaster-recovery-plan.md)
- [Software overview — Bastion](../software/list-all-the-software.md#bastion)
- [Upstream documentation — The Bastion (OVH)](https://ovh.github.io/the-bastion/)

## Where the files are located

| Element | Path |
|---------|------|
| Bastion Ansible role | `config/ansible/roles/bastion/` |
| Role defaults (groups, users) | `config/ansible/roles/bastion/defaults/main.yml` |
| Host variables | `config/ansible/host_vars/vm1-1/vars.yml` |
| pfSense NAT (WAN :22222) | `config/ansible/host_vars/pfsense-vm1/vars.yml` |
| pfSense firewall rules (VLAN 99) | `config/ansible/roles/pfsense/defaults/main.yml` |
| Inventory group | `config/ansible/inventory/hosts.yml` (`bastion_hosts`) |
| Main playbook | `config/ansible/site.yml` — tag `bastion` |
