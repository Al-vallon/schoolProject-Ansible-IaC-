# 4. Verification and troubleshooting

## 4.1 Automatic verification (built into the deployment)

At the end of the role, `site_to_site.yml` tests the tunnel itself:

1. It sends a **ping** from pfSense towards the peer's tunnel IP
   (`POST /api/v2/diagnostics/ping/`, on the `tun_wg0` interface).
2. It checks with an `assert` that the ping succeeded:

```yaml
- name: Assert tunnel is reachable
  ansible.builtin.assert:
    that:
      - item.json.data.result_code == 0
    fail_msg: "WireGuard tunnel to {{ item.item.name }} is DOWN ..."
    success_msg: "WireGuard tunnel to {{ item.item.name }} is UP"
```

If the playbook finishes without error, the tunnel is up. If it fails on this
task, the tunnel does not respond → see the troubleshooting below.

## 4.2 Manual verifications

### On the pfSense side (web interface)

- **VPN → WireGuard → Tunnels**: the `tun_wg0` tunnel must be *enabled*.
- **VPN → WireGuard → Peers**: the peer must show a recent *handshake* and
  **RX/TX counters that increase**.
- **Status → Interfaces**: the `S2S_WireGuard` interface (`opt6`) must be *up*
  with the IP `10.100.0.x`.

### On the command line (on the pfSense)

```bash
# State of the tunnel and peers (handshake, transfer)
wg show

# Check the interface
ifconfig tun_wg0
```

A **recent last handshake** and bytes transferred on both sides indicate a
functional tunnel.

### End-to-end test (inter-site)

From a machine on the master LAN (`10.1.0.0/16`), reach a machine on the slave
LAN (`10.2.0.0/16`):

```bash
ping 10.2.<vlan>.<x>
# or test a service
ssh user@10.2.<vlan>.<x>
```

## 4.3 Idempotence

Re-running the deployment a second time must result in the **same outcome** (the
role cleans up then recreates on each run):

```bash
ansible-playbook site.yml --limit firewalls --tags wireguard
```

## 4.4 Common problems

| Symptom | Likely cause | Solution |
|----------|----------------|----------|
| The playbook fails reading `/var/db/pfsense_api_key` | The `pfsense_api` role did not run | Re-run including `pfsense_api` (same tags), check that the pfSense REST API is enabled |
| Vault decryption error | Secret encrypted without a password provided | Add `--ask-vault-pass` (or a `vault-password-file`) |
| `<...>` placeholder in a key | `secret.yml` not filled in | Generate the keys (`wg genkey`/`wg pubkey`) and complete `wireguard_s2s_*` |
| Peer never established (no handshake) | Wrong `endpoint` (WAN IP) or wrong remote public key | Check `pfsense_*_wan_ip` and the peer's public key (via `hostvars`) |
| Handshake OK but no ping | WAN UDP/51820 rule missing or blocked | Check the `Allow WireGuard UDP inbound` rule on the WAN |
| Tunnel OK but remote LAN unreachable | Incomplete `allowed_ips` or VLAN rules | Check the remote LAN `/16` in `allowed_ips` and the `Allow to remote LAN via WireGuard` rules |
| Traffic blocked towards the remote LAN from a VLAN | Private-network blocking rule has priority | The WireGuard rule must be **before** `... block private networks` (`before:` option) |

## 4.5 Points of attention on ports and addresses

- **UDP 51820** must be open on the WAN of **both** firewalls.
- The public **WAN IPs** (`pfsense_vm1_wan_ip`, `pfsense_vm001_wan_ip`) are
  defined in `group_vars/all/vars.yml` and serve as the `endpoint`. If a WAN IP
  changes, it must be updated there.
- The `10.100.0.x` addresses are internal to the tunnel: do not confuse them
  with the LANs `10.1.0.0/16` / `10.2.0.0/16`.

## 4.6 Planned evolution: user access (wg1)

The file `roles/wireguard/tasks/user_access.yml` contains (in comments) a second
phase: a **user access** tunnel (`wg1` / `tun_wg1`, interface `opt7`), distinct
from the site-to-site one, with:

- a dedicated port per firewall (`51821` for the master, `51822` for the slave),
- its own tunnel network (`10.101.0.0/24` / `10.102.0.0/24`),
- automated key generation with storage in **Vault**.

This phase is **not active** currently: only the site-to-site tunnel is
deployed. The documentation above covers only the site-to-site phase.
