# Software list and distribution

Due to a lot of limitations in the project, known early, or discovered lately,
A trade-off has been made :

## Constraints

- We have 4 machines. 2 machines per sites, 2 sites. Additionally, we got a
pfSense VM on each site.

- As we can't change the VLAN type on the layer 2 side, we can't have zero
trust VLANs.
> This mean to block communications between 2 machines, they need to be on a
different VLAN



## Proposal

Our proposal is this one

We need the following software :
- **Bastion** for external access
- **WireGuard** for connection between sites and between internal users and sites
- **Ansible** for IaC
- **Netbox** for IPAM
- **Kibana** & **Elastic** for Logging and dashboard
- **Filebeat** to retrieve logs from about anything to elastic
- **Vault** for secrets



| What | Where | Which | Why |
| ---- | ----- | ----- | --- |
| Personnal computer | Outside Network | Ansible | Not to depend on the VMs |
| VM1-1 | Site 1 - VLAN 99 | Bastion | Bastion is exposed to internet, must be separated from other criticals |
| VM1-2 | Site 1 - VLAN 98 | Vault, Netbox, Filebeat | All other services required on premise cause only one VM left, vault is critical |
| VM001-1 | Site 2 - VLAN 98 | Netbox | IPAM is critical |
| VM001-2 | Site 2 - VLAN 20 | Kibana, Elastic, Filebeat | All other Not critical services |
| pf1     | Site 1 - Firewall | 5.196.51.229 | pfSense & Wireguard | - |
| pf001   | Site 2 - Firewall | 5.39.122.41 | pfSense & Wireguard | - |
