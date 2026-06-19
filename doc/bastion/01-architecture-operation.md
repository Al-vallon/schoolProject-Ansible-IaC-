# 1. Architecture and operation

## 1.1 The problem to solve

The infrastructure spans two remote sites with private networks (`10.1.0.0/16`
and `10.2.0.0/16`). Administrators and operators need **SSH access from the
Internet** to internal machines, but exposing every VM directly on the WAN would
be unsafe and hard to audit.

The project requirement `sec_bastion` mandates that remote access goes through
a bastion host.

## 1.2 The solution: The Bastion on the master site

[The Bastion](https://ovh.github.io/the-bastion/) (OVH) is deployed on
**`vm1-1` only** (master site). It acts as a single, audited entry point:

- Users authenticate to the bastion (SSH key + optional MFA).
- Every connection and command is logged.
- Access to internal machines is controlled through **groups** and **egress keys**.
- Users reach targets with a proxy command: `ssh … -- user@target`.

The slave site has **no bastion** (by design — see
[VLAN specifications](../specifications/Vlans.md)).

## 1.3 Network placement

| Layer | Detail |
|-------|--------|
| VLAN | **99 — Bastion** (`10.1.99.0/24`) |
| VM | `vm1-1` at `10.1.99.100` |
| Isolation | Bastion is separated from the critical VLAN (98) to limit blast radius |
| DNS | `bastion.arpa` → `10.1.99.100` (pfSense override on `pfsense-vm1`) |

Because the bastion is exposed to external traffic, it lives on its own VLAN
rather than alongside Vault, NetBox or Elasticsearch.

## 1.4 External access path

1. The user connects to the **pfSense WAN IP** of the master site
   (`5.196.51.229`) on port **22222**.
2. pfSense **NAT** forwards `WAN:22222` → `10.1.99.100:22222`.
3. The Bastion container listens on port **22222** on `vm1-1` (host networking).
4. From the bastion, SSH traffic is allowed by pfSense rules to:
   - the **Critical VLAN** (98) — e.g. `vm1-2`, `vm001-1` (via WireGuard),
   - the **Management VLAN** (20) — e.g. `vm001-2` (via WireGuard).

> Ansible reaches `vm1-1` through a **different** path: WAN port `2222` →
> `10.1.99.100:22` (direct SSH to the VM, not through The Bastion container).

## 1.5 Access model: groups and egress keys

The Bastion does not use personal SSH keys on each target. Instead:

| Concept | Role |
|---------|------|
| **Group** | Named set of target servers (ACL) |
| **Egress key** | One SSH key pair per group, used by the bastion to connect to targets |
| **User** | Bastion account belonging to one or more groups |
| **User key** | SSH key the user uses to authenticate *to* the bastion |

When a user connects through the bastion to a target, the bastion uses the
group's egress private key. Ansible deploys each group's egress **public** key
into `authorized_keys` on the target VMs.

Default groups (see `defaults/main.yml`):

| Group | Scope | Example targets |
|-------|--------|-----------------|
| `infra` | All infrastructure servers | `vm1-1`, `vm1-2`, `vm001-1`, `vm001-2` |
| `management` | Monitoring stack only | `vm001-2` (Kibana / Elasticsearch) |

Test users `testinfra` and `testmgmt` are created for demonstration.

## 1.6 Session flow

```mermaid
sequenceDiagram
    actor USER as USER (external network)
    participant PFSENSE as pfSense WAN NAT
    participant BASTION as The Bastion (vm1-1)
    participant VM as INTERNAL MACHINE
    USER->>PFSENSE: SSH :22222
    PFSENSE->>BASTION: forward to 10.1.99.100:22222
    USER->>BASTION: authenticate (user key)
    Note over BASTION: log connection
    BASTION->>VM: SSH with group egress key
    VM->>BASTION: session established
    BASTION->>USER: proxied session
    USER->>BASTION: remote command
    Note over BASTION: log command
    BASTION->>VM: execute via SSH
    VM->>BASTION: stdout / stderr
    BASTION->>USER: stdout / stderr
```

## 1.7 Connecting to a target

```bash
ssh -i <USER_KEY> -p 22222 -t \
    <BASTION_USER>@<PFSENSE_MASTER_WAN_IP> \
    -- <TARGET_USER>@<TARGET_IP>
```

| Placeholder | Meaning |
|-------------|---------|
| `<USER_KEY>` | Private key for bastion user authentication |
| `<BASTION_USER>` | Account on The Bastion (e.g. `testmgmt`) |
| `<PFSENSE_MASTER_WAN_IP>` | `5.196.51.229` (`pfsense_vm1_wan_ip`) |
| `<TARGET_USER>` | OS user on the target VM |
| `<TARGET_IP>` | Internal IP of the target |

Example — connect to `vm001-2` as `ubuntu2`:

```bash
ssh -i testmgmt_key -p 22222 -t \
    testmgmt@5.196.51.229 -- ubuntu2@10.2.20.100
```

For deployment details, see [Deployment with Ansible](02-ansible-deployment.md).
