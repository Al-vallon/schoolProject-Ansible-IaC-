# Software Overview
This document presents the main tools used for infrastructure, high availability, and centralized deployment.
---
## Contents
- [Ansible](#ansible)
- [pfSense](#pfsense)
- [WireGuard](#wireguard)
- [Bastion](#bastion)
- [Filebeat](#filebeat)
- [NetBox](#netbox)
- [Vault](#vault)
- [Kibana](#kibana)
- [Elastic](#elastic)
  
---

## Ansible
**Ansible** is an open-source IT automation tool. It allows you to manage configuration, application deployment, and task orchestration across a large number of servers.
### Key features
- **Agentless**: Ansible does not require any software to be installed on managed machines, it uses SSH.
- **Declarative**: Tasks are described in YAML files called *playbooks*.
- **Idempotent**: Actions can be repeated without side effects.
- **Extensible**: Many modules allow you to manage various systems and applications.
### Use cases
- Application deployment
- System configuration management
- Orchestration of complex tasks
- Automation of repetitive tasks
  
---

## pfSense
**pfSense** is an open-source distribution based on FreeBSD, specialized in firewall and router functions. It provides an intuitive web interface for network management and configuration.
### Key features
- **Advanced firewall**: Network traffic filtering with custom rules.
- **Built-in VPN**: Support for multiple VPN protocols (OpenVPN, IPsec, WireGuard).
- **High availability**: Redundancy and failover capabilities.
- **Extensible**: Installation of many additional packages to add features.
### Use cases
- Securing enterprise or home networks
- Setting up VPNs for secure remote access
- Managing load balancing and multi-WAN
- Monitoring and analyzing network traffic
  
---

## WireGuard
**WireGuard** is a modern, open-source VPN protocol designed to be simple, fast, and secure. It easily integrates into many operating systems and offers minimalist configuration.
### Key features
- **High performance**: Fast encryption and low latency.
- **Simplicity**: Easy configuration with few parameters.
- **Security**: Use of modern cryptographic protocols.
- **Portability**: Available on many platforms (Linux, Windows, macOS, mobile).
### Use cases
- Secure VPN connections between sites or users
- Remote access to private networks
- Replacement for more complex traditional VPN solutions
  
---

## Bastion
**Bastion** is an open-source solution for securing and controlling SSH access to servers. It centralizes connections, tracks actions, and simplifies access-rights management.
### Key features
- **Access control**: Fine-grained management of users and permissions.
- **Audit**: Comprehensive logging of sessions and commands.
- **Centralization**: Single entry point for SSH connections.
- **Security**: Isolation of access and risk reduction.
### Use cases
- Securing administrative access to servers
- Traceability of user actions
- Centralized management of SSH rights
- Regulatory compliance and audits
  
---

## Filebeat
**Filebeat** is a lightweight agent developed by Elastic to collect and forward log files to analysis systems such as Elasticsearch or Logstash.
### Key features
- **Lightweight**: Uses few system resources.
- **Flexible**: Supports many log formats.
- **Integration**: Compatible with the Elastic stack.
- **Reliable**: Handles interruptions and resumes automatically.
### Use cases
- Collection of application or system logs
- Centralization of logs for analysis
- Preprocessing and filtering of logs
- Real-time monitoring
  
---

## NetBox
**NetBox** is an open-source network infrastructure management application (IPAM/DCIM). It allows you to document and visualize devices, IP addresses, and connections.
### Key features
- **IPAM management**: Tracking IP address ranges and allocations.
- **DCIM**: Documentation of devices and racks.
- **API**: Automation and integration with other tools.
- **Web interface**: User-friendly visualization and editing.
### Use cases
- Documentation of the network infrastructure
- Management of IP addresses and VLANs
- Tracking of devices and physical connections
- Automation of network tasks
  
---

## Vault
**Vault** is an open-source secrets management solution developed by HashiCorp. It allows you to securely store, control, and access sensitive information.
### Key features
- **Secure storage**: Encryption of secrets at rest.
- **Access control**: Fine-grained permission management.
- **Automatic rotation**: Regular secret updates.
- **API**: Integration with applications and workflows.
### Use cases
- Storing passwords, API keys, and certificates
- Centralized secrets management for applications
- Rotation and revocation of sensitive access
- Security compliance and auditing
  
---

## Kibana
**Kibana** is an open-source web interface for visualizing and exploring data stored in Elasticsearch. It allows you to create dashboards and interactive charts.
### Key features
- **Visualization**: Creation of charts, maps, and dashboards.
- **Exploration**: Real-time search and filtering of data.
- **Integration**: Compatible with the Elastic stack.
- **Customization**: Tailored visualizations to match requirements.
### Use cases
- Log analysis and monitoring
- Creating dashboards for observability
- Exploration of business data
- Reporting and custom alerts
  
---

## Elastic
**Elastic** (Elasticsearch) is a distributed search and data analytics engine.
### Key features
- **Distributed search engine**: Fast indexing and searching of large volumes of data.
- **Scalability**: Easily add nodes to handle increased load.
- **Real-time analytics**: On-the-fly aggregation and processing of data.
- **Integration**: Works with many tools (Kibana, Logstash, Filebeat).
### Use cases
- Indexing and searching logs or documents
- Analysis of large-scale data (Big Data)
- Real-time monitoring and alerting
- Powering search engines for web applications
  
---
