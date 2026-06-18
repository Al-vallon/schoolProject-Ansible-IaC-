# Add a third site (Cluster Slave)

This guide allows you to quickly add a new site based on the slave cluster model (vm001).

## Prerequisites

- New Proxmox cluster with pfSense (base snapshot restored)
- Public WAN IP of the new site
- MAC addresses of the VMs

## Naming convention

For the third site, we will use the prefix `vm002`:
- Firewall: `pfsense-vm002`
- VM1 (chief): `vm002-1`
- VM2 (management): `vm002-2`
- LAN network: `10.3.0.0/16`
- WireGuard tunnel address: `10.100.0.3`

---

## 1. Global variables

### `config/ansible/group_vars/all/vars.yml`

Add:

```yaml
pfsense_vm002_wan_ip: <IP_WAN_PUBLIQUE>
pfsense_vm002_wan_gateway: <GATEWAY_WAN>
pfsense_vm002_masked_lan_root: 10.3
```

### `config/ansible/host_vars/vm1-1/vars.yml`

Add the new site network to `bastion_allowed_networks`:

```yaml
bastion_allowed_networks:
  - "10.1.0.0/16"   # Master site
  - "10.2.0.0/16"   # Slave site
  - "10.3.0.0/16"   # Nouveau site (vm002)
  - "10.100.0.0/24" # WireGuard tunnel
  # ...
```

---

## 2. Inventory

### `config/ansible/inventory/hosts.yml`

Add:

```yaml
all:
  children:
    # ... existing ...
    
    # New site
    slave002_chief_hosts:
      hosts:
        vm002-1:
          ansible_host: "{{ pfsense_vm002_wan_ip }}"
          ansible_ssh_port: 2222
          ansible_become: true
    slave002_management_hosts:
      hosts:
        vm002-2:
          ansible_host: "{{ pfsense_vm002_wan_ip }}"
          ansible_ssh_port: 2223
          ansible_become: true
    
    firewalls:
      hosts:
        # ... existing ...
        pfsense-vm002:
          ansible_python_interpreter: /usr/local/bin/python3.11
          ansible_host: "{{ pfsense_vm002_wan_ip }}"
          ansible_user: admin
          ansible_become: false
```

---

## 3. pfSense configuration

### Create `config/ansible/host_vars/pfsense-vm002/vars.yml`

```yaml
---
pfsense_wan_ip: "{{ pfsense_vm002_wan_ip }}"
pfsense_wan_gateway: "{{ pfsense_vm002_wan_gateway }}"
pfsense_masked_lan_root: "{{ pfsense_vm002_masked_lan_root }}"
ansible_ssh_pass: "{{ pfsense_admin_password }}"

# Adresses MAC des VMs (à récupérer sur Proxmox)
vm1_mac_address: <MAC_VM1>
vm2_mac_address: <MAC_VM2>

pfsense_dhcp_static_mappings:
  - name: vm1
    macaddr: "{{ vm1_mac_address }}"
    ipaddr: "{{ pfsense_static_hosts.vm1_lan_ip }}"
    netif: critical
    descr: "VM1 in Critical VLAN"
  - name: vm2
    macaddr: "{{ vm2_mac_address }}"
    ipaddr: "{{ pfsense_static_hosts.vm2_lan_ip }}"
    netif: management
    descr: "VM2 in Management VLAN"

pfsense_static_hosts:
  vm1_lan_ip: "{{ pfsense_masked_lan_root }}.{{ pfsense_vlans.critical.vlan_id }}.100"
  vm2_lan_ip: "{{ pfsense_masked_lan_root }}.{{ pfsense_vlans.management.vlan_id }}.100"

# DNS - pointe vers le reverse proxy du master
reverse_proxy_ip: "{{ hostvars['pfsense-vm1']['pfsense_static_hosts']['vm2_lan_ip'] }}"

pfsense_dns_resolver:
  hosts:
    - host: netbox.1
      domain: arpa
      ip: "{{ reverse_proxy_ip }}"
      descr: "Netbox via reverse proxy"
    - host: vault
      domain: arpa
      ip: "{{ reverse_proxy_ip }}"
      descr: "Vault via reverse proxy"
    - host: kibana
      domain: arpa
      ip: "{{ reverse_proxy_ip }}"
      descr: "Kibana via reverse proxy"
    - host: elastic
      domain: arpa
      ip: "{{ reverse_proxy_ip }}"
      descr: "Elasticsearch via reverse proxy"
    - host: bastion
      domain: arpa
      ip: "{{ hostvars['pfsense-vm1']['pfsense_static_hosts']['vm1_lan_ip'] }}"
      descr: "Bastion host (via WireGuard)"

# WireGuard - tunnel vers le master
wireguard_remote_lan_cidr: "10.1.0.0/16"

wireguard:
  listen_port: "51820"
  description: "Site-to-site WireGuard tunnel"
  private_key: "{{ wireguard_s2s_private_key }}"
  public_key: "{{ wireguard_s2s_public_key }}"
  address: "10.100.0.3"
  mask: 30
  peers:
    - name: "pfsense-vm1"
      public_key: "{{ hostvars['pfsense-vm1']['wireguard_s2s_public_key'] }}"
      allowed_ips:
        - address: 10.100.0.1
          mask: 32
          descr: vm1
        - address: "10.1.0.0"
          mask: 16
          descr: vm1 LAN
      endpoint: "{{ hostvars['pfsense-vm1']['pfsense_wan_ip'] }}"
      port: "{{ hostvars['pfsense-vm1']['wireguard']['listen_port'] }}"
```

