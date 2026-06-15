# Specifications

This document list the final specification written by the team

## Infrastructure

The following diagram outlines the network infrastructure of the project

![Infrastructure Diagram](infrastructure.svg)

## Machines 

| Machine name | Cluster |  VLAN           | IP           | Services           |
| ------------ | ------- | --------------- | ------------ | ------------------ |
| pf1          | 1       | N/A (Firewall)  | 5.196.51.229 | Firewall, VPN, DNS |
| pf001        | 001     | N/A (Firewall)  | 5.39.122.41  | Firewall, VPN, DNS |
| vm1-1        | 1       | Bastion (99)    | 10.1.99.100  | Bastion            |
| vm1-2        | 1       | Critical (98)   | 10.1.98.100  | Netbox, Vault, Nginx|
| vm001-1      | 001     | Critical (98)   | 10.2.98.100  | Netbox             |
| vm001-2      | 001     | Management (20) | 10.2.20.100  | Kibana, Elastic    |
