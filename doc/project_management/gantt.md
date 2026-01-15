```mermaid
%%{init: {'gantt': {'leftPadding': 150}}}%%
gantt
  title [PROJET KANBAN] T-NSA-810-CIA
  dateFormat YYYY-MM-DD

  section Milestones
  END-ON-SITE : milestone, m954, 2026-01-16, 0d
  Follow-up 1 : milestone, m730, 2026-03-02, 0d
  Follow-up 2 : milestone, m453, 2026-04-27, 0d
  Follow-up 3 : milestone, m25, 2026-06-01, 0d
  FINAL DELIVERY : milestone, m512, 2026-06-14, 0d
  Keynote : milestone, m472, 2026-06-22, 0d

  section doc
  Write Glossary : 2026-01-15, 2026-01-18
  Perform a complete review on the documentation : 2026-06-12, 2026-06-15
  Create a Keynote slide : 2026-06-15, 2026-06-22

  section jump-box
  Set up Bastion on Master : 2026-04-06, 2026-04-26

  section monitoring
  Connect Netbox to the DNS server : 2026-02-16, 2026-03-02
  PRA : 2026-04-06, 2026-04-26
  Kibana logg : 2026-04-20, 2026-05-04
  Elastic alerts/incident reports : 2026-04-27, 2026-05-04
  Elastic Dashboard : 2026-05-05, 2026-05-18

  section other
  Prepare the questions : 2026-06-15, 2026-06-22

  section project-management
  Benchmark : 2026-01-15, 2026-01-18
  List tasks & backlogs : 2026-01-15, 2026-01-18
  Create a Gantt : 2026-01-15, 2026-01-18
  Draw the "Infrastructure diagram" : 2026-01-15, 2026-01-26
  List contraints : 2026-01-15, 2026-01-26
  Write the Technological choices : 2026-01-15, 2026-01-18
  Process   naming conventions, Git rules : 2026-01-15, 2026-01-19
  Write scripts/hooks for git rules/conventions if needed : 2026-01-19, 2026-02-02
  Setup Gitops : 2026-01-26, 2026-01-29
  Create Test Plan : 2026-02-23, 2026-03-01
  Prepare Follow-up 1 : 2026-03-02, 2026-03-05
  Define CI Test Plan : 2026-03-02, 2026-03-08
  Prepare Follow-up 2 : 2026-04-27, 2026-04-30
  Prepare Follow-up 3 : 2026-06-01, 2026-06-04
  Submit the project : 2026-06-13, 2026-06-16

  section proxmox
  Setup Azure : 2026-01-15, 2026-01-18
  Setup proxmox and test remote access : 2026-01-15, 2026-01-18
  Config Proxmox : 2026-01-19, 2026-01-22
  Add IPAM : 2026-02-16, 2026-03-02
  Add Vault : 2026-02-16, 2026-03-02
  Reporting Solution : 2026-02-16, 2026-03-02
  Setup VLANs : 2026-02-22, 2026-02-28

  section rights
  Network Segmentation : 2026-03-02, 2026-03-23
  Kill switch Firewall : 2026-03-23, 2026-04-06
  Kill switch VPN : 2026-03-23, 2026-04-06
  limit IPs + Firewall opnsense : 2026-04-20, 2026-04-25

  section vpn-tunneling
  Connect 2 sites with VPN : 2026-01-19, 2026-02-02

```
