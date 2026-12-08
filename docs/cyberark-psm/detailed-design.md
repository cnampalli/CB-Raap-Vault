# Detailed Design — CyberArk Privileged Session Manager (PSM, PSM for SSH, PTA) and PVWA Smart-card Login (PKIPN)

| | |
|---|---|
| **Document type** | Detailed Design (low-level design, KD4 of the impact assessment) |
| **Status** | DRAFT v0.1 for architecture forum review. Becomes v1.0 when approved at G2 |
| **Date** | 2026-12-08 |
| **Author** | CyberArk lead / CyberArk architect (name to be added before G2) |
| **Scope** | OFFICIAL, PROTECTED and SECRET production; PROTECTED non-production |
| **Platform** | CyberArk PAM Self-Hosted 14.6 (PSM 14.6.0.28, PSMP 14.6.0.13, PTA 14.6.0.18) [CA] |
| **Input document** | [Impact Assessment — CyberArk Privileged Session Manager](impact-assessment.md) (DRAFT v0.26, 2026-11-30) |
| **Change type** | Major (confirmed by the sponsor) |
| **Approval sought** | Architecture forum approval of the detailed design at G2, as the basis for the non-production build and, after the authority to operate (G4), the production build |

**How to read this document.** This detailed design consumes the approved impact assessment (IA)
and expresses it as an implementable low-level design. The IA remains the single home of each
planning fact — effort, costs, gates, work packages, the full flow matrix and the resource tables.
Where this document needs one of those facts it links to the IA rather than restating it, so the two
never diverge. Section numbering below follows the detailed-design format required by the design
authority. Each classification (OFFICIAL, PROTECTED, SECRET) is built to the same design; the
PROTECTED non-production environment is built to production specification so that per-node capacity
and every integration are proven before the authority to operate (DEC-27).

**Conventions.** Identifiers and source tags are inherited from the IA. **[CA ✓]** marks a CyberArk
fact confirmed on 2026-12-07 against the current PAM Self-Hosted documentation and the 14.6 release
notes; the CyberArk lead re-checks each against the version-pinned 14.6 pages before G2. **[CA]** marks
a fact from the CyberArk documentation, checked against 14.6 before G2. *(to be validated)* marks a
statement not yet confirmed, and names the check that will confirm it. Identifier prefixes: A assumption,
R risk, D dependency, DEC decision, KD key deliverable, G gate, WP work package, F/NP network flow,
HA/DR test case, Q question — all defined in the IA.

**Relationship to the governance gates.** This is the detailed design (the LLDs, KD4) approved at G2.
It is submitted with the security risk assessment and system security plan (KD5) and the test strategy
and plans (KD6). No CyberArk software is installed in production before the authority to operate (G4).

---

# 1. Reference information

## 1.1 Reference documents

This detailed design is subordinate to, and consistent with, the documents below. Baseline versions are
listed by the CyberArk lead before G2 (Q15).

| Ref | Document | Owner | Gate |
|---|---|---|---|
| RD1 | [Impact Assessment — CyberArk PSM, PSMP, PTA](impact-assessment.md) (the input to this design) | CyberArk lead | G0/G1 |
| RD2 | High-level design (HLD, KD1) | CyberArk architect | G1 |
| RD3 | Attachment A — Firewall and flow matrix (KD3) | Network manager | G1/G2/G5/G6 |
| RD4 | Attachment B — Build sheet | CyberArk architect | G1/G2 |
| RD5 | Attachment C — Capacity model | CyberArk architect | G1 |
| RD6 | Attachment D — ServiceNow integration specification | CyberArk lead, ServiceNow team | G2 |
| RD7 | Attachment E — SIEM use case catalogue | SIEM lead | G2/G3 |
| RD8 | [Attachment F — Platform, Safe, role, CPM and connection-component baseline](attachment-f-baseline.md) | CyberArk architect | G2/G3 |
| RD9 | Attachment G — Test strategy and plans (KD6) | Test lead | G2 |
| RD10 | [Attachment H — Application integration intake and custom connector guide](attachment-h-application-integration.md) | CyberArk lead | G1 |
| RD11 | Security risk assessment and system security plan for each classification (KD5) | Security lead | G2 |
| RD12 | *PVWA Certificate Authentication (PKIPN) Guide*, with the *Certificate Login Options Analysis* | CyberArk team | G1 |
| RD13 | CyberArk PAM Self-Hosted 14.6 documentation and release notes | CyberArk (Palo Alto Networks) | — |
| RD14 | [cyberark-pvwa-pkipn runbook set](../cyberark-pvwa-pkipn/README.md) (smart-card login build and test steps) | CyberArk lead | G2 |

