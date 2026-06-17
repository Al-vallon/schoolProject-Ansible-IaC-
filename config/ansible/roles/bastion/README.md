# Bastion

This [The Bastion](https://github.com/ovh/the-bastion) deployment allows external
access to internal machines through the Bastion.

The Bastion documentation : https://ovh.github.io/the-bastion/

It allows authenticating, identify and log access and what's being done.

The role installs the Bastion on VM1-1 and creates 2 groups : management and 
infra with different accesses for test purpose.

The role also creates 2 users (one in each) for testing purpose and prints the
ssh key and a command to try to connect to a host. 


```mermaid
sequenceDiagram
    actor USER as USER (external network)
    participant BASTION
    participant VM as INTERNAL MACHINE
    USER->>BASTION: connection
    Note over BASTION: logs connection
    BASTION->>VM: connection
    VM->>BASTION: connection OK
    BASTION->>USER: connection OK
    USER->>BASTION: ssh command
    Note over BASTION: logs command
    BASTION->>VM: ssh command
    VM->>BASTION: stdout/stderr
    BASTION->>USER: stdout/stderr
```

Usually connecting to a host through the Bastion is done with command :
```bash
ssh -i <SSH_KEY> -p 22222 -t \
    <USER>@<PFSENSE_MASTER_IP> \
    -- <TARGET_MACHINE_USER>@<TARGET_MACHINE_IP>
```

with :
- `<SSH_KEY>` The ssh private key given by the bastion
    > same for all targeted host, it's for bastion authentication
- `<USER>` The User as known by the bastion
- `<PFSENSE_MASTER_IP>` The IP of the WAN IP where the bastion is. See 
    Ansible variable `pfsense_vm1_wan_ip`
- `<TARGET_MACHINE_USER>` The user in the target machine.
- `<TARGET_MACHINE_IP>` The internal IP of the target machine.

For example, connecting to vm001-2:
```bash
 ssh -i testmgmt_key -p 22222 -t \
    testmgmt@5.196.51.229 -- ubuntu2@10.2.20.100
```
