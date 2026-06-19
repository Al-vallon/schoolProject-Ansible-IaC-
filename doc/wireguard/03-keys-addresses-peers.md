# 3. Keys, tunnel addresses and peers

This page explains **where** and **how** the three elements essential to the
tunnel are defined: the encryption keys, the tunnel addresses, and the peers.

## 3.1 Overview of the variables

The WireGuard configuration is spread across three places:

| What | File | Content |
|------|---------|---------|
| Private/public keys (secrets) | `host_vars/<firewall>/secret.yml` (Vault-encrypted) | `wireguard_s2s_private_key`, `wireguard_s2s_public_key` |
| Tunnel addresses + peers | `host_vars/<firewall>/vars.yml` | `wireguard` dictionary + `wireguard_remote_lan_cidr` |
| Firewall rules | `group_vars/all/wireguard.yml` | `pfsense_firewall_wireguard_rules`, etc. |

Each firewall (`pfsense-vm1` and `pfsense-vm001`) therefore has **its own pair
of files** `vars.yml` + `secret.yml`.

## 3.2 Creating the WireGuard keys

WireGuard uses a **private key / public key** pair per endpoint:

- The **private key** stays secret on the firewall and is used to decrypt.
- The **public key** is derived from the private one and is shared with the peer
  on the other side (which uses it to encrypt what it sends us).

### How to generate a key pair

WireGuard provides two commands (`wg genkey` and `wg pubkey`). To generate a
pair:

```bash
# Generate a private key, and derive the public key from it
wg genkey | tee privatekey | wg pubkey > publickey

cat privatekey   # → to put in wireguard_s2s_private_key
cat publickey    # → to put in wireguard_s2s_public_key
```

> The same generation scheme is visible (in comments, for the future user
> access) in `roles/wireguard/tasks/user_access.yml`: `wg genkey` then
> `echo <key> | wg pubkey`, with possible storage in Vault. For the current
> site-to-site tunnel, the keys are generated once and then placed in the
> `secret.yml` files.

You need to generate **one pair per firewall**:

- one pair for `pfsense-vm1`,
- one pair for `pfsense-vm001`.

### Where to put the keys

In `host_vars/<firewall>/secret.yml`:

```yaml
wireguard_s2s_private_key: "<private key of THIS firewall>"
wireguard_s2s_public_key:  "<public key of THIS firewall>"
```

### How the keys are used

In `host_vars/<firewall>/vars.yml`, the `wireguard` dictionary references these
variables:

```yaml
wireguard:
  private_key: "{{ wireguard_s2s_private_key }}"   # local private key
  public_key:  "{{ wireguard_s2s_public_key }}"    # local public key
```

The important point for a tunnel: **each firewall must know the other's public
key**. This is done thanks to `hostvars`, which allows reading a variable from
another host of the inventory:

```yaml
# vars.yml of pfsense-vm1, in the peers list
peers:
  - name: "pfsense-vm001"
    public_key: "{{ hostvars['pfsense-vm001']['wireguard_s2s_public_key'] }}"
```

Thus `pfsense-vm1` automatically retrieves the public key of `pfsense-vm001`,
and vice versa. No need to manually copy-paste the keys from one file to
another.

### Encryption of secrets (Ansible Vault)

The private keys **must never be in clear text** in the repository. The
`secret.yml` files are encrypted with Ansible Vault:

```bash
# Encrypt a secrets file
ansible-vault encrypt config/ansible/host_vars/pfsense-vm1/secret.yml
ansible-vault encrypt config/ansible/host_vars/pfsense-vm001/secret.yml

# Edit it later
ansible-vault edit config/ansible/host_vars/pfsense-vm1/secret.yml
```

An encrypted file starts with `$ANSIBLE_VAULT;1.1;AES256` (this is the case in
the repository). At deployment time, we unlock with `--ask-vault-pass` (or a
`vault-password-file`).

## 3.3 Tunnel addresses

Each endpoint has an address **internal to the tunnel**, in the `10.100.0.0/24`
network. It is defined in `host_vars/<firewall>/vars.yml`:

**`pfsense-vm1`** (`host_vars/pfsense-vm1/vars.yml`):

```yaml
wireguard:
  address: "10.100.0.1"   # IP of this firewall INSIDE the tunnel
  mask: 30
```

**`pfsense-vm001`** (`host_vars/pfsense-vm001/vars.yml`):

