# Comparative Benchmark #

# VPN – OpenVPN vs WireGuard #
### 1. Network Architecture and Topology ###

| Criterion                              | OpenVPN                  | WireGuard                 |
| -------------------------------------- | ------------------------ | ------------------------- |
| Primary model                          | Client / Server          | Peer-to-peer              |
| Native topology                        | Hub-and-spoke            | Full-mesh or hub-and-spoke |
| Direct site-to-site communication      | No (via central server)  | Yes                       |
| Dependency on a central node           | Strong                   | Weak or optional          |
| Suited to distributed infrastructures  | Moderate                 | Excellent                 |

### 2. Resilience and Fault Tolerance ###
| Scenario                              | OpenVPN                         | WireGuard                     |
| ------------------------------------- | ------------------------------- | ----------------------------- |
| Central VPN server outage             | VPN fully unavailable           | No impact if direct tunnels   |
| Admin bastion outage                  | Total loss of inter-site access | Infra traffic maintained      |
| Continuity of Proxmox replications    | No                              | Yes                           |
| Continuity of inter-site backups      | No                              | Yes                           |
| Separation of admin vs infra traffic  | Complex                         | Native                        |

### 3. Network Performance ###
| Criterion                         | OpenVPN         | WireGuard  |
| -------------------------------- | --------------- | ---------- |
| Protocol                         | TLS (TCP/UDP)   | UDP        |
| Latency                          | Medium to high  | Very low   |
| Throughput                       | Medium          | High       |
| Overhead                         | Significant     | Very low   |
| Performance on unstable links    | Medium          | Excellent  |

### 4. Cryptographic Security ###
| Criterion                         | OpenVPN           | WireGuard         |
| --------------------------------- | ----------------- | ----------------- |
| Algorithms                        | Configurable      | Fixed (modern)    |
| Attack surface                    | Large             | Very small        |
| Key management                    | X.509 certificates | Public keys       |
| Code audit                        | Partial           | Complete          |
| Risk of misconfiguration          | High              | Low               |


### 5. Administration and Operations ###
| Criterion                     | OpenVPN  | WireGuard |
| ----------------------------- | -------- | --------- |
| Configuration complexity      | High     | Low       |
| Number of config files        | Large    | Minimal   |
| Long-term maintenance         | Heavy    | Light     |
| Readability of network rules  | Moderate | Excellent |
| Firewall integration          | Moderate | Excellent |

### 6. Fit for a Multi-Site Proxmox Project ###
| Use case                         | OpenVPN        | WireGuard |
| -------------------------------- | -------------- | --------- |
| Admin access via bastion         | Yes            | Yes       |
| Inter-site ZFS replication       | Not recommended | Recommended |
| Stretched cluster / storage      | Limited        | Suitable  |
| Inter-site backups               | Fragile        | Robust    |
| Scalability (adding a site)      | Complex        | Simple    |

### 7. Impact if Proxmox Admin / Bastion Is Unavailable ###
| Situation                        | OpenVPN         | WireGuard           |
| -------------------------------- | --------------- | ------------------- |
| Bastion unavailable              | Everything blocked | Infra traffic maintained |
| Administration impossible        | Yes             | Yes                 |
| Data still synchronized          | No              | Yes                 |
| Infra partially functional       | No              | Yes                 |

### Decision Summary ###
| Key project criterion            | Best-suited solution |
| -------------------------------- | -------------------- |
| Inter-site resilience            | WireGuard            |
| Operational simplicity           | WireGuard            |
| Security by default              | WireGuard            |
| Service continuity               | WireGuard            |
| Modern architecture              | WireGuard            |
| Multi-site Proxmox environment   | WireGuard            |


## Project Conclusion ##

    For a multi-site Proxmox infrastructure requiring high resilience, continuous inter-hypervisor traffic, and a clear separation between administration and production flows, WireGuard emerges as the VPN solution better suited than OpenVPN. Its peer-to-peer model keeps critical communications alive even if the bastion or a central node goes down, significantly reducing single points of failure.
