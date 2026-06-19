# t-nsa-810-cia

Documentation for the **T-NSA-810-CIA** project: multi-site hybrid infrastructure (pfSense, Proxmox, ELK observability, Ansible IaC).

## Where to start?

| Profile | Entry point |
|---------|-------------|
| Developer / IaC | [Ansible configuration](config/ansible/README.md) |
| External SSH access | [Bastion index](doc/bastion/README.md) |
| Operations / incident | [Disaster recovery plan](doc/incident/disaster-recovery-plan.md) |
| Site-to-site VPN | [WireGuard - troubleshooting](doc/wireguard/04-verification-troubleshooting.md) |
| Epitech review / defense | [Follow-up 1](doc/epitech/follow-up-1.md) · [Follow-up 2](doc/epitech/follow-up-2.md) |
| Infrastructure overview | [Specifications](doc/specifications/specifications.md) · [Infrastructure diagram](doc/specifications/infrastructure.svg) |

## Table of Contents

### Infrastructure as Code

> Automated deployment and configuration ([glossary - IaC](doc/glossary.md#acronyms))

- [Ansible - main guide](config/ansible/README.md)
- **Ansible roles**
    - [Bastion](config/ansible/roles/bastion/README.md)
    - [WireGuard (role)](config/ansible/roles/wireguard/README-wireguard.md)

### Analysis phase

> Team reasoning that led to the specifications (internal document, may be outdated)

- [Initial analysis](doc/analysis_phase/analysis.md)
- [VPN & firewall technological choices](doc/analysis_phase/technological-choices.md)
- [VLANs (analysis)](doc/analysis_phase/Vlans.md)
- **Benchmarks**
    - [VPN](doc/analysis_phase/benchmark/benchmark-VPN.md)
    - [Firewall](doc/analysis_phase/benchmark/benchmark-firewall.md)
- **Diagrams**
    - [Architecture (draw.io)](doc/analysis_phase/architecture.drawio.svg)
    - [Network LLD (draw.io)](doc/analysis_phase/LLD-Network.drawio.svg)

### Project management

> Organisation, planning and conventions

- [Project management](doc/project_management/project_management.md)
- [Gantt](doc/project_management/gantt.md)
- [Initial task listing](doc/project_management/initial_task_listing.md)
- [Conventions](doc/project_management/conventions.md)

### Requirements

> Project brief and grading criteria

- [Requirements](doc/requirements/requirements.md)
- [Project document (PDF)](doc/requirements/project.pdf)

### Specifications

> Final specifications written by the team

- [Specifications](doc/specifications/specifications.md)
- [VLANs](doc/specifications/Vlans.md)
- **Diagrams**
    - [Infrastructure (SVG)](doc/specifications/infrastructure.svg)
    - [Infrastructure v1 (SVG)](doc/specifications/infra_v1.svg)
    - [Infrastructure (PlantUML)](doc/specifications/infrastructure.puml)
    - [VLAN LLD (draw.io)](doc/specifications/lld-vlans.drawio.svg)

### Software

> Service distribution across machines and per-component documentation

- [Software overview](doc/software/software.md)
- [Full software list](doc/software/list-all-the-software.md)
- **Bastion**
    - [Overview](doc/software/list-all-the-software.md#bastion)
    - [Documentation index](doc/bastion/README.md)
- **Elasticsearch**
    - [Overview](doc/software/elasticsearch/overview.md)
    - [Deployment](doc/software/elasticsearch/deployment.md)
    - [Troubleshooting](doc/software/elasticsearch/troubleshooting.md)
- **Kibana**
    - [Overview](doc/software/kibana/overview.md)
    - [Deployment](doc/software/kibana/deployment.md)
    - [ElastAlert2](doc/software/kibana/elastalert.md)
    - [WAN kill switch](doc/software/kibana/killswitch.md)
- **Filebeat**
    - [Overview](doc/software/filebeat/overview.md)
    - [vm001-1](doc/software/filebeat/vm001-1.md)
    - [vm001-2](doc/software/filebeat/vm001-2.md)
    - [Indices](doc/software/filebeat/indices.md)

### Bastion

> Secure SSH jump host for external access (master site only - `vm1-1`, VLAN 99)

- [Bastion index](doc/bastion/README.md)
- [Architecture and operation](doc/bastion/01-architecture-operation.md)
- [Ansible deployment](doc/bastion/02-ansible-deployment.md)
- [Groups, users and keys](doc/bastion/03-groups-users-and-keys.md)
- [Verification and troubleshooting](doc/bastion/04-verification-troubleshooting.md)
- [Ansible role (quick reference)](config/ansible/roles/bastion/README.md)
- [Recovery prerequisites](doc/incident/disaster-recovery-plan.md)
- [Upstream documentation - The Bastion (OVH)](https://ovh.github.io/the-bastion/)

### WireGuard

> Site-to-site VPN between the two pfSense firewalls

- [WireGuard index](doc/wireguard/README.md)
- [Architecture and operation](doc/wireguard/01-architecture-operation.md)
- [Ansible deployment](doc/wireguard/02-ansible-deployment.md)
- [Keys, tunnel addresses and peers](doc/wireguard/03-keys-addresses-peers.md)
- [Verification and troubleshooting](doc/wireguard/04-verification-troubleshooting.md)

### Incidents and recovery

> Recovery plan and incident procedures

- [Incidents index](doc/incident/README.md)
- [Disaster recovery plan (DRP)](doc/incident/disaster-recovery-plan.md)
- [Add a 3rd site](doc/3rd-site.md)

### Epitech follow-up

> Notes for reviews and defenses

- [Follow-up 1](doc/epitech/follow-up-1.md)
- [Follow-up 2](doc/epitech/follow-up-2.md)

### Reference

- [Glossary](doc/glossary.md)

## Useful links

| Name | URL |
|------|-----|
| Proxmox `vm1` | https://ns3050272.ip-51-255-76.eu:8006/ |
| Proxmox `vm001` | https://ns3183326.ip-146-59-253.eu:8006/ |
| pfSense `vm1` | https://5.196.51.229 |
| pfSense `vm001` | https://5.39.122.41 |