### Create `config/ansible/host_vars/pfsense-vm002/secret.yml`

Install wireguard, create the keys, then create the secrets with ansible-vault:


```yaml
---
# This file contains sensitive variables and should not be checked in plaintext.
# If you can read this but did not run `ansible-vault edit secrets.yml` WE'VE GOT A LEAK
pfsense_admin_password: <PFSENSE_PASSWORD>

# WireGuard tunnels
wireguard_s2s_private_key: <WIREGUARD PRIVATE KEY>
wireguard_s2s_public_key: <WIREGUARD PUBLIC KEY>
```


---

## 4. VMs configuration

### Create `config/ansible/host_vars/vm002-1/vars.yml`

```yaml
---
netbox_pfsense_host: pfsense-vm002
netbox_pfsense_api_ip: "{{ pfsense_vm002_masked_lan_root }}.98.1"
elasticsearch_host: "10.2.20.100"
elasticsearch_port: 9200
filebeat_base_dir: /opt/filebeat
```

### Create `config/ansible/host_vars/vm002-1/secret.yml`

Create the secrets with ansible-vault:
```yaml
---
# This file contains sensitive variables and should not be checked in plaintext.
# If you can read this but did not run `ansible-vault edit secrets.yml` WE'VE GOT A LEAK
ansible_user: <USERNAME>
ansible_become_password: <PASSWORD>
```

### Create `config/ansible/host_vars/vm002-2/secret.yml`

Create the secrets with ansible-vault:
```yaml
---
# This file contains sensitive variables and should not be checked in plaintext.
# If you can read this but did not run `ansible-vault edit secrets.yml` WE'VE GOT A LEAK
ansible_user: <USERNAME>
ansible_become_password: <PASSWORD>
```

---

## 5. Update the master (WireGuard)

### `config/ansible/host_vars/pfsense-vm1/vars.yml`

Add the new peer in the `wireguard.peers` section:

```yaml
wireguard:
  # ... config existante ...
  peers:
    - name: "pfsense-vm001"
      # ... existant ...
    
    # Nouveau site
    - name: "pfsense-vm002"
      public_key: "{{ hostvars['pfsense-vm002']['wireguard_s2s_public_key'] }}"
      allowed_ips:
        - address: 10.100.0.3
          mask: 32
          descr: vm002
        - address: "10.3.0.0"
          mask: 16
          descr: vm002 LAN
      endpoint: "{{ hostvars['pfsense-vm002']['pfsense_wan_ip'] }}"
      port: "{{ hostvars['pfsense-vm002']['wireguard']['listen_port'] }}"

```

---

## 6. Update `site.yml`

Add the new host groups to the appropriate plays:

```yaml
- name: Base VM Setup
  hosts: bastion_hosts:master_chief_hosts:slave_management_hosts:slave_chief_hosts:slave002_chief_hosts:slave002_management_hosts
  # ...

- name: Netbox Setup
  hosts: slave_chief_hosts:master_chief_hosts:slave002_chief_hosts
  # ...
```

Add a play for Filebeat if necessary:

```yaml
- name: Filebeat Setup on slave002_chief
  hosts: slave002_chief_hosts
  become: true
  tags: [filebeat, kibana]
  tasks:
    - name: Deploy Filebeat on vm002-1
      ansible.builtin.include_role:
        name: kibana
        tasks_from: filebeat_vm002-1
```

---

## 7. Deployment

### Execution order

```bash
cd config/ansible

# 1. Configure firewalls (pfSense + WireGuard)
./run.sh --tags pfsense,wireguard -l pfsense-vm1,pfsense-vm002

# 2. Configure VMs
./run.sh --limit vm002-1,vm002-2
```

---

## Quick checklist

| Step | File(s) | Action |
|-------|-----------|--------|
| 1 | `group_vars/all/vars.yml` | Add WAN IP + subnet |
| 2 | `inventory/hosts.yml` | Add groups + firewall |
| 3 | `host_vars/pfsense-vm002/vars.yml` | Create pfSense config |
| 4 | `host_vars/pfsense-vm002/secret.yml` | WireGuard keys (encrypted) |
| 5 | `host_vars/vm002-1/vars.yml` | Chief VM config |
| 6 | `host_vars/pfsense-vm1/vars.yml` | Add WireGuard peer |
| 7 | `site.yml` | Add new groups |
| 8 | Terminal | `./run.sh` |