CyberArk documentation references (system requirements, load-balancing installation, ServiceNow and
SIEM integration, PTA disaster recovery, PKI authentication, multiple-PVWA installation, Microsoft
lifecycle) are listed in full in [IA Appendix 8 — References](impact-assessment.md#references).

## 1.2 Glossary of terms

The glossary is the one agreed in the impact assessment and is reproduced here so this document reads on
its own. The authoritative copy is
[IA Appendix 8 — Glossary](impact-assessment.md#glossary).

| Term | Meaning |
|---|---|
| Accreditation authority | The person or body that issues the authority to operate for a classification |
| AD | Active Directory |
| AD Bridge | Software that lets a Linux server authenticate users against Active Directory |
| Architecture forum | The design authority that endorses the HLD (G1) and the detailed design/LLD (G2) |
| Authority to operate | The accreditation authority's approval to use a system in production at a classification (G4); issued before any production installation |
| BAU | Business as usual: the service after project handover |
| BIA | Business impact analysis: sets the maximum tolerable downtime of each service |
| Block storage | Storage presented to a server as a disk (a VM disk or SAN LUN) and formatted with a file system; used by every CyberArk component |
| Break-glass | An emergency account for use when normal access fails |
| CAB | Change advisory board: approves production changes (G4 production build, G5, G6) |
| CAL | Client Access Licence (RDS CAL: Remote Desktop Services CAL) |
| CDS | Cross-domain solution: the approved path for moving files into SECRET |
| CMDB | Configuration Management Database (ServiceNow) |
| CND | Computer Network Defence team |
| Connection component | How PSM opens a session to a target type (RDP, SSH, a database client, a web connector) |
| CPM | Central Policy Manager: rotates and verifies passwords |
| CRL / OCSP | Certificate revocation list / Online Certificate Status Protocol: how the login checks that a smart-card certificate is not revoked |
| DCE | Data Centre Engineering |
| DR | Disaster recovery |
| DSOC | The security operations centre that triages SIEM alerts |
| DSRM | Directory Services Restore Mode: the local recovery logon of a domain controller (Tier 0) |
| EDR | Endpoint detection and response |
| Escrow | An offline copy of a Tier 1 credential, kept sealed for use when CyberArk is unavailable |
| Essential Eight | The Australian Signals Directorate's baseline mitigation strategies, assessed in maturity levels |
| F5 / BIG-IP | The load balancer platform used in every classification |
| F5 DNS (GTM) | F5's DNS-based global load balancing; a *wide IP* is a DNS name it answers with the virtual servers of the healthy sites |
| FTE | Full-time equivalent |
| Gate | A formal approval point (G0–G7) |
| Go-live | The first production use: Wave 1 passing G5 |
| GPO | Group Policy Object |
| HA | High availability |
| HSM | Hardware security module |
| Hypercare | Enhanced support for 4 weeks after a wave goes live and for 4 weeks after its enforcement |
| iControl REST | The F5 management API, used by monitoring to drain a failed node |
| IRAP | Infosec Registered Assessors Program: independent assessment against the ISM |
| ISM | Information Security Manual |
| ITSM | IT service management (here, ServiceNow) |
| KB | Knowledge base (Service Desk articles) |
| L1 / L2 / L3 | First-, second- and third-line support |
| LDAP | Lightweight Directory Access Protocol: how the Vault looks up AD users and groups |
| LLD / HLD | Low-level design / high-level design |
| LTM | F5 Local Traffic Manager: the per-site load balancer |
| M&C | Monitoring and Control team |
| MFA | Multi-factor authentication |
| NLA | Network Level Authentication (RDP) |
| Object storage (S3) | Storage accessed as objects over an HTTP API (S3-compatible); used here only for the recording archive (Q44) |
| OOB | Out-of-band management (for example, iLO and iDRAC) |
| Operational acceptance | Service Operations' acceptance of the service into BAU (G7) |
| OU | Organisational unit (Active Directory) |
| PAM | Privileged Access Management |
| PARAgent | The CyberArk agent that allows remote control of the Vault service from PARClient |
| Phase | The period between two gates |
| Phishing-resistant MFA | MFA that cannot be relayed by a fake site, such as a smart card whose key never leaves the card |
| PKI | Public key infrastructure (the internal certificate authority) |
| PKIPN | PVWA certificate login using the Principal Name (UPN) in the certificate |
| Platform | A CyberArk policy for a type of account (rotation, connection and session settings) |
| PrivateArk Client / PARClient | CyberArk tools for administering the Vault and controlling the Vault service remotely |
| PSM | Privileged Session Manager: Windows servers that run privileged sessions on the user's behalf |
| PSMP | PSM for SSH: Linux servers that proxy SSH sessions |
| PTA | Privileged Threat Analytics |
| PVT | Production verification test: the checks after the authority to operate that need production's two sites and Vault pair (KD30) |
| PVWA | Password Vault Web Access: the CyberArk web portal |
| RBAC | Role-based access control |
| RDSH | Remote Desktop Session Host (the Windows role that PSM uses) |
| Records authority | The body that sets how long recordings are kept |
| RTO / RPO | Recovery time objective / recovery point objective |
| Safe | A Vault container for accounts, with its own permissions |
| SAN | Subject alternative name: the certificate field that carries the user's UPN (*Principal Name*) |
| Service life | From the Wave 1 go-live to October 2031, the end of Windows Server 2022 extended support |
| SIEM | Security information and event management (Splunk) |
| SNAT | Source network address translation on the F5, so return traffic passes back through it |
| SOE | Standard operating environment (hardened server build) |
| Steering group | The funding approver, CyberArk lead, project manager, and Security, Network and Service Operations leads |
| Test summary report | The report that closes non-production testing (KD17, G3) |
| Tier 0 / 1 / 2 (break-glass) | The three break-glass tiers: offline only; in CyberArk with offline escrow; in CyberArk only |
| TLS | Transport Layer Security |
| UAT | User acceptance testing |
| UPN | User principal name |
| VIP | A virtual IP address on the load balancer that fronts a pool |
| Virtual server (F5 LTM) | An address and port on the F5 that receives connections and balances them over a pool of nodes |
| Wave / Wave 1 | A group of teams, targets and accounts onboarded and enforced together; Wave 1 is the first production wave (one PROTECTED team) |
| WebDriver | The browser automation component that PSM web connectors use |
| WORM / object lock | Write once, read many: object storage that prevents deletion or change until a retention date |
| XSL | The stylesheet language the Vault uses to format syslog output |
| Zone | A network segment with its own trust level, separated from other zones by firewalls (Z1–Z9, with Z4 split into Z4a and Z4b) |

---

# 2. Solution Overview

## 2.1 Problem statement

Today most privileged access is direct RDP, SSH, database or web access from jump hosts or from
dedicated administration workstations. Administrators know or can retrieve privileged passwords.
Sessions are not isolated, recorded or tied to a change or incident ticket, and Splunk correlates
privileged activity only partly. Break-glass accounts exist but are not consistently vaulted or checked
out. PVWA smart-card login (PKIPN) has been proven only in development. The result is standing knowledge
of privileged credentials, unattributable and unauthorised privileged activity, and weak detection of
misuse and bypass.

This detailed design removes standing knowledge of privileged passwords, requires a valid ServiceNow
ticket for every session, records every session, blocks and detects bypass, and does so resiliently
(no single point of failure in any pool) and supportably (one version per pool, supported operating
systems for the service life) across three classifications.

## 2.2 Current solution

Confirmed by the sponsor on 2026-11-25 (Q35).

| Area | Today |
|---|---|
| CyberArk | Each classification has a Vault (primary site), a DR Vault (secondary site), 4 PVWA nodes (2 per site) and 2 CPM servers (active at the primary site, standby at the secondary). A non-production Vault, PVWA and CPM exist in each classification; this change reuses the PROTECTED one. There is no PSM, PSMP or PTA. |
| Login | PVWA smart-card login (PKIPN) is proven only in development (RD12). |
| Access | Most privileged access is direct RDP, SSH, database or web access from jump hosts or dedicated administration workstations; passwords are known or retrievable. CND work from CND workstations, other teams from their own. |
| Sessions and detection | Sessions are not isolated, recorded or tied to tickets. Splunk correlates privileged activity only partly. |
| Break-glass | Break-glass accounts exist but are not consistently vaulted or checked out. |
| Known defects | A GPO places an internal sub-CA in Trusted Root; the PVWA client-certificate revocation check is disabled; a `ClientAuthTrustMode = 2` workaround is in place. All three are fixed before formal testing starts at G2 (KD8). |

The existing Vault, DR Vault, PVWA, CPM, ServiceNow, Cribl, Splunk, AD and PKI are **integrated, not
rebuilt**. This change adds PSM, PSMP, PTA and Vault administration VMs, brings PKIPN into production,
and onboards every in-scope account.

## 2.3 Component scope

### 2.3.1 In scope

| In scope |
|---|
| PSM, PSMP, PTA and Vault administration VMs in OFFICIAL, PROTECTED and SECRET |
| PVWA smart-card login (PKIPN) in production (DEC-20, WP33) |
| A PROTECTED non-production PSM/PSMP/PTA environment in which everything is tested before production (DEC-27) |
| ServiceNow ticket validation, SIEM integration, monitoring |
| Onboarding every in-scope account, platform and break-glass account; CPM rotation |
| Bypass prevention and jump host retirement at enforcement |
| Removal of standing privilege: no permanent personal members in privileged AD groups (DEC-24) |
| Break-glass tiering (Tier 0 / 1 / 2) and CyberArk internal emergency users (DEC-22, DEC-23) |
| Handover to Service Operations (G7) |

### 2.3.2 Out of scope

| Out of scope |
|---|
| Changes to the Vault, PVWA or CPM architecture beyond what this change needs (14.6 alignment is a dependency, A1) |
| The PSM HTML5 Gateway (DEC-06, WP14 unused) |
| New non-production PSM/PSMP/PTA in OFFICIAL and SECRET (PROTECTED evidence supports their authorities to operate, DEC-27) |
| RDP straight to PSM without PVWA *Connect* (DEC-01) |
| Application service accounts and moving application credentials to CyberArk credential providers (R27) |
| Application changes to make credentials rotatable (handled as concessions, R12) |
| Workstation changes beyond user guides; access from outside the classification networks; cross-classification access |

## 2.4 Locations and security domains

The solution is deployed in three self-contained security domains (classifications). No network flow
crosses between classifications; software reaches SECRET only through the cross-domain solution (CDS).

| Classification | Users | Sites | Non-production |
|---|---|---|---|
| OFFICIAL | 90 privileged + CND share | Primary + secondary | — (uses PROTECTED evidence) |
| PROTECTED | 250 privileged + CND share | Primary + secondary | PROTECTED non-production (production-spec PSM) |
| SECRET | 200 privileged + CND share | Primary + secondary | — (uses PROTECTED evidence); software via CDS only |

In addition there are 15 CND analysts who work across all three classifications from dedicated CND
workstations. Each classification has a primary site (Vault and active CPM) and a secondary site
(DR Vault and standby CPM); PVWA and the new session pools are active at both sites (A9). Within each
classification, components are placed in ten security zones (Z1–Z9, with Z4 split into Z4a consumer and
Z4b CND); see [8.1 Network configuration](#81-network-configuration). The zone model is *proposed* and
is mapped to the existing zones, VLANs and firewalls by Network before G1 (Q51).

## 2.5 Design assumptions

The design is valid under the assumptions below, carried from the IA. Each open assumption has an owner
and a gate by which it must be confirmed.

| # | Assumption | Status (owner, gate) |
|---|---|---|
| A1 | The Vault, DR Vault, PVWA and CPM are healthy and on 14.6: non-production before G2, production before G4. | Open: load measured (Q36). CyberArk lead, G1 |
| A2 | PSM, PSMP and PTA are within the CyberArk entitlement or will be bought. | Open (Q14). Steering group, G0 |
| A4 | 540 users with 2–4 sessions each at peak. | Confirmed |
| A5, A6 | PSM servers are domain-joined in a dedicated OU; PSMP uses AD Bridge and PVWA MFA caching. | Confirmed |
| A7 | Each classification's PVWA can reach its ServiceNow instance. | Confirmed; CMDB quality open (Q50) |
| A9 | Each classification has a primary and a secondary site. | Confirmed |
| A10 | SECRET receives software only through the CDS. | Confirmed; transfer lead time confirmed by DevSecOps, G1 |
| A11 | Recording retention is not yet set; recordings are kept without purge until it is. | Open (D13). Records management, before Wave 1 |
| A13 | CND users reach CND pools only from CND networks; the CND monitoring group reaches only CND nodes. | Open. CND lead, G1 |
| A14 | There are 6–10 consuming teams (used for effort). | Open (Q27). Project manager, G1 |
| A15 | The 14.6 ServiceNow integration checks ticket fields only, not the target CI. | *Assumed*; tested in non-production in Phase 1. CyberArk lead, G2 |
| A16 | The existing non-production Vault, PVWA and CPM are in PROTECTED and on 14.6. | *Assumed*. CyberArk lead, G1 |
| A17 | Normal Changes in *Implement* inside their window are eligible tickets, with the types in Q41. | *Assumed*. ITSM process owner, G2 |
| A18 | Every privileged user works from a dedicated administration workstation, and only those workstation networks can reach PVWA and the PSM/PSMP entry points. | Confirmed by the sponsor; source ranges confirmed by Network (F1–F3) before G1 |
| A19 | The PROTECTED non-production Vault has a DR peer so Vault failover is tested before the authority to operate. | Open (Q57). CyberArk lead, G1 |
| A20 | Existing Vault, DR Vault and backup storage is block storage that can grow by the recording volume, and the backup server can hold a full Vault copy. | Open (Q59). DCE manager, G1 |
| A21 | Non-production PKIPN testing uses testers' real cards against a non-production directory with test Safes only. | Agreed by the sponsor (2026-12-07); Identity lead provides accounts before G2 |
| A22 | The existing F5 virtual servers for PVWA pass TLS through without decrypting it, so client certificates reach IIS. | Confirmed as existing; Network confirms the profile before G2 |

## 2.6 Design decisions

The design decisions that shape this LLD, carried from the IA decision log. *Agreed* decisions are
endorsed at the gate shown; *Proposed* and *Pending* decisions are owned and closed at the gate shown.
The full history is in [IA Appendix 7](impact-assessment.md#appendix-7--decision-trail).

| # | Decision | Status |
|---|---|---|
| DEC-01 | PVWA *Connect* launches the native RDP client after the ticket check; direct RDP to PSM is disabled. | Agreed; endorsed at G1 |
| DEC-02 | ServiceNow in each classification; PSMP users enter the ticket at PSMP and PVWA validates it. | Agreed; endorsed at G1 |
| DEC-03 | PSM on Windows Server 2022, built new. | Agreed; endorsed at G1 |
| DEC-04 | OFFICIAL in scope like the others; CND pools in all three. | Agreed; endorsed at G1 |
| DEC-05 | PTA mandatory: one active PTA at the primary site and a passive DR PTA at the secondary site, per classification. | Revised 2026-12-07; endorsed at G1 |
| DEC-06 | HTML5 Gateway not included. | Agreed; endorsed at G1 |
| DEC-07 | Two Vault administration VMs per classification, one per site. | Agreed; endorsed at G1 |
| DEC-08 | Ticket validation logic lives in ServiceNow. | Agreed; endorsed at G1 |
| DEC-09 | CyberArk-based sizing: 4 consumer PSM per classification, +3 PROTECTED and +2 SECRET contingency. | Agreed; endorsed at G1 |
| DEC-10 | Check-out/check-in for every break-glass account; native rotation where supported, otherwise a concession. | Agreed; endorsed at G1 |
| DEC-11 | Ansible for build and configuration wherever a validated role exists. | Agreed; endorsed at G1 |
| DEC-12 | Retention set by the records authority; no purge until then. | Agreed; retention value pending (D13) |
| DEC-14 | Session policy and emergency path. | Pending; Security lead, G1 (emergency path confirmed at G2) |
| DEC-15 | Safe and RBAC model. | Pending; architecture forum, G2 |
| DEC-16 | Enforcement approach for each team. | Pending; CAB, each G6 |
| DEC-17 | Non-production in PROTECTED, reusing the existing non-production Vault, PVWA and CPM. | Agreed; endorsed at G1 |
| DEC-19 | RHEL 8 for PSMP and PTA under a concession; RHEL 9 before May 2029. | Agreed; endorsed at G1 |
| DEC-20 | PKIPN brought into production as part of this change (WP33). | Agreed; endorsed at G1 |
| DEC-21 | F5 LTM per site with SNAT, client-address logging and source-address persistence; F5 DNS wide IPs, active-active, without DNS persistence. | Proposed; architecture forum, G1 |
| DEC-22 | Break-glass tiering: Tier 0 offline only; Tier 1 in CyberArk with offline escrow; Tier 2 in CyberArk only. | Proposed; Security lead, G1 |
| DEC-23 | Two or three CyberArk internal (non-LDAP) emergency users per classification, under dual control and alerted. | Proposed; Security lead, G1 |
| DEC-24 | No standing privilege: personal accounts removed from privileged AD groups; domain administration via vaulted accounts through PSM or time-bound membership. | Agreed; endorsed at G1 |
| DEC-25 | The CND pools are an evidence-integrity boundary for CND-owned tools, not a Tier 0 boundary. | Agreed; endorsed at G1 |
| DEC-26 | The consumer PSM/PSMP pools also serve Tier 0 targets and are governed as Tier 0 assets; no separate Tier 0 pool. | Agreed; endorsed at G1 |
| DEC-27 | Non-production first: production is built only after the LLD is approved, every test is complete with a test summary report, and the authority to operate is issued. | Agreed; endorsed by the accreditation authorities at G4 |
| DEC-28 | Local block storage only for every CyberArk component; network file or object storage only outside CyberArk. | Proposed; architecture forum, G1 |
| DEC-29 | PKIPN is the phishing-resistant MFA for privileged users, subject to hardware-only issuance, a PIN with lockout, and PVWA trusting only the smart-card issuing CAs. | Proposed; Security lead, G1 |

## 2.7 Constraints

The design operates within the following constraints.

| # | Constraint | Source / consequence |
|---|---|---|
| C1 | **Non-production first.** No CyberArk software is installed in production, and no user is given production access, until the LLD is approved (G2), every test is run with a test summary report (G3), and the authority to operate is issued (G4). | DEC-27; drives the delivery sequence |
| C2 | **No cross-classification flow.** Each classification is self-contained; software reaches SECRET only through the CDS, which adds a transfer lead time. | A10; affects SECRET build and Ansible (offline in SECRET) |
| C3 | **Local block storage only for CyberArk.** No CyberArk component may mount NFS, SMB/CIFS or object storage at runtime; the Vault does not support them for its data [CA]. | DEC-28; sizing in Table R7 |
| C4 | **PSM per-node ceiling.** No more than 60 concurrent sessions per PSM [CA]; the design limit is 42 (70%). | NFR2; capacity model |
| C5 | **Operating-system support window.** Windows Server 2022 for PSM (2025 not supported for PSM [CA]); RHEL 8.8+ for PSMP and PTA. Service life ends with Windows Server 2022 extended support (October 2031). | DEC-03, DEC-19; lifecycle |
| C6 | **One version per load-balanced pool** [CA]; all PSMP nodes in a pool share one SSH host key; PSM certificates carry the wide-IP name. | NFR6; consistency |
| C7 | **ServiceNow is a hard dependency** for ticket validation; a ServiceNow outage blocks normal access and forces the emergency path. | R5, R22 |
| C8 | **AD is a hard dependency** for LDAP/PKIPN login, PSM domain logon and PSMP AD Bridge; an AD outage is covered only by internal emergency users and Tier 0 offline recovery. | R30 |
| C9 | **Revocation checking is fail-closed.** If a PVWA node can reach neither OCSP nor a valid cached CRL, smart-card login on that node fails. | R37 |
| C10 | **PTA has no active-active option** [CA ✓]; only one secondary (DR) and a manual failover. | DEC-05 |
| C11 | **F5 pass-through only** (no TLS or SSH termination on the session path; no client-SSL profile on the PVWA path), so client certificates and session protocols reach the nodes end to end. | DEC-21, A22 |

## 2.8 Risks and issues

The full risk register (R1–R37, with likelihood, impact, mitigation and owner) is in
[IA Risks](impact-assessment.md#risks). The design-relevant risks this LLD must carry are summarised
below; each is already mitigated in the design sections referenced.

| # | Risk (summary) | Design mitigation (section) |
|---|---|---|
| R2 | Firewall change volume across target networks | One matrix per classification, batched per wave ([8.2](#82-data-flows)) |
| R3 | Peak demand exceeds 4 PSM nodes | Design limit 42; contingency nodes; scale-out trigger ([2.13](#213-designed-capacity), [6.3](#63-scalability)) |
| R5, R22 | ServiceNow outage / low service tier blocks access | Deny-by-default plus alerted emergency path ([2.9.5](#295-use-cases), [8.4](#84-it-service-management-approach)) |
| R9 | Health check passes while PSM is broken | Monitoring-driven drain via iControl REST ([7.1](#71-fault-management)) |
| R10, R32 | Bypass of PSM; standing privilege | Enforcement blocks, GPOs, `sshd` restrictions, DEC-24 removal of standing membership ([4.5](#45-supporting-security-controls)) |
| R13, R30 | Break-glass unusable when CyberArk or AD is down | Break-glass tiering and internal emergency users ([2.14](#214-logical-tiers), [6.2](#62-resilience)) |
| R19, R27 | Rotation breaks hard-coded passwords / scripts | Dependency discovery (WP29) and owner sign-off before rotation ([5](#5-authentication-authorisation-audit)) |
| R28, R37 | PKIPN not ready / revocation outage | Tested in non-production; concession fallback; OCSP with CRL fallback and monitoring ([5](#5-authentication-authorisation-audit)) |
| R33 | A compromised shared pool node exposes Tier 0 sessions | DEC-26 Tier 0 governance; isolated sessions; PTA/DSOC detection ([2.11](#211-system-architecture-alignment)) |
| R34 | Production build differs from the accredited design | Same Ansible and versions; PVT configuration compliance scan ([3.6](#36-configuration-management)) |

**Open issues (questions).** The open questions carried into the build, with owner and gate, are in
[IA Open questions](impact-assessment.md#open-questions). The design-critical ones are Q36 (PVWA/CPM
load), Q51 (zone mapping), Q52 (F5 DNS licensing), Q57 (non-production DR Vault; isolated recovery
host), Q59 (storage headroom) and Q60 (smart-card facts per classification).

## 2.9 Solution use concept and objectives

### 2.9.1 Architecture

The end state in one classification: a privileged user on a dedicated administration workstation (Z1, or
Z2 for CND) logs in to PVWA (Z3) with a smart card (PKIPN). For an RDP, database or web target they use
PVWA *Connect*, which validates a ServiceNow ticket and launches the native client against an F5 virtual
server; the F5 passes the connection through (SNAT, no decryption) to a consumer PSM node (Z4a), which
opens the session to the target (Z7) using a vaulted credential the user never sees, and records it. For
an SSH target they use their native SSH client to a PSMP node (Z4b consumer or Z4b CND) through the F5;
PSMP prompts for the ticket, PVWA validates it, and PSMP opens the SSH session with a short-lived key.
CPM (Z6) rotates credentials; PTA (Z6) and Splunk detect misuse and bypass; the Vault and DR Vault (Z5)
hold credentials, audit and recordings; Vault administration VMs (Z9) are the only place the Vault is
administered. F5 DNS selects a site; an F5 LTM pair balances local nodes at each site. See
[IA Figure 1](impact-assessment.md#executive-summary) for the solution overview and
[IA Figure 3](impact-assessment.md#network-zones) for zone placement. Component counts are in
[3.1](#31-softwarehardware-components); sizing is in [IA Appendix 1](impact-assessment.md#appendix-1--resource-summary).

### 2.9.2 Configuration

| Area | Configuration |
|---|---|
| Session launch | PVWA *Connect* launches the native RDP client via a one-time token in the RDP file (DEC-01); direct RDP to PSM is disabled. SSH uses the native client through PSMP (DEC-02). |
| Ticketing | CyberArk's ServiceNow integration on PVWA in each classification; the computed eligibility flag is read at connect time; PSMP validates through PVWA over 443 (DEC-02, DEC-08). |
| Session policy | 12-hour maximum; 60-minute idle disconnect; clipboard off except approved platforms; no drive, printer or USB redirection; file transfer only by each platform's logged method; NLA and TLS to targets; up to 4 sessions per user; video for PSM, keystrokes for SSH (DEC-14). |
| Platforms, Safes, roles | Per Attachment F (RD8): platforms per account type, Safes per team and classification, the RBAC roles in [5](#5-authentication-authorisation-audit), CPM policy classes and connection components. The tested configuration is tagged as the production baseline (KD12). |
| PKIPN | `pkipn` authentication method enabled; LDAP `UserLogonName` set to `userPrincipalName`; `ValidatePKICertificate = Yes`; IIS requires client certificates; TLS 1.3 negotiates client certificates (post-handshake) [CA ✓] (see [5](#5-authentication-authorisation-audit)). |
| Load balancing | F5 DNS wide IPs (`psm`, `psmp`, `psm-cnd`, `psmp-cnd`), active-active, 30-second TTL, no DNS persistence; F5 LTM per site, one virtual server per service, TCP pass-through, SNAT, source-address persistence, TCP idle timeout ≥ 3,900 s (DEC-21). |
| Automation | Ansible for build and configuration using CyberArk's published roles once validated against 14.6 (DEC-11); offline in SECRET. |

### 2.9.3 Authentication methods

| Actor | Method |
|---|---|
| Privileged user to PVWA | Smart card (PKIPN): the card certificate's UPN (SAN *Principal Name*) is matched to a directory account whose groups grant CyberArk access; no CyberArk password exists (DEC-20, DEC-29). Two factors: the card (key non-exportable) and the PIN (checked by the card, never seen by PVWA). |
| Privileged user to a target (RDP/DB/web) | Vaulted privileged credential injected by PSM; never shown to the user. |
| Privileged user to a target (SSH) | AD plus PVWA MFA caching: PVWA issues a short-lived SSH key after smart-card login; PSMP uses AD Bridge (A6). |
| CyberArk administrator | Smart-card login to PVWA; all administration of targets, the Vault admin VMs and components is through PSM with a ticket (F22). |
| Internal emergency users | Defined inside the Vault (not LDAP), strong authentication, dual control, DSOC-alerted; usable when AD is down (DEC-23). |
| Components (PVWA, CPM, PTA, PSMP, integration) | Vaulted component or service-account credentials; least privilege (for example the F5 Operator role limited to the PAM partition). |

### 2.9.4 Solution objectives

The solution is accepted against the outcomes and measures agreed in the IA; the closure report (KD45)
reports against them.

| Objective | Measure |
|---|---|
| No standing knowledge of privileged passwords | In-scope accounts used only through PSM/PSMP and rotated by CPM; end users do not hold *Retrieve* |
| Every session is authorised | 100% of sessions carry an eligible ServiceNow ticket, or a logged and alerted emergency use |
| Every session is recorded | Auditors can retrieve any recording for the retention period (D13) |
| Bypass is prevented and detected | Direct administrative access to onboarded targets is blocked and attempts alert DSOC |
| Resilient | No pool has a single point of failure; losing a node or a site does not stop new sessions |
| Supportable | Supported operating systems for the service life; one version per pool; a documented upgrade path |

### 2.9.5 Use cases

| # | Use case | Path |
|---|---|---|
| UC1 | RDP session to a Windows target | PVWA *Connect* → ticket check → native RDP client → F5 → PSM → target; recorded (video) ([IA Figure 5](impact-assessment.md#sessions-and-access)) |
| UC2 | Database session | PVWA *Connect* → ticket check → SQL Server Management Studio / pgAdmin via PSM → target |
| UC3 | Web console / virtualisation / OOB session | PVWA *Connect* → ticket check → web connector (Chromium/Edge with a pinned WebDriver) via PSM → target |
| UC4 | SSH session to a Linux/Unix or network target | Native SSH client → F5 → PSMP → ticket prompt (PVWA validates) → short-lived key → target; recorded (keystrokes) ([IA Figure 6](impact-assessment.md#sessions-and-access)) |
| UC5 | CND administration of CND tools | As UC1/UC4 but through the CND pools (Z4b), CND Safes and roles; no non-CND access (FR9) |
| UC6 | Live session monitoring / termination | Authorised operator via PVWA *Monitor* connects to the node running the session (F27) |
| UC7 | Break-glass check-out | Exclusive check-out, dual control, ticket, *Retrieve*, rotation on check-in ([IA Figure 9](impact-assessment.md#security-controls)) |
| UC8 | Emergency path (ServiceNow down) | Named emergency group, reason + dual-control approval in PVWA, 4-hour limit, DSOC alert, retrospective ticket |
| UC9 | CPM rotation | Verify, change and reconcile on each platform's schedule; one-time passwords for break-glass |
| UC10 | Threat detection | PTA analyses Vault, session and AD activity; alerts PVWA, Splunk and DSOC |

## 2.10 Support concept

Support is 24×7 (Q46). The service uses a three-line model, with hypercare after each wave's go-live and
enforcement.

| Line | Team | Responsibility |
|---|---|---|
| L1 | Service Desk | First contact; KB-driven triage; ≥ 70% first-line resolution at hypercare exit |
| L2 | Security Operations (24×7) | Session and alert handling; break-glass support; emergency-path confirmation |
| L3 | CyberArk team | Platform engineering, onboarding, connectors, upgrades, break-glass tiering |
| Specialist | Network, Identity/PKI, Platform, ServiceNow, SIEM/DSOC, M&C, Records, Backup, DevSecOps | Their own components, per the RACI |

Hypercare lasts 4 weeks after each wave's go-live and 4 weeks after its enforcement, exiting when no
critical/high incident is open, the Service Desk resolves ≥ 70% at first line, and KB articles cover the
top 10 queries. Indicative ongoing run cost is **about 2.7–4.8 FTE** across teams (confirmed at G7); the
breakdown is in [IA Service operations](impact-assessment.md#service-operations). Runbooks (KD40),
as-built records (KD43), automation (KD41) and the upgrade procedure (KD42) are handed to Service
Operations at G7.

## 2.11 System architecture alignment

The design follows established industry and government practice rather than bespoke approaches.

| Practice | Recognised source | Where applied |
|---|---|---|
| PAM platform treated as Tier 0; administration tiered; hosts running Tier 0 sessions are Tier 0 | Microsoft Enterprise Access Model | Z5, Z9; Vault admin VMs; Tier 0 break-glass; DEC-26 |
| Standalone hardened Vault, not domain-joined, administered only from a dedicated host | CyberArk Vault security standard [CA] | Z5, Z9, DEC-07 |
| Isolated, recorded sessions; credentials never shown; access tied to a ticket | CyberArk Blueprint [CA]; Essential Eight | PSM, PSMP, ticketing |
| Emergency access that avoids normal dependencies, with split custody, monitoring and testing | Microsoft emergency access guidance; ISM break-glass | Break-glass tiering (DEC-22, DEC-23) |
| DNS-based global load balancing with pass-through | CyberArk load-balancing guidance [CA] | DEC-21 |
| Default-deny segmentation into security zones | ISM network design guidelines | Zones, [8.2](#82-data-flows) |
| Separate privileged operating environment | Essential Eight; ISM privileged access | Dedicated admin workstations (A18), F1–F3 |
| Just-in-time administration; no standing privilege | Essential Eight (ML3); zero standing privilege | DEC-24, KD38 |
| Numeric RTO/RPO from a BIA, tested regularly | NIST SP 800-34; ISO 22301 | [6.2](#62-resilience) |
| Changes proven in non-production before production | ITIL change enablement | DEC-27 |
| Authority to operate before production | ISM system authorisation; IRAP | G4; PVT as a condition |

**Tier 0 governance of shared pools (DEC-26, R33).** The consumer PSM/PSMP pools serve Tier 0 targets
(domain controllers, the Vault, PKI, hypervisors, backup) as well as lower-tier targets, so every
consumer node is governed as a Tier 0 asset: its own OU and GPOs; administered only by Tier 0
administrators through the Vault administration path; no lower-tier management agents or logon rights;
patched within the Tier 0 timeframe; EDR in block mode; every interactive logon alerted to DSOC; monthly
hardening re-check. A dedicated Tier 0 pool is held as the G1 fallback option if the forum does not
accept shared-pool governance.

## 2.12 Availability and performance needs

### 2.12.1 High availability

| Requirement | Design |
|---|---|
| NFR1: no single point of failure in any pool; losing one site leaves at least half of each pool | 4 consumer PSM + 4 PSMP per classification, half at each site, active-active behind F5; 2 + 2 CND nodes; PVWA 2 per site; Vault active/passive with DR Vault; CPM active/standby; PTA active + passive DR (DEC-05) |
| Site selection | F5 DNS wide IP per service answers with both sites in proportion to healthy nodes; 30-second TTL; no DNS persistence (DEC-21) |
| Local balancing | F5 LTM pair per site, TCP pass-through, SNAT, source-address persistence |
| Node failure | Ends sessions on that node; users reconnect to other nodes; new sessions under 1 minute (health monitor) |
| Site failure | Site dropped from DNS answers; surviving site holds half of each pool; new sessions under 5 minutes at half capacity |
| F5 DNS fallback (Q52, R29) | A static DNS name points at the primary site (whose pool includes secondary nodes); site failover is a manual DNS change (F29) |

Full component resilience, RTO and RPO targets are in [6.2](#62-resilience).

### 2.12.2 Performance

| Requirement | Target |
|---|---|
| NFR2 | Peak served with one node out of service, at ≤ 42 sessions per PSM (design limit; CyberArk ceiling 60 [CA]) |
| NFR3 | A session launches within 15 seconds of *Connect* (confirmed by Service Operations at G1) |
| NFR5 | Security events reach Splunk within 5 minutes (confirmed by DSOC at G1) |
| Health/drain | TCP monitors every 10 s; a failed node is disabled through the F5 (iControl REST), scoped to the PAM partition (R9) |
| Persistence/timeout | LTM source-address persistence and TCP idle timeout ≥ 3,900 s (longer than the 60-minute idle disconnect) |

Per-node capacity is proven on a production-specification non-production PSM node at the design limit (42)
and the ceiling (60) before the authority to operate; launch time and upload throughput are measured
there (test area *Performance*, RD9).

## 2.13 Designed capacity

| Item | Basis |
|---|---|
| Per-node ceiling | ≤ 60 concurrent sessions per PSM [CA]; design limit 42 (70%). PSMP sized to 60 until the Phase 2 test measures it *(to be validated)* |
| Demand | 30–40% of users active at peak, 2–4 sessions each; 60% PSM / 40% PSMP. Peak PSM demand: PROTECTED 90–240, SECRET 72–192, OFFICIAL 32–86 sessions |
| PSM nodes to serve peak with one node out | PROTECTED 7, SECRET 6, OFFICIAL 4. Each classification starts with 4 consumer PSM; the rest are contingency (DEC-09): +3 PROTECTED, +2 SECRET, +0 OFFICIAL |
| Site loss | Surviving site has 2 consumer PSM per classification: 84 sessions at the design limit, 120 at the ceiling. In PROTECTED and SECRET this is below peak, so beyond capacity new sessions are refused and the outage runbook sets priorities (R23); contingency nodes raise this |
| Scale-out trigger | Any node above 42 sessions on 3 business days in a month → the CyberArk lead raises a change to build contingency nodes (KD31) |
| PVWA / CPM | Current load measured in Phase 0 (Q36); the forum decides at G1 whether to add nodes (0–3 PVWA/CPM per classification, R20) |
| Recordings | 1,000–2,000 sessions/day; 12–67 TB a year per copy (Vault and DR Vault) at one-year retention; replication 3–17 Mbit/s average. Wave 1 usage replaces these estimates |

Detailed numbers are in [IA Appendix 1, Table R3 and the capacity section](impact-assessment.md#capacity).

## 2.14 Logical tiers

The solution is organised in logical tiers, each mapped to one or more network zones.

| Logical tier | Role | Zones | Components |
|---|---|---|---|
| User / presentation | Where privileged users start | Z1 (consumer), Z2 (CND) | Dedicated administration workstations; auditor workstations |
| Access / portal | Authenticate, authorise, select and balance | Z3 | PVWA (existing); F5 LTM virtual servers |
| Session / proxy | Run and record isolated sessions | Z4a (consumer), Z4b (CND) | PSM, PSMP |
| Core / data | Hold credentials, audit, recordings | Z5 | Vault, DR Vault (existing) |
| Management | Rotate credentials; analytics | Z6 | CPM (existing), PTA |
| Administration | Administer the Vault | Z9 | Vault administration VMs |
| Target | The systems administered | Z7 | Windows, Linux/Unix, network, databases, web/OOB |
| Enterprise services | Shared services | Z8 | AD, DNS, NTP, PKI, F5 DNS, ServiceNow, Cribl, Splunk, monitoring, patching, EDR, backup, Ansible |

**Break-glass tiers (DEC-22, DEC-23).** Orthogonal to the network tiers, every break-glass credential is
assigned one of three custody tiers that break the two lock-out loops (CyberArk recovery credentials
inside CyberArk; AD recovery credentials unusable when AD is down):

| Tier | Membership rule | Where held | Rotation |
|---|---|---|---|
| Tier 0 | Credentials needed to recover identity, the PAM platform or the infrastructure under them (DSRM, emergency domain admin, Vault Master and recovery key, hypervisor/OOB consoles for DCs and Vault, PAM-zone network/firewall/F5 consoles, backup admin, HSM cards if Q53) | **Offline only**: sealed, split-knowledge, tamper-evident envelopes in a physical safe at each site, in each classification (Q55) | On use and ≥ every 12 months; resealed each time |
| Tier 1 | Credentials for systems whose maximum tolerable downtime is shorter than CyberArk's recovery time (BIA-driven, Q54; cap 50 per classification) | **In CyberArk with offline escrow** (sealed envelopes or an encrypted export refreshed each rotation) | On use (CPM at check-in), then escrow refreshed |
| Tier 2 | All other privileged and break-glass accounts | **In CyberArk only** | CPM on each platform's schedule |

CyberArk internal emergency users (2–3 per classification) are defined inside the Vault, not in LDAP, so
they can log in when AD is down and retrieve Tier 1/Tier 2 credentials (DEC-23).

## 2.15 Major interfaces

### 2.15.1 External interfaces

"External" means interfaces to systems outside the CyberArk solution (but within the same
classification, except the CDS). All flow identifiers refer to
[IA Appendix 2](impact-assessment.md#appendix-2--network-flows).

| # | Interface | Protocol / port | Direction | Purpose |
|---|---|---|---|---|
| EX1 | PVWA ↔ ServiceNow | TCP 443 (TLS), dedicated vaulted integration account | PVWA → ServiceNow | Ticket validation (F7) |
| EX2 | PVWA ↔ PKI revocation (OCSP/CRL) via proxy | Proxy port, then TCP 80; SECRET uses the internal CRL distribution point | PVWA → proxy → CA | PKIPN revocation checks (F8, D16) |
| EX3 | Components ↔ Active Directory | TCP/UDP 53, 88, 389; TCP 464, 636, 445 | Component → AD | Name resolution, Kerberos, DC locator/GPO, password change, LDAPS, AD Bridge (F15) |
| EX4 | All PAM zones ↔ Cribl → Splunk | TCP 6514 (syslog/TLS) or TCP 9997 (forwarder) | Component → Cribl | Logging (F16) |
| EX5 | PTA ↔ domain controller events | Decided at G1 (agent or SIEM forwarding, Q37) | Source → PTA | Analytics (F13) |
| EX6 | Components ↔ operations services | Per service: patching, NTP, CRL/OCSP, EDR, backup | Component → Z8 | Operations (F21). Z5 reaches only NTP and backup |
| EX7 | Session nodes ↔ targets | RDP 3389; SSH 22; SQL 1433; PostgreSQL 5432; web 443; others per Appendix 5 | PSM/PSMP → target | Sessions (F23, F24) |
| EX8 | CPM ↔ targets and AD | Each platform's ports (445/RPC, 22, DB ports, LDAPS 636) | CPM → target/AD | Verify/change/reconcile (F25) |
| EX9 | Monitoring ↔ F5 management | TCP 443 (iControl REST), F5 Operator role on the PAM partition | Monitoring → F5 | Drain a failed node (F18) |
| EX10 | Enterprise DNS ↔ F5 DNS listeners | UDP/TCP 53 (delegated wide-IP subdomain) | Resolver → F5 DNS | Resolve wide IPs (F4) |
| EX11 | Software into SECRET | CDS approval process; as the CDS defines | → SECRET | Installers, patches, Ansible artefacts (media only) |
| EX12 | Recording archive (Q44) | Outside CyberArk: on-premises S3-compatible object storage with object lock | Archive process → object store | Recordings after their active period |

### 2.15.2 Internal interfaces

"Internal" means interfaces between the CyberArk components of the solution.

| # | Interface | Protocol / port | Direction | Purpose |
|---|---|---|---|---|
| IN1 | User workstation ↔ PVWA | TCP 443 (TLS 1.2+), smart card (PKIPN) | Z1/Z2 → Z3 | Portal and *Connect* (F1) |
| IN2 | User workstation ↔ F5 session virtual servers | TCP 3389, 22 | Z1/Z2 → Z3 | Sessions to the pools (F2, F3) |
| IN3 | F5 ↔ session nodes (same site) | TCP 3389, 22, pass-through + SNAT | Z3 → Z4a/Z4b | Load-balanced sessions (F5) |
| IN4 | PSMP ↔ PVWA | TCP 443 | Z4 → Z3 | Ticket validation for SSH [CA] (F6) |
| IN5 | PVWA/PSM/PSMP/CPM/PTA/admin VM ↔ Vault and DR Vault | TCP 1858 (Vault protocol, encrypted), cross-site | Z3/Z4/Z6/Z9 → Z5 | Credential and audit traffic (F9) |
| IN6 | Vault administration VM ↔ Vault | TCP 9022 (PARAgent) *(to be validated)* | Z9 → Z5 | Remote Vault administration (F10) |
| IN7 | Vault ↔ DR Vault | TCP 1858 | Z5 → Z5 | Replication (existing, F11) |
| IN8 | Vault ↔ PTA | TCP 6514 (syslog/TLS) if supported in 14.6, else TCP 514 by exception; PTA default listener is 514 [CA ✓] | Z5 → Z6 | Vault audit (incl. session activity) for analytics (F12) |
| IN9 | PTA ↔ PVWA | TCP 443 *(to be validated)* | Z6 → Z3 | PTA alerts in PVWA (F14) |
| IN10 | Active PTA ↔ DR PTA | TCP 27017 (DB replication); TCP 22 (file sync) [CA ✓] | Z6 → Z6 cross-site | Keep the DR PTA synchronised (F30) |
| IN11 | Ansible controller ↔ nodes | TCP 5986 (WinRM/HTTPS); TCP 22 (2222 on PSMP) | Z8 → Z4/Z6/Z9 | Build and configuration (F20) |
| IN12 | CyberArk admin (through PSM) ↔ managed nodes | TCP 3389 (PSM, admin VMs); TCP 2222 (PSMP); TCP 22 (PTA) | Z4a → Z4/Z6/Z9 | Server administration (F22) |
| IN13 | Live monitoring ↔ session node | TCP 3389 | Z1/Z2 named group → Z4 node | Live monitoring connects to the node running the session [CA] (F27) |
| IN14 | Vault administration VM ↔ PVWA | TCP 443 | Z9 → Z3 | PVWA administration (F28) |

## 2.16 States and modes alignment

The solution has one normal mode and a set of degraded modes, each with a defined behaviour and recovery
path. Numeric RTO/RPO targets are in [6.2](#62-resilience).

| State / mode | Trigger | Behaviour | Recovery path |
|---|---|---|---|
| Normal | — | Both sites active; F5 DNS balances by healthy nodes; active Vault at the primary site | — |
| Node drain / maintenance | Patching or a failed health check | Monitoring disables the node via iControl REST; existing sessions continue, no new sessions routed | Node returns to the pool after the check passes |
| Node failure | Node lost | Sessions on the node end; new sessions to other nodes within 1 minute; local recordings upload when the node returns | Rebuild from automation (1 business day) |
| Site failure | Site lost | F5 DNS answers with the surviving site only; half capacity | Failed site rebuilt; contingency nodes if needed |
| Vault failover | Primary Vault lost | Components hold both addresses and reconnect to the DR Vault | DR-02 failover (RTO 1 h, RPO 15 min) |
| CyberArk fully down (Vault + DR) | Both lost/corrupted | No credential can be retrieved; running services and sessions continue (no password changes) | Tier 0 envelopes rebuild the Vault; Tier 1 escrow keeps critical services running (R13) |
| ServiceNow down | Ticketing unreachable/slow/error | Ticket checks deny by default | Emergency path (UC8); immediate DSOC alert |
| AD down | AD / AD-integrated DNS lost | LDAP and PKIPN logins fail; PSM domain logon and PSMP AD Bridge fail; CPM cannot rotate domain accounts; Vault keeps running | Tier 0 envelopes recover AD; internal emergency users retrieve Tier 1; IP-based runbooks (R30) |
| PTA down | Active PTA or primary site lost | Analytics paused | Manual failover to DR PTA by runbook (RTO 4 h incl. Vault restart); Splunk use cases continue (R25) |
| CPM down | Active CPM lost | Rotations wait; sessions unaffected | Activate the standby CPM (RTO 4 h) |
| Recording upload backlog | Vault upload fails | Recordings held on PSM local disk, retried, alerted | Clears on reconnect; ~1 day of headroom at full load on the 150 GB volume |

---

# 3. Components

## 3.1 Software/hardware components

Each production classification has the same components; existing components are integrated, not rebuilt.
Counts are per classification. Totals across three classifications and non-production are in
[IA Appendix 1, Table R2](impact-assessment.md#appendix-1--resource-summary).

| Component | New / existing | Per classification | Sites | Purpose |
|---|---|---|---|---|
| Consumer PSM pool | New | 4 Windows Server 2022 nodes (+3 PROTECTED, +2 SECRET contingency) | 2 + 2 | RDP, database and web sessions |
| Consumer PSMP pool | New | 4 RHEL 8 nodes | 2 + 2 | SSH sessions |
| CND PSM pool | New | 2 nodes | 1 + 1 | CND-owned Windows tools (FR9) |
| CND PSMP pool | New | 2 nodes | 1 + 1 | CND-owned SSH tools (FR9) |
| PTA | New | 1 active + 1 passive DR (DEC-05) | 1 + 1 | Threat analytics and bypass detection |
| Vault administration VM | New | 2 (DEC-07) | 1 + 1 | The only place the Vault and DR Vault are administered |
| F5 load balancing | New config on existing F5 | 4 LTM virtual servers per site; 4 wide IPs | Both | Site selection and local balancing (DEC-21) |
| Vault, DR Vault | Existing | 1 + 1 | Both | Credentials, audit, recordings (Z5) |
| PVWA | Existing | 4 (2 per site) | Both | Portal, *Connect*, PKIPN, ticket validation |
| CPM | Existing | 2 (active/standby) | Both | Rotate and verify credentials |
| ServiceNow, Cribl, Splunk, AD, PKI | Existing | — | Both | Integrated enterprise services |

**Software versions and lifecycle** (see also [9.1](#91-license-and-vendor-support)):

| Item | Version |
|---|---|
| CyberArk | 14.6 on every node: PSM 14.6.0.28, PSMP 14.6.0.13, PTA 14.6.0.18 [CA] |
| Windows | Windows Server 2022 for PSM and the Vault administration VMs (DEC-03); 2025 not supported for PSM [CA]; extended support ends 14 October 2031. 2019 only under a concession if the 2022 SOE is late (R8) |
| Linux | RHEL 8 (8.8+) for PSMP and PTA (DEC-19); RHEL 8 maintenance ends May 2029 *(to be validated, Linux Platform, G1)*; RHEL 9 uplift before then |
| RDS CALs | Per User, same or newer version than the PSM operating system |

## 3.2 Installed roles and functions

| Component | Operating-system role / software | Function |
|---|---|---|
| PSM | Remote Desktop Session Host (RDSH); CyberArk PSM 14.6; client tools (RDP, SQL Server Management Studio, pgAdmin, Chromium/Edge + pinned WebDriver); AppLocker | Launch and record isolated RDP/DB/web sessions; inject vaulted credentials |
| PSMP | CyberArk PSM for SSH 14.6; AD Bridge; `psmpsrv`, `sshd` (admin on 2222); host key shared across the pool | Proxy and record SSH sessions; validate tickets via PVWA; use short-lived keys |
| PTA | CyberArk PTA 14.6 (`ptadb`, `ptaq` services [CA ✓]); analytics database and queue | Analyse Vault/session/AD activity; alert PVWA, Splunk, DSOC; detect bypass |
| Vault administration VM | PrivateArk Client / PARClient; PARAgent remote control | Administer the Vault and DR Vault (the only place this is done, DEC-07) |
| PVWA (existing) | IIS with client-certificate binding; `pkipn` method; ServiceNow integration | Smart-card login; *Connect*; ticket validation; PTA alert display |
| CPM (existing) | CyberArk CPM; platform plugins | Verify, change and reconcile onboarded credentials |
| Vault / DR Vault (existing) | PrivateArk Server; DR replication | Hold credentials, audit, metadata and recordings; encrypt data at rest |
| F5 (existing platform) | LTM virtual servers; F5 DNS (GTM) wide IPs | Pass-through load balancing, SNAT, source persistence; DNS site selection |

## 3.3 Minimum specifications

Per-VM build specification (planning values; the build sheet, RD4, is the record of what is built).
Source: [IA Appendix 1, Table R1](impact-assessment.md#appendix-1--resource-summary).

| Role | OS | vCPU | RAM (GB) | OS disk (GB) | Data disk (GB) | NICs | Basis |
|---|---|---|---|---|---|---|---|
| PSM | Windows Server 2022 | 16 | 32 | 100 | 150 (local block, SSD tier, temporary recordings) | 1 | CyberArk 31–60 sessions tier [CA]; design limit 42 |
| PSMP | RHEL 8 | 8 | 16 | 40 | 60 (temporary workspace) | 1 | Above CyberArk's minimum (4 cores, 8 GB) [CA] |
| PTA | RHEL 8, minimal | 8 | 32 | 100 | 400 | 1 | *To be validated* against CyberArk's PTA spec |
| Vault administration VM | Windows Server 2022 | 4 | 16 | 100 | — | 1 | Administration tools only |
| Non-production PSM | Windows Server 2022 | 16 | 32 | 100 | 150 (local block, SSD tier) | 1 | Production specification, so per-node capacity is proven before the authority to operate (DEC-27) |
| Non-production PSMP | RHEL 8 | 4 | 8 | 40 | 40 | 1 | CyberArk minimum [CA] |
| Non-production PTA | RHEL 8, minimal | 4 | 16 | 100 | 200 | 1 | Reduced for test volumes |
| Non-production Vault administration VM | Windows Server 2022 | 4 | 16 | 100 | — | 1 | As production |

Firm totals across 48 production VMs, up to 5 contingency PSM and 6 non-production VMs: 632 vCPU,
1,424 GB RAM, ≈ 12.2 TB VM disk, plus 24–134 TB a year of recording storage (Vault and DR Vault). See
[IA Appendix 1, Table R3](impact-assessment.md#appendix-1--resource-summary).

## 3.4 Virtualisation specifications

| Design point | Design |
|---|---|
| Platform | VMs on the existing virtualisation platform in each classification; DCE provides them to the build sheet (RD4) |
| Placement | Pools split across the two sites; host anti-affinity so no two nodes of a pool share a host (WP05) |
| Storage | Local block storage only (DEC-28): a VM disk on a datastore or a SAN LUN, NTFS (Windows) or XFS/ext4 (RHEL). No CyberArk VM mounts NFS, SMB or object storage at runtime |
| Recording volumes | PSM temporary recordings on a separate local SSD-tier volume; PSMP on local disk; never a network share, so a file-server outage cannot stop recording [CA] |
| Snapshots | No array/VM snapshots of a running Vault as backup or DR — they can capture an inconsistent Vault [CA]. Session-node VMs are rebuilt from automation rather than restored from snapshot |
| Profiles | PSM uses local, temporary profiles cleaned up at logoff; no roaming profiles or folder redirection [CA] |

## 3.5 Physical specifications

The CyberArk components are virtual; the only physical elements are the custody and storage items that
support the design.

| Item | Physical requirement |
|---|---|
| Tier 0 break-glass custody | A physical safe at each site, in each classification, holding sealed, tamper-evident, split-knowledge envelopes (Q55); at least two cleared custodians per site |
| HSM (if Q53 confirms one) | HSM and operator cards for Tier 0 secrets; cards held offline in Tier 0 custody |
| Recording archive (Q44) | On-premises S3-compatible object storage (WORM/object lock) hardware, or an archive NAS, in each classification |
| Underlying storage | Block storage (SAN LUN or local datastore) with performance-tier headroom for the Vault and DR Vault; DCE confirms platform, tier and growth headroom before G1 (A20, Q59) |
| Network hardware | Existing F5 BIG-IP platform (LTM and DNS/GTM module, Q52); existing firewalls between every zone |

No new rack, power or cooling requirement beyond the virtualisation and storage capacity DCE provisions;
confirmed in the build sheet (RD4).

## 3.6 Configuration management

| Area | Approach |
|---|---|
| Build and configuration | Ansible for every CyberArk component where a validated role exists (DEC-11), using CyberArk's published roles once the CyberArk team validates them against 14.6; offline in SECRET (CDS media). Any node of any role rebuilds from automation (KD41) |
| Baseline | The platforms, Safes, roles, CPM policies and connection components are built to Attachment F (RD8); the tested non-production configuration is **tagged as the production baseline** (KD12) and imported into production with no manual change (KD32) |
| Drift control | A configuration compliance scan against the LLD runs in the PVT (KD30); the drift check must match the tagged baseline before a wave goes live. Deviations go back through design change control (R34) |
| Version consistency | One CyberArk version per load-balanced pool [CA]; all PSMP nodes in a pool share one SSH host key; PSM certificates carry the wide-IP name (C6) |
| Configuration backup | Every new server's configuration (CyberArk config, PTA config, admin tools) is backed up with 30-day retention (WP31); a configuration restore is tested for each role |
| Records | As-built records (KD43) match the LLD or record approved deviations; registers (risk, decision, concession, defect) are kept by the project manager to G7, then by Service Operations |

---

# 4. Security management

## 4.1 TLS

| Interface | TLS |
|---|---|
| Workstation → PVWA (F1) | TLS 1.2 or later; mutual TLS with the client smart-card certificate (PKIPN). With TLS 1.3 the IIS binding negotiates client certificates (post-handshake authentication) [CA ✓]. F5 passes TLS through without decrypting (no client-SSL profile), so the client certificate reaches IIS (A22, C11) |
| PVWA → ServiceNow (F7) | TLS with a dedicated vaulted integration account |
| PVWA → OCSP/CRL (F8) | HTTP(S) via proxy to the revocation service; SECRET uses the internal CRL distribution point |
| Component → Vault (F9) | Vault protocol encryption on TCP 1858 [CA] |
| Vault admin VM → Vault (F10) | PARAgent on TCP 9022 *(to be validated)* |
| Vault → PTA (F12) | Syslog over TLS on TCP 6514 if the 14.6 listener supports it; otherwise TCP 514 only by Security-approved exception [CA ✓] |
| All PAM zones → Cribl (F16) | Syslog over TLS (6514) or Splunk forwarder (9997) with a certificate or forwarder token |
| Sessions to targets (F23–F25) | RDP TLS (NLA), SSH, and TLS for web/database where the target supports it |
| Monitoring → F5 / nodes (F17, F18) | TLS; iControl REST over HTTPS; WinRM over HTTPS |

Certificates are issued by the internal CA (Table R5): PSM RDP (node name plus the wide-IP/virtual-server
name in the SAN), PTA, and syslog-TLS certificates for every new server. PKIPN adds the issuing CAs'
certificates to the PVWA trust stores (WP33); existing PVWA server certificates are kept.

## 4.2 Data at rest security

| Data | Protection |
|---|---|
| Credentials, audit, metadata, recordings | Held in Safes on the Vault's own block volumes; the Vault encrypts its data at rest [CA] |
| Recording storage | Growth of the Vault and DR Vault block storage on a performance tier, with separate volumes for the OS, the Vault software and Safe data [CA] |
| Temporary recordings on nodes | Written to a local SSD-tier volume (PSM) or local disk (PSMP), cleaned up after upload; never a network share [CA] |
| Backups | Vault backup made by CyberArk's replication utility to a dedicated local-disk backup server; the enterprise backup then copies it onward. No array/VM snapshots of a running Vault [CA] |
| Recording archive (Q44) | On-premises S3-compatible object storage with object lock (WORM) in each classification; accredited at the classification; legal hold by object lock |
| Tier 0 / Tier 1 escrow | Offline sealed envelopes with split knowledge (Tier 0); sealed envelopes or an encrypted export refreshed each rotation (Tier 1) |
| PSM user profiles | Local, temporary, cleaned up at logoff; no roaming profiles or folder redirection [CA] |

## 4.3 Data in transit security

All in-transit protection is summarised in [4.1](#41-tls) and the trust-boundary table in
[8.3](#83-security-policies). Principles: every management, logging and session hop uses TLS, SSH or the
Vault's encrypted protocol; the F5 is pass-through only (no decryption of session or PVWA client-cert
traffic, C11); credentials are injected into sessions and never shown to the user; no flow crosses
classifications, and software reaches SECRET only through the CDS.

## 4.4 Solution hardening and modifications

### 4.4.1 Network, OS and process hardening

| Area | Hardening |
|---|---|
| Network | Default-deny between every zone; only the flows in [IA Appendix 2](impact-assessment.md#appendix-2--network-flows) are allowed. Session traffic reaches nodes only via the F5 (SNAT), so no node needs a route to the user zones and firewalls remain the zone boundary |
| OS (Windows) | Windows Server 2022 SOE with CyberArk PSM hardening and AppLocker; the RDSH role allowed; each deviation recorded for Security. Only PSMConnect, PSMAdminConnect and administrators through PSM may log on |
| OS (Linux) | RHEL 8 SOE (minimal for PTA); PSMP `sshd` restricted, server administration on port 2222 from PSM and Ansible only; target `sshd` restrictions applied at enforcement |
| Process | EDR in block mode on Tier 0 nodes; exclusions proven in non-production so EDR/AppLocker do not block PSM or client tools (R7); hardening re-checked monthly on Tier 0 nodes |
| Tier 0 governance | Consumer nodes in their own OU and GPOs; no lower-tier management agents or logon rights; patched within the Tier 0 timeframe; every interactive logon alerted to DSOC (DEC-26) |
| Known-defect fixes | Sub-CA removed from Trusted Root (GPO fixed at source before G3, R17); PVWA revocation check re-enabled; `ClientAuthTrustMode = 2` workaround removed (KD8) |

### 4.4.2 Application hardening

| Area | Hardening |
|---|---|
| Session policy | 12-hour maximum; 60-minute idle disconnect; clipboard off except approved platforms; no drive, printer or USB redirection; file transfer only by each platform's logged method; up to 4 sessions per user; NLA and TLS to targets (DEC-14) |
| PVWA | `pkipn` enabled; `ValidatePKICertificate = Yes` (rejects self-signed, SHA-1/MD5, and certificates not from the configured issuer [CA ✓]); IIS requires client certificates; only the smart-card issuing CAs trusted for client login |
| PSM | Direct RDP to PSM disabled (DEC-01); connection launched only via PVWA *Connect* with a one-time token; recording always on |
| PSMP | Ticket prompt enforced; validation only through PVWA; shared host key; MFA-caching short-lived keys |
| Break-glass platforms | Exclusive access and dual control for break-glass and high-risk accounts; one-time passwords |
| CND isolation | CND Safes, roles and pools; no non-CND access; any CND Safe membership change needs CND dual control and alerts CND and DSOC (FR9) |

## 4.5 Supporting security controls

| Control | Design |
|---|---|
| Bypass prevention | At each wave's enforcement (G6): firewall blocks (F26), Windows target GPOs, Linux `sshd` restrictions, jump host retirement; PTA and Splunk detect attempts (R10) |
| No standing privilege (DEC-24) | Privileged AD groups (Domain/Enterprise/Schema Admins, built-in Administrators, Account/Server/Backup Operators and platform equivalents) hold no permanent personal members; domain administration uses vaulted accounts through PSM or time-bound membership (Q56); monthly attestation; any change alerts DSOC (KD38, R32) |
| Privileged workstations (A18) | Only dedicated administration-workstation networks (Z1/Z2) may reach PVWA and the PSM/PSMP entry points (F1–F3); ordinary user workstations cannot start privileged sessions |
| Segregation of duties | Administrators work only through PSM to the Vault admin VMs and cannot delete recordings or audit; Security reviews a monthly sample of administrator sessions (size set by the Security lead at G1, R26); CyberArk administrators are not members of CND Safes |
| Break-glass custody and assurance | ≥ 2 cleared custodians per site; no envelope opened alone; every opening logged with an incident ticket; Tier 0/Tier 1 logons alert DSOC; rotate-and-reseal after use; six-monthly "AD down" and "CyberArk down" tests (KD13, KD33); one register per classification |
| ISM mapping | The control responsibility matrix (inherited / shared / this system) forms part of KD5; control numbers validated against the current ISM by the Security lead before G1 |

## 4.6 Auditing and log management

| Item | Design |
|---|---|
| Sources | Vault audit (syslog via XSL), PSM/PSMP, PVWA, CPM, PTA, F5, ServiceNow validation and OS logs |
| Path | Sources → Cribl → Splunk over TLS; DSOC triages; SECRET SIEM content copied through the CDS |
| Client-address join | The F5 logs each connection's original client address (behind SNAT) to Splunk, joined to the session logs |
| Use cases (minimum) | Spike in smart-card login failures from revocation checks; emergency path used; break-glass check-out; *Retrieve* outside break-glass; direct logon to an onboarded target from a non-PSM source; PTA high-risk alert; repeated failed authentication; CPM failure; recording upload failure; PSM/PSMP/PTA down; out-of-hours session; dormant account use; Safe permission change; change to a privileged AD group; privileged logon by a personal account; Vault administration session. Catalogue in Attachment E (RD7); core set live before Wave 1, full set before the first enforcement |
| Retention of logs | Per the SIEM platform's policy; recordings per the records authority (D13), no purge until set |
| Recording access | Only the Auditor role retrieves recordings; every retrieval audited; requests met within 5 business days; purge, disposal register and legal hold at end of retention |

---

# 5. Authentication, Authorisation, Audit

**Authentication.** Privileged users authenticate to PVWA by smart card (PKIPN, DEC-20). The card
certificate carries the user's UPN in the SAN (*Principal Name*) and is used for smart-card logon and
client authentication [CA]. A user reaches a classification's CyberArk only if that classification's
directory holds an account with the same UPN and that account's groups grant CyberArk access; the same
card therefore works in every classification where the user is provisioned and nowhere else. The LDAP
profile's `UserLogonName` is changed from `sAMAccountName` to `userPrincipalName` with a matching
directory mapping [CA ✓]; the Vault finds the LDAP user by UPN. PSMP users authenticate with AD plus PVWA
MFA caching (a short-lived SSH key issued after smart-card login, A6). CyberArk administrators log in by
smart card. Internal emergency users are defined in the Vault, not LDAP, with strong authentication and
dual control (DEC-23). The full build and test steps are in the
[cyberark-pvwa-pkipn runbook set](../cyberark-pvwa-pkipn/README.md) (RD14).

*Revocation (fail-closed, R37, C9).* Each PVWA node checks every login against OCSP with CRL fallback,
through the proxy (F8, D16); SECRET uses the internal CRL distribution point. Revocation is checked by
IIS and Windows certificate-chain validation on each PVWA node (CyberArk's documentation does not
describe a PVWA-level CRL/OCSP check); the non-production test proves it by refusing a revoked
certificate (KD8). If a node can reach neither OCSP nor a valid cached CRL, smart-card login on that node
fails; CRL freshness and OCSP reachability are monitored so an alert is raised well before a cached CRL
expires, and internal emergency users remain as the revocation-outage path (DEC-23).

*Multi-factor (DEC-29).* A smart-card login is two factors — the card (non-exportable key) and the PIN
(checked by the card; PVWA never sees it). It counts as phishing-resistant MFA only when: certificates
are issued only to hardware cards under a template/issuance policy that forbids software keys; the card
requires the PIN and locks after a few wrong PINs; and PVWA trusts only the smart-card issuing CAs so a
software-held certificate is refused. The Identity and PKI leads confirm these (Q60) and the
non-production tests prove them (KD8).

**Authorisation (RBAC).** Access is by Safe, per team and classification. Roles (endorsed at G2,
DEC-15):

| Role | Permissions |
|---|---|
| End user | *Use*, *List*; **no** *Retrieve* |
| Approver | Approves dual-control and break-glass requests |
| Safe Manager | Manages Safe membership |
| Auditor | Retrieves recordings and reviews session audit (retrieval audited) |
| CyberArk Administrator | Administers the platform (through PSM; not a member of CND Safes) |
| CND | Administers CND-owned tools through the CND pools and Safes only (FR9) |

Credentials are rotated by CPM at onboarding (after dependency checks, WP29) and on each platform's
schedule; break-glass accounts use exclusive check-out, dual control, a ticket and rotation on check-in,
with one-time passwords (FR6, DEC-10). Rotation is not applied until the account owner signs the
dependency checklist, because rotation can break hard-coded passwords and scripts (R19, R27). Every
session requires an eligible ServiceNow ticket, or a logged and alerted emergency use (FR3); ticket
authorisation is detailed in [8.4](#84-it-service-management-approach).

**Audit.** Logging, use cases and recording access are in [4.6](#46-auditing-and-log-management).
Every privileged action is attributable: the PVWA login (smart card), the ticket, the session recording,
the F5 client-address join, the Vault audit (to PTA and Splunk), and the DSOC use cases together give a
complete, tamper-evident audit trail. Tier 0/Tier 1 break-glass logons and Vault administration sessions
are specific, always-alerted use cases.

---

# 6. Backups, Resiliency and Scalability

## 6.1 Backups

| Item | Design |
|---|---|
| Vault backup | Daily to a dedicated backup server using CyberArk's replication utility, in addition to the DR Vault (which protects against corruption replicated to the DR copy) *(to be validated against the existing Vault backup)*; every backup monitored |
| Restore test | In the PVT and then quarterly, a backup is restored to an isolated recovery host in the same classification (Q57), never to non-production; elapsed time recorded (DR-03) |
| Configuration backup | Every new server's configuration backed up with 30-day retention (WP31); a configuration restore tested for each role |
| Recording protection | Recordings uploaded to recording Safes and replicated to the DR Vault; archived to object storage (Q44) when storage runs short or at end of active period |
| No snapshots as backup | Array/VM snapshots of a running Vault are not used as backup or DR [CA] |

## 6.2 Resilience

Each component uses the resilience model CyberArk supports and that Tier 0 practice expects. Numeric
targets below are set at Tier 0 levels and confirmed by Service Operations at G1 against the BIA. Vault
failover is measured in non-production before G4; site failover, production Vault failover and backup
recovery are measured in the PVT before Wave 1; all are re-measured yearly. If a test misses a target,
the design is fixed or the steering group approves a revised target.

| Component | Model | Failure → recovery | RTO | RPO |
|---|---|---|---|---|
| Session pool node | Active-active behind F5 | Other nodes take new sessions; node rebuilt from automation | New sessions < 1 min; rebuild 1 business day | Credentials none lost; node sessions end; local recordings upload on return *(HA-04)* |
| Session pools, one site | Active-active, both sites | F5 DNS answers with the other site | New sessions < 5 min, half capacity | As for a node |
| PVWA | Active-active, 2 per site | Other nodes/site continue | < 5 min | None (state in the Vault) |
| Vault | Active / passive (DR Vault) | Failover to DR Vault; components hold both addresses and reconnect (DR-02) | 1 hour | 15 min (credentials/audit); 1 hour (recordings) |
| Vault + DR Vault | — | Rebuild from backup using Tier 0 envelopes; Tier 1 escrow keeps critical services running | 24 hours | 24 hours (daily backup) |
| CPM | Active / standby | Activate the standby CPM | 4 hours (rotations wait; sessions unaffected) | None |
| PTA | Active / passive DR | Manual failover by runbook: power off primary, run the promote script, re-enter Vault admin credentials to resync the PTA app user, re-point the Vault syslog (`SyslogServerIP` in `dbparm.ini`) and restart the Vault [CA ✓]; Splunk use cases continue (R25) | 4 hours (incl. approved Vault restart); rebuild 2 business days | Near zero for analytics (continuously replicated [CA ✓]); config daily |
| Vault administration VM | Two independent hosts | The other site's VM continues | Immediate; rebuild 1 business day | 24 hours (daily config backup) |
| ServiceNow | — | Emergency path | Immediate via the emergency path | — |
| Recording upload | Local retry | Kept on PSM disk, retried, alerted | — | None while the 150 GB disk lasts (~1 day at full load) |

DR test cadence: Vault failover (DR-02) non-production before G4, PVT, yearly; backup restore (DR-03) PVT
then quarterly; site failover (HA-03) PVT then yearly; break-glass / "AD down" / "CyberArk down" (KD13,
KD33) six-monthly.

## 6.3 Scalability

| Dimension | Design |
|---|---|
| Session capacity | Each classification starts with 4 consumer PSM; contingency nodes (PROTECTED +3, SECRET +2) are pre-approved and built when the scale-out trigger fires (any node > 42 sessions on 3 business days in a month, KD31). PSMP sized to 60 pending the Phase 2 measurement |
| Horizontal scale | Pools are active-active behind F5; adding a node is an Ansible rebuild plus an F5 pool-member add. One version per pool is maintained (C6) |
| PVWA / CPM | 0–3 extra PVWA/CPM nodes per classification may be added after the Phase 0 load measurement (Q36), decided at G1 (R20) |
| Recording storage | Block-storage growth on the Vault and DR Vault, monitored; archive to object storage (Q44) when short; replication lag alerts above 15 minutes |
| New targets / connectors | Standard connectors first; niche and custom connectors added in later waves after passing the non-production test matrix (Attachment H, WP37) |
| New waves | Each wave adds platforms, accounts, target flows and (at G6) enforcement; waves are capped at ≤ 300 accounts and ≤ 60 users under the accelerated plan |

---

# 7. Monitoring and Control Concept

Monitoring is delivered by the Monitoring and Control team (M&C) with DSOC for security detection. Health
and capacity alerts reach the owning support group; security use cases reach DSOC via Splunk. Events
reach Splunk within 5 minutes (NFR5).

## 7.1 Fault management

| Item | Design |
|---|---|
| Health checks | F5 TCP monitors every 10 s; a failed node is disabled through the F5 (iControl REST) with an F5 Operator role limited to the PAM partition (R9) |
| Component health | Service health of PSM, RDS, PSMP (`psmpsrv`, `sshd`, AD Bridge), PTA, Vault administration VMs and non-production monitored; alerts on service down |
| Fault alerts | PSM/PSMP or PTA down; CPM failure; recording upload failure; Vault replication lag above 15 minutes; certificate expiry 60 days ahead; daily backup success; CRL freshness and OCSP reachability from each PVWA node (alert well before a cached CRL expires) |
| Routing | Each alert routed to its support group; security-relevant faults also become DSOC use cases |
| PTA detection | Alert-only at first; each automatic response needs Security approval after 4 weeks of tuning; while PTA is down the Splunk use cases continue (R25) |

## 7.2 Performance management

| Item | Design |
|---|---|
| Session metrics | Sessions per node (alert at 42), CPU, RAM, disk per node |
| Launch time | A session launches within 15 seconds of *Connect* (NFR3); measured in non-production and monitored in production |
| Log latency | Security events reach Splunk within 5 minutes (NFR5) |
| Replication | Vault→DR Vault replication lag monitored and alerted above 15 minutes; replication averages 3–17 Mbit/s |
| F5 | Virtual-server health, drain state, connection counts; F5 connection log with client address to Splunk |

## 7.3 Capacity management

| Item | Design |
|---|---|
| Scale-out trigger | Any node above 42 sessions on 3 business days in a month → the CyberArk lead raises a change for contingency nodes (KD31) |
| Capacity model | Attachment C (RD5); Wave 1 real usage replaces the estimates after go-live |
| Storage | Recording storage growth monitored (12–67 TB a year per copy); archive to object storage when short (Q44) |
| PVWA / CPM | Load measured in Phase 0 (Q36); nodes added if needed (R20) |
| Licence headroom | Session (CAL), Splunk ingest (measured in non-production; Cribl filtering, R16) and CyberArk entitlement tracked against demand |

---

# 8. Network integrations

## 8.1 Network configuration

Every component sits in one of ten security zones; a firewall separates every zone from every other and
the default rule is deny. The zone model is *proposed* and mapped to the existing zones, VLANs and
firewalls by Network before G1 (Q51).

| Zone | Contains | Trust | Accepts connections from |
|---|---|---|---|
| Z1 User | Dedicated consumer administration workstations; auditor workstations | Low–medium | — (users initiate) |
| Z2 CND | Dedicated CND workstations | Low–medium | — |
| Z3 PAM access | F5 virtual servers; PVWA (existing) | Medium | Z1, Z2; ticket checks from Z4; PTA and admin VMs; monitoring |
| Z4a Session, consumer | Consumer PSM and PSMP | Highest (Tier 0, DEC-26) | F5 only; live monitoring group; monitoring, Ansible |
| Z4b Session, CND | CND PSM and PSMP | High | F5 CND virtual servers; CND monitoring group; administration from Z4a; monitoring, Ansible |
| Z5 PAM core | Vault, DR Vault (existing) | Highest | TCP 1858 from Z3/Z4/Z6/Z9; TCP 9022 from Z9 |
| Z6 PAM management | CPM (existing), PTA | High | Vault audit syslog; DC events; administration through PSM |
| Z7 Targets | Windows, Linux/Unix, network, SQL Server, PostgreSQL, web, OOB | Varies | Z4 sessions and Z6 CPM only, after enforcement |
| Z8 Enterprise services | AD, DNS, NTP, PKI, F5 DNS, ServiceNow, Cribl, Splunk, monitoring, patching, EDR, backup, Ansible | High | As each service needs |
| Z9 PAM administration | Vault administration VMs | Highest | Administration through PSM; monitoring, Ansible |

**Addressing, DNS and load balancing (DEC-21).**

| Item | Design |
|---|---|
| IP addresses | One per VM NIC; 85 new IP addresses in total (59 VMs, 26 F5 LTM virtual servers); see [IA Table R4](impact-assessment.md#appendix-1--resource-summary) |
| F5 LTM | One virtual server per service per site (4 services × 2 sites = 8 per classification), TCP pass-through, SNAT, source-address persistence, TCP idle timeout ≥ 3,900 s |
| F5 DNS (GTM) | 4 wide IPs per classification (`psm`, `psmp`, `psm-cnd`, `psmp-cnd`), active-active, 30-second TTL, no DNS persistence; the wide-IP subdomain is delegated from enterprise DNS to the F5 DNS listeners at each site; iQuery (TCP 4353) for site health |
| DNS records | 103 in total (VM A records, virtual-server A records, wide-IP service names, delegation records); see [IA Table R4](impact-assessment.md#appendix-1--resource-summary) |
| Fallback | If F5 DNS is unavailable (Q52), a static DNS name points at the primary site whose pool includes secondary nodes; site failover is a manual DNS change (F29, R29) |

## 8.2 Data flows

Every allowed zone-to-zone flow is defined in the flow matrix (F1–F30) and the non-production flows
(NP1–NP15) in [IA Appendix 2](impact-assessment.md#appendix-2--network-flows); Attachment A (RD3) turns
it into firewall rules (KD3), every rule flow-tested. The matrix is the authoritative home; the key
flows are summarised in the interface tables at [2.15.1](#2151-external-interfaces) and
[2.15.2](#2152-internal-interfaces). Flow timing by gate:

| Flows | Implemented by |
|---|---|
| Component flows (F1–F22, F27, F28, F30) | Before G4 (production); non-production equivalents (NP1–NP15) in Phase 1 before G2 |
| Target flows (F23–F25) | Before each wave (G5) |
| Bypass blocks and jump host retirement (F26) | At each wave's enforcement (G6) |
| F5 DNS fallback (F29) | Only if Q52 shows F5 DNS is unavailable |

Firewall effort assumes 30–60 target networks and is re-based on the inventory at G1 (R2). No user or
session flow runs between Z4a and Z4b, or between Z6 and Z9; the only Z4a→Z4b flow is F22 (CyberArk
administration). No flow runs from Z1/Z2 to Z5, Z6 or Z9, or, after enforcement, from Z1/Z2 to Z7.

## 8.3 Security policies

Default-deny segmentation; only listed flows allowed. Trust-boundary controls (full table in
[IA Appendix 2](impact-assessment.md#security-controls-at-each-trust-boundary)):

| Boundary | Authentication | Encryption | Inspection | Logging |
|---|---|---|---|---|
| Z1/Z2 → Z3 (PVWA, F1) | Smart card (PKIPN) with revocation | TLS 1.2+ | None (TLS end to end to PVWA) | PVWA and F5 logs to Splunk |
| Z1/Z2 → Z4 sessions (F2/F3/F5) | RDP: one-time PVWA token; SSH: AD + MFA-caching key | RDP TLS/NLA; SSH | F5 pass-through, no decryption | F5 client-address log; session log and recording |
| Z3/Z4/Z6/Z9 → Z5 (Vault, F9/F10) | Component/admin credentials | Vault protocol (1858); PARAgent (9022) | Vault firewall | Vault audit to PTA and Splunk |
| Z4/Z6 → Z7 (targets, F23–F25) | Vaulted credential, never shown | RDP TLS, SSH, TLS where supported | None | Target logs; bypass use cases in Splunk |
| Z4a → Z4b/Z6/Z9 (admin, F22) | CyberArk admin through PSM, with a ticket | RDP TLS, SSH | None | Recorded PSM session; "Vault administration session" use case |
| Z8 → PAM zones (F17/F18/F20) | Least-privilege service accounts (F5 Operator on PAM partition only) | TLS, WinRM/HTTPS, SSH | None | Change/access logs to Splunk |
| Between classifications | None: no flows | — | — | — |
| Into SECRET (media only) | CDS approval | As the CDS defines | CDS content checks | CDS records |

## 8.4 IT Service management approach

| Item | Design |
|---|---|
| Ticketing integration | CyberArk's ServiceNow integration on PVWA in each classification (DEC-02); PSMP validates through PVWA (443 only). Specified in Attachment D (RD6) |
| Eligible tickets | Incidents, Problem tasks, Service Requests and Standard Change tasks (Q41); Normal Changes in *Implement* inside their window (A17). The ITSM process owner fixes eligible states and the requester field in Attachment D before G2 |
| Validation logic | In ServiceNow (DEC-08): a computed flag true only for an eligible type and state, inside the Change window, assigned to a person, with a CI set; refreshed every 5 minutes. The PVWA user must be the ticket's *Assigned to* user (supported since 10.6 [CA]) |
| Target CI | Not in the baseline (A15); can be added at G2 if the integration supports it and CMDB data is verified (Q50); the custom broker (option I4) is held as the CI-matching fallback |
| Failure handling | Unreachable, slow (> 10 s), error or invalid → denied |
| Emergency path | Named emergency group (≤ 10 per classification, Security-approved); reason plus dual-control approval in PVWA (works when ServiceNow is down); 4-hour limit; immediate DSOC alert; retrospective ticket and Security review next business day (DEC-14; native 14.6 support tested in Phase 1, Q40) |
| Change governance | Production changes go through the CAB at G4 (production build), G5 (each wave) and G6 (each enforcement); new servers registered in the CMDB with their support group (KD29); assignment groups and a standard change template built by the ServiceNow team |
| Service tier | ServiceNow service tier reviewed before G1 because it is a hard dependency (Q42, R22); non-production instance confirmed |

---

# 9. Lifecycle management

## 9.1 License and vendor support

| Item | Design |
|---|---|
| CyberArk entitlement | PSM, PSMP, PTA and non-production within the CyberArk entitlement or bought (A2, Q14); professional services from CyberArk (Palo Alto Networks) remove the CyberArk team as the bottleneck |
| Windows Server | 32 VMs (24 production, 5 contingency, 3 non-production); per-VM or per-host licensing confirmed by Procurement before G1 (456 cores if per VM) |
| RHEL | 27 subscriptions (24 production, 3 non-production) |
| RDS and Windows CALs | ≈ 655 of each (Per User RDS CALs); Procurement confirms enterprise-agreement coverage |
| F5 | 26 LTM virtual servers; 3 F5 DNS modules (one per classification), availability confirmed (Q52) |
| Vendor support window | CyberArk 14.6 supported for the service life; Windows Server 2022 extended support to October 2031; RHEL 8 maintenance to May 2029 *(to be validated)* |

Licence quantities are in [IA Appendix 1, Table R6](impact-assessment.md#appendix-1--resource-summary);
amounts are in [IA Costs](impact-assessment.md#costs).

## 9.2 Patch management

| Item | Design |
|---|---|
| Node patching | Node by node with drain: monitoring disables the node via iControl REST, the node is patched, then returned to the pool; sessions on other nodes are unaffected |
| Order | CyberArk upgrades follow the vendor order (Vault, PVWA, CPM, PSM/PSMP, PTA), validated in non-production first, a pool upgraded as a whole (a ~4-hour drained window or a parallel pool); each upgrade needs CAB approval |
| Cadence | Monthly OS patching with drain (Windows and Linux Platform); Tier 0 nodes patched within the Tier 0 timeframe |
| Hardening-safe | DevSecOps provides scanning and patching that keeps hardening intact; EDR/AppLocker exclusions re-validated |
| Recurring updates | WebDriver and client-tool updates; CAL and certificate renewals (certificate expiry alerted 60 days ahead) |
| Version consistency | One CyberArk version per pool maintained through patching (C6, NFR6); drift mitigated by pool-level upgrades rehearsed in non-production (R14) |

## 9.3 Development lifecycle

| Item | Design |
|---|---|
| Environments | PROTECTED non-production (production-spec PSM) is the development and test environment for every change; it holds test data only, has no flow to the production PAM zones, runs the same versions and automation as production and is upgraded at least 2 weeks earlier (DEC-17) |
| Non-production first | Every component, integration and control is built and tested in non-production before anything is installed in production (DEC-27); production is built only after the LLD is approved (G2), every test is run with a test summary report (G3) and the authority to operate is issued (G4) |
| Automation | Ansible roles (CyberArk's published roles validated against 14.6) are the unit of change; offline in SECRET; any node rebuilds from automation (DEC-11, KD41) |
| Connectors and plugins | Standard connectors from the Marketplace first; custom connectors and CPM plugins built, security-reviewed, packaged into Ansible and tested in non-production (Attachment H, WP37); each custom item has a named owner and is regression-tested at every upgrade (R35); client multi-user RDSH licensing confirmed before G2 (R36) |
| Change control | Production changes match the tested, accredited design; deviations go back through design change control and a PVT configuration compliance scan (R34) |
| Testing | The non-production campaign (smoke, functional, ticketing, security, HA, Vault failover/DR, performance, operational) runs before the authority to operate; the PVT runs the checks that need production's two sites and Vault pair (RD9) |

## 9.4 Transition to support

| Item | Design |
|---|---|
| Support model | L1 Service Desk, L2 Security Operations (24×7), L3 CyberArk team ([2.10](#210-support-concept)); assignment groups, categories and KB articles created |
| Handover artefacts | Operational runbooks (KD40, drafts validated in non-production testing), as-built records (KD43), Ansible automation (KD41, support rebuilds a node of each role), the upgrade procedure (KD42, rehearsed in non-production) |
| Service transition | Service transition package and hypercare plan (KD39); hypercare 4 weeks after each wave's go-live and enforcement |
| CMDB | New servers registered with their support group (KD29) |
| Acceptance | Operational acceptance certificate (KD44) and closure report (KD45) at G7, when all waves are out of hypercare, alerts reach support groups, the support model and CMDB are in place, BAU funding is confirmed and every open defect and concession is owned |
| BAU run cost | About 2.7–4.8 FTE, confirmed at G7 |

## 9.5 Training considerations

| When | Audience | What |
|---|---|---|
| Phase 0 | Team leads | Scope, commitments, inventory template |
| Before Wave 1 | All privileged users | Workforce notice on session recording (KD18, KD34) |
| 4 weeks and 2 weeks before each wave | Wave users | Announcement and user guide; practical training (≥ 90% of the wave trained, KD35) |
| Go-live | Wave users | Floor-walking and a hypercare channel |
| ≥ 4 weeks before enforcement | Users and account owners | The date direct access is removed |
| At handover | Service Operations (L1/L2/L3) | Runbook walk-throughs, KB articles, upgrade and break-glass procedures |

User-facing change: PVWA login, a ticket for every session, no known passwords, recorded sessions, the
session policy (clipboard/file-transfer limits and the 12-hour maximum, so long jobs run on the target).
A target type with no connector is raised through the inventory and either gets a connector or a
concession.

## 9.6 Decommissioning and disposal

*(This subsection completes section 9; the original format list was truncated at 9.6. Added by the
design author to cover end-of-life, pending confirmation of the intended heading by the design
authority.)*

| Item | Design |
|---|---|
| Jump host retirement | Legacy jump hosts and direct administrative paths are retired at each wave's enforcement (G6), after the wave is onboarded and bypass blocks are in place (F26, KD37) |
| Node decommissioning | A session node removed from service is drained, removed from the F5 pool and DNS, and its VM and local recording volume securely wiped per the classification's media-handling policy; any un-uploaded recording is uploaded first |
| OS uplift and retirement | RHEL 8 → RHEL 9 before May 2029; Windows Server 2022 uplift before October 2031; the superseded OS build is retired under change control (R8, DEC-19) |
| Recording disposal | Recordings are purged at end of the retention period set by the records authority (D13), with a disposal register and legal-hold handling; no purge until the period is set (DEC-12) |
| Break-glass disposal | On rotation or decommissioning, offline envelopes are destroyed under dual control and the tier register updated |
| Data sanitisation | Decommissioned Vault, backup and archive media are sanitised per the classification's media-security controls; object-lock (WORM) archives are disposed of only after the retention date |
| Service decommissioning | If the service itself is retired, credentials are returned to owners under dual control, direct paths are reopened under approved change, and all components are removed from the CMDB and monitoring |

---

*End of Detailed Design. This document is the low-level design (KD4) that implements the approved
impact assessment (RD1); it is approved by the architecture forum at G2 and maintained through the
delivery gates by the CyberArk architect.*
