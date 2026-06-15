# VLAN SETUP

This is the first defined VLAN segmentation.
Unfortunately, as most of the project, this is not do-able.
The reason ? Not enough VMs available. To see the final addressing plan,
with a lot of tradeoffs we would not see in industrial infrastructure, see
[VLANs specifications](../specifications/Vlans.md)

## Objective

Define a consistent, simple, and scalable VLAN architecture for:
- On-Premise Site
- Remote Site
- Site 3 (optional)

The architecture must ensure:
- Isolation of environments
- Securing the Management VLAN
- Scalability without major redesign

---

# 1. Design Principles

- Minimal yet secure segmentation
- Strict isolation of the Management VLAN
- Inter-VLAN routing only via pfSense
- Principle of least privilege
- Inter-site VPN carrying only the necessary subnets

---

# 2. VLAN Definition

| VLAN ID | Name       | Role |
|----------|------------|------|
| 10       | Users      | Employee workstations + access to internal applications |
| 98       | Security   | Security infrastructure |
| 99       | Management | Administration infrastructure |
| 200      | Guest      | Isolated visitor network |

---

# 3. Rationale

## VLAN 10 - Users

Contains:
- Employee workstations
- Internal application services

Traffic is restricted to:
- Management VLAN (forbidden)
- Other VLANs only if allowed by the firewall

---

## VLAN 98 - Security

Contains:
- Bastion
- Vault

Goal:
- Completely isolate the critical components
- Prevent any direct access from VLAN Users or Guest

---

## VLAN 99 - Management

Contains:
- pfSense
- Proxmox
- NetBox
- Administration tools

Goal:
- Completely isolate the management components
- Prevent any direct access from VLAN Users or Guest

---

## VLAN 200 - Guest

Totally isolated network:

- No access to internal VLANs
- Internet access only
- Strict filtering via pfSense

Choosing VLAN 200 improves clarity and the logical separation of environments.

# 4. Addressing Plan

The addressing plan is structured using the model:

10.<SiteID>.<VLANID>.0/24

## Site 1 - On-Prem

| VLAN | Subnet |
|------|--------|
| 10   | 10.1.10.0/24 |
| 98   | 10.1.98.0/24 |
| 99   | 10.1.99.0/24 |
| 200  | 10.1.200.0/24 |

## Site 2 - Remote

| VLAN | Subnet |
|------|--------|
| 10   | 10.2.10.0/24 |
| 98   | 10.2.98.0/24 |
| 99   | 10.2.99.0/24 |
| 200  | 10.2.200.0/24 |

## Site 3 - Future

| VLAN | Subnet |
|------|--------|
| 10   | 10.3.10.0/24 |
| 98   | 10.3.98.0/24 |
| 99   | 10.3.99.0/24 |
| 200  | 10.3.200.0/24 |


## LLD overview

![LLD Network](./LLD-Network.drawio.svg)