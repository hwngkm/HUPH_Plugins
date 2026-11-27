---
name: infrastructure-operations
description: "Plans and runs IT infrastructure operations: inventory and configuration, capacity, ITSM (incident, problem, change, service levels), patching, backup and disaster recovery (RTO, RPO, restore drills), identity and access, network segmentation, on-prem versus cloud, vendor SLAs, hospital IT (HIS, LIS, PACS, downtime procedures), Vietnamese information-system security levels looked up live. Use for \"vận hành hạ tầng\", \"vận hành hệ thống\", \"backup\", \"khôi phục thảm hoạ\", \"ITSM\", \"SLA nhà cung cấp\", \"server bệnh viện\", \"HIS sập\", \"downtime\", \"on-prem hay cloud\"."
---

# Infrastructure operations

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if the research kit is installed. Documents follow the official or institutional format (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory.

Reply in the user's language (default Vietnamese); keep English technical terms. Scope: keeping systems, servers, networks and endpoints running safely day to day. Software delivery pipelines and SLOs live in `devops-sre`; security engineering of code in `secure-engineering`; cost in `tech-finance-modeling`. Size to the organisation: a 10-person office needs an inventory, MFA, backups that are tested and a patch day, not a full ITIL rollout.

## 1. Know what you run
- Inventory every service, server, VM, database, network device, endpoint, SaaS account and certificate: owner, purpose, location (on-prem, cloud region), data classification, criticality, support contract, end-of-life date.
- Map dependencies (what breaks if this goes down) and keep diagrams current. Store config as code where possible.
- Track certificate and domain expiry, licence renewals and hardware warranty with alerts.

## 2. Capacity and performance
- Measure utilisation (CPU, memory, disk, IOPS, network, licence seats) against headroom targets set by the owner; forecast from trend and planned growth; validate with load tests (`non-functional-testing`).
- Plan lead time: hardware procurement in public facilities can take months; cloud quotas need requests.

## 3. Service management (ITIL 4 practices as a menu, adopt only what helps)
- Service desk and service requests: one intake channel, categories, priorities, response targets.
- Incident management: severity levels, on-call, communication, restore first; postmortem for major ones (`engineering:incident-response` if installed).
- Problem management: root cause for repeat incidents, known-error records.
- Change enablement: standard (pre-approved), normal (reviewed), emergency changes; maintenance windows; rollback plan for every change.
- Service level management: internal SLOs and vendor SLAs measured, reported monthly.
- Knowledge: runbooks for each critical system (start, stop, health check, common faults, escalation contacts).

## 4. Patching and vulnerability management
- Monthly patch cycle plus an emergency path for actively exploited vulnerabilities (check CISA KEV and vendor advisories).
- Scan internal and external surfaces; fix by severity and exposure; track exceptions with an owner and expiry.
- Remove or isolate end-of-life systems; if a medical device or legacy HIS cannot be patched, segment it and document compensating controls.

## 5. Backup and disaster recovery
- Set RPO and RTO per system with its owner, from business impact, not from what the tool does by default.
- 3-2-1 backups: three copies, two media types, one off-site; keep at least one copy immutable or offline against ransomware.
- Encrypt backups; protect backup credentials separately from production admin accounts.
- Restore drills on a schedule, with measured time to restore against RTO; a backup that was never restored is untested.
- DR plan: failover steps, contact tree, decision authority, communication; test at least a tabletop exercise.

## 6. Identity, access and endpoints
- Single sign-on where possible, MFA for all admin and remote access, least privilege, separate admin accounts, privileged access logging.
- Joiner, mover, leaver process tied to HR; quarterly access reviews for sensitive systems (patient records, finance).
- Endpoint management: disk encryption, automatic updates, EDR or antivirus, screen lock; shared clinical workstations with fast user switching and auto logout.

## 7. Network
- Segment by trust: user, server, management, guest, medical devices and IoT; deny by default between segments.
- Remote access through VPN or zero-trust access (NIST SP 800-207 principles), never exposed RDP or database ports.
- DNS and DHCP documented; firewall rules reviewed; redundant internet links for critical sites.

## 8. On-prem, cloud or hybrid
Decide per workload: data sensitivity and residency rules (look up current Vietnamese requirements on data localisation and cross-border transfer), latency to users, staff skills to operate, uptime needed, power and cooling at the site, and TCO over 3 to 5 years (`tech-finance-modeling`). Hospitals often keep HIS and PACS on-prem with cloud for backup, analytics and email; say which and why.

## 9. Hospital and clinic IT
- Systems: HIS, LIS, RIS/PACS, EMR, pharmacy, billing and insurance claim interfaces; standards HL7 v2, FHIR, DICOM.
- Downtime procedures: paper forms, read-only replica or printed census, recovery and back-entry plan; drill them with clinical staff.
- Power: UPS sized for safe shutdown or generator transfer; monitor battery health.
- Electronic medical records and health data: look up current Bộ Y tế rules (for example the circular on EMR) and the personal data protection law before designing storage, access logs and retention.

## 10. Vietnamese compliance (look up each time)
Before planning, run `vn-legal-policy-research` for: classification of information systems by level (cấp độ hệ thống thông tin; since 19/8/2026 under Nghị định 331/2026/NĐ-CP of Luật An ninh mạng 116/2025/QH15, which replaced Luật An toàn thông tin mạng 86/2015 on 01/7/2026, checked 24/11/2026) and any circular that now governs it; Luật An ninh mạng and its decrees on data storage in Vietnam; Luật Bảo vệ dữ liệu cá nhân and its decree; sector rules from Bộ Y tế. Record số hiệu, điều/khoản and validity; unverified means [TBD]. Do not assume an older decree is still in force.

## 11. Vendors and contracts
SLA with measurable uptime, response and resolution times, support hours, escalation path, service credits, data ownership and export on exit, security obligations and breach notification, subcontractors, location of data. Review performance monthly against the SLA.

## Deliverables on request
Inventory and dependency map (Sheets), RACI for operations, runbook template, patch and change calendar, backup and DR plan with drill log, access review checklist, vendor SLA scorecard, monthly operations report (incidents, availability, changes, capacity, risks). Log the work as SFIA evidence (ITOP, CPMG, AVMT, COPL, USUP, CHMG, SLMO, IAMT, SUPP) with `sfia-growth-plan` if the user tracks growth.

Sources: AXELOS ITIL 4 practices; CISA guidance on 3-2-1 backups and the Known Exploited Vulnerabilities catalog (cisa.gov/known-exploited-vulnerabilities-catalog); NIST SP 800-207 Zero Trust Architecture; NIST SP 800-34 Rev. 1 Contingency Planning Guide; HL7 FHIR (hl7.org/fhir).

## Top-level practice (SFIA 9, CWA 18398 AI roles)
Targets from the SFIA Foundation mapping of CWA 18398:2026 (eng-product-kit `sfia-growth-plan/references/cwa18398-ai-roles.json`). Read level text at https://sfia-online.org/en/skillcode/9/<CODE> and paraphrase; never copy. Skills produce the work products of these levels; accountability stays with the people who hold the role.
Targets: IFDN L6, CPMG L6, COPL L6, IAMT L6, SLMO L6, ITMG L6, ITOP L5. Roles: AI Platform Engineer, AI Operations Manager, AI Reliability Engineer.
- L5 (ITOP): runs AI compute, storage and network operations for a domain; ensures procedures, automation and monitoring.
- L6: sets infrastructure design standards for AI platforms (GPU pools, isolation, data residency, cost tags), capacity planning across training and inference with demand forecasts, continuity strategy (RTO/RPO for model serving and data, tested restores, fallback paths), identity and access policy for models, data and secrets, and service level management with internal customers and providers.
- L6 (ITMG): designs the technology service management model for AI services (catalogue, service owners, support tiers, supplier interfaces) and leads its improvement.
Work products: AI platform reference architecture, capacity plan, continuity plan with drill results, IAM policy, service catalogue and SLA set, service review pack.
