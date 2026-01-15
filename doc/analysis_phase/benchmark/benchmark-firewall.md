# Firewall PfSense vs OpenSense #
## Comparative Benchmark – OPNsense vs pfSense ##

### 1. Distribution Model and Governance ###
| Criterion                       | pfSense CE      | OPNsense |
| ----------------------------- | --------------- | -------- |
| License                       | Apache 2.0 (CE) | BSD      |
| Publisher                     | Netgate         | Deciso   |
| Publisher Dependency           | Strong          | Weak     |
| Development Transparency       | Medium          | High     |
| Open-source Policy            | Ambiguous       | Clear    |

### 2. Free and Updates ###
| Criterion                            | pfSense CE              | OPNsense  |
| ---------------------------------- | ----------------------- | --------- |
| Free Version                       | Yes (Community Edition) | Yes       |
| Update Frequency                   | Low to Medium          | High      |
| Security Patches                   | Variable               | Regular   |
| Backward Compatibility              | Good                   | Good     |
| Risk of Paid Features              | High                   | Low      |

### 3. Security and Best Practices ###
| Criterion                     | pfSense CE        | OPNsense           |
| --------------------------- | ----------------- | ------------------ |
| Stateful Firewall           | Yes               | Yes                |
| Integrated IDS / IPS       | Suricata (manual) | Suricata (integrated) |
| MFA / 2FA                   | Limited            | Native              |
| System Hardening            | Medium             | High               |
| Secure-by-default Policy    | Medium             | High               |

### 4. VPN (recommended WireGuard context) ###
| Criterion                  | pfSense CE       | OPNsense      |
| ------------------------ | ---------------- | ------------- |
| OpenVPN                  | Yes              | Yes           |
| WireGuard                | Variable support | Native support |
| WireGuard UI Integration | Limited          | Excellent     |
| Multi-site Management    | Complex          | Simple        |
| Tunnel Maintenance        | Heavy            | Light         |

### 5. Proxmox / Virtualization Integration ###
| Criterion               | pfSense CE | OPNsense   |
| --------------------- | ---------- | ---------- |
| Proxmox Compatibility | Excellent | Excellent |
| VM Deployment        | Stable     | Stable     |
| Available Templates   | Yes        | Yes        |
| VirtIO Support        | Yes        | Yes        |
| VM Performance        | Good      | Very good |

### 6. Administration and Operation ###
| Criterion                       | pfSense CE    | OPNsense   |
| ----------------------------- | ------------- | ---------- |
| Web Interface                 | Functional    | Modern    |
| Ergonomics                     | Fair          | Very good |
| Learning Curve                | Medium       | Medium    |
| Centralized Logs (Elastic)    | Yes           | Yes        |
| Usable API                     | Limited       | Complete   |

### 7. Observability and Logging ###
| Criterion                | pfSense CE | OPNsense   |
| ---------------------- | ---------- | ---------- |
| Syslog Export          | Yes        | Yes        |
| Structured Format       | Medium      | Good        |
| Elastic Integration    | Manual     | Facilitated  |
| Rule Traceability      | Medium    | Excellent |
| Security Audit         | Medium      | High      |

### 8. Multi-site Scalability (S1 / S2 / S3) ###
| Project Use Case             | pfSense CE | OPNsense    |
| ------------------------------ | ---------- | ----------- |
| WireGuard Mesh VPN             | Complex   | Native       |
| Adding a New Site              | Slow       | Fast        |
| LAN / DMZ / Admin Segmentation | Yes        | Yes         |
| Centralized Bastion            | Yes        | Yes         |
| Site-specific Kill Switch      | Possible   | Simpler     |

### Project Decision Summary ###
| Key Criterion             | Best-suited Solution |
| ----------------------- | ------------------------ |
| Long-term Free Usage     | OPNsense                 |
| Regular Updates          | OPNsense                 |
| Multi-site WireGuard     | OPNsense                 |
| Default Security         | OPNsense                 |
| API / Automation         | OPNsense                 |
| Open-source Sustainability | OPNsense                 |

## Project Conclusion ##

    In the context of a Proxmox multi-site infrastructure focused on resilience, automation, and security, OPNsense offers significant advantages over pfSense Community Edition. Its native support for WireGuard, regular update policy, and open-source governance model make it a more suitable solution for an educational and evolutionary project, without a strong dependency on a publisher.