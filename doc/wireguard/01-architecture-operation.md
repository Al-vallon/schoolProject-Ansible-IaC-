# 1. Architecture and operation

## 1.1 The problem to solve

We have two geographically separated sites, each with its own private network:

- **Master site** (`pfsense-vm1`): internal network `10.1.0.0/16`
- **Slave site** (`pfsense-vm001`): internal network `10.2.0.0/16`

These two private networks cannot "see" each other directly: between them, there
is only the Internet. Yet we want the machines of the master site to be able to
talk to the machines of the slave site (and vice versa), **without exposing this
traffic in clear text** over the Internet.

## 1.2 The solution: a site-to-site WireGuard tunnel

WireGuard is a modern, fast and simple VPN. Here, it is installed **on each
pfSense** and creates an **encrypted tunnel** between the two firewalls.

In practice, we obtain an "encrypted virtual cable" between the two pfSense
firewalls. Everything that enters one side comes out the other, encrypted while
travelling over the Internet.

```
Master LAN                pfsense-vm1 ══════ tunnel ══════ pfsense-vm001                Slave LAN
10.1.0.0/16  ───────────▶ 10.100.0.1                       10.100.0.2 ───────────▶ 10.2.0.0/16
                          (encrypts)                          (decrypts)
```

This is a "**site-to-site**" tunnel (as opposed to a "user" access where it
would be a laptop connecting): two entire networks are linked via their
respective firewalls.

## 1.3 The key elements of the tunnel

| Element | Value | Role |
|---------|--------|------|
| Tunnel name | `wg0` / interface `tun_wg0` | The WireGuard interface created on pfSense |
| Assigned interface | `opt6` (name `S2S_WireGuard`) | To apply routing and firewall rules |
| Listening port | **UDP 51820** | The port on which the pfSense firewalls exchange encrypted traffic |
| Tunnel network | `10.100.0.0/24` | The "small network" internal to the tunnel |
| Master tunnel address | `10.100.0.1/30` | The IP of `pfsense-vm1` in the tunnel |
| Slave tunnel address | `10.100.0.2/30` | The IP of `pfsense-vm001` in the tunnel |

> The `10.100.0.x` addresses are **not** the site networks: they are addresses
> internal to the tunnel, just so that the two endpoints can identify each
> other. The real networks exchanged are `10.1.0.0/16` and `10.2.0.0/16`.

## 1.4 The notion of "peer" and `allowed_ips`

In WireGuard, each endpoint declares the other endpoint as a **peer**. For each
peer, we specify:

- its **public key** (for encryption and authentication),
- its **endpoint**: the public address (WAN IP) + the port to reach it,
- its **`allowed_ips`**: the list of networks that we accept to route *to* this
  peer through the tunnel.

The `allowed_ips` play **two roles**: they are both a filter (which traffic is
allowed into the tunnel) and a routing table (which traffic goes into the
tunnel).

Example, as seen from `pfsense-vm1`, the peer `pfsense-vm001` has as
`allowed_ips`:

| Allowed network | Why |
|-----------------|----------|
| `10.100.0.2/32` | The peer's IP in the tunnel |
| `10.100.0.0/16` | The internal tunnel network (gateway) |
| `10.2.0.0/16` | The **remote LAN** of the slave site we want to reach |

It is this `10.2.0.0/16` line that allows, from the master site, reaching the
machines of the slave site via the tunnel (and symmetrically, the slave site
declares `10.1.0.0/16` to reach the master site).

## 1.5 The complete path of a packet

Example: a `10.1.98.x` machine on the master site wants to reach a `10.2.98.x`
machine on the slave site.

1. The machine sends its packet to its gateway, the firewall `pfsense-vm1`.
2. `pfsense-vm1` sees that `10.2.0.0/16` is in the `allowed_ips` of the peer
   `pfsense-vm001` → it encrypts the packet and encapsulates it in WireGuard.
3. The encrypted packet leaves over **UDP 51820** towards the **WAN IP** of
   `pfsense-vm001` (`5.39.122.41`).
4. `pfsense-vm001` receives, decrypts, and routes the packet to its machine
   `10.2.98.x` on its LAN.
5. The reply takes the reverse path.

For all this to work, the Ansible deployment also sets up:

- the **firewall rules** (allow inbound UDP 51820 on the WAN +
  allow traffic on the tunnel interface + allow internal VLANs to
  reach the remote LAN),
- the **static routes** towards the remote LAN and the peer's tunnel IP.

All of this is detailed on the [Deployment with Ansible](02-ansible-deployment.md) page.
