# Addressing plan

This is not the first version, but due to project constraints, this is a
tradeoff.

## Objective

Define a consistent, simple, and scalable VLAN architecture for:
- On-Premise Site
- Remote Site
- Optional Sites (duplicates of the remote one)

The architecture must ensure:
- Isolation of environments
- Securing the critical VLANs
- Scalability without major redesign

> Critical VLANs are VLAN were security related services sit.

---

# 1. Design Principles

- Minimal yet secure segmentation
- Strict isolation of the Critical VLANs
- Inter-VLAN routing only via pfSense
- Principle of least privilege
- Inter-site VPN carrying only the necessary subnets

---

# 2. VLAN Definition

| VLAN ID | Name       | Role                                          |
| ------- | ---------- | --------------------------------------------- |
| 10      | Users      | Employee workstations + internal applications |
| 20      | Management | Management applications                       |
| 98      | Critical   | Security infrastructure                       |
| 99      | Bastion    | Hold only the Bastion                         |
| 200     | Guest      | Isolated visitor network                      |

Here is a quick overview:

![VLANs overview](./lld-vlans.drawio.svg)

---

# 3. Rationale

## VLAN 10 - Users

Contains:
- Employee workstations
- Some internal application services

The goal is for internal users not to be in direct contact with critical
application, but still have some freedom in a controlled environment.

Traffic is restricted to:
- Exposed management applications
- Other users
- Outbound internet

---

## VLAN 20 - Management

Contains:
- Non-critical management applications like the Elastic stack
- Administration tools

The goal is to seperate the hosting of applications that might be access
restricted. Those are not critical though and rules can be flexible.

Traffic is restricted to:
- inside the VLAN
- Some specific routes to hosted services with USER
- Some specific routes with BASTION


---

## VLAN 98 - Critical

Contains:
- Critical application with security impact
- Vault
- NetBox (IPAM)

Goal:
- Completely isolate critical components
- Prevent any direct access from VLAN Users or Guest

Traffic is restricted to:
- Very specific routes for Vault access
- Zero trust (Not possible with current Proxmox Setup)

---

## VLAN 99 - Bastion

As the Bastion is exposed to external traffic, the decision to separate
it from the critical VLAN to emulate a zero trust has been taken.


This has about the same rules as the critical with an additional separation.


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

| VLAN | Subnet        |
| ---- | ------------- |
| 10   | 10.1.10.0/24  |
| 20   | 10.1.20.0/24  |
| 98   | 10.1.98.0/24  |
| 99   | 10.1.99.0/24  |
| 200  | 10.1.200.0/24 |

## Site 2 - Remote

| VLAN | Subnet        |
| ---- | ------------- |
| 10   | 10.2.10.0/24  |
| 20   | 10.2.20.0/24  |
| 98   | 10.2.98.0/24  |
| 200  | 10.2.200.0/24 |

> No Bastion on others sites planed.

## Site 3 - Future

| VLAN | Subnet        |
| ---- | ------------- |
| 10   | 10.3.10.0/24  |
| 20   | 10.3.20.0/24  |
| 98   | 10.3.98.0/24  |
| 200  | 10.3.200.0/24 |

> No Bastion on others sites planed.