```yaml
wireguard:
  address: "10.100.0.2"   # IP of this firewall INSIDE the tunnel
  mask: 30
```

These `address` / `mask` values are injected:

- into the **tunnel creation** (`addresses` field of the API),
- then into the **creation of the interface** `S2S_WireGuard` (GraphQL
  `createInterface(..., ipaddr, subnet, ...)`).

> The listening port is also in this dictionary:
> `listen_port: "51820"` (identical on both sides).

## 3.4 Peer definition

The peer describes **the firewall on the other side**. It is listed under
`wireguard.peers` in the `vars.yml` of each firewall.

Complete example, as seen from `pfsense-vm1`
(`host_vars/pfsense-vm1/vars.yml`):

```yaml
wireguard:
  ...
  peers:
    - name: "pfsense-vm001"
      # Public key of the remote peer, retrieved via hostvars
      public_key: "{{ hostvars['pfsense-vm001']['wireguard_s2s_public_key'] }}"
      allowed_ips:
        - address: 10.100.0.2      # IP of the peer in the tunnel
          mask: 32
          descr: vm001
        - address: "10.100.0.0"    # tunnel network (gateway)
          mask: 16
          descr: gateway
        - address: "10.2.0.0"      # remote LAN to reach
          mask: 16
          descr: vm001 LAN
      # Endpoint = public WAN IP of the remote firewall
      endpoint: "{{ hostvars['pfsense-vm001']['pfsense_wan_ip'] }}"
      # Listening port of the remote firewall
      port: "{{ hostvars['pfsense-vm001']['wireguard']['listen_port'] }}"
```

The fields, one by one:

| Field | Role | Value here |
|-------|------|------------|
| `name` | Peer label | `pfsense-vm001` |
| `public_key` | Public key of the peer (encryption/auth) | read via `hostvars` |
| `allowed_ips` | Networks routed/allowed in the tunnel towards this peer | peer's /32 IP, tunnel network, remote LAN |
| `endpoint` | Where to reach the peer on the Internet | its **WAN IP** |
| `port` | UDP port of the peer | `51820` |

### The symmetric pair

The configuration is a **mirror** from one site to the other:

| | `pfsense-vm1` | `pfsense-vm001` |
|-|---------------|------------------|
| Local tunnel IP | `10.100.0.1` | `10.100.0.2` |
| Local LAN | `10.1.0.0/16` | `10.2.0.0/16` |
| Peer (`endpoint`) | WAN of vm001 (`5.39.122.41`) | WAN of vm1 (`5.196.51.229`) |
| `allowed_ips` of the remote LAN | `10.2.0.0/16` | `10.1.0.0/16` |
| `wireguard_remote_lan_cidr` | `10.2.0.0/16` | `10.1.0.0/16` |

The `wireguard_remote_lan_cidr` variable (in the same `vars.yml`) is used by the
tasks that add the **static route** towards the remote LAN.

## 3.5 Associated firewall rules

Defined in `group_vars/all/wireguard.yml`, they are applied by the role (and
aggregated by the `pfsense` role):

- **`Allow WireGuard UDP inbound`** - allows inbound UDP `51820` on the WAN
  (otherwise the remote peer cannot establish the tunnel).
- **`Allow WireGuard tunnel traffic`** - allows `10.100.0.0/24` traffic on the
  tunnel interface (`opt6`).
- **`Allow to remote LAN via WireGuard`** (`critical` and `management` VLANs) -
  allows the internal VLANs to reach the remote LAN
  (`wireguard_remote_lan_cidr`), **placed before** the private-network blocking
  rules so it is not blocked.

## 3.6 Summary: what must be filled in for a new site?

1. Generate a key pair (`wg genkey | wg pubkey`).
2. Put the keys in `host_vars/<firewall>/secret.yml`
   (`wireguard_s2s_private_key`, `wireguard_s2s_public_key`) and encrypt the
   file with Ansible Vault.
3. Fill in `host_vars/<firewall>/vars.yml`:
   - `wireguard.address` / `wireguard.mask` (tunnel IP),
   - `wireguard.peers` (with `hostvars` for the public key and WAN IP of the
     peer),
   - `wireguard_remote_lan_cidr` (the remote LAN).
4. Check that the peer's WAN IP is properly defined in
   `group_vars/all/vars.yml` (`pfsense_*_wan_ip`).
5. Deploy (see [Deployment with Ansible](02-ansible-deployment.md)).
