> Back to [main README.md](../../README.md)

# Requirements

This section aims to sumerize the gathered requirements.

> See the kickoff document [project.pdf](doc/requirements/project.pdf)

## Grading criterias

| code | description |
| ---- | ----------- |
| infra_delivery | A hybrid cloud infrastructure is delivered AND functional. |
| infra_spec | The vast majority of required services are present and functional. |
| infra_scalability | The infrastructure is scalable: it is easy and quick to integrate other sites. |
| infra_choices | The elements for the chosen technical stack are supported by the community and properly updated. |
| diagram_delivery | An infrastructure diagram is presented during the first review. |
diagram_quality | The infrastructure diagram includes the two sites and their networks, control points, VPN, bastion, | DNS  |forwarding, IP management tools and observability.
| iac_delivery | Most resources are deployed using Infrastructure as Code. |
| iac_quality | The code defining the infrastructure is readable and follows best practices. |
| network_spec1 | The on-prem site is only accessible internally and students can demonstrate it. |
| network_spec2 | The remote site is accessible externally and students can demonstrate it. |
| network_vpn | The two sites are interconnected via a secure VPN. |
| network_firewall | There is a firewall on each site: they are properly configured, particularly for traffic separation.  |Students can demonstrate their effectiveness.
| network_dns | DNS forwarding exists between the two sites. |
| network_ip_mngmt | IP management is automated via an IPAM, which is updated automatically. |
| sec_access | An approach of least privilege is properly implemented. |
| sec_bastion | Access to the remote site is secured through the implementation of a bastion. |
| sec_credentials | Credential and secret management is properly secured (vault, encryption, etc.). |
| incident_killswitch | An emergency shutdown (kill switch) strategy exists that does not prevent recovery. |
| incident_recovery | The disaster recovery strategy is usable and reproducible: it specifies the steps to rebuild the  |infrastructure.
| log_centralisation | Logs from all infrastructure components are centralised. |
log_observability | Complete observability (logs + indicators + traces) allows real-time monitoring of all | infrastructure  |components.
| log_analysis | Telemetry data analysis is relevant. |
| log_visuals | Telemetry data analysis is enhanced through visual representations. |
| repo_practices | Students use a versioning tool with a proper workflow, including branching strategy, regular commits,  |descriptive messages, and a gitignore file.
| repo_doc | The repository contains clear, structured and understandable documentation. |
| repo_content | The repository contains source code and component configurations (virtual machines, networks, tools). |
| proj_subdivision | The subdivision of the project into phases is visually represented via a GANTT chart or equivalent,  |presented during the first review and updated regularly.
| proj_planning | A backlog including tasks to be completed and their distribution within the team is presented during the  |first review and updated regularly.
| proj_presentation | The project is presented in a professional way using relevant support (slides and/or demo). |