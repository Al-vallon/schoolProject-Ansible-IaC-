
# Technical Choices - Proxmox Multi-Site Infrastructure


## Selected Stack

- **VPN**: WireGuard
- **Firewall**: OPNsense
- **Monitoring**: ?

---


## WireGuard - Advantages and Disadvantages

### Advantages
- **Peer-to-peer architecture**: Direct communication between sites without a central server
- **Exceptional resilience**: Infrastructure traffic continues even if the bastion is unavailable
- **Superior performance**: Very low latency, high throughput, minimal overhead
- **Modern security**: Fixed and auditable algorithms, reduced attack surface
- **Simplified operations**: Minimalist configuration, lightweight maintenance, Infrastructure As Code
- **Multi-site scalability**: Fast and simple addition of sites

### Disadvantages
- Less configuration flexibility (but unnecessary for this project)
- Historically less mature ecosystem (negligible impact today)

---


## OPNsense - Advantages and Disadvantages

### Advantages
- **Sustainable open-source governance**: Clear BSD license, no commercial dependency
- **Unlimited freemium**: No paid features unlike pfSense
- **Regular updates**: Predictable security patches
- **Native WireGuard support**: Integrated interface, simplified multi-site management
- **Default security**: Native hardening, integrated Suricata IDS/IPS (intrusion detection/prevention), native MFA (multifactor auth)
- **Modern administration**: Ergonomic web interface, complete API
    > Check that configuration can be done IaC (as code)
- **Proxmox-friendly**: Stable VM deployment, optimal performance

### Disadvantages
- Fewer third-party plugins than pfSense (minor impact for common needs)
- Less third-party external documentation (but excellent official documentation)

---


## Justification of the Choice


**WireGuard + OPNsense** offers the best fit for a Proxmox multi-site infrastructure:

1. **Resilience**: Eliminates single points of failure thanks to peer-to-peer topology
2. **Service continuity**: ZFS replication and backups persist even without a bastion
3. **Security**: Modern and auditable approach (WireGuard) + native hardening (OPNsense)
4. **Operations**: Lightweight and maintainable configuration in the long term
5. **Sustainability**: Durable open-source, no risk of monetization or lock-in
6. **Synergy**: Native WireGuard/OPNsense integration = simplified deployment

This duo guarantees an infrastructure that is **resilient, high-performance, secure, and maintainable**.

---

## UPDATE - 20/01/2026

Following the configuration of Proxmox by a third party, we are no longer able to use the VPN of our choice. The VPN stack is now imposed, and the choice has been made to use **PfSense**.

### Implications of Using PfSense

- **Integration**: PfSense is widely recognized for its compatibility with Proxmox environments, ensuring stable and reliable virtual machine deployment.
- **Flexibility**: PfSense offers extensive configuration options and a rich ecosystem of plugins, which can be beneficial for complex or evolving network requirements.
- **Documentation and Support**: PfSense benefits from a large community and extensive third-party documentation, making troubleshooting and configuration easier.
- **Security**: PfSense provides robust security features, including advanced firewall rules, VPN support, and intrusion detection/prevention systems.

While the initial choice of WireGuard + OPNsense was justified by its simplicity, resilience, and modern security approach, the shift to PfSense aligns with the constraints imposed by the third-party configuration. The team will focus on leveraging PfSense's strengths to maintain a secure, resilient, and high-performance multi-site infrastructure.
