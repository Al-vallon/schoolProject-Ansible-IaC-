# t-nsa-810-cia

## Table of Contents

- Developer Documentation
    > Specific for developers
    - [Ansible](config/ansible/README.md)
- [Analysis Phase](doc/analysis_phase/analysis.md)
    > Records the team's reasoning that led to the specifications. DOES NOT REFLECT CURRENT STATE
    - [Benchmark VPN](doc/analysis_phase/benchmark/benchmark-VPN.md)
    - [Benchmark Firewall](doc/analysis_phase/benchmark/benchmark-firewall.md)
    - [VPN & Firewall: Technological choices](doc/analysis_phase/technological-choices.md)
    - [VLANs (analysis)](doc/analysis_phase/Vlans.md)
- [Project Management](doc/project_management/project_management.md)
    > Project organisation and conventions
    - [Gantt](doc/project_management/gantt.md)
    - [Initial task listing](doc/project_management/initial_task_listing.md)
    - [Conventions](doc/project_management/conventions.md)
- [Requirements](doc/requirements/requirements.md)
    > Requirements gathered throughout the project
    - [Project PDF](doc/requirements/project.pdf)
- [Specifications](doc/specifications/specifications.md)
    > Final specifications written by the team
    - [VLANs](doc/specifications/Vlans.md)
- [Software](doc/software/software.md)
    > Software distribution across machines and per-component documentation
    - [Software overview](doc/software/list-all-the-software.md)
    - **Elasticsearch**
        - [Overview](doc/software/elasticsearch/overview.md)
        - [Deployment](doc/software/elasticsearch/deployment.md)
        - [Troubleshooting](doc/software/elasticsearch/troubleshooting.md)
    - **Kibana**
        - [Overview](doc/software/kibana/overview.md)
        - [Deployment](doc/software/kibana/deployment.md)
        - [ElastAlert2](doc/software/kibana/elastalert.md)
        - [Kill switch](doc/software/kibana/killswitch.md)
    - **Filebeat**
        - [Overview](doc/software/filebeat/overview.md)
        - [vm001-1](doc/software/filebeat/vm001-1.md)
        - [vm001-2](doc/software/filebeat/vm001-2.md)
        - [Indices](doc/software/filebeat/indices.md)
- [WireGuard](doc/wireguard/README.md)
    > Site-to-site VPN between the two pfSense firewalls
    - [Architecture & operation](doc/wireguard/01-architecture-fonctionnement.md)
    - [Ansible deployment](doc/wireguard/02-deploiement-ansible.md)
    - [Keys, tunnel addresses & peers](doc/wireguard/03-cles-adresses-peers.md)
    - [Verification & troubleshooting](doc/wireguard/04-verification-depannage.md)
- [Incidents & recovery](doc/incident/README.md)
    > Error recovery plan and incident procedures
    - [Disaster recovery plan](doc/incident/disaster-recovery-plan.md)
- [Add a 3rd site](doc/3rd-site.md)
- [Glossary](doc/glossary.md)
    > Project-specific vocabulary

## How to get started?

If you are a developer, chances are you're looking for the
[Ansible configuration](config/ansible/README.md) (project [IaC](doc/glossary.md#acronyms)).

For operational runbooks, start with the [disaster recovery plan](doc/incident/disaster-recovery-plan.md) or the [WireGuard troubleshooting guide](doc/wireguard/04-verification-depannage.md).

## Useful links

| Name            | URL                                      |
| --------------- | ---------------------------------------- |
| Proxmox `vm1`   | https://ns3050272.ip-51-255-76.eu:8006/  |
| Proxmox `vm001` | https://ns3183326.ip-146-59-253.eu:8006/ |
| pfSense `vm1`   | https://5.196.51.229                     |
| pfSense `vm001` | https://5.39.122.41                      |
