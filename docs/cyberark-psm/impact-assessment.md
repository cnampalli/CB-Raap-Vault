# Impact Assessment — CyberArk Privileged Session Manager (PSM, PSM for SSH, PTA)

| | |
|---|---|
| **Status** | DRAFT v0.26 for stakeholder review. Becomes v1.0 when approved at G0 |
| **Date** | 2026-11-30 |
| **Author** | CyberArk lead (name to be added before G0) |
| **Scope** | OFFICIAL, PROTECTED and SECRET production; PROTECTED non-production |
| **Platform** | CyberArk PAM Self-Hosted 14.6 |
| **Change type** | Major (confirmed by the sponsor) |
| **Decision sought** | Approve scope, gates, the accelerated plan and funding for Phases 0–1 (G0 to G2) at G0 ([Executive summary](#executive-summary)) |

**How to read this document.** The main body is written to be read end to end in about 30 minutes.
The detailed reference material sits in the appendices: resource tables, firewall flows, workstream
detail, work packages, templates, the decision trail, the glossary and the version history. Each fact has
one home, and other sections link to it.

| Reader | Read | Approve at |
|---|---|---|
| Steering group, funding approver | Executive summary, [Delivery plan](#delivery-plan), [Costs](#costs) | G0 |
| Change authority, CAB | Executive summary, [Delivery plan](#delivery-plan) | G0, G4, G5, G6 |
| Architecture forum | [Scope](#scope), [Solution design](#solution-design), [Appendix 1](#appendix-1--resource-summary) | G1, G2 |
| Network architect | [Network zones](#network-zones), [Sites, high availability and load balancing](#sites-high-availability-and-load-balancing), [Appendix 2](#appendix-2--network-flows); DEC-21, KD3, Q51, Q52 | G1 |
| Security lead | [Ticketing](#ticketing), [Security controls](#security-controls), [Recording, logging and detection](#recording-logging-and-detection), [Risks](#risks) | G1, G2, G3, G4 |
| Accreditation authority (each classification) | [Solution design](#solution-design) (security sections), [Risks](#risks), [Appendix 2](#appendix-2--network-flows) | G4 |
| Workstream leads | [Workstream commitments](#workstream-commitments) (each lead signs their row), [Appendix 3](#appendix-3--workstream-detail), [Appendix 4](#appendix-4--work-packages-and-raci) | G1 (effort confirmed) |
| Service Operations, test lead | [Delivery plan](#delivery-plan), [Impact](#impact), [Resilience and recovery](#resilience-and-recovery) | G2, G3, G5, G7 |

**Conventions.** **[CA ✓]** marks a CyberArk fact confirmed on 2026-12-07 against CyberArk's current PAM Self-Hosted documentation and the 14.6 release notes (see References); the CyberArk lead re-checks it against the version-pinned 14.6 pages, which could not be opened from the authoring environment. Every open item has one owner (a role) and the gate by which it is needed; calendar
dates are set at G0. **[CA]** marks a fact from the CyberArk documentation, which the CyberArk lead checks
against version 14.6 before G1. *(to be validated)* marks a statement that has not been confirmed yet,
and each one names the check that will confirm it. Identifiers: A assumption, R risk, D dependency, DEC
decision, KD key deliverable, G gate, WP work package, F/NP network flow, HA/DR test case, Q question.
The **sponsor** is the senior responsible owner who commissioned this change and chairs the steering group.

**Signing** this document confirms that the signatory has read the sections for their role, accepts
their team's commitments and effort, and agrees the gate at which they approve next. Approvers named
against a single deliverable (for example the privacy officer for KD18, KD34) sign that deliverable, not this
document.

| Role | Name | Signature and date |
|---|---|---|
| Steering group chair (funding approver) | TBC | |
| Change authority | TBC | |
| Architecture forum chair | TBC | |
| Security lead | TBC | |
| Network architect | TBC | |
| Accreditation authority, OFFICIAL | TBC (Q45) | |
| Accreditation authority, PROTECTED | TBC (Q45) | |
| Accreditation authority, SECRET | TBC (Q45) | |
| CAB chair | TBC | |
| Service Operations manager | TBC | |
| Test lead | TBC | |
| Project manager | TBC | |
| CyberArk lead (author) | TBC | |
| Workstream leads | Sign their row in [Workstream commitments](#workstream-commitments) | |

---

## Executive summary

**What.** This change adds CyberArk Privileged Session Manager to the existing CyberArk platform in
OFFICIAL, PROTECTED and SECRET. Privileged users reach Windows, database and web targets through PSM, and
SSH targets through PSM for SSH (PSMP), in isolated, recorded sessions that each need a valid ServiceNow
ticket. Privileged Threat Analytics (PTA) and Splunk use cases, triaged by the security operations
centre (DSOC), detect misuse and bypass. Every in-scope privileged account, including break-glass
accounts, is vaulted and rotated. Computer Network Defence (CND) analysts get their own pools.
PVWA smart-card login (PKIPN), so far proven only in development, is brought into production. Everything is built and tested in non-production first: production is built
only after the detailed design is approved, every test is complete with a test summary report, and the
authority to operate is issued (DEC-27).

**Why.** Today most privileged access is direct from workstations or jump hosts. Administrators know or
can retrieve privileged passwords, and sessions are neither recorded nor tied to a ticket.

**Decision sought at G0.** The steering group is asked to:
1. approve the scope ([Scope](#scope)) and the gate model ([Governance and gates](#governance-and-gates));
2. approve the **accelerated plan** and its preconditions ([Delivery plan](#delivery-plan));
3. release funding for Phases 0 and 1, to G2 (envelope below), with the rest released by the steering group at G2; and
4. approve indicative BAU funding ([Service operations](#service-operations)), confirmed at G7.

**Recommendation.** The CyberArk lead recommends the accelerated plan (DEC-18). It puts Wave 1, the first
production team, live after about **7.5 months** and reaches operational acceptance after about
**13 months**, against about 18 months for the standard plan, for about 25–40 fewer person-days. It needs the preconditions in
[Delivery plan](#delivery-plan) to be met in the first 4 weeks. The project manager reports them to the
steering group in week 4; if they are not met, the steering group moves the project to the standard plan
at G1.

| At a glance | |
|---|---|
| Users | 540 privileged users (250 PROTECTED, 200 SECRET, 90 OFFICIAL) and 15 CND analysts |
| New servers | 48 production VMs, up to 5 contingency PSM nodes, 6 non-production VMs: 632 vCPU, 1,424 GB RAM, about 12.2 TB disk in total, plus 24–134 TB a year of recording storage (Vault and DR Vault); local block storage only, with no NFS, SMB or S3 for CyberArk components ([Storage](#storage)) ([Appendix 1](#appendix-1--resource-summary)) |
| Network | Ten security zones (Z4 split into consumer and CND), 2 sites per classification, 26 F5 virtual servers, 12 F5 DNS wide IPs, 29 flow groups (F29 only in the F5 DNS fallback) ([Appendix 2](#appendix-2--network-flows)) |
| Effort | About **918–1,475 person-days** (accelerated) or 943–1,515 (standard), plus account onboarding and the custom integration allowance (WP37); CyberArk team 290–495 of these ([Workstream commitments](#workstream-commitments)) |
| Duration | Wave 1 live about 7.5 months; all waves enforced about 12 months; acceptance about 13 months ([Figure 12](#delivery-plan)) |
| Funding requested at G0 | Envelope for Phases 0–1 (G0 to G2) and indicative BAU cost: provided by the project manager before G0 ([Costs](#costs)) |
| Recovery targets | Vault: RTO 1 hour, RPO 15 minutes; session pools: under 5 minutes after a site loss ([Resilience and recovery](#resilience-and-recovery)) |
| Ongoing run cost | About 2.7–4.8 FTE across teams ([Service operations](#service-operations)) |
| Top risks | Firewall volume (R2), capacity at peak (R3), ServiceNow as a hard dependency (R5, R22), rotation breaking hard-coded passwords (R19, R27), accreditation timing (R15), an AD or CyberArk outage blocking privileged access (R30, R13) |

![Figure 1 — Solution overview](images/fig01-solution-overview.svg)

*Figure 1 — Solution overview. Numbers show the order of a session.*

---

## Context

### Current state

The sponsor confirmed this current state on 2026-11-25 (Q35).

| Area | Today |
|---|---|
| CyberArk | Each classification has a Vault (primary site), a DR Vault (secondary site), 4 PVWA nodes (2 per site) and 2 CPM servers (active at the primary site, standby at the secondary). A non-production Vault, PVWA and CPM exist in each classification; this change uses the PROTECTED one. There is no PSM, PSMP or PTA. |
| Login | PVWA smart-card login (PKIPN) is proven only in development (*PVWA Certificate Authentication (PKIPN) Guide*). |
| Access | Most privileged access is direct RDP, SSH, database or web access from jump hosts or from dedicated administration workstations; passwords are known or retrievable. Privileged users already work from dedicated administration workstations: CND from CND workstations, other teams from their own. |
| Sessions and detection | Sessions are not isolated, recorded or tied to tickets. Splunk correlates privileged activity only partly. |
| Break-glass | Break-glass accounts exist but are not consistently vaulted or checked out. |
| Known defects | A GPO puts an internal sub-CA in Trusted Root; the PVWA client-certificate revocation check is disabled. Both are fixed before formal testing starts at G2 ([Debt and concessions](#debt-and-concessions)). |

### Outcomes and measures

The closure report (KD45) reports against these measures.

| Outcome | Measure |
|---|---|
| No standing knowledge of privileged passwords | In-scope accounts are used only through PSM/PSMP and rotated by CPM; end users do not hold *Retrieve*. |
| Every session is authorised | 100% of sessions carry an eligible ServiceNow ticket, or a logged and alerted emergency use. |
| Every session is recorded | Auditors can retrieve any recording for the retention period set by the records authority (D13). |
| Bypass is prevented and detected | Direct administrative access to onboarded targets is blocked, and attempts alert DSOC. |
| Resilient | No pool has a single point of failure; losing a node or a site does not stop new sessions. |
| Supportable | Supported operating systems for the service life (Wave 1 go-live to October 2031); one version per pool; a documented upgrade path. |

---

## Scope

| In scope | Out of scope |
|---|---|
| PSM, PSMP, PTA and Vault administration VMs in OFFICIAL, PROTECTED and SECRET | Changes to the Vault, PVWA or CPM architecture beyond what this change needs (14.6 alignment is a dependency, A1) |
| PVWA smart-card login (PKIPN) in production | The PSM HTML5 Gateway (DEC-06) |
| A non-production PSM, PSMP and PTA environment in PROTECTED, in which everything is tested before production (DEC-27) | New non-production PSM, PSMP and PTA in OFFICIAL and SECRET; the PROTECTED evidence supports their authorities to operate (DEC-27) |
| ServiceNow ticket validation, SIEM integration, monitoring | RDP to PSM without PVWA (DEC-01) |
| Onboarding every in-scope account, platform and break-glass account | Application service accounts and moving application credentials to CyberArk credential providers (R27) |
| Bypass prevention and jump host retirement at enforcement | Application changes to make credentials rotatable (concessions, R12) |
| Removal of standing privilege: no permanent personal members in privileged AD groups (DEC-24) |  |
| Handover to Service Operations (G7) | Workstation changes beyond user guides; access from outside the classification networks; cross-classification access |

**Targets.**

| Target type | Connects through | Client or connector |
|---|---|---|
| Windows servers | PSM (RDP) | PSM-RDP |
| Linux/Unix servers, network devices | PSMP (SSH); PSM-SSH as fallback | Native SSH client |
| Databases | PSM | SQL Server Management Studio (SQL Server), pgAdmin (PostgreSQL); no licence needed |
| Web consoles, virtualisation, out-of-band | PSM | Web connectors (Chromium or Edge with a pinned WebDriver) |

Onboarding covers every account listed through [Appendix 5](#appendix-5--account-inventory-template),
its platform, Safe, roles and CPM policy, and a break-glass account for each platform. Application
local credentials are rotated where a CPM plugin or the application's API allows; otherwise they are
vaulted and recorded, and the owner raises a concession.

### Assumptions

| # | Assumption | Status |
|---|---|---|
| A1 | The Vault, DR Vault, PVWA and CPM are healthy and on 14.6: non-production before G2, production before G4. | Open: load to be measured (Q36). CyberArk lead, G1 |
| A2 | PSM, PSMP and PTA are within the CyberArk entitlement or will be bought. | Open (Q14). Steering group, G0 |
| A4 | 540 users with 2–4 sessions each at peak. | Confirmed |
| A5, A6 | PSM servers are domain-joined in a dedicated OU; PSMP uses AD Bridge and PVWA MFA caching. | Confirmed |
| A7 | Each classification's PVWA can reach its ServiceNow instance. | Confirmed; CMDB quality open (Q50) |
| A9 | Each classification has a primary and a secondary site. | Confirmed |
| A10 | SECRET receives software only through the cross-domain solution (CDS). | Confirmed; transfer lead time to be confirmed by DevSecOps, G1 |
| A11 | Recording retention is not yet set; recordings are kept without purge until it is. | Open (D13). Records management, before Wave 1 |
| A13 | CND users reach the CND pools only from CND networks; the CND monitoring group reaches only CND nodes. | Open. CND lead, G1 |
| A14 | There are 6–10 consuming teams (used for effort). | Open (Q27). Project manager, G1 |
| A15 | The 14.6 ServiceNow integration checks ticket fields only, not the target CI. | *Assumed*; tested in non-production in Phase 1. CyberArk lead, G2 |
| A16 | The existing non-production Vault, PVWA and CPM are in PROTECTED and on 14.6. | *Assumed*. CyberArk lead, G1 |
| A17 | Normal Changes in state *Implement* inside their window are eligible tickets, as well as the types in Q41. | *Assumed*. ITSM process owner, G2 |
| A18 | Every privileged user works from a dedicated administration workstation (CND from CND workstations; other teams from their own), and only those workstation networks can reach PVWA and the PSM/PSMP entry points. | Confirmed by the sponsor; Network confirms the source ranges in the flow matrix (F1–F3) before G1 |
| A19 | The PROTECTED non-production Vault has a DR peer, or one is provided, so that Vault failover is tested before the authority to operate. | Open (Q57). CyberArk lead, G1 |
| A20 | The existing Vault, DR Vault and backup server storage is block storage that can grow by the recording volume (Table R7), and the backup server's local disk can hold a full Vault copy. | Open (Q59). DCE manager, G1 |
| A21 | Non-production PKIPN testing uses testers' real cards: the non-production PVWA trusts the same issuing CAs, and each tester's UPN maps to a dedicated non-production directory account with test Safes only. | Agreed by the sponsor (2026-12-07); Identity lead provides the accounts before G2 |
| A22 | The existing F5 virtual servers for PVWA pass TLS through without decrypting it (no client-SSL profile), so client certificates reach IIS. | Confirmed as existing by the sponsor; Network confirms the profile before G2, and it is tested in non-production |

### Dependencies

| # | Dependency | Owner | Needed by |
|---|---|---|---|
| D1 | VMs to specification from Data Centre Engineering (DCE) ([Appendix 1](#appendix-1--resource-summary)) | DCE | Non-production in Phase 1; production infrastructure during Phases 2–3, ready at G4 |
| D2 | Windows Server 2022 standard operating environment (SOE); RHEL 8 SOE confirmed for PSMP and PTA | Windows and Linux Platform | Readiness at G1 |
| D3, D4 | IP addresses, DNS, F5 virtual servers; firewall flows ([Appendix 2](#appendix-2--network-flows)) | Network | Phase 1; target flows before each G5; blocks at each G6 |
| D5, D6 | AD objects and RD Licensing; certificates | Identity; PKI | Non-production before G2; production before G4 |
| D7 | Licences ([Appendix 1](#appendix-1--resource-summary), Table R6) | Procurement | Non-production before the Phase 1 build; production before G4 |
| D8 | ServiceNow integration and validation logic | ServiceNow team | Non-production in Phase 1; production before the PVT |
| D9, D10 | SIEM routes, DSOC use cases; monitoring | SIEM, DSOC; Monitoring and Control | Non-production before G3; production core before Wave 1; full before the first G6 |
| D11 | Ansible environment (offline in SECRET), EDR and AppLocker policy | DevSecOps | Before G4 |
| D12 | Account inventories, test users and account owners | Consuming teams, CND | Week 4 of Phase 0; owners before each G5 |
| D13 | Recording retention period | Records management | Before Wave 1 |
| D14 | Risk assessment, privacy assessment, authority to operate | Security | G4 in each classification |
| D15 | Configuration backup | Backup | Non-production before G3; production before the PVT |
| D16 | Proxy access from PVWA to the user-certificate CRL/OCSP addresses | Network | Before KD8, KD28 |

---

## Solution design

This section is the basis of the high-level design (KD1), which the architecture forum endorses at G1.
The low-level designs (KD4) follow at G2.

### Components

Each production classification has the same components.

| Component | Per classification | Sites | Purpose |
|---|---|---|---|
| Consumer PSM pool | 4 Windows Server 2022 nodes (+3 PROTECTED, +2 SECRET contingency) | 2 + 2 | Sessions to Windows, database and web targets |
| Consumer PSMP pool | 4 RHEL 8 nodes | 2 + 2 | SSH sessions to Linux/Unix and network devices |
| CND PSM and PSMP pools | 2 + 2 nodes | 1 + 1 each | Administration of CND-owned security and investigation tools by CND staff only, so that no one outside CND can alter investigation records (FR9) |
| PTA | 1 active + 1 passive DR (DEC-05) | 1 + 1 | Threat analytics and bypass detection |
| Vault administration VM | 2 (DEC-07) | 1 + 1 | The only place from which the Vault and DR Vault are administered |
| F5 load balancing | 4 virtual servers per site; 4 wide IPs | Both | Site selection and local load balancing (DEC-21) |
| Existing, reused | Vault, DR Vault, 4 PVWA, 2 CPM, ServiceNow, Cribl, Splunk, AD, PKI | Both | Integrated, not rebuilt |

Sizes and totals are in [Appendix 1](#appendix-1--resource-summary). Each classification is
self-contained: no network flow crosses between classifications, and software reaches SECRET only
through the CDS (Figure 2).

![Figure 2 — Classification boundaries](images/fig02-classification-boundaries.svg)

*Figure 2 — Classification boundaries.*

### Network zones

Every component sits in one of ten security zones (Z1–Z9, with Z4 split into Z4a and Z4b). A firewall separates every zone from every other,
and the default rule is deny; only the flows in [Appendix 2](#appendix-2--network-flows) are allowed.
The zone model is *proposed*: Network maps it to the existing zones, VLANs and firewalls before G1
(Q51).

| Zone | Contains | Trust | Accepts connections from |
|---|---|---|---|
| Z1 User | Dedicated administration workstations of the consuming teams (privileged operating environment); auditor workstations | Low to medium | — (users start connections) |
| Z2 CND | Dedicated CND workstations | Low to medium | — |
| Z3 PAM access | F5 virtual servers; PVWA (existing) | Medium | Z1, Z2; ticket checks from Z4; PTA and admin VMs; monitoring |
| Z4a Session, consumer | Consumer PSM and PSMP | Highest (governed as Tier 0, DEC-26) | F5 only; live monitoring (named group); monitoring, Ansible |
| Z4b Session, CND | CND PSM and PSMP | High | F5 CND virtual servers; CND monitoring group (live monitoring); administration from Z4a; monitoring, Ansible |
| Z5 PAM core | Vault, DR Vault (existing) | Highest | TCP 1858 from Z3, Z4, Z6, Z9; TCP 9022 from Z9 |
| Z6 PAM management | CPM (existing), PTA | High | Vault audit syslog; DC events; administration through PSM |
| Z7 Targets | Windows, Linux/Unix, network, SQL Server, PostgreSQL, web consoles, OOB | Varies | Z4 sessions and Z6 CPM only, after enforcement |
| Z8 Enterprise services | AD, DNS, NTP, PKI, F5 DNS, ServiceNow, Cribl, Splunk, monitoring, patching, EDR, backup, Ansible | High | As each service needs |
| Z9 PAM administration | Vault administration VMs | Highest | Administration through PSM; monitoring, Ansible |

![Figure 3 — Network zones and component placement](images/fig03-network-zones.svg)

*Figure 3 — Network zones and component placement (one production classification). Fn refers to the flow
matrix in [Appendix 2](#appendix-2--network-flows). Monitoring, drain, Ansible, administration and live
monitoring flows are listed there but not drawn.*

### Sites, high availability and load balancing

The existing Vault and CPM are active at the primary site and on standby at the secondary site; the
existing PVWA nodes, and the new session pools, are active at both sites. Session nodes at both sites connect to the active Vault, which is at the primary site in normal
operation, and move to the DR Vault after a Vault failover.

![Figure 4 — Primary and secondary sites](images/fig04-sites.svg)

*Figure 4 — Primary and secondary sites (one production classification).*

| Design point | Design |
|---|---|
| Site selection | An F5 DNS wide IP for each service (`psm`, `psmp`, `psm-cnd`, `psmp-cnd`) answers with both sites in proportion to their healthy nodes: active-active, 30-second TTL, no DNS persistence. Listeners at both sites. Follows CyberArk's DNS load-balancing and pass-through recommendation [CA] (DEC-21). |
| Local load balancing | An F5 Local Traffic Manager (LTM) pair at each site, with one virtual server per service that balances only local nodes, in TCP pass-through mode (no TLS or SSH termination). |
| Client address | Source NAT (SNAT) makes return traffic pass back through the F5, so no node needs a route to the user zones and firewalls stay the zone boundary. The F5 logs each connection's original client address to Splunk, where it is joined to the session logs. |
| Persistence and timeouts | LTM source-address persistence, and a TCP idle timeout, of at least 3,900 s (longer than the 60-minute idle disconnect). |
| Health and drain | TCP monitors every 10 s; monitoring disables a failed node through the F5 management API (iControl REST), with a role limited to the PAM partition (R9). |
| Failure | A node failure ends the sessions on that node, and users reconnect to the site's other nodes. A site failure drops that site from DNS answers, and the remaining site holds half of each pool's nodes (NFR1). |
| Fallback | If F5 DNS is not available (Q52), a static DNS name points at the primary site, whose pool includes secondary nodes; site failover is a manual DNS change (R29). |
| Consistency | Every node in a pool runs the same version [CA]; all PSMP nodes share one SSH host key; PSM certificates carry the wide-IP name. |

**Component resilience.** Each component uses the resilience model that CyberArk supports for it and
that industry practice expects for a Tier 0 platform.

| Component | Model | Per classification | Reason |
|---|---|---|---|
| Vault and DR Vault (existing) | Active / passive | 1 + 1 | CyberArk's disaster-recovery replication [CA] |
| PVWA (existing) | Active-active behind F5 at both sites | 2 per site | CyberArk supports several PVWAs on one Vault behind a load balancer with sticky sessions, all on the same version, and its reference designs deploy PVWAs in pairs or larger pools [CA ✓]. One node per site is not enough. Smart-card login, PSM *Connect*, PSMP ticket validation and PSMP MFA caching all go through PVWA, so each site needs N+1 for patching and node failure. Capacity is confirmed by Q36 |
| CPM (existing) | Active / standby | 1 + 1 | One active CPM manages a given set of Safes [CA] |
| PSM and PSMP | Active-active behind F5 at both sites | 4 + 2 each, half at each site | As designed above |
| Vault administration VMs | Two independent hosts, both usable at any time | 1 per site | They hold no state, so they are not clustered and nothing fails over; if one is lost, administrators use the other (DEC-07) |
| PTA | Active / passive | 1 active at the primary site + 1 passive DR at the secondary site | PTA supports only one secondary (DR) server and only a manual failover; there is no active-active option. The secondary is kept in sync by database replication and file synchronisation; at failover a promote script makes it primary [CA ✓] (DEC-05) |

### Sessions and access

| Method | Ticket checked | In scope |
|---|---|---|
| PVWA *Connect*, then the native RDP client (Figure 5) | At PVWA | Yes (default) |
| Native SSH through PSMP (Figure 6) | PSMP prompts; PVWA validates [CA] | Yes |
| Break-glass *Retrieve* (Figure 9) | In the request | Break-glass accounts only |
| RDP straight to PSM; HTML5 Gateway | — | No |

![Figure 5 — RDP, database and web session](images/fig05-rdp-session.svg)

*Figure 5 — RDP, database and web session.*

![Figure 6 — SSH session through PSMP](images/fig06-ssh-session.svg)

*Figure 6 — SSH session through PSMP. PSMP ticket IDs cannot contain `( ) = ,` [CA]. If the PSMP ticket
path fails its non-production test, the architecture forum chooses a fallback at G2
([Appendix 6](#appendix-6--options-considered)).*

### Smart-card login (PKIPN)

**What it means.** Every privileged user already holds a smart card, and it already works for logon in
pre-production and production. PVWA smart-card login (the PKIPN authentication method) reuses that card
to log in to PVWA: no CyberArk password exists or is typed. The card does not grant access on its own.
A user reaches a classification's CyberArk only if that classification's directory holds an account with
the same user principal name (UPN) as the certificate, and that account's groups give CyberArk access.
The same card therefore works in every classification where the user is provisioned, and nowhere else.

![Figure 7 — Smart-card login to PVWA (PKIPN)](images/fig07-pkipn-login.svg)

*Figure 7 — Smart-card login to PVWA (PKIPN), in one classification. The steps are the same in each
classification, against that classification's PVWA, revocation service and directory.*

| Requirement | Design |
|---|---|
| Certificate | The card certificate carries the user's UPN in the subject alternative name (*Principal Name*), and the smart-card logon and client authentication uses [CA]. |
| Trust | Each PVWA node trusts only the CAs that issue smart-card certificates (root in *Trusted Root*, issuing CA in *Intermediate*), and no other CA for client login (KD8). PVWA's `ValidatePKICertificate` option is set to Yes, which adds checks that the certificate is not self-signed and does not use SHA-1 or MD5, and that it was issued by the configured issuer [CA ✓]. |
| Revocation | Each PVWA node checks every login against OCSP, falling back to the CRL, through the proxy (F8, D16); in SECRET, against the internal CRL distribution point. Each classification uses its own reachable revocation service; no flow crosses classifications. |
| Load balancer | The existing F5 virtual servers for PVWA pass the TLS connection through without decrypting it, so the client certificate reaches IIS (A22). CyberArk requires sticky sessions and a load balancer that does not change page content or the application path, with a simple health-check page [CA ✓]; source-address persistence provides the stickiness. |
| Directory | The UPN is unique in each classification's directory and matches the certificate exactly. The Vault finds the LDAP user by UPN (*PVWA Certificate Authentication (PKIPN) Guide*). |
| PVWA configuration | The `pkipn` authentication method is enabled; the LDAP profile's `UserLogonName` is changed from `sAMAccountName` to `userPrincipalName`, with a matching directory mapping [CA ✓]. IIS requires client certificates on the PVWA application. With TLS 1.3, the IIS binding must negotiate client certificates (post-handshake authentication) [CA ✓]. |
| Revocation check owner | CyberArk's documentation does not describe a PVWA-level CRL or OCSP check; revocation is checked by IIS and Windows certificate chain validation on each PVWA node. The non-production test proves it by refusing a revoked certificate (KD8). |
| Mapping strength | UPN mapping now; strong certificate mapping is tracked as a concession ([Debt and concessions](#debt-and-concessions)). |
| Outside PKIPN | PSMP users cannot use the card in an SSH client; they use PVWA MFA caching, a short-lived SSH key issued after smart-card login (A6). Internal emergency users log in without the card (DEC-23). |

**Revocation is fail-closed.** If a PVWA node can reach neither the OCSP responder nor a CRL that is
still valid in its cache, every smart-card login on that node fails. The design therefore uses OCSP with
CRL fallback, confirms each CA's CRL publication interval and cache lifetime (Q60), monitors CRL
freshness and OCSP reachability so that an alert is raised well before a cached CRL expires, and keeps
the internal emergency users (DEC-23) for a revocation outage (R37).

**Multi-factor authentication.** A smart-card login is two factors: the card, whose private key is
generated on the card and cannot be exported (something the user has), and the PIN, which the card
requires before it uses the key (something the user knows). The card checks the PIN; PVWA never sees it.
PVWA sees proof that the private key was used during the TLS handshake. It counts as phishing-resistant
multi-factor authentication (DEC-29) only when three conditions hold, which the Identity and PKI leads
confirm (Q60) and the non-production tests prove (KD8):
- certificates are issued only to hardware cards, under a certificate template or issuance policy that
  forbids software keys;
- the card requires the PIN to use the key, and locks after a small number of wrong PINs;
- PVWA trusts only the smart-card issuing CAs, so a certificate held in software is refused.

**In non-production.** Testers use their real cards. The non-production PVWA trusts the same issuing
CAs, and each tester's UPN maps to a dedicated non-production directory account with access to test
Safes only (A21). This proves the real certificate chain, the revocation path and the PIN behaviour
before the authority to operate.

### Ticketing

![Figure 8 — Ticket decision](images/fig08-ticket-decision.svg)

*Figure 8 — Ticket decision.*

| Item | Design |
|---|---|
| Integration | CyberArk's ServiceNow integration on PVWA in each classification (DEC-02). PSMP checks through PVWA, so PSMP needs only 443 to PVWA. |
| Eligible tickets | Incidents, Problem tasks, Service Requests and Standard Change tasks (Q41); Normal Changes in *Implement* inside their window (A17). The ITSM process owner fixes eligible states and the requester field in Attachment D, the ServiceNow integration specification, before G2. |
| Validation logic | In ServiceNow (DEC-08): a computed flag is true only for an eligible type and state, inside the Change window, assigned to a person, with a CI set. A job refreshes it every 5 minutes. |
| Requester | The PVWA user must be the ticket's *Assigned to* user (supported since 10.6 [CA]). |
| Target CI | Not in the baseline (A15); can be added at G2 if the integration supports it and CMDB data is verified (Q50). |
| Failure | Unreachable, slow (over 10 s), error or invalid: denied. |
| Emergency path | Named emergency group (at most 10 per classification, approved by Security); reason plus dual-control approval in PVWA, so it works when ServiceNow is down; 4-hour limit; immediate DSOC alert; retrospective ticket and Security review next business day. Native 14.6 support is tested in Phase 1 (Q40); Security approves at G1 and confirms at G2 (DEC-14). This row is the single statement of the emergency path. |

### Security controls

| Control | Design |
|---|---|
| Authentication | PVWA by smart card (PKIPN); PSMP through AD and PVWA MFA caching (PVWA issues a short-lived SSH key after smart-card login). |
| Roles | Safes per team and classification. Roles: End user (*Use*, *List*; no *Retrieve*), Approver, Safe Manager, Auditor, CyberArk Administrator, CND. The Safe and RBAC model is endorsed at G2 (DEC-15). |
| Credentials | CPM rotates at onboarding, after dependency checks (WP29), then on each platform's schedule; one-time passwords for break-glass. |
| Platforms | *Connect through PSM*, ticket required, recording on. Exclusive access and dual control for break-glass and high-risk accounts. |
| Hardening | CyberArk hardening, SOE baseline, AppLocker. Only PSMConnect, PSMAdminConnect and administrators through PSM may log on to PSM/PSMP. |
| Bypass prevention | At each wave's enforcement: firewall blocks, Windows GPOs, Linux `sshd` restrictions, jump host retirement; removal of standing membership of privileged AD groups (DEC-24); PTA and Splunk detect attempts. |
| Tier 0 session hosts | Domain controllers, the Vault, PKI, hypervisors and backup are administered through the consumer PSM/PSMP pools, so every consumer node is governed as a Tier 0 asset (DEC-26): its own OU and GPOs, administered only by Tier 0 administrators through the Vault administration path; no lower-tier management agents or accounts with logon rights; patched within the Tier 0 timeframe; EDR in block mode; every interactive logon alerted to DSOC; hardening re-checked monthly. |
| Privileged workstations | Privileged users connect only from dedicated administration workstations (A18). F1–F3 allow only those workstation networks to reach PVWA and the PSM/PSMP entry points. Ordinary user workstations cannot start privileged sessions. |
| Standing privilege | Privileged AD groups (Domain, Enterprise and Schema Admins, built-in Administrators, Account, Server and Backup Operators, and equivalent groups for each platform) hold no permanent personal members. Domain-level administration uses vaulted accounts through PSM, or time-bound group membership (Q56). Membership is attested monthly, and any change alerts DSOC (DEC-24, KD38). |
| Segregation of duties | Administrators work only through PSM to the Vault administration VMs, cannot delete recordings or audit. Security reviews a monthly sample of administrator sessions, of a size the Security lead sets at G1 (R26). CyberArk administrators are not members of CND Safes; any change to CND Safe membership needs CND dual-control approval and alerts CND and DSOC (insider-threat control for investigation records). |
| Session policy | 12-hour maximum; 60-minute idle disconnect; clipboard off except approved platforms; no drive, printer or USB redirection; file transfer only by each platform's logged method; NLA and TLS to targets; up to 4 sessions per user; video for PSM, keystrokes for SSH. Security approves at G1 (DEC-14). |

![Figure 9 — Break-glass check-out and check-in](images/fig09-break-glass.svg)

*Figure 9 — Break-glass check-out and check-in.*

### Break-glass tiering and platform outages

Two loops could lock the organisation out when it most needs privileged access. The first: the
break-glass credentials needed to recover CyberArk would be stored inside CyberArk. The second: when Active
Directory (AD) is down, LDAP users, and so every PKIPN smart-card user, cannot log in to CyberArk, while
the credentials needed to fix AD would be inside CyberArk. The tiering model breaks both loops. Each
break-glass credential goes into one of three tiers, and each tier has a home and a recovery path that
do not depend on the system that has failed (DEC-22, KD13, KD33).

![Figure 10 — Break-glass tiers and outage paths](images/fig10-break-glass-tiers.svg)

*Figure 10 — Break-glass tiers and what each tier does in each outage.*

| Tier | Rule for membership | Where it is held | Rotation |
|---|---|---|---|
| **Tier 0** | Any credential needed to recover identity, the PAM platform or the infrastructure under them: domain controller DSRM passwords; the emergency domain administrator; the Vault Master user and recovery key; hypervisor and out-of-band consoles for the domain controllers and Vault; network, firewall and F5 consoles for the PAM zones; backup system administrator; HSM cards, if Q53 confirms an HSM. Fixed by this rule, not by business judgement. | **Offline only.** Sealed, tamper-evident envelopes with split knowledge (two halves, two custodians), in a physical safe at each site, in each classification (Q55). | On use, and at least every 12 months; resealed each time. |
| **Tier 1** | Privileged credentials for systems whose maximum tolerable downtime, from the business impact analysis, is shorter than CyberArk's recovery time, and which may need administration in that window. Approved by the service owners and Security, reviewed yearly (Q54). Proposed cap: 50 accounts per classification; more needs Security lead approval. | **In CyberArk**, with **offline escrow**: sealed envelopes, or an encrypted export refreshed by every rotation. | On use (CPM rotates at check-in), then escrow refreshed. |
| **Tier 2** | All other privileged and break-glass accounts. | **In CyberArk only.** | CPM on each platform's schedule. |

**CyberArk internal emergency users (DEC-23).** Two or three users per classification are defined inside
the Vault, not in LDAP. They have strong authentication, are held under dual control, and alert DSOC on
every logon. They can still log in to PVWA or the PrivateArk Client when AD is down, and retrieve Tier 1
and Tier 2 credentials with *Retrieve*, because PSM and PSMP depend on AD.

**What each outage does, and the path that applies:**

| Outage | Effect | Path |
|---|---|---|
| ServiceNow | No ticket validation | Emergency path ([Ticketing](#ticketing)) |
| PSM or PSMP pools | No sessions | Break-glass check-out with *Retrieve* (Figure 9), under the outage runbook (R23) |
| Active Directory (including AD-integrated DNS) | LDAP and PKIPN users cannot log in; PSM logon (domain PSMConnect) and PSMP (AD Bridge) fail; CPM cannot rotate domain accounts. The Vault keeps running, and no password changes. | Tier 0 envelopes recover AD (DSRM, consoles, emergency domain admin). Internal emergency users retrieve Tier 1 credentials. Runbooks use IP addresses. (R30) |
| Primary Vault | — | Failover to the DR Vault (existing procedure) |
| Vault and DR Vault | No credential can be retrieved | Tier 0 envelopes rebuild the Vault; Tier 1 escrow keeps critical services running (R13) |

A CyberArk outage changes no password, so running services and sessions continue. The risk is only to
new retrievals, which Tier 1 covers.

**Custody and assurance.**
- Named custodians: at least two per site in each classification, cleared to that classification.
- Nobody opens an envelope alone. Every opening is logged and needs an incident ticket (raised
  retrospectively if ServiceNow is down).
- Logons by Tier 0 and Tier 1 accounts raise a DSOC alert. The SIEM works when CyberArk is down.
- After any use, the custodian rotates the credential, reseals it and updates the register.
- The six-monthly test (KD13, KD33) exercises "AD down" and "CyberArk down" in non-production:
  - open Tier 0 envelopes and recover the non-production Vault;
  - log in as an internal emergency user with AD unreachable;
  - release a Tier 1 credential from escrow.
- One register per classification lists each account's tier, purpose, location, custodians, last
  rotation and last test.

**Control responsibility and ISM mapping.** The control numbers below are to be validated against the
current ISM release by the Security lead before G1. The full statement of applicability forms part of
KD5.

| Control | ISM (to be validated) | Responsibility |
|---|---|---|
| Emergency access method documented and tested | ISM-1610 | This system (KD13, KD33) |
| Break-glass only when normal authentication cannot be used, for authorised activities | ISM-1611, ISM-1612 | This system |
| Use logged and alerted | ISM-1613; privileged event logging (ISM-1509, ISM-1650) | Shared: the SIEM platform collects, this system defines the use cases |
| Credentials changed by the custodian after use, and tested | ISM-1614, ISM-1615 | This system |
| Minimal, validated privileged access | ISM-1507, ISM-1508, ISM-1647, ISM-1648 | This system |
| Safes, media handling, custodian clearances | Physical, media and personnel security | Inherited: site physical security and the personnel security process |
| AD recovery (DSRM, emergency domain admin) | Break-glass; business continuity | Shared with the identity platform's system security plan |
| Recovery not dependent on the failed system | Business continuity and backup | This system and the platforms it depends on |

### Recording, logging and detection

| Item | Design |
|---|---|
| Recordings | Uploaded to recording Safes and replicated to the DR Vault. Retention is set by the records authority (D13); until then, no purge. Only the Auditor role retrieves recordings, and every retrieval is audited; requests are met within 5 business days. Purge at end of retention, a disposal register, and legal hold. Held at the classification and caveats of the session. If storage runs short, recordings go to an archive that Records management and Security name (Q44). A privacy impact assessment and workforce notice come before Wave 1 (KD18, KD34). |
| Logging | Vault audit (syslog via XSL), PSM/PSMP, PVWA, CPM, PTA, F5, ServiceNow validation and operating system logs go through Cribl to Splunk over TLS. DSOC triages the use cases. |
| Use cases (minimum) | Spike in smart-card login failures from revocation checks; Emergency path used; break-glass check-out; *Retrieve* outside break-glass; direct logon to an onboarded target from a non-PSM source; PTA high-risk alert; repeated failed authentication; CPM failure; recording upload failure; PSM/PSMP or PTA down; out-of-hours session; dormant account use; Safe permission change; change to a privileged AD group; privileged logon by a personal account; Vault administration session. Tested in non-production before G3; core set live before Wave 1; full set before the first enforcement. |
| PTA | Vault audit (including session activity) and domain controller events (source decided at G1, Q37). Alert-only at first; each automatic response needs Security approval after 4 weeks of tuning. While PTA is down, the Splunk use cases continue (R25). |
| Monitoring | Service health, sessions per node (alert at 42), disk, certificates (60 days before expiry), F5 drain, Vault replication lag (alert above 15 minutes), CRL freshness and OCSP reachability from each PVWA node (alert well before a cached CRL expires), and daily backup success. |

### Capacity

| Item | Basis |
|---|---|
| Ceiling | No more than 60 concurrent sessions per PSM [CA]; design limit 42 (70%). PSMP is sized to 60 until the Phase 2 test measures it *(to be validated)*. |
| Demand | 30–40% of users active at peak, with 2–4 sessions each; 60% PSM and 40% PSMP. Peak PSM demand: PROTECTED 90–240, SECRET 72–192, OFFICIAL 32–86 sessions. |
| PSM nodes | Serving the top of the range with one node out of service needs 7 in PROTECTED, 6 in SECRET and 4 in OFFICIAL. Each classification starts with 4; the others are contingency (DEC-09). |
| Site loss | The surviving site has 2 consumer PSM nodes in each classification: 84 sessions at the design limit, 120 at the ceiling. In PROTECTED and SECRET this is below the top of the peak range, so during a site outage new sessions beyond capacity are refused and the outage runbook sets priorities (R23). Built contingency nodes raise this. |
| Scale-out trigger | Any node above 42 sessions on 3 business days in a month: the CyberArk lead raises a change to build contingency nodes (KD31). |
| PVWA and CPM | Current load is measured in Phase 0 (Q36); the architecture forum decides at G1 whether to add nodes (R20). |
| Recordings | 1,000–2,000 sessions a day; 12–67 TB a year for each copy (Vault and DR Vault) at one-year retention; replication averages 3–17 Mbit/s. Wave 1 usage replaces these estimates. |

### Storage

Every CyberArk component in this change uses local block storage. No component needs network file
storage (NFS, SMB/CIFS) or object storage (S3), and the Vault does not support them for its data [CA]
(DEC-28). The storage type, tier and size of each component are in Table R7
([Appendix 1](#appendix-1--resource-summary)).

| Design point | Design |
|---|---|
| Principle | Block storage only: a VM disk on a datastore, or a SAN LUN, formatted NTFS (Windows) or XFS/ext4 (RHEL). No CyberArk server mounts an NFS export, an SMB share or an object store at runtime. |
| Vault data | Credentials, audit, metadata and session recordings are held in Safes on the Vault's own block volumes [CA]. The recording growth (12–67 TB a year for each copy) is growth of the Vault's and DR Vault's block storage, on a performance tier, with separate volumes for the operating system, the Vault software and the Safe data [CA]. |
| Vault protection at the storage layer | The Vault encrypts its data [CA], replicates to the DR Vault, and is backed up with CyberArk's replication utility. Storage-array replication, array snapshots and VM snapshots of a running Vault are not used as backup or disaster recovery, because they can capture an inconsistent Vault [CA]. |
| Temporary recordings | PSM and PSMP write each recording to a local folder and upload it to the Vault when the session ends [CA]. The folder is on a local SSD-tier volume (PSM) or local disk (PSMP), never a network share, so a file-server outage cannot stop recording. |
| User profiles on PSM | Local, temporary profiles cleaned up at logoff. No roaming profiles and no folder redirection to file servers, which would break the hardening and the profile clean-up [CA]. |
| Storage outside CyberArk | Network or object storage appears only outside the CyberArk components: the enterprise backup target behind the Vault backup server; the recording archive (Q44), for which on-premises S3-compatible object storage with object lock (WORM) is recommended; and software staging for Ansible at build time. Each sits in its own classification and is accredited with it. |
| Confirmation | DCE confirms the storage platform and growth headroom of the existing Vault, DR Vault and backup server before G1 (A20, Q59). |

### Resilience and recovery

The targets below are set at levels typical for a privileged access platform treated as critical (Tier 0)
infrastructure. Service Operations confirms them at G1 against the business impact analysis, which also sets the
Tier 1 list (Q54).
Vault failover is measured in non-production before G4; site failover, production Vault failover and
backup recovery are measured in the PVT before Wave 1, and all are measured again every year. If a test misses a target, the design is
fixed, or the steering group approves a revised target.

| Component | Failure | Recovery | RTO (target) | RPO (target) |
|---|---|---|---|---|
| Session pool node | Node lost | The other nodes take new sessions; the failed node is rebuilt from automation | New sessions: under 1 minute (31-second health monitor). Rebuild: 1 business day | Credentials: none lost (held in the Vault). Sessions on the node end; its local recordings upload when the node returns *(to be validated, HA-04)* |
| Session pools, one site | Site lost | F5 DNS answers with the other site only | New sessions: under 5 minutes (detection plus 30-second TTL), at half capacity | As for a node |
| PVWA | Node or site lost | The other nodes and site continue | Under 5 minutes | None (state is held in the Vault) |
| Vault | Primary Vault lost | Failover to the DR Vault; every component holds both addresses and reconnects (DR-02) | 1 hour | 15 minutes for credentials and audit; 1 hour for recordings. Replication lag is monitored, and alerts above these values |
| Vault and DR Vault | Both lost or corrupted | Rebuild from the Vault backup, using Tier 0 envelopes. Tier 1 escrow keeps critical services running meanwhile | 24 hours | 24 hours (daily Vault backup) |
| CPM | Active CPM lost | Activate the standby CPM | 4 hours (sessions unaffected; only rotations wait) | None (state is held in the Vault) |
| PTA | Active PTA or primary site lost | Manual failover by runbook: power off the primary, run the promote script on the DR PTA, re-enter the Vault administrator credentials so that the PTA application user resynchronises, then point the Vault's syslog (`SyslogServerIP` in `dbparm.ini`) at the new primary and restart the Vault [CA ✓]. The Vault restart is a short, approved outage. Splunk use cases continue meanwhile (R25); the failed node is rebuilt from automation | 4 hours (including the approved Vault restart). Rebuild: 2 business days | Near zero for analytics data, which is replicated continuously [CA ✓]; configuration backed up daily |
| Vault administration VM | VM or site lost | The other site's VM continues | Immediate. Rebuild: 1 business day | 24 hours (daily configuration backup) |
| ServiceNow | Unavailable | Emergency path | Immediate, through the emergency path. ServiceNow itself: its own targets (Q42) | — |
| Recording upload | Upload fails | Kept on the PSM disk, retried, and alerted | — | None while the 150 GB local disk lasts: about a day at full load |

**Recovery practice.**
- **Backups.** The Vault is backed up daily to a dedicated backup server using CyberArk's replication
  utility, in addition to the DR Vault, which protects against corruption replicated to the DR copy
  *(to be validated against the existing Vault backup)*. Every backup is monitored.
- **Restore test.** In the PVT and then every quarter, a backup is restored to an isolated recovery host in
  the same classification (Q57), never to non-production, which holds test data only. The elapsed time
  is recorded (DR-03).
- **Vault failover.** Failover to the DR Vault is tested in non-production before G4, in production in the
  PVT, and every year after, in an approved window, and the RTO and
  RPO achieved are recorded against the targets (DR-02).
- **Other tests.** Site failover is tested in the PVT and every year after (HA-03). Break-glass, "AD down" and "CyberArk down"
  are tested every six months (KD13, KD33).

### Industry practices applied

The design follows practices that are established and proven across industry and government, rather than
bespoke approaches.

| Practice | Recognised source | Where it is applied |
|---|---|---|
| The PAM platform is treated as Tier 0, and administration is tiered; hosts that run Tier 0 sessions are Tier 0 | Microsoft Enterprise Access Model | Zones Z5 and Z9; Vault administration VMs; Tier 0 break-glass |
| Standalone, hardened Vault, not domain-joined, administered only from a dedicated host | CyberArk Vault security standard [CA] | Z5, Z9, DEC-07 |
| Isolated, recorded privileged sessions; credentials never shown; access tied to a ticket | CyberArk Blueprint for Identity Security [CA]; Essential Eight, "Restrict administrative privileges" | PSM, PSMP, ticketing |
| Emergency access that avoids normal dependencies, with split custody, monitoring and testing | Microsoft emergency access account guidance; ISM break-glass controls | Break-glass tiering (DEC-22, DEC-23) |
| DNS-based global load balancing with pass-through | CyberArk load-balancing guidance [CA] | DEC-21 |
| Default-deny segmentation into security zones | ISM network design and segmentation guidelines | Network zones, Appendix 2 |
| Separate privileged operating environment | Essential Eight, "Restrict administrative privileges"; ISM privileged access controls | Existing dedicated administration workstations (A18), restricted at F1–F3 |
| Just-in-time administration; no standing privilege | Essential Eight, "Restrict administrative privileges" (Maturity Level 3); zero standing privilege | DEC-24, KD38 |
| Numeric recovery targets from a business impact analysis, tested regularly | NIST SP 800-34; ISO 22301 | Resilience and recovery |
| Changes proven in non-production before production | ITIL change enablement and release management | Non-production first (DEC-27): design approval, complete testing with a test summary report, and the authority to operate all precede production (G2–G4) |
| Authority to operate before production use | ISM system authorisation; IRAP assessment | G4 before any production installation; PVT as an authorisation condition |
| Phase gates with design authority, accreditation and CAB approval | ITIL; IRAP assessment | Governance and gates |

### Non-production environment

Non-production is where every test before the authority to operate runs (DEC-27). Its PSM nodes are
built to production specification, so per-node capacity is proven there. It proves designs,
integrations and upgrades before production, and stays in service for
upgrades, patches, connector changes and PTA tuning (DEC-17). It holds test data only, has no flow to
the production PAM zones, and runs the same versions and automation as production, upgraded at least 2
weeks earlier.

![Figure 11 — Non-production placement](images/fig11-non-production.svg)

*Figure 11 — Non-production placement (PROTECTED). The flows NP1–NP15 are in
[Appendix 2](#appendix-2--network-flows).*

### Versions and lifecycle

| Item | Decision |
|---|---|
| CyberArk | 14.6 on every node (PSM 14.6.0.28, PSMP 14.6.0.13 [CA]). |
| Windows | Windows Server 2022 for PSM and the Vault administration VMs (DEC-03); 2025 is not supported for PSM [CA]. Extended support ends 14 October 2031. If the 2022 SOE is late, 2019 is used under a concession, with uplift to 2022 before G7 (R8). |
| Linux | PSMP and PTA on the existing RHEL 8 SOE, 8.8 or later (DEC-19). RHEL 8 maintenance ends May 2029 *(to be validated by Linux Platform before G1)*, so a concession records the uplift to RHEL 9 before then. |
| RDS CALs | Per User, same or newer version than the PSM operating system. |

### Decision log

*Agreed* decisions reflect the sponsor's answers and are endorsed at the gate shown; *Proposed* decisions
await the body and gate shown; *Pending* decisions are open with the owner and gate shown. Withdrawn
decisions and the full history are in [Appendix 7](#appendix-7--decision-trail).

| # | Decision | Status |
|---|---|---|
| DEC-01 | PVWA *Connect* launches the native RDP client after the ticket check; direct RDP to PSM is disabled. | Agreed; endorsed at G1 |
| DEC-02 | ServiceNow in each classification; PSMP users enter the ticket at PSMP and PVWA validates it. | Agreed; endorsed at G1 |
| DEC-03 | PSM on Windows Server 2022, built new. | Agreed; endorsed at G1 |
| DEC-04 | OFFICIAL in scope like the others; CND pools in all three. | Agreed; endorsed at G1 |
| DEC-05 | PTA mandatory: one active PTA at the primary site and a passive DR PTA at the secondary site in each classification. | Revised by the sponsor (2026-12-07); endorsed at G1 |
| DEC-06 | HTML5 Gateway not included. | Agreed; endorsed at G1 |
| DEC-07 | Two Vault administration VMs per classification, one per site. | Agreed; endorsed at G1 |
| DEC-08 | Ticket validation logic lives in ServiceNow. | Agreed; endorsed at G1 |
| DEC-09 | CyberArk-based sizing: 4 consumer PSM per classification, +3 PROTECTED and +2 SECRET contingency. | Agreed; endorsed at G1 |
| DEC-10 | Check-out and check-in for every break-glass account; native rotation where a CPM plugin or the application's API supports it, otherwise a concession. | Agreed; endorsed at G1 |
| DEC-11 | Ansible for build and configuration wherever a validated role exists. | Agreed; endorsed at G1 |
| DEC-12 | Retention set by the records authority; no purge until then. | Agreed; retention value pending (D13) |
| DEC-14 | Session policy and emergency path. | Pending; Security lead, G1 (emergency path confirmed at G2) |
| DEC-15 | Safe and RBAC model. | Pending; architecture forum, G2 |
| DEC-16 | Enforcement approach for each team. | Pending; CAB, each G6 |
| DEC-17 | Non-production in PROTECTED, reusing the existing non-production Vault, PVWA and CPM. | Agreed; endorsed at G1 |
| DEC-18 | Accelerated plan recommended. | Proposed; steering group, G0 |
| DEC-19 | RHEL 8 for PSMP and PTA under a concession; RHEL 9 before May 2029. | Agreed; endorsed at G1 |
| DEC-20 | PKIPN brought into production as part of this change (WP33). | Agreed; endorsed at G1 |
| DEC-21 | F5 LTM per site with SNAT, client-address logging and source-address persistence; F5 DNS wide IPs, active-active, without DNS persistence. | Proposed; architecture forum, G1 |
| DEC-22 | Break-glass tiering: Tier 0 offline only (sealed, split knowledge, safe at each site); Tier 1 in CyberArk with offline escrow; Tier 2 in CyberArk only; rotate on use, then reseal. | Proposed; Security lead, G1 |
| DEC-23 | Two or three CyberArk internal (non-LDAP) emergency users per classification, under dual control and alerted. | Proposed; Security lead, G1 |
| DEC-24 | No standing privilege: personal accounts are removed from privileged AD groups; domain-level administration uses vaulted accounts through PSM or time-bound membership. | Agreed; endorsed by the Security lead at G1 |
| DEC-25 | The CND pools are an evidence-integrity boundary for CND-owned tools, not a Tier 0 boundary. Tier 0 administration does not use them. | Agreed (2026-11-30); endorsed at G1 |
| DEC-26 | The consumer PSM/PSMP pools also serve Tier 0 targets and are governed as Tier 0 assets; no separate Tier 0 pool. | Agreed (2026-11-30); endorsed by the Security lead at G1 |
| DEC-27 | Non-production first: production is built only after the LLD is approved, every test is complete in non-production with a test summary report, and the authority to operate is issued. PROTECTED non-production evidence supports all three authorities to operate; a PVT passes before Wave 1. | Agreed (2026-11-30); endorsed by the accreditation authorities at G4 |
| DEC-28 | Local block storage only for every CyberArk component; network file or object storage only outside CyberArk (backup target, recording archive, software staging). | Proposed; architecture forum, G1 |
| DEC-29 | PVWA smart-card login (PKIPN) is the phishing-resistant multi-factor authentication for privileged users, subject to hardware-only certificate issuance, a PIN with lockout, and PVWA trusting only the smart-card issuing CAs. | Proposed; Security lead, G1 |

---

## Requirements and deliverables

### Requirements

| # | Requirement | Verified by |
|---|---|---|
| FR1 | Users shall start RDP, database and web sessions from PVWA *Connect* through PSM. | Functional, UAT |
| FR2 | Users shall start SSH sessions with their native client through PSMP, authenticated by AD and PVWA MFA caching. | Functional, UAT |
| FR3 | Every session shall require a valid ServiceNow ticket. | Ticketing |
| FR4 | Every session shall be recorded and retained for the approved period. | Recordings |
| FR5 | Authorised operators shall be able to monitor and end live sessions. | Functional |
| FR6 | Break-glass accounts shall use exclusive check-out, dual control, a ticket and rotation on check-in. | Break-glass |
| FR7 | CPM shall verify, change and reconcile onboarded credentials on each platform's schedule. | CPM |
| FR8 | PTA shall analyse Vault, session and AD activity and alert Splunk, DSOC and PVWA. | Logging |
| FR9 | Only CND staff shall administer CND-owned security and investigation tools, through dedicated CND pools, Safes, roles and zone. No one outside CND, including CyberArk administrators, shall gain access to CND Safes without dual control by CND and an alert to CND and DSOC. | Security |
| FR10 | The session policy shall apply to every session. | Security |
| NFR1 | No single point of failure in any pool; losing one site leaves at least half of each pool. | HA |
| NFR2 | Peak served with one node out of service, at no more than 42 sessions per PSM (design limit; CyberArk ceiling 60). | Performance |
| NFR3 | A session launches within 15 seconds of *Connect* (target confirmed by Service Operations at G1). | Performance |
| NFR4 | Hardened to CyberArk guidance and the SOE; no logon to PSM/PSMP outside sessions. | Security |
| NFR5 | Security events reach Splunk within 5 minutes (target confirmed by DSOC at G1). | Logging |
| NFR6 | One CyberArk version per pool, on an operating system supported for the service life. | Build checks |
| NFR7 | Components meet the RTO and RPO in [Resilience and recovery](#resilience-and-recovery). | DR |

### Key deliverables

Deliverables are grouped by delivery stage, in the order the stages occur, and listed within each stage
in the order they are approved. Every build, configuration and integration is delivered first in
non-production and proven by the non-production tests (KD7–KD17); its production counterpart is built
only after the authority to operate (KD19, DEC-27). Each deliverable has one owner and is approved at a gate. The work
packages that produce them are in [Appendix 4](#appendix-4--work-packages-and-raci).

| # | Deliverable | Owner | Approver | Gate | Accepted when |
|---|---|---|---|---|---|
| **Governance and design (G1–G2)** | | | | | |
| KD1 | High-level design | CyberArk architect | Architecture forum | G1 | Endorsed, with conditions recorded (KD2) |
| KD2 | Architecture forum endorsement records | Project manager | Forum chair | G1, G2 | Filed; conditions owned |
| KD3 | Firewall and flow matrix (Attachment A) | Network manager | Network design authority, Security lead | G1 (non-production flows), G2 (production component flows), G5 (target flows), G6 (blocks) | Approved; every rule flow-tested |
| KD4 | Detailed design: low-level design for each classification and non-production | CyberArk architect | Architecture forum | G2 | Approved; G1 conditions closed; design-validation findings from non-production incorporated |
| KD5 | Security risk assessment and system security plan for each classification | Security lead | Accreditation authority | G2 (submitted with the LLD); accepted before G3 | Reviewed alongside the LLD; accepted before testing ends; includes the control responsibility matrix (inherited, shared, this system) |
| KD6 | Test strategy and plans (Attachment G), covering the non-production campaign and the PVT | Test lead | Security lead, Service Operations | G2 | Signed; every test area planned, with entry and exit criteria |
| **Non-production build, configuration and integration (G1–G3)** | | | | | |
| KD7 | Non-production environment (PROTECTED): PSM and PSMP (production specification), PTA, Vault administration VM, F5 virtual servers, RD Licensing | CyberArk lead | Test lead | G2 | Built from Ansible to the approved LLD; licensing diagnostic clean; smoke test passes; ready for formal testing |
| KD8 | Known PKI defects fixed (sub-CA removed from Trusted Root by GPO; PVWA revocation check re-enabled; `ClientAuthTrustMode` workaround removed), and PKIPN configured in non-production | Identity lead (CyberArk lead for PVWA) | Security lead | G2 (configured); G3 (tested) | No sub-CA in Trusted Root; revocation on; smart-card login works in non-production for every issuing CA without the workaround; revoked certificate refused; PIN prompt and wrong-PIN lockout shown; a software-held certificate refused; revocation by OCSP and by CRL fallback proven |
| KD9 | ServiceNow ticketing integration in non-production: validation logic, eligibility flag, requester match, emergency path, PSMP ticket path | ServiceNow service owner | ITSM process owner, test lead | G2 (configured); G3 (tested) | Every ticketing test passes in non-production, including ServiceNow down or slow and the emergency path allowed and denied |
| KD10 | SIEM integration and DSOC use cases in non-production (Splunk test index) | SIEM lead | DSOC manager | G2 (configured); G3 (tested) | Every use case in the catalogue fires and is triaged |
| KD11 | Monitoring and alerting in non-production | Monitoring and Control lead | Service Operations | G2 (configured); G3 (tested) | Each alert reaches its support group |
| KD12 | Platforms, Safes, roles, CPM policies and connection components in non-production | CyberArk lead | Architecture forum (model); test lead | G2 (model); G3 (tested) | Built to Attachment F; its baseline test matrix (every platform × connection component × CPM action × role) passes; the tested configuration is tagged as the production baseline |
| KD13 | Break-glass procedures in non-production: check-out procedure for a PSM/PSMP outage, internal emergency users, tier register design, outage runbooks for "AD down" and "CyberArk down" (Figure 10) | CyberArk lead | Security lead | G2 (configured); G3 (tested) | Check-out, use and check-in with rotation, and both outage scenarios, completed in non-production; timings recorded |
| KD14 | Recording lifecycle procedure | CyberArk lead | Records management | G3 | Retrieval, purge and legal hold tested in non-production; procedure approved |
| **Non-production testing and accreditation (G3–G4)** | | | | | |
| KD15 | Test evidence from the non-production campaign | Test lead | Security lead | G3 | Every test case has a recorded result and filed evidence, covering KD7–KD14 |
| KD16 | Penetration test report (PROTECTED non-production) | Security lead | Accreditation authority | G3 | Critical and high findings closed or accepted |
| KD17 | Test summary report | Test lead | Security lead, Service Operations | G3 | Every test area complete, including ticketing, Vault failover and the smoke test; no critical or high defect open; every medium defect owned and dated |
| KD18 | Privacy impact assessment | Security lead | Privacy officer | Before G4 | Approved and included in the accreditation submission |
| KD19 | Authority to operate for each classification | Security lead | Accreditation authority | G4 | Issued, with its conditions (including the PVT) recorded |
| **Production build and verification (G4–G5): no CyberArk software is installed in production before G4** | | | | | |
| KD20 | CAB approvals (production build, each wave, each enforcement) | Project manager | CAB | G4, G5, G6 | Approved change records |
| KD21 | 36 production PSM/PSMP nodes, with RD Licensing and CALs | CyberArk lead | Test lead | Wave 1 G5 | Built from the same automation and versions as the tested non-production environment; licensing diagnostic clean; no critical or high hardening finding; one version per pool |
| KD22 | Production F5 load balancing: 26 virtual servers, 12 wide IPs | Network manager | Test lead | Wave 1 G5 | Configured as tested in non-production; HA-03 (site loss) passes in the PVT |
| KD23 | Vault administration VMs at both sites | CyberArk lead | Security lead | Wave 1 G5 | Administration only from these VMs |
| KD24 | PTA in each production classification, active and DR | CyberArk lead | Security lead | Wave 1 G5 | Configured as tested; a test detection fires and alerts in the PVT; the DR PTA is activated and returned in the PVT |
| KD25 | ServiceNow ticketing integration in production | ServiceNow service owner | ITSM process owner, test lead | Wave 1 G5 | Configured as tested in non-production; a ticketed session and an emergency-path session succeed in the PVT smoke test |
| KD26 | SIEM feeds and DSOC use cases in production | SIEM lead | DSOC manager | Wave 1 G5 (core); first G6 (all) | Every source reaches Splunk; each use case is enabled from the tested catalogue |
| KD27 | Monitoring and alerting in production | Monitoring and Control lead | Service Operations | Wave 1 G5 | Each alert reaches its support group |
| KD28 | PKIPN in production on every PVWA node | CyberArk lead | Security lead | First G5 in each classification | Configured as tested; smart-card login works for every issuing CA; revoked certificate refused |
| KD29 | New servers in the CMDB | Service Operations | ServiceNow team | Wave 1 G5 | Every server registered with its support group |
| KD30 | Production verification test (PVT) report for each classification | Test lead | Security lead; copied to the accreditation authority | First G5 in each classification | Installation verification, smoke test, site failover, production Vault DR failover and backup recovery pass; configuration matches the LLD |
| KD31 | Contingency PSM nodes, when triggered | CyberArk lead | CAB | When triggered | As KD21, after a smoke test |
| **Go-live readiness (G5)** | | | | | |
| KD32 | Platforms, Safes, roles and connectors for each wave, configured in production from the tested baseline (KD12) | CyberArk lead | Test lead | Each G5 | Imported from the tagged Attachment F baseline, with no manual change; the drift check matches; a smoke session succeeds on each platform |
| KD33 | Break-glass tiering in production: Tier 0 and Tier 1 register approved, envelopes sealed at both sites, internal emergency users created | CyberArk lead | Security lead | Wave 1 G5 | Register approved; envelopes sealed; custodians named; procedures as tested (KD13) |
| KD34 | Workforce notice on session recording | Security lead | Privacy officer | Wave 1 G5 | Issued to all privileged users |
| KD35 | User guides, communications, training | Service Operations | Team leads | Each G5 | At least 90% of the wave trained |
| **Onboarding and enforcement (G6)** | | | | | |
| KD36 | All in-scope accounts onboarded | CyberArk lead | Account owners | Each G6; G7 | At least 98% rotated per wave; the rest under approved exceptions |
| KD37 | Bypass prevention and jump host retirement | Network manager | CAB, Security lead | Each G6 | Every bypass attempt blocked and alerted |
| KD38 | Standing privilege removed: privileged group inventory, removal plan per wave, time-bound access mechanism, monthly attestation | Identity lead | Security lead | Each G6; G7 | No permanent personal members in privileged groups for onboarded systems; exceptions approved and dated |
| **Transition and closure (G7)** | | | | | |
| KD39 | Service transition package and hypercare plan | Service Operations | Steering group | Wave 1 G5; G7 | Hypercare exit criteria met |
| KD40 | Operational runbooks | CyberArk lead | Service Operations | G7 (drafts validated in non-production testing at G3) | Walked through with their users |
| KD41 | Ansible automation handed over | DevSecOps lead | Service Operations | G7 | Support team rebuilds a node of each role |
| KD42 | Upgrade procedure | CyberArk lead | Service Operations | G7 | Rehearsed in non-production |
| KD43 | As-built records | CyberArk lead | Service Operations | G7 | Match the LLD, or deviations approved |
| KD44 | Operational acceptance certificate | Project manager | Service Operations | G7 | Acceptance criteria met |
| KD45 | Closure report | Project manager | Steering group | G7 | Accepted; residual risks handed over |


**Supporting artefacts** (produced by the owner shown, approved at the gate shown):

| Attachment | Artefact | Owner | Gate |
|---|---|---|---|
| A | Firewall and flow matrix | Network manager | As KD3 |
| B | Build sheet | CyberArk architect | Draft at G1 (non-production and long-lead items); final at G2 |
| C | Capacity model | CyberArk architect | G1; after Wave 1 |
| D | ServiceNow integration specification | CyberArk lead, ServiceNow team | G2 |
| E | SIEM use case catalogue | SIEM lead | G2 draft; G3 final (tested) |
| F | [Platform, Safe, role, CPM and connection-component baseline](attachment-f-baseline.md) | CyberArk architect | G2 (model); G3 (tested baseline); each G5 (wave additions) |
| G | Test strategy and plans (KD6) | Test lead | G2 |
| H | [Application integration intake and custom connector guide](attachment-h-application-integration.md), with the [intake workbook](attachment-h-intake-workbook.xlsx) | CyberArk lead | Issued at the start of Phase 0; returned by week 4; tiers and effort confirmed at G1 |
| — | Risk, decision, concession and defect registers | Project manager | G0 to G7, then Service Operations |

The author lists the baseline documents (HLD, LLD, security documentation, network diagrams, SOE
standards, ServiceNow and SIEM standards, PKIPN guide) with versions before G1 (Q15, open).

---

## Workstream commitments

Each workstream lead confirms these commitments and the effort by signing their row before G1. Effort is in
person-days for all three classifications and non-production, summed from the work packages in
[Appendix 4](#appendix-4--work-packages-and-raci). Detailed tasks and acceptance criteria are in
[Appendix 3](#appendix-3--workstream-detail).

| Team | Commits to | Needs (from, by) | Effort (d) | Active between gates | Lead signature |
|---|---|---|---|---|---|
| CyberArk team | Design; build and configuration; non-production; PKIPN; break-glass tiering; onboarding; runbooks; handover; inputs to every team | Answers to the open questions | 290–495 accelerated; 302–521 standard; plus onboarding and custom integration (WP37) | All | |
| Data Centre Engineering | Up to 59 VMs across both sites; Vault storage growth; backup policy | Build sheet (CyberArk, G1) | 35–60 | G0–G2 | |
| Network | IPs, DNS, F5 (26 virtual servers, 12 wide IPs), component and target flows, bypass blocks, jump host retirement, CRL proxy access | Flow requirements (CyberArk, G1; each wave −4 weeks) | 70–119 | G1 to the last G6 | |
| Windows Platform | Windows Server 2022 SOE with the RDSH role; patching with drain | PSM OS requirements (Phase 0) | 14–28 | G0–G2 | |
| Linux Platform | RHEL 8 SOE confirmation; `sshd` restrictions on targets; RHEL 9 uplift plan | OS requirements; target lists | 9–18 | G0–G2; each G6 | |
| Identity | OUs, GPOs, service accounts, delegations, RD Licensing, break-glass review, target GPOs, sub-CA fix, UPN mapping, Tier 0 AD recovery credentials, standing privilege removal | AD change list (G1) | 37–62 | G1–G2; each wave | |
| PKI | Server certificates; CA certificates and CRL details for PKIPN | Certificate list (G1) | 9–16 | G1–G2 | |
| Procurement | Licences and capacity (Appendix 1, Table R6) | Quantities (G1) | 6–12 | G0–G2 | |
| ServiceNow team | Integration, validation logic, test tickets, emergency support, CMDB, assignment groups | Attachment D (draft G1, final G2) | 25–40 | G1–G5 | |
| SIEM | Cribl routes; Splunk indexes, add-on, dashboards | Sources and samples (Phase 1) | 28–50 | G1–G5 | |
| DSOC | Use cases, runbooks, PTA triage | Attachment E (G2) | 14–28 | G2 to the last G6 | |
| Monitoring and Control | Health, capacity and certificate alerts; F5 drain | Monitoring specification (G1) | 11–21 | G1–G5 | |
| DevSecOps | Ansible (offline in SECRET), scanning, EDR and AppLocker, handover | Playbooks (Phase 1) | 34–53 | G1–G5; G7 | |
| Security | Risk assessments, privacy assessment, policies, penetration tests, accreditation, break-glass custody and Tier 1 approval | HLD, LLD, test evidence | 35–63 | G0–G4 | |
| Test team | Strategy, plans, test data, non-production execution, test summary report, PVT reports | LLD (G2); non-production | 58–92 | G1–G5 | |
| Service Operations | Support model (L2 Security Operations, 24x7), KB, training, hypercare, acceptance | Runbooks, guides (before G5) | 14–21 | G2–G7 | |
| Records management | Retention, disposal, legal hold; archive (with Security) | Recording design (G2) | 3–5 | G1–G4 | |
| Backup | Configuration backup of the new servers | Backup scope (G2) | 3–6 | G1–G5 | |
| Consuming teams (6–10) and CND | Inventories, account owners, dependency checks, UAT, change windows | Templates (Phase 0); wave plan (G1) | 5–9 per team (30–90); CND 5–9 | G0–G1; each wave | |
| Project management | Gates, registers, CAB submissions, reporting, closure | All teams | About 190 accelerated; 198 standard | All | |
| **Total** | | | **About 918–1,475 accelerated; 943–1,515 standard**, plus onboarding (about 115 or 215 at the example volume) and the custom integration allowance (about 25–100, WP37) | | |

---

## Delivery plan

### Governance and gates

A steering group (funding approver, CyberArk lead, project manager, and the Security, Network and
Service Operations leads) meets monthly. Work past a gate starts only when the gate is passed.

**Non-production first (DEC-27).** Every component, integration and control is built and tested in
non-production before anything is installed in production. No CyberArk software is installed in
production, and no user is given production access, until all four conditions are met for the
classification:
1. the detailed design (the LLDs, KD4) is approved (G2);
2. every test in the test plans has been run in non-production and its result documented (KD15);
3. the test summary report has been issued with no critical or high defect open (KD17, G3); and
4. the accreditation authority has issued the authority to operate (KD19, G4).

Before G4, production infrastructure only may be prepared, under CAB approval: VMs, IP addresses, DNS
records, component firewall rules, AD objects and licences. The PROTECTED non-production campaign is the
test evidence for the authority to operate in all three classifications (confirmed by the sponsor); each
classification's system security plan adds its own configuration evidence. The checks that need
production's two sites and Vault pair form the production verification test (PVT, KD30). The authority
to operate lists the PVT as a condition, and it must pass before Wave 1 goes live in that classification.

| Gate | When | Approved by | Evidence | Outcome |
|---|---|---|---|---|
| G0 | Before Phase 0 | Steering group, change authority | This document; cost envelope; plan; accreditation authorities named (Q45) | Scope, plan and funding for Phases 0–1 (to G2) |
| G1 | End of Phase 0 | Architecture forum (design); steering group (plan and effort) | HLD (KD1); decisions; non-production and component firewall matrix (KD3); zone mapping (Q51); G1 answers; confirmed effort; preconditions report | HLD endorsed; non-production build may start; effort re-baselined |
| G2 | End of Phase 1 | Architecture forum (design); steering group (funding) | LLDs (KD4) updated with non-production design-validation findings; risk assessment and system security plan submitted with the LLDs (KD5); test strategy and plans (KD6); RBAC model; non-production built, configured and integrated (KD7–KD13) | Detailed design approved; formal testing may start; remaining funding released |
| G3 | End of Phase 2 (non-production testing) | Test lead, with the Security lead and Service Operations | Every non-production deliverable tested (KD7–KD14); test evidence (KD15); penetration test report (KD16); test summary report (KD17); risk assessment and system security plan accepted (KD5) | Testing complete; accreditation submissions made |
| G4 | End of Phase 3 (accreditation), before any production installation, for each classification | Accreditation authority; then CAB | Approved LLD (KD4); accepted risk assessment and system security plan (KD5); penetration test report (KD16); test summary report (KD17); privacy impact assessment (KD18) | Authority to operate (KD19); CAB approves the production build (KD20) |
| G5 | Start of each wave (Phase 5); the first G5 in a classification ends Phase 4 | CAB with Service Operations | Production build complete (KD21–KD29); PVT report (KD30) at the first G5 in each classification; wave entry criteria (below) | Wave goes live |
| G6 | Within each wave, before its enforcement | CAB | Enforcement entry criteria (below) | Direct paths closed |
| G7 | End of Phase 6 | Service Operations; steering group | Acceptance criteria (below); closure report | Service in BAU; project closed |

### Recommended plan

The accelerated plan keeps every gate and the non-production-first rule. It saves time by running
other teams' lead times in parallel: production infrastructure is prepared while non-production is
tested, one test campaign supports all three authorities to operate, and the three production
classifications are built together after G4. Wave 1 is the first production wave: one PROTECTED team
on the tested, accredited and verified platform. It proves operational readiness (support, training,
hypercare and real usage), not the design, which non-production has already proven.

![Figure 12 — Delivery schedule](images/fig12-delivery-schedule.svg)

*Figure 12 — Delivery schedule (accelerated plan, illustrative start date). G4 follows G3 by the 4-week
accreditation lead time (Q45). No CyberArk software is installed in production before G4.*

**Phases.** A phase is the period between two gates. This table is the only definition of the phases;
elsewhere the document refers to gates. A phase starts only when its start gate is passed. Work that
runs alongside a phase, such as preparing the service transition or adding deferred connectors, is an
activity within that phase, not a phase of its own.

| Phase | Name | Starts at | Ends at (exit gate) | What happens | Back-out |
|---|---|---|---|---|---|
| 0 | Discovery and high-level design | G0 | G1 | Inventories and intake (Appendix 5, Attachment H), wave plan, HLD, decisions, long-lead orders | Documents only |
| 1 | Non-production build and detailed design | G1 | G2 | Non-production built, configured and integrated (KD7–KD14); design validation; LLDs and the risk assessment and system security plan submitted; test plans | Remove non-production objects |
| 2 | Non-production testing | G2 | G3 | Every test area in non-production ([Testing](#testing)); test summary report (KD17) | Fix and re-test; the gate is not passed |
| 3 | Accreditation | G3 | G4 | Accreditation assessment and the authority to operate for each classification (KD19). Production infrastructure is prepared, without CyberArk software | Release unused production infrastructure |
| 4 | Production build and verification | G4 | First G5 in each classification | All three classifications built in parallel from the tagged baseline, with CDS transfers and offline automation in SECRET; PVT in each classification (KD30) | Disable new components |
| 5 | Waves (repeats for each wave; Wave 1 first) | The wave's G5 | The wave's hypercare exit, after its G6 | Onboarding (platforms, accounts, break-glass, target flows, wave acceptance checks); at G6, enforcement (blocks, GPOs, `sshd` restrictions, jump host retirement); hypercare | Before G6: pause the wave and restore passwords to owners under dual control. After G6: the CAB may approve an emergency change that reopens one direct path for up to 5 days while the fault is fixed |
| 6 | Transition and closure | Last wave's hypercare exit | G7 | Final handover, operational acceptance, closure report | Extend hypercare in 2-week steps |

Deferred connectors are added in later waves, after they pass the test matrix in non-production
(Attachment H); until then the connector stays unavailable.

| Lever | Effect |
|---|---|
| Wave 1 first (one PROTECTED team, RDP and SSH, core use cases) | Production use after about 7.5 months, with limited operational exposure |
| Production infrastructure prepared during non-production testing | About 1–2 months saved; no CyberArk software before G4 |
| One non-production test campaign for all three authorities to operate; production builds in parallel | About 2–3 months saved |
| Standard platforms and connectors first; niche connectors later | About 12–26 person-days saved |
| Discovery-led onboarding | Onboarding about 0.05 instead of 0.1 days per account |
| CyberArk (Palo Alto Networks) Professional Services | Removes the CyberArk team as the bottleneck |

**Preconditions (by week 4 of Phase 0 unless shown):** CDS transfer lead time known (DevSecOps);
funding and entitlement (steering group, G0); PVWA and CPM load measured (CyberArk lead); VM capacity and
licences orderable (DCE, Procurement); firewall and accreditation able to run in parallel (Network,
Security); one Wave 1 team committed (project manager); Professional Services scope agreed (project
manager, G1). **Added risk:** higher peaks for Network, DCE and the CyberArk team. Each wave has no more
than 300 accounts and no more than 60 users.

The standard plan runs the same phases in sequence: production infrastructure is prepared only after G3,
and SECRET and OFFICIAL are built after PROTECTED Wave 1, for about 18 months to G7.

### Wave, enforcement and acceptance criteria

| Gate | Criteria |
|---|---|
| G5 wave entry | G4 passed for the classification; at the first G5 in each classification, PVT passed (KD30); the wave's platforms pass the test matrix in non-production; dependency checklist signed by every account owner (WP29); target flows tested; announcement 4 weeks and training 2 weeks before; Service Desk briefed; CAB approval. Wave 1 only: core use cases live, break-glass check-out procedure tested (KD13), break-glass tiering in place (KD13, KD33), privacy notice issued (KD18, KD34). |
| G6 enforcement entry | At least 98% rotated; standing privilege removed for the wave's systems (KD38); full use case catalogue live; 4 weeks' notice given; no open critical or high incident from the wave; team lead agrees the date; CAB approval. |
| Hypercare exit | Hypercare lasts 4 weeks after each wave's go-live and 4 weeks after its enforcement. It ends when no critical or high incident is open, the Service Desk resolves at least 70% at first line, and KB articles cover the top 10 queries. |
| G7 acceptance | All waves out of hypercare; runbooks, as-built records, automation and upgrade procedure accepted; alerts reach support groups; support model and CMDB in place; BAU funding confirmed; every open defect and concession owned. |

### Testing

Testing follows the non-production-first rule (DEC-27). Every test case runs in the PROTECTED
non-production environment before the authority to operate. Production then runs only the verification
checks that need its two sites and its Vault pair.

**Before the authority to operate: non-production campaign (G3)**

| Area | Coverage |
|---|---|
| Smoke test | Smart-card login; an RDP and an SSH session with a valid ticket; the session recorded and the recording retrieved |
| Functional | Every connector against every target type |
| Ticketing | Every eligible type; wrong state, window, requester; ServiceNow down or slow; emergency path allowed and denied; PSMP entry |
| Security | Bypass attempts against test targets; *Retrieve* denied; hardening; AppLocker breakout; RBAC; CND isolation; smart-card login (PIN, lockout, software certificate refused, revoked certificate refused, OCSP outage with CRL fallback, user without an account refused); penetration test (KD16) |
| High availability | Node loss, drain, recording continuity and F5 failover within a site (HA-01, HA-02, HA-04, HA-05) |
| Vault failover and recovery | Failover to the non-production DR Vault and back, with every component reconnecting (A19); node rebuild from automation (DR-01). Times are measured against the RTO and RPO targets |
| Performance | One production-specification PSM node at the design limit (42 sessions) and the ceiling (60); launch time; upload throughput; PSMP sizing |
| Operational | Logging and use cases; break-glass check-out; "AD down" and "CyberArk down"; CPM and onboarding; recordings; upgrade rehearsal; runbook walk-through; UAT rehearsal with Wave 1 users |

**After the authority to operate: production verification test (PVT, KD30), before Wave 1 in each classification**

| Area | Coverage |
|---|---|
| Installation verification | Every node built from the tested automation and versions; configuration compliance scan against the LLD; configuration review by Security |
| Smoke test | As in non-production, at each site |
| Site failover (HA-03) | Loss of one site: F5 DNS answers with the other site; new sessions within the RTO |
| Vault DR failover (DR-02) | Failover of the production Vault to the DR Vault in an approved window; components reconnect; RTO and RPO recorded |
| Backup recovery (DR-03) | Restore of the production Vault backup to an isolated recovery host in the classification (Q57), timed; configuration restore of each new role |
| Integrations | ServiceNow, SIEM feeds, monitoring alerts and PKIPN work in production |
| PTA disaster recovery | The DR PTA is promoted, the Vault syslog is re-pointed (with the approved Vault restart), a test detection is raised, and the PTA pair is returned to its normal roles by failback; the elapsed time is recorded against the 4-hour RTO |

After go-live, each wave passes wave acceptance checks: its platforms, accounts and target flows work for
the wave's users before enforcement.

**G3 exit (test summary report):** every case run and its evidence filed; no critical or high defect open;
every medium defect owned and dated; the test summary report issued (KD17). Defect severity: *critical*
(service or control fails), *high* (no workaround), *medium* (workaround), *low* (cosmetic).

---

## Impact

| Area | Rating | Why |
|---|---|---|
| Design | High | New tiers in three classifications and non-production; two architecture gates |
| Testing | High | Every connector and target type, ticketing, HA, DR, security and performance, all in non-production before the authority to operate; a PVT in each classification |
| Deployment | High | 54 VMs plus up to 5 contingency, CDS transfers, PKIPN, onboarding waves, enforcement |
| Production | High | 540 users change how they work; rotation can break hard-coded passwords |
| Service operations | Medium–High | 54 more servers (up to 59); upgrades; RHEL 9 uplift |
| Documentation | Medium–High | 45 key deliverables and 7 attachments |

### People and ways of working

| Who | What changes | Impact |
|---|---|---|
| Administrators | PVWA login, a ticket for every session, no known passwords, sessions recorded | High |
| CND analysts | Own pools and Safes for CND tools; same ticket and recording rules; CND approves any change to CND Safe membership | Medium |
| Auditors | Recording retrieval and session audit | Positive |
| DSOC and Service Desk | New use cases, PTA alerts, L1 questions | Medium–High |
| Network, Identity, DCE | Firewall volume, GPOs, VMs and storage | High |
| Application owners | Rotation, dependency checks, possible concessions | Medium |

**Daily work.** Routine work can run under a Service Request or a Standard Change task. The session
policy ([Security controls](#security-controls)) limits the clipboard and file transfer, and ends
sessions after 12 hours, so long jobs must run on the target. A target type
with no connector is raised through the inventory, and either gets a connector or a concession.

**Incidents.** Responders use the same path with an Incident ticket. If ServiceNow, PSM or the Vault is
down, the outage paths in [Break-glass tiering and platform outages](#break-glass-tiering-and-platform-outages) apply.

### Service operations

Upgrades follow CyberArk's order (Vault, PVWA, CPM, PSM/PSMP, PTA), are validated in non-production first,
and upgrade a pool as a whole, either by a drained window of about 4 hours or by a parallel pool. Each
upgrade needs CAB approval. Patching is node by node with drain. Recurring work includes WebDriver and
client updates, CAL and certificate renewals, the RHEL 9 uplift before May 2029, the next Windows uplift
before October 2031, recording requests, and break-glass reviews and six-monthly tests.

| Team | Ongoing effort after G7 (indicative; confirmed at G7) |
|---|---|
| CyberArk team | 1.7–2.7 FTE |
| DSOC and Security Operations (L2, 24x7) | 0.3–0.7 FTE |
| Service Desk (L1) | 0.2–0.4 FTE (0.4–0.8 during hypercare) |
| Network, Windows/Linux Platform, SIEM | 0.1–0.2 FTE each |
| Identity, ServiceNow, Monitoring and Control | 0.05–0.1 FTE each |
| PKI, Records management | 0.02–0.05 FTE each |
| **Total** | **About 2.7–4.8 FTE** |

### Communications and training

| When | Audience | What |
|---|---|---|
| Phase 0 | Team leads | Scope, commitments, inventory template |
| Before Wave 1 | All privileged users | Workforce notice on recording (KD18, KD34) |
| 4 weeks and 2 weeks before each wave | Wave users | Announcement and guide; practical training |
| Go-live | Wave users | Floor-walking and a hypercare channel |
| At least 4 weeks before enforcement | Users and account owners | Date direct access is removed |

### Debt and concessions

Concessions are raised in the concession register with a reason, a compensating control and an expiry
of no more than 12 months. Security approves them, and they are reviewed every quarter.

| Item | Owner | Status |
|---|---|---|
| Sub-CA in Trusted Root (GPO); PVWA revocation check off; `ClientAuthTrustMode` = 2 workaround | Identity lead | Defects; fixed before G2 (KD8) |
| PKIPN uses UPN mapping, not strong certificate mapping | Security | Decision before G1 (*Certificate Login Options Analysis*) |
| PSMP and PTA on RHEL 8 | Linux Platform | Accepted (DEC-19); RHEL 9 before May 2029 |
| Windows Server 2019, only if the 2022 SOE is late | Windows Platform | Conditional (R8); uplift to 2022 before G7 |
| Current PVWA login for a classification's first wave, only if PKIPN is late | CyberArk lead | Conditional (R28) |
| Credentials that applications cannot rotate | Consuming-team lead | Raised during onboarding (R12) |
| Retention not yet set | Records management | No purge until set (D13) |

The CyberArk architect updates the HLD, LLD and security documentation (G1, G2). Network updates its
diagrams after each enforcement, Windows and Linux Platform update the SOE standards (G2), and Security
updates the access policy before the first enforcement.

---

## Risks

Likelihood (L) and impact (I): H high, M medium, L low. Each risk has one accountable owner.

| # | Risk | L | I | Mitigation | Owner |
|---|---|---|---|---|---|
| R1 | VM delivery is delayed | M | H | Capacity requested in Phase 0; non-production VMs first | DCE manager |
| R2 | Firewall change volume across target networks | H | H | One matrix per classification; targets collected up front; batched per wave | Network manager |
| R3 | Peak demand exceeds 4 PSM nodes | M | H | Per-node load test in non-production; Wave 1 usage; scale-out trigger; contingency nodes | CyberArk lead |
| R4 | CAL shortfall stops PSM sessions | M | H | Quantities agreed at G1; non-production licences before the Phase 1 build; production before G4 | Procurement |
| R5 | A ServiceNow outage blocks access | M | H | Deny by default; alerted emergency path | ServiceNow service owner |
| R6 | Recordings exhaust Vault storage or replication | M | H | Sizing, monitoring; block storage growth confirmed at G1 (Q59); archive to object storage (Q44) | CyberArk lead |
| R7 | Hardening or EDR blocks PSM or client tools | M | M | Exclusions proven in non-production | DevSecOps lead |
| R8 | Windows Server 2022 SOE is late | M | M | Readiness at G1; 2019 under concession | Windows Platform lead |
| R9 | Health check passes while PSM is broken | M | H | Monitoring-driven drain | Network manager |
| R10 | Access bypasses PSM | H | H | Rotation; enforcement; PTA and Splunk detection | CyberArk lead |
| R11 | Productivity drops or users resist | M | M | Wave 1 first, guides, training, phased enforcement, hypercare | Project manager |
| R12 | Applications cannot rotate credentials | M | M | Vault and record; concession | Consuming-team lead |
| R13 | Break-glass unusable when CyberArk is down | L | H | Tiering (DEC-22): Tier 0 offline only, Tier 1 escrow; tested six-monthly (KD13, KD33) | CyberArk lead |
| R14 | Version drift within a pool | M | M | Pool-level upgrades, rehearsed in non-production | CyberArk lead |
| R15 | Accreditation delays production use | M | H | Security engaged from Phase 0; one PROTECTED non-production campaign supports all three authorities to operate; evidence drafted during testing | Security lead |
| R16 | Splunk ingest exceeds licence | M | M | Volume measured in non-production; Cribl filtering | SIEM lead |
| R17 | Sub-CA GPO affects new servers | H | M | Fixed at source before G2 | Identity lead |
| R18 | Onboarding volume unknown | H | H | Inventories in Phase 0; unit rates; re-baseline at G1 | Project manager |
| R19 | Rotation breaks hard-coded passwords | H | H | Dependency discovery; owner sign-off before rotation | Consuming-team lead |
| R20 | PVWA or CPM capacity too low | M | M | Measure in Phase 0; decide at G1 | CyberArk lead |
| R21 | The PVT disrupts service | M | M | PVT runs before any user is onboarded, in approved windows; everything else in non-production | Test lead |
| R22 | ServiceNow service tier too low for a hard dependency | M | H | Tier review before G1 (Q42); emergency path | ServiceNow service owner |
| R23 | Total pool outage overwhelms break-glass | L | H | Two sites; outage runbook approved before G5 | CyberArk lead |
| R24 | Recording raises privacy concerns | M | M | Privacy assessment and notice before Wave 1; audited access | Security lead |
| R25 | Detection gap while PTA is down | M | M | Passive DR PTA activated by runbook within 4 hours; Splunk use cases continue meanwhile | Security lead |
| R26 | Limited oversight of CyberArk administrators | M | H | Recorded admin sessions; alerts; monthly review | Security lead |
| R27 | Scripts and agents break at rotation or enforcement | H | M | Found by WP29; not rotated until moved or conceded | Consuming-team lead |
| R28 | PKIPN not ready for a classification's first wave | M | H | Started in Phase 1; tested in non-production; concession fallback | CyberArk lead |
| R29 | No F5 DNS, so site failover is manual | M | M | Confirmed in week 4 (Q52); manual DNS step in the runbook | Network manager |
| R30 | An AD outage blocks LDAP and PKIPN logins, PSM and PSMP, when privileged access is needed to fix AD | M | H | Internal emergency users (DEC-23); Tier 0 AD recovery credentials offline; IP-based runbooks; tested six-monthly | CyberArk lead |
| R31 | Offline copies go stale, or the Tier 1 list grows too large to escrow | M | M | Rotate on use and reseal; register reconciled after every use and yearly; Tier 1 driven by the business impact analysis and capped at 50 accounts per classification | Security lead |
| R32 | Personal admin accounts with standing privilege bypass PSM | H | H | DEC-24 and KD38: remove standing membership, time-bound access, monthly attestation, DSOC alerts on group changes and privileged personal logons | Identity lead |
| R33 | Compromise of one consumer PSM/PSMP node exposes Tier 0 sessions, because the pool serves all tiers | L | H | DEC-26 Tier 0 governance of the pools; isolated sessions; no standing privilege (DEC-24); PTA and DSOC detection; reviewed at G1 with a dedicated Tier 0 pool as the fallback option | Security lead |
| R34 | The production build differs from the tested, accredited design | M | H | Same Ansible code and versions as non-production; PVT with a configuration compliance scan against the LLD; deviations go back through design change control | CyberArk lead |
| R35 | Custom connectors or CPM plugins become unsupportable, or break at an upgrade | M | M | Marketplace and configuration first; engineering standards and security review (Attachment H); regression of every custom item at each upgrade; a named owner for each | CyberArk lead |
| R36 | An application client is not licensed for multi-user Remote Desktop Session Host servers, so it cannot run on PSM | M | H | Intake question in Attachment H; Procurement confirms client licensing before G2; concession path if not resolvable | Procurement |
| R37 | The OCSP responder and CRL are both unavailable to PVWA, so every smart-card login fails (revocation checking is fail-closed) | L | H | OCSP with CRL fallback; CRL publication and cache lifetime confirmed (Q60); CRL freshness and OCSP reachability monitored; internal emergency users (DEC-23) | Identity lead |

---

## Costs

Amounts are not yet known. The project manager provides a budget envelope before G0 and firm amounts
before G2, from chargeback rates and quotes. Quantities are in [Appendix 1](#appendix-1--resource-summary).

| Item | Quantity | Amount |
|---|---|---|
| Funding source and CyberArk entitlement (PSM, PSMP, PTA, non-production) | — | TBC (Q14) |
| VMs: production, non-production, contingency | 48, 6, up to 5 | TBC |
| Vault and DR Vault storage for recordings (block, performance tier) | 12–67 TB a year for each copy | TBC |
| Recording archive (object storage, Q44) | Sized by the retention period (D13) | TBC |
| RDS CALs and Windows Server CALs | About 655 each | TBC |
| Windows Server and RHEL licences | 32 Windows VMs (456 cores if per VM); 27 RHEL | TBC |
| F5 virtual servers and the F5 DNS module | 26; 3 modules (Q52) | TBC |
| Splunk ingest, Cribl capacity, Ansible platform | Estimated by SIEM and DevSecOps before G2 | TBC |
| RD Licensing servers; extra PVWA or CPM nodes | 0–3; 0–9 (decided at G1) | TBC |
| CyberArk (Palo Alto Networks) Professional Services | Scope agreed before G1 | TBC |
| Penetration test; PVT configuration reviews | 1 (PROTECTED non-production); 3 (one per classification) | TBC |
| Contingency | Capacity (5 PSM); 15% of onboarding; 10% of labour (recommended) | TBC |
| BAU run cost | 2.7–4.8 FTE | TBC |

---

## Open questions

| # | Question | Owner | Needed by |
|---|---|---|---|
| Q14 | Funding source; CyberArk entitlement including non-production | Steering group | G0 |
| Q45 | Accreditation authority for each classification | Project manager | G0 |
| Q36 | Current PVWA and CPM load | CyberArk lead | Week 4 |
| Q52 | F5 DNS licensed in each classification | Network manager | Week 4 |
| Q27 | Number of consuming teams; account counts | Project manager | G1 |
| Q15 | Baseline documents and versions | CyberArk lead (author) | G1 |
| Q37 | PTA domain controller events: agent or SIEM forwarding | Security lead | G1 |
| Q38 | Existing or new RD Licensing server | DCE manager | G1 |
| Q42 | ServiceNow service tier; non-production instance | ServiceNow service owner | G1 |
| Q51 | Mapping of Z1–Z9 to existing zones; F5 partition, SNAT and logging | Network manager | G1 |
| Q53 | Is there an HSM for Tier 0 secrets? | Security lead | G1 |
| Q55 | Safe locations and custodians at each site; are sealed envelopes acceptable at SECRET? | Security lead | G1 |
| Q57 | Non-production DR Vault for the failover test (A19); isolated recovery host for production backup restores | CyberArk lead | G1 |
| Q58 | Access to the CyberArk Marketplace from the classified networks, and CyberArk's support position on custom connectors and plugins | CyberArk lead | G1 |
| Q59 | Storage platform behind the existing Vault, DR Vault and backup server (local, SAN or vSAN; tier), and its growth headroom | DCE manager | G1 |
| Q60 | Smart-card facts for each classification: certificates issued only to hardware cards (template or issuance policy); PIN policy, lockout and middleware PIN caching; CRL publication interval, cache lifetime and OCSP availability | Identity lead, with the PKI lead | G1 |
| Q56 | Time-bound access mechanism: AD time-limited group membership (needs the AD Privileged Access Management feature) or vaulted accounts only | Identity lead | G1 |
| Q40 | Native emergency ticket bypass in 14.6; PSMP emergency path | CyberArk lead (non-production test) | G2 |
| Q44 | Archive system for recordings (recommended: on-premises S3-compatible object storage with object lock) | Records management lead | G2 |
| Q54 | Tier 1 list: systems whose maximum tolerable downtime is shorter than CyberArk's recovery time | Project manager, with service owners | G2 |
| Q50 | CMDB quality for CI matching (only if CI matching is added) | ServiceNow team | G2 |

Answered questions are recorded in [Appendix 7](#appendix-7--decision-trail).

---

# Appendices

## Appendix 1 — Resource summary

Planning values, validated by the CyberArk architect before G2; the build sheet (Attachment B) is the
record of what is built. Totals are calculated from Tables R1 and R2.

**Table R1 — Build specification for each VM role**

| Role | Operating system | vCPU | RAM (GB) | OS disk (GB) | Data disk (GB) | NICs | Basis |
|---|---|---|---|---|---|---|---|
| PSM | Windows Server 2022 | 16 | 32 | 100 | 150, local block, SSD tier (temporary recordings) | 1 | CyberArk 31–60 sessions tier [CA]; design limit 42 sessions per node |
| PSMP | RHEL 8 | 8 | 16 | 40 | 60 (temporary workspace) | 1 | Above CyberArk's minimum of 4 cores, 8 GB, 10 + 40 GB [CA] |
| PTA | RHEL 8, minimal | 8 | 32 | 100 | 400 | 1 | To be validated against CyberArk's PTA specification |
| Vault administration VM | Windows Server 2022 | 4 | 16 | 100 | — | 1 | Administration tools only |
| Non-production PSM | Windows Server 2022 | 16 | 32 | 100 | 150, local block, SSD tier | 1 | Production specification, so that per-node capacity is proven before the authority to operate (DEC-27) |
| Non-production PSMP | RHEL 8 | 4 | 8 | 40 | 40 | 1 | CyberArk minimum for PSMP [CA] |
| Non-production PTA | RHEL 8, minimal | 4 | 16 | 100 | 200 | 1 | Reduced for test volumes |
| Non-production Vault administration VM | Windows Server 2022 | 4 | 16 | 100 | — | 1 | As production |

**Table R2 — Number of VMs by role, site and classification**

| Role | Primary site (each classification) | Secondary site (each classification) | Each classification | Production (3 classifications) | Non-production (PROTECTED) |
|---|---|---|---|---|---|
| Consumer PSM | 2 | 2 | 4 | 12 | 2 |
| Consumer PSMP | 2 | 2 | 4 | 12 | 2 |
| CND PSM | 1 | 1 | 2 | 6 | — |
| CND PSMP | 1 | 1 | 2 | 6 | — |
| PTA (active; DR) | 1 | 1 | 2 | 6 | 1 |
| Vault administration VM | 1 | 1 | 2 | 6 | 1 |
| **Firm total** | **8** | **8** | **16** | **48** | **6** |
| Contingency PSM, built only when triggered | PROTECTED 2, SECRET 1 | PROTECTED 1, SECRET 1 | PROTECTED 3, SECRET 2, OFFICIAL 0 | 5 | — |
| Possible additions decided before G1 | RD Licensing server: 0–1 per classification (Q38); PVWA or CPM nodes: 0–3 per classification (Q36) | | | Up to 3 + up to 9 | — |

**Table R3 — Total compute and storage**

| Group | VMs | vCPU | RAM (GB) | OS disk (GB) | SSD data disk (GB) | Other data disk (GB) | Total VM disk (GB) |
|---|---|---|---|---|---|---|---|
| Each production classification | 16 | 168 | 384 | 1,240 | 900 | 1,160 | 3,300 |
| Production, 3 classifications | 48 | 504 | 1,152 | 3,720 | 2,700 | 3,480 | 9,900 |
| Contingency PSM (if triggered) | 5 | 80 | 160 | 500 | 750 | — | 1,250 |
| Non-production | 6 | 48 | 112 | 480 | 300 | 280 | 1,060 |
| **Grand total** | **59** | **632** | **1,424** | **4,700** | **3,750** | **3,760** | **12,210 (≈ 12.2 TB)** |

| Recording storage (in addition to VM disk) | Per year, example one-year retention | Owner |
|---|---|---|
| Vault (primary site), all three classifications | 12–67 TB | DCE |
| DR Vault (secondary site), all three classifications | 12–67 TB | DCE |
| **Total recording storage** | **24–134 TB** | DCE |

**Table R7 — Storage type by component** (design in [Storage](#storage))

| Component | What it stores | Storage type and format | Tier | Size | NFS, SMB or S3? | Protection |
|---|---|---|---|---|---|---|
| Vault and DR Vault (existing) | Safes: credentials, audit, metadata, recordings | Block (dedicated datastore or SAN LUN), NTFS; separate volumes for the OS, the Vault software and Safe data [CA] | Performance (SSD or flash), low latency | Existing, plus 12–67 TB a year for each copy | Not supported [CA] | Vault encryption [CA]; replication to the DR Vault; daily backup; no array or VM snapshots |
| Vault backup server (existing, *to be validated*) | Backup copy made by CyberArk's replication utility [CA] | Local block, NTFS | Capacity | At least the Vault's data plus a year's growth | Target is local disk [CA]; the enterprise backup then copies it to its own disk, tape or object storage | Enterprise backup policy |
| PSM | OS, CyberArk software, client tools; temporary recordings | Local block, NTFS; recordings on a separate volume | SSD for the recordings volume | 100 + 150 GB | No | Rebuilt from automation; configuration backup |
| PSMP | OS; temporary recordings and workspace | Local block, XFS/ext4 | Standard | 40 + 60 GB | No | As PSM |
| PTA | OS; analytics data | Local block, XFS/ext4 | Standard; SSD preferred for the data volume | 100 + 400 GB | No [CA] | Configuration backup |
| Vault administration VM | OS; administration tools | Local block, NTFS | Standard | 100 GB | No | Rebuilt; configuration backup |
| PVWA, CPM (existing) | OS; application | Local block (unchanged) | — | — | No | Existing |
| Recording archive (Q44) | Recordings after their active period | Outside CyberArk. Recommended: on-premises S3-compatible object storage with object lock (WORM) in each classification; alternatively an archive NAS | Capacity | Set by the retention period (D13) | Yes: the only place object storage applies | Accredited at the classification; legal hold by object lock |
| Software staging | Installers, patches, Ansible artefacts | Ansible controller repository; HTTPS or SMB at build time | — | Small | Build time only, never at runtime | DevSecOps |

**Table R4 — Network resources**

| Item | Each production classification | Production (3) | Contingency | Non-production | Total |
|---|---|---|---|---|---|
| NICs (one per VM) | 16 | 48 | 5 | 6 | **59** |
| IP addresses for VMs | 16 | 48 | 5 | 6 | **59** |
| F5 LTM virtual servers (one IP each): 4 services × 2 sites | 8 | 24 | — | 2 (single site) | **26** |
| **Total new IP addresses** | 24 | 72 | 5 | 8 | **85** |
| F5 DNS wide IPs (`psm`, `psmp`, `psm-cnd`, `psmp-cnd`) | 4 | 12 | — | — (plain DNS records) | **12** |
| DNS A records: VMs | 16 | 48 | 5 | 6 | 59 |
| DNS A records: virtual servers | 8 | 24 | — | 2 | 26 |
| DNS service names: F5 DNS wide IPs (non-production uses its virtual server records) | 4 | 12 | — | — | 12 |
| DNS delegation records: the wide-IP subdomain delegated to the F5 DNS listener at each site | 2 | 6 | — | — | 6 |
| **Total DNS records** | 30 | 90 | 5 | 8 | **103** |
| Firewall flow groups | F1–F22, F27, F28 once; F23–F26 for each wave; F29 only in the F5 DNS fallback; F30 for PTA DR | | | NP1–NP15 | — |
| Inter-site replication bandwidth (Vault to DR Vault) | — | 3–17 Mbit/s average, all classifications | — | — | Network confirms before G2 |

F5 self IP addresses, SNAT addresses, the F5 high-availability network, the F5 DNS listener addresses and
management addresses belong to Network and are not counted here.

**Table R5 — Certificates**

| Certificate | Production | Contingency | Non-production | Total | Issued by |
|---|---|---|---|---|---|
| PSM RDP (node name, plus the wide-IP name in production or the virtual server name in non-production, in the subject alternative names) | 18 | 5 | 2 | 25 | Internal CA |
| PTA (active and DR) | 6 | — | 1 | 7 | Internal CA |
| Syslog TLS (one per new server sending logs to Cribl; existing Vault, PVWA and CPM keep their current log transport) | 48 | 5 | 6 | 59 | Internal CA |
| **Total new certificates** | 72 | 10 | 9 | **91** | |
| PVWA (PKIPN) | Existing PVWA certificates are kept; PKIPN adds the issuing CAs' certificates to the PVWA trust stores (WP33) | | | | — |

**Table R6 — Licence quantities** (amounts are in [Costs](#costs))

| Licence | Production | Contingency | Non-production | Total | Note |
|---|---|---|---|---|---|
| Windows Server: VMs | 24 (18 PSM, 6 Vault administration) | 5 | 3 (2 PSM, 1 Vault administration) | 32 | — |
| Windows Server: core licences if licensed per VM (minimum 8 per VM) | 336 | 80 | 40 | 456 | Procurement confirms the licensing model (per VM or per host) before G1 |
| RHEL subscriptions | 24 (18 PSMP, 6 PTA) | — | 3 (2 PSMP, 1 PTA) | 27 | — |
| RDS CALs (Per User) | 645 | — | 10 | ≈ 655 | 292 PROTECTED, 237 SECRET, 116 OFFICIAL, each including 17 for CND |
| Windows Server CALs | 645 | — | 10 | ≈ 655 | Procurement confirms enterprise agreement coverage |
| F5 LTM virtual servers | 24 | — | 2 | 26 | — |
| F5 DNS module | 1 per classification (12 wide IPs) | — | — | 3 | Availability to be confirmed (Q52) |
| CyberArk PSM, PSMP, PTA entitlement | Per licence model | — | Non-production use | — | Q14 |


## Appendix 2 — Network flows

### Zone-to-zone flow matrix

Every allowed flow between zones. Attachment A turns this into firewall rules (KD3). "Both sites" means
from either site to either site.

| # | From zone | To zone | Ports | Initiated by | Purpose | When |
|---|---|---|---|---|---|---|
| F1 | Z1, Z2 (dedicated administration workstation networks only) | Z3 (PVWA) | TCP 443 | User | PVWA portal, PVWA *Connect* | Before G4 |
| F2 | Z1 (dedicated administration workstation networks only) | Z3 (F5 consumer virtual servers) | TCP 3389, 22 | User | Sessions to the consumer pools | Before G4 |
| F3 | Z2 (dedicated CND workstations only) | Z3 (F5 CND virtual servers) | TCP 3389, 22 | User | Sessions to the CND pools | Before G4 |
| F4 | Z1, Z2 | Z8 (enterprise DNS resolvers), which forward the delegated wide-IP subdomain to the F5 DNS listeners | UDP/TCP 53 | Workstation, then resolver | Resolve wide IPs | Before G4 |
| F5 | Z3 (F5) | Z4a, Z4b, same site | TCP 3389, 22 | F5 (pass-through, SNAT) | Load-balanced sessions to local nodes | Before G4 |
| F6 | Z4a, Z4b (PSMP) | Z3 (PVWA), both sites | TCP 443 | PSMP | Ticket validation for SSH sessions [CA] | Before G4 |
| F7 | Z3 (PVWA) | Z8 (ServiceNow) | TCP 443 | PVWA | Ticket validation | Before G4 |
| F8 | Z3 (PVWA) | Z8 (proxy, then the CAs' CRL/OCSP; in SECRET, the internal CRL distribution point) | Proxy port, then TCP 80 | PVWA | PKIPN revocation checks (D16) | Before G4 |
| F9 | Z3 (PVWA), Z4a, Z4b, Z6 (CPM, PTA), Z9, both sites | Z5 (Vault and DR Vault), cross-site | TCP 1858 | Component | Vault protocol | Before G4 |
| F10 | Z9 (Vault administration VMs), both sites | Z5 (Vault and DR Vault), cross-site | TCP 9022 (to be validated) | Vault administration VM | PARAgent remote administration | Before G4 |
| F11 | Z5 (Vault) | Z5 (DR Vault), cross-site | TCP 1858 | Vault | Replication (existing) | Existing |
| F12 | Z5 | Z6 (PTA) | TCP 6514 (syslog over TLS) if PTA's syslog listener supports TLS in 14.6 *(to be validated; PTA's default listener is TCP/UDP 514 [CA ✓])*; TCP 514 only with a Security-approved exception | Vault | Vault audit, including PSM/PSMP session activity, for analytics | Before G4 |
| F13 | Z8 (domain controllers, or SIEM) | Z6 (PTA) | As decided at G1 (Q37) | Source | Domain controller events for analytics | Before G4 |
| F14 | Z6 (PTA) | Z3 (PVWA) | TCP 443 (to be validated) | PTA | PTA alerts in PVWA | Before G4 |
| F15 | Z4a, Z4b, Z6, Z9 | Z8 (AD) | TCP/UDP 53, TCP/UDP 88, TCP/UDP 389, TCP 464, TCP 636, TCP 445 | Component | Name resolution, Kerberos, DC locator and Group Policy, password change, LDAPS, AD Bridge | Before G4 |
| F16 | Z3, Z4a, Z4b, Z5, Z6, Z9 | Z8 (Cribl) | TCP 6514 (syslog over TLS), or TCP 9997 (Splunk forwarder) | Component | Logging | Before G4 |
| F17 | Z8 (monitoring) | Z3, Z4a, Z4b, Z6, Z9 | Monitoring tool ports (Attachment A) | Monitoring | Health | Before G4 |
| F18 | Z8 (monitoring) | Z3 (F5 management) | TCP 443 (iControl REST), using an F5 Operator role limited to the PAM partition (enable and disable pool members only) | Monitoring | Drain a failed node (R9) | Before G4 |
| F19 | Z8 (F5 DNS) | Z3 (F5 LTM), both sites | TCP 4353 (iQuery) | F5 DNS | Site health for global load balancing (DEC-21) | Before G4 |
| F20 | Z8 (Ansible controller) | Z4a, Z4b, Z6, Z9 | TCP 5986 (WinRM), TCP 22 (2222 on PSMP) | Ansible | Build and configuration | Before G4 |
| F21 | Z4a, Z4b, Z6, Z9 | Z8 (patching, NTP, CRL/OCSP, EDR, backup) | Each service's ports (Attachment A) | Component | Operations. Z5 reaches only NTP and backup | Before G4 |
| F22 | Z4a (consumer PSM, CyberArk administrators only) | Z4a, Z4b, Z6, Z9 | TCP 3389 (PSM, Vault administration VMs), TCP 2222 (PSMP), TCP 22 (PTA) | CyberArk administrator, through PSM | Server administration | Before G4 |
| F23 | Z4a, Z4b (PSM) | Z7 | TCP 3389; TCP 1433 (SQL Server); TCP 5432 (PostgreSQL); TCP 443 (web consoles); other ports from Appendix 5 | PSM | Sessions to targets | Before each wave (G5) |
| F24 | Z4a, Z4b (PSMP) | Z7 | TCP 22 | PSMP | SSH sessions to targets | Before each wave (G5) |
| F25 | Z6 (CPM) | Z7, and Z8 (AD, for domain accounts such as PSMConnect) | The ports each platform needs (for example TCP 445 and RPC for Windows, TCP 22, database ports, LDAPS 636) | CPM | Verify, change and reconcile passwords | Before each wave (G5) |
| F26 | Z1, jump hosts | Z7 | Administrative ports | — | **Denied**, then jump hosts retired | At each wave's enforcement (G6) |
| F27 | Z1 (named monitoring group: auditors and CyberArk operators) to Z4a; Z2 (named CND monitoring group) to Z4b | Z4a, Z4b node addresses | TCP 3389 | Operator, through PVWA *Monitor* | Live monitoring connects to the node that runs the session, not the virtual server [CA] | Before G4 |
| F28 | Z9 (Vault administration VMs) | Z3 (PVWA) | TCP 443 | Vault administration VM | PVWA administration | Before G4 |
| F29 | Z3 (primary-site F5) | Z4a, Z4b at the secondary site | TCP 3389, 22 | F5 | **Only in the fallback without F5 DNS** (R29): the primary virtual servers also balance the secondary nodes | Only if Q52 shows F5 DNS is not available |
| F30 | Z6 (active PTA) | Z6 (DR PTA), cross-site | TCP 27017 (PTA database replication); TCP 22 (file synchronisation) [CA ✓] | PTA | Keeps the DR PTA synchronised. Both PTA servers have static IP addresses and run the same PTA version [CA ✓]; at failover the Vault's syslog destination (F12) is changed to the DR PTA | Before G4 |

No user or session flow runs between Z4a and Z4b, or between Z6 and Z9. The only flow from Z4a to Z4b is
F22, server administration by CyberArk administrators. No flow runs from Z1 or Z2 to Z5, Z6 or Z9, or,
after enforcement, from Z1 or Z2 to Z7.


### Security controls at each trust boundary

| Boundary | Authentication | Encryption | Inspection | Logging |
|---|---|---|---|---|
| Z1/Z2 → Z3 (PVWA) (F1) | Smart card (PKIPN), with revocation checking | TLS 1.2 or later | Not inspected (TLS end to end to PVWA) | PVWA and F5 logs to Splunk |
| Z1/Z2 → Z3 → Z4 (sessions) (F2, F3, F5) | RDP: one-time token from PVWA in the RDP file. SSH: AD plus the PVWA MFA-caching key | RDP TLS (NLA to targets); SSH | F5 pass-through, no decryption | F5 connection log with the client address; PSM/PSMP session log and recording |
| Z1/Z2 → Z4 nodes (live monitoring) (F27) | PVWA *Monitor* permission and the PSMAdminConnect session | RDP TLS | None | PVWA audit; Vault audit |
| Z4/Z6 → Z3 (PVWA) (F6, F14) and Z9 → Z3 (F28) | Component credentials; CyberArk administrator smart-card login | TLS | None | PVWA logs |
| Z3, Z4, Z6, Z9 → Z5 (Vault) (F9, F10) | CyberArk component or administrator credentials | Vault protocol encryption (1858); PARAgent (9022) | Vault firewall | Vault audit to PTA and Splunk |
| Z5 → Z6 (PTA) (F12) | Certificate (syslog TLS) | TLS (6514) | None | PTA and Splunk |
| Z4/Z6 → Z7 (targets) (F23–F25) | Vaulted privileged credential, never shown to the user | RDP TLS, SSH, and TLS for web and database where the target supports it | None | Target logs; bypass use cases in Splunk |
| Z4a → Z4b, Z6, Z9 (administration) (F22) | CyberArk administrator through PSM, with a ticket | RDP TLS, SSH | None | Recorded PSM session; DSOC use case "Vault administration session" |
| Z3 → Z8 (ServiceNow) (F7) | Dedicated integration account, vaulted | TLS | None | ServiceNow validation log to Splunk |
| Z8 → PAM zones (monitoring, Ansible, iControl) (F17, F18, F20) | Service accounts with least privilege (F5 Operator role on the PAM partition only) | TLS, WinRM over HTTPS, SSH | None | Change and access logs to Splunk |
| All PAM zones → Z8 (Cribl) (F16) | Certificate (syslog TLS) or forwarder token | TLS | None | Cribl and Splunk |
| Between classifications | None: no flows | — | — | — |
| Into SECRET (media only) | CDS approval process | As the CDS defines | CDS content checks | CDS records |


### Non-production flows

All within PROTECTED, built in Phase 1 (before G2). The production flows above are prepared during
Phases 2–3 and carry no traffic until the authority to operate (G4). Non-production is a single zone
holding test data only. It uses a dedicated F5
partition and route domain with no route to the production PAM partition.

| # | From | To | Ports | Purpose |
|---|---|---|---|---|
| NP1 | Z1 (testers) | Non-production PVWA | TCP 443 | Portal, PVWA *Connect* |
| NP2 | Z1 (testers) | Non-production F5 virtual servers | TCP 3389, 22 | Test sessions |
| NP3 | Non-production F5 | Non-production PSM and PSMP | TCP 3389, 22 | Load-balanced sessions |
| NP4 | Z1 (named testers) | Non-production PSM and PSMP node addresses | TCP 3389 | Live monitoring tests |
| NP5 | Non-production PSMP | Non-production PVWA | TCP 443 | Ticket validation |
| NP6 | Non-production PVWA | Z8 non-production ServiceNow (Q42) | TCP 443 | Ticket validation |
| NP7 | Non-production PVWA | Z8 proxy, then the CAs' CRL/OCSP | Proxy port, then TCP 80 | PKIPN revocation checks (WP33 tests here first) |
| NP8 | Within the zone: PSM, PSMP, PVWA, CPM, PTA, Vault administration VM | Non-production Vault | TCP 1858; TCP 9022 from the Vault administration VM | Vault protocol, PARAgent |
| NP9 | Within the zone: non-production Vault | Non-production PTA | TCP 6514 | Vault audit for analytics |
| NP10 | Z8 (domain controllers, or SIEM) | Non-production PTA | As decided at G1 (Q37) | Domain controller events |
| NP11 | Within the zone: PTA | Non-production PVWA | TCP 443 | PTA alerts |
| NP12 | Within the zone: PSM, PSMP, CPM | Test targets | As F23–F25 | Test sessions and rotation |
| NP13 | All non-production servers | Z8 (AD, Cribl, NTP, patching, EDR, backup) | As F15, F16 and F21 | Directory, logging to the Splunk test index, operations |
| NP14 | Z8 (monitoring, Ansible) | All non-production servers | As F17 and F20 | Health, build and configuration |
| NP15 | Within the zone: Vault administration VM (through non-production PSM) | Non-production servers | As F22 | Server administration |


## Appendix 3 — Workstream detail

What each team does, and how its work is accepted. The summary is in
[Workstream commitments](#workstream-commitments).

| Team | Tasks | Accepted when |
|---|---|---|
| Data Centre Engineering | Provide the 6 non-production VMs within 4 weeks of the start of Phase 1, and 16 VMs per classification (6 PSM, 6 PSMP, 2 PTA (active at the primary site, DR at the secondary), 2 Vault administration VMs, one per site) by G4, all requested in Phase 0; hold capacity for 5 contingency PSM; split pools across sites with host anti-affinity; expand Vault and DR Vault storage and state the lead time before G1; apply the backup policy. Provide local block storage to Table R7 (no NFS or SMB mounts on CyberArk servers), and confirm the storage platform and headroom of the existing Vault, DR Vault and backup server (Q59). | VMs to the build sheet; placement evidence; backups configured |
| Network | Provide IP addresses and DNS records; implement the flows in Appendix 2 at the gates in KD3, target flows before each wave, and bypass blocks and jump host retirement at each enforcement; build the F5 LTM virtual servers and F5 DNS wide IPs as designed in [Sites, high availability and load balancing](#sites-high-availability-and-load-balancing), with delegation from enterprise DNS; confirm replication bandwidth before G2. Firewall effort assumes 30–60 target networks and is re-based on the inventory at G1. | Every rule flow-tested; HA-01, HA-02, HA-04 and HA-05 pass in non-production and HA-03 in the PVT; bypass tests blocked and alerted |
| Windows Platform | Provide the Windows Server 2022 SOE in all three classifications (readiness confirmed at G1); allow the RDSH role, CyberArk hardening and AppLocker, recording each deviation for Security; patch monthly with drain. | PSM installs and hardens on the SOE in non-production |
| Linux Platform | Confirm the RHEL 8 SOE (8.8 or later, minimal for PTA) before G1 and raise the RHEL 8 concession; plan the RHEL 9 uplift before May 2029; allow PSMP's `sshd` changes, with server administration on port 2222 from PSM and Ansible only; apply target `sshd` restrictions at each enforcement; patch monthly with drain. | PSMP and PTA install cleanly; SSH bypass attempts rejected |
| Identity | Create the PSM OU and link the hardening GPO, filtering conflicting GPOs; create PSMConnect and PSMAdminConnect as domain accounts rotated by CPM (choice confirmed by G2); provide RD Licensing in Per User mode (Q38); confirm UPN mapping for PKIPN; create LDAP bind, CPM and PTA accounts; delegate password reset and unlock to CPM; align and hand over emergency accounts under a break-glass standard issued before G2; apply target GPOs at each enforcement; fix the sub-CA GPO before G3; place the DSRM and emergency domain admin credentials into Tier 0 custody; inventory privileged group membership and remove standing personal members wave by wave, with monthly attestation (KD38). | AD changes tested in non-production before G2 and applied in production before G4; GPOs pass bypass tests |
| PKI | Issue server certificates (PSM RDP with node and wide-IP names, PTA, syslog TLS); provide the CA certificates and CRL/OCSP addresses for every issuing CA used for smart cards; provide the renewal procedure; support the sub-CA fix. | Chains validate; no non-root certificate in Trusted Root on new servers |
| Procurement | Confirm quantities and licence models before G1; order long-lead items before G1 and the rest before G2; confirm Windows Server CAL coverage and CyberArk entitlement (Q14). | Non-production licences before the Phase 1 build; production licences before G4 |
| ServiceNow team | In non-production, then each instance: integration user and ACLs; eligibility flag and 5-minute job; test tickets in every state; emergency support and retrospective tickets; CMDB registration, assignment groups, incident categories; a standard change template for waves. Confirm the service tier (Q42) and the API load (one call per session launch, 540 users). CI matching and CMDB verification only if added at G2. | Every ticketing test passes in non-production and each classification |
| SIEM and DSOC | Build Cribl routes and Splunk indexes, sourcetypes and the CyberArk add-on (SECRET copy through the CDS), TLS on every hop; build dashboards before G3. DSOC writes a runbook for each use case with severity, triage target and 24x7 or business-hours handling (approved at G4). | Each use case fires and is triaged |
| Monitoring and Control | Monitor PSM, RDS, PSMP (`psmpsrv`, `sshd`, AD Bridge), PTA, Vault administration VMs and non-production; sessions per node (alert at 42), CPU, RAM, disks; F5 drain; certificate expiry 60 days ahead. | Each alert reaches its support group |
| DevSecOps | Provide the Ansible environment (offline in SECRET), using CyberArk's published roles once the CyberArk team validates them against 14.6; support bulk onboarding through the REST API; provide EDR exclusions, AppLocker policy, scanning and patching that keeps hardening intact; hand over automation at G7. | Any node rebuilds from automation; scans clean or exceptions approved |
| Security | Review the HLD and LLD; submit the risk assessment and system security plan for each classification with the LLDs (G2), for acceptance before non-production testing ends (G3); complete the privacy assessment and notice before Wave 1; approve the session policy and the emergency path ([Ticketing](#ticketing)) at G1; commission the penetration test of the PROTECTED non-production environment before G3, and a configuration review of each classification at its PVT; approve concessions and PTA automatic responses; review a sample of administrator sessions monthly; approve the break-glass tiering, custodians and Tier 1 list; validate the ISM mapping and produce the control responsibility matrix. | Authority to operate before any production installation in each classification; critical and high findings closed or accepted |
| Test team | Write the strategy and plans before G2; define test users, targets and tickets; run every test area in non-production; provide load-generation tooling; issue the test summary report (G3) and a PVT report for each classification (G5). | Exit criteria met |
| Service Operations and Records management | Define the support model (L1 Service Desk, L2 Security Operations 24x7, L3 CyberArk team); create assignment groups, categories and KB articles; deliver training; run hypercare; register servers in the CMDB; accept the service at G7. Records management approves the recording procedure, names the archive with Security (Q44) and obtains the retention period (D13). | Hypercare exit and acceptance criteria met |
| Backup | Back up the configuration of every new server, including non-production (CyberArk configuration, PTA configuration, administration tools), with 30-day retention. | A configuration restore is tested for each role |
| Consuming teams and CND | Return the inventory (Appendix 5) within 4 weeks; name an accountable owner for every account and sign the dependency checklist before rotation; nominate UAT testers; agree change windows; raise concessions. | UAT passes; checklists signed |
| Project management | Run the gates; keep the registers; prepare CAB submissions; report monthly to the steering group and fortnightly to leads; re-baseline effort at G1; deliver the closure report. | Closure report accepted |
| CyberArk team | Design; build every CyberArk component; run the break-glass tiering (KD13, KD33); onboard accounts; support testing; write runbooks and as-built records; supply every other team's inputs on time. Peak demand of 3–4 engineers is met with Professional Services. | Its key deliverables accepted |

## Appendix 4 — Work packages and RACI

Effort in person-days for all three classifications and non-production; where several teams work on a
package, each team's share is shown.

| WP | Work package | Owner | Supporting | Depends on | Gate | Effort (d) |
|---|---|---|---|---|---|---|
| WP01 | Discovery: Appendix 5 inventories, user inventory, wave plan | CyberArk | Consuming teams, CND | — | G1 | CyberArk 15–25; consuming teams 2–3 per team (12–30); CND 2–3 |
| WP02 | HLD, LLDs, decision records, architecture forum submissions (KD1, KD4) | CyberArk | Security, Network | WP01 | G1, G2 | CyberArk 30–45 |
| WP03 | Security risk assessments, system security plans, privacy impact assessment, penetration test coordination, accreditation submissions, concession approvals (KD5, KD16, KD18, KD19, KD34) | Security | CyberArk | WP02 | G2 (risk assessment and system security plan), G3 (penetration test), G4 (authority to operate) | Security 30–55; CyberArk 8–12 |
| WP04 | Procurement: capacity, CALs, licences, RHEL, client tools (KD7, KD21) | Procurement | CyberArk, DCE | WP02 | G2 (non-production); G4 (production) | Procurement 6–12; CyberArk 2–3 |
| WP05 | VM provisioning (up to 59) and placement; Vault storage expansion | DCE | — | WP04, WP06 | G2 (non-production); G4 (production) | DCE 35–60 |
| WP06 | Windows Server 2022 SOE readiness and SOE; confirmation of the RHEL 8 SOE for PSMP and PTA | Windows Platform | Linux Platform, CyberArk | WP02 | G1 (readiness), G2 | Windows 14–28; Linux 3–6; CyberArk 3–5 |
| WP07 | IP addresses, DNS, component firewall flows, including non-production (KD3) | Network | CyberArk | WP02 | G1 (non-production flows), G4 (production component flows) | Network 16–24 |
| WP08 | Load balancing: VIPs, persistence, health checks, drain integration (KD22) | Network | Monitoring and Control, CyberArk | WP05, WP07 | G2 (non-production); G5 (production; HA-03 in the PVT) | Network 14–21 |
| WP09 | AD: OUs, GPOs, service accounts, delegations, RD Licensing, break-glass review (KD7, KD21) | Identity | CyberArk | WP02 | G2 (non-production); G4 (production) | Identity 14–21 |
| WP10 | PKI certificates (PKI); the sub-CA GPO fix (Identity) and the PVWA certificate fixes (CyberArk) (KD8) | PKI | Identity, CyberArk | WP02 | G2 | PKI 7–12; Identity 2–3; CyberArk 1–2 |
| WP11 | Ansible environment (all classifications, offline in SECRET) and playbooks (KD41) | DevSecOps | CyberArk | WP06 | G2 | DevSecOps 20–32; CyberArk 5–8 |
| WP12 | PSM build and configuration: 18 nodes, plus contingency nodes when triggered (KD21, KD31) | CyberArk | DevSecOps | WP05–WP11, WP30 | G4 (start); G5 (complete) | CyberArk 28–42 |
| WP13 | PSMP build and configuration: 18 nodes (AD Bridge, MFA caching, host keys, ticket prompt) (KD21) | CyberArk | Identity | WP05–WP11, WP30 | G4 (start); G5 (complete) | CyberArk 22–35 |
| WP14 | Not used: the HTML5 Gateway is not included (DEC-06) | — | — | — | — | 0 |
| WP15 | PTA deployment and integration: 6 production nodes (active and DR) and 1 non-production (KD24) | CyberArk | Identity, SIEM | WP05, WP06, WP11 | G4 (start); G5 (complete) | CyberArk 17–33 |
| WP16 | ServiceNow integration in non-production and three instances, including validation logic and the PSMP ticket path (KD9, KD25) | ServiceNow | CyberArk, Security | WP02, WP30 | G3 (non-production); G5 (production) | ServiceNow 25–40; CyberArk 12–18 |
| WP17 | Hardening, AppLocker, EDR exclusions, scanning | DevSecOps | CyberArk | WP06, WP11 | G3 | DevSecOps 14–21; CyberArk 4–6 |
| WP18 | SIEM: Cribl, Splunk, dashboards (KD10, KD26) | SIEM | CyberArk | WP30, WP12–WP15 | G3 (non-production); G5 (production) | SIEM 28–50; CyberArk 4–6 |
| WP19 | DSOC use cases and runbooks (KD10, KD26) | DSOC | SIEM, CyberArk | WP18 | G5 (core), first G6 (full) | DSOC 14–28; CyberArk 2–4 |
| WP20 | Monitoring and alerting (KD11, KD27) | Monitoring and Control | CyberArk | WP30, WP12–WP15 | G3 (non-production); G5 (production) | Monitoring and Control 11–21; CyberArk 2–4 |
| WP21 | Standard connection components and client tools, tiers T0–T1 (KD12, KD32): 15–25 components × 1–2 days, re-based from the Attachment H returns at G1 | CyberArk | DevSecOps | WP30 | G3 (non-production); each G5 | CyberArk 15–50 |
| WP22 | Platforms, Safes, RBAC, CPM and reconcile policies (KD12, KD32): 20–30 platform types × 1–1.5 days = 20–45, plus 10 for the Safe and RBAC model | CyberArk | Identity, account owners | WP02 | G2 (model), G5 | CyberArk 30–55 |
| WP23 | Account onboarding waves, including break-glass and native application credentials (KD36) | CyberArk | Account owners, Identity, Network | WP21, WP22, WP24, WP29 | G5 (start); G6 (complete) | CyberArk 0.05–0.15 per account (bulk) + 0.5–1 per non-standard application; account owners 1–2 per team (6–20); CND 1–2 |
| WP24 | Target firewall flows for each wave (KD3) | Network | CyberArk | WP01, WP07 | G5 (before each wave) | Network 22–42 |
| WP25 | Enforcement: bypass blocks and jump host retirement (Network), Windows target GPOs (Identity), Linux `sshd` restrictions (Linux Platform) (KD37) | Network | Identity, Linux Platform, CyberArk | WP23, WP18, WP19 | G6 | Network 14–24; Identity 8–14; Linux 6–12; CyberArk 4–6 |
| WP26 | Non-production testing: smoke, functional, ticketing, security, HA, Vault failover, DR, performance, logging, UAT rehearsal; test summary report (KD6, KD15, KD17) | Test | CyberArk, all teams | WP30, WP16–WP20 (non-production) | G2 (plans), G3 (test summary report) | Test 50–80; CyberArk 20–30; consuming teams 1–2 per team (6–20); CND 1–2 |
| WP27 | Service transition: runbooks, KB, training, communications, hypercare, CMDB, upgrade procedure, operational acceptance (produces KD29, KD35, KD39; supports KD13, KD40, KD42, KD43, KD44) | Service Operations | CyberArk | WP26 | G5, G7 | Service Operations 14–21; CyberArk 11–17 |
| WP28 | Vault administration VMs: 6 production (one per site in each classification) and 1 non-production (KD23) | CyberArk | DCE, Network, DevSecOps | WP05, WP11 | G5 | CyberArk 8–13 |
| WP29 | Credential dependency discovery before each wave (services, scheduled tasks, scripts, application configuration files, agents; CPM usages) | CyberArk | Account owners | WP01 | G5 | CyberArk 10–20; consuming teams 1–2 per team (6–20); CND 1–2 |
| WP30 | Non-production environment on the existing non-production Vault, PVWA and CPM: build, and maintenance until G7 (KD7) | CyberArk | DCE, Network, Identity, ServiceNow, SIEM | WP05, WP07, WP09, WP11 | G2 (ready for testing) | CyberArk 15–25 |
| WP31 | Configuration backup of the new servers | Backup | CyberArk | WP05 | G3 (non-production); G5 (production) | Backup 3–6 |
| WP32 | Recording lifecycle procedure: retention, archive, disposal, legal hold (KD14) | Records management | CyberArk, Security | WP02, D13 | G5 | Records 3–5; CyberArk 1–2 |
| WP33 | PVWA certificate login (PKIPN) in production: trust stores, IIS client-certificate configuration, revocation through the proxy, issuer settings and LDAP UPN mapping on the 12 production PVWA nodes and non-production, following the *PVWA Certificate Authentication (PKIPN) Guide* (KD8, KD28) | CyberArk | PKI, Network, Identity | WP10, D16 | G5 (first wave in each classification) | CyberArk 15–25; PKI 2–4; Network 2–4; Identity 1–2 |
| WP34 | Break-glass tiering: Tier 0 and Tier 1 register, offline escrow and custody, internal emergency users, outage runbooks and tests (KD13, KD33) | CyberArk | Security, Identity | WP02, WP28 | G3 (tested); Wave 1 G5 | CyberArk 8–12; Security 3–5; Identity 2–4 |
| WP35 | Standing privilege removal: privileged group inventory, removal per wave, time-bound access, attestation, alerts (KD38) | Identity | CyberArk, Security, SIEM | WP01, WP09 | Each G6 | Identity 10–18; CyberArk 4–8; Security 2–3 |
| WP36 | Production verification test in each classification: installation verification, smoke test, site failover, Vault DR failover, backup recovery, configuration compliance scan (KD30) | Test | CyberArk, Network, Security | WP12, WP13, WP15, WP26; G4 | First G5 in each classification | Test 8–12; CyberArk 6–10; Network 2–4 |
| WP37 | Custom connectors and CPM plugins (tiers T2–T3 and custom CPM plugins, Attachment H): build, security review, packaging into Ansible, testing in non-production; planning allowance outside the firm totals until the returns are in | CyberArk | Application owners, Security, DevSecOps | WP01 (Attachment H returns), WP30 | G3 (tested); each G5; later waves for deferred items | Allowance: CyberArk 25–100 (3–6 custom connectors and 2–4 custom CPM plugins); application owners 1–3 per application; re-based at G1 |
| — | Project management, gates, registers, CAB submissions, closure (KD2, KD20, KD45) | Project manager | All | — | All | Accelerated about 190 (0.8 FTE × 13 months); standard about 198 (0.6 FTE × 18 months), at 18.3 working days a month |

**Onboarding example.** Replace these numbers with the Appendix 5 totals at G1. The example volume is
2,000 accounts and 20 non-standard applications.
- Standard plan: 2,000 accounts × 0.1 d = 200 d, plus 20 applications × 0.75 d = 15 d, for about
  **215 d**.
- Accelerated plan, discovery-led: 2,000 × 0.05 d = 100 d, plus 15 d, for about **115 d**.
- In both plans, account owners spend 1–2 days per team on verification (included in the consuming-team effort).

**Critical path (accelerated plan):**
1. WP01 → WP02 (HLD, G1)
2. WP05, WP06, WP07 (non-production) → WP30 (non-production build) → WP02 (LLDs, G2); WP33 (PKIPN)
   runs in parallel
3. WP26 (non-production testing and test summary report, G3) → WP03 (authorities to operate, G4,
   4 weeks after G3); production infrastructure is prepared in parallel
4. WP12, WP13, WP15 (production build, all classifications) → WP36 (PVT) → WP29 → WP24 → WP23 (Wave 1,
   G5) → further waves
5. WP25 (G6) → WP27 (G7)

In the standard plan, production infrastructure is prepared only after G3, and the SECRET and OFFICIAL
builds wait for PROTECTED Wave 1.

**RACI** (R responsible, A accountable, C consulted, I informed; one A per row):

| Activity | CyberArk | PM | DCE | Network | Identity / PKI | Platform | DevSecOps | ServiceNow | SIEM / DSOC | M&C | Security | Test | Service Ops | Records | Procurement | Consuming teams and CND |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Design (HLD, LLD) | A/R | I | C | C | C | C | C | C | C | C | C | C | I | I | I | I |
| Procurement | C | C | C | — | — | — | — | — | — | — | — | — | — | — | A/R | — |
| VMs and storage | C | I | A/R | — | — | — | — | — | — | — | — | — | — | — | C | — |
| Network flows, load balancing and jump host retirement | C | I | — | A/R | — | — | — | — | — | C | C | — | — | — | — | C |
| PKIPN in production | A/R | I | — | R | R | — | — | — | — | — | C | C | — | — | — | I |
| AD and PKI | C | I | — | — | A/R | — | — | — | — | — | C | — | — | — | — | — |
| SOE and patching | C | I | — | — | — | A/R | C | — | — | — | C | — | I | — | — | — |
| Automation and hardening | R | I | — | — | — | C | A/R | — | — | — | C | — | I | — | — | — |
| Build and configuration | A/R | I | C | C | C | C | C | — | — | — | C | I | — | — | — | — |
| Non-production environment | A/R | I | R | R | R | C | C | R | R | C | I | C | I | — | — | C |
| Ticketing | R | I | — | C | — | — | — | A/R | I | — | C | C | I | — | — | I |
| Logging and use cases | C | I | — | — | — | — | — | — | A/R | — | C | C | I | — | — | — |
| Monitoring | C | I | — | C | — | — | — | — | — | A/R | — | C | C | — | — | — |
| Accreditation and privacy | C | I | — | — | — | — | — | — | — | — | A/R | C | I | C | — | I |
| Testing | R | I | C | C | C | C | C | R | R | C | R | A/R | C | — | — | R |
| Onboarding and rotation | A/R | I | — | R | R | — | — | — | I | — | I | C | I | — | — | R |
| Enforcement | R | I | — | A/R | R | R | — | — | C | — | C | C | I | — | — | C |
| Communications and training | R | C | — | — | — | — | — | — | — | — | C | — | A/R | — | — | I |
| Service transition and operational acceptance | R | C | — | — | — | — | — | C | C | C | I | I | A/R | — | — | I |
| Recording lifecycle procedure | R | I | — | — | — | — | — | — | — | — | C | — | C | A/R | — | — |
| Gates, registers, CAB submissions, closure | C | A/R | I | I | I | I | I | I | I | I | C | C | C | I | I | I |


## Appendix 5 — Account inventory template

An account is one privileged login that CyberArk will store, rotate and use for sessions: a username,
plus its password or SSH key, on one target. Examples:
- the local `Administrator` on each Windows server;
- `root` on each Linux server;
- the local administrator on each network device;
- `sa` or `sys` on each database;
- the built-in administrator of each application;
- emergency domain administrator accounts.

For example, ten Linux servers, each with `root`, are 10 accounts. Personal day-to-day user accounts are
not onboarded, and application service accounts are out of scope ([Exclusions](#scope)).

Teams complete this template on **their own team tab** of the
[intake workbook](attachment-h-intake-workbook.xlsx): one workbook is shared by every consuming team, and
each row covers one application and one type of admin account, following
[Attachment H](attachment-h-application-integration.md). "Servers or instances" × "accounts on each"
gives the account count below; the team contact is the owner. The workbook works out, for every row,
whether a custom connector or CPM plugin is needed and whether the client can run on a multi-user PSM
server, and gathers every team's rows on its *CyberArk summary* tab.

| Team | Target type | Number of targets | Privileged account(s) per target | Accounts (= targets × accounts per target) | Break-glass? | Can it be rotated natively? | Password used by services, tasks, scripts or agents? | Client tool needed on PSM | Test target for non-production | Owner |
|---|---|---|---|---|---|---|---|---|---|---|
| Example: Platform | Windows servers | 120 | local Administrator | 120 | Yes | n/a | Check services and tasks | RDP | `win-test-01` | Name |
| Example: Platform | Linux servers | 200 | root | 200 | Yes | n/a | Check scripts | SSH | `lnx-test-01` | Name |
| Example: Network | Switches and routers | 80 | local admin | 80 | Yes | Yes (CPM plugin) | No | SSH / web | Lab switch | Name |
| Example: DBA | SQL Server instances | 40 | sa | 40 | Yes | Yes | Check application configuration files | SQL Server Management Studio | `sql-test-01` | Name |
| Example: DBA | PostgreSQL instances | 20 | postgres | 20 | Yes | Yes | Check application configuration files | pgAdmin | `pg-test-01` | Name |
| Example: Application team | Application X | 1 | built-in admin | 1 | Yes | No (concession) | No | Browser | Test instance | Name |

**When to return it.** Return the template within 4 weeks of the start of Phase 0 under the accelerated
plan, or by the end of Phase 0 under the standard plan.

**How precise to be.** Estimates to the nearest 10 accounts are enough for sizing. Exact counts are
needed before each wave's G5. The returns set the onboarding effort (WP23), the platforms and connection
components needed (Attachment F), the custom integration effort (WP37), the target flows, and the firewall
volume.

## Appendix 6 — Options considered

**Direct RDP options.** DEC-01 chose N1.

| Option | How | Ticket enforced | Notes |
|---|---|---|---|
| N1. PVWA *Connect* with RDP file | Native client launched by PVWA after the ticket check | Every session | **Chosen** |
| N2. Access request, then native connection string | Approved request with a ticket, then mstsc directly | Once per request window, if PSM honours it (to be validated) | Not chosen |
| N3. Ticket in the connection string or PSM prompt | Ticket on the direct path | Every session, if supported (to be validated) | Not chosen |
| N4. Direct path with detection only | Splunk flags sessions without a ticket | After the fact | Not chosen |

**ITSM options.** DEC-02 chose I1.

| Option | Description | Status |
|---|---|---|
| I1. ServiceNow, using CyberArk's integration | Live validation at connect time | **Chosen** |
| I2. SM9, using CyberArk's HP Service Manager integration | Historical HPSM integration; support in 14.6 is unverified | Not chosen |
| I3. A mix for each classification | ServiceNow where available, SM9 elsewhere | Not chosen |
| I4. Custom plugin or broker | An internal service that answers "is ticket X valid for user Y and target Z" | Kept as the fallback for target CI matching ([Ticketing](#ticketing)) |
| I5. ITSM-initiated access | ServiceNow grants time-boxed access through the CyberArk REST API | Not chosen |
| I6. Format check plus later reconciliation | No live lookup; reconciliation in Splunk | Not chosen |

**PSMP fallbacks.** These are used only if the non-production test of the PSMP ticket path fails; the
architecture forum selects one at G2.
- **P1:** an access request in PVWA first.
- **P2:** SSH launched from PVWA *Connect* through PSM-SSH. Users lose their native SSH client.
- **P3:** a reason only, reconciled in Splunk. This is a concession.

**Load balancing options.** DEC-21 proposes L-C.

| Option | Description | Status |
|---|---|---|
| L-A. DNS load balancing only | Round-robin DNS across nodes | Not chosen: no health checks, drain or connection logging |
| L-B. One F5 LTM virtual server across both sites | Pool spans sites | Not chosen: cross-site session traffic; site failure depends on one LTM pair |
| L-C. F5 DNS across sites with a local F5 LTM at each site | DNS-based site selection, as CyberArk recommends [CA], with local health checks, drain and logging | **Proposed** (DEC-21) |

## Appendix 7 — Decision trail

### Answered questions

| # | Answer |
|---|---|
| Q1 / Q2 | Each classification has 4 PSM + 4 PSMP for consumers and 2 PSM + 2 PSMP for CND. Originally production only; a non-production environment in PROTECTED was added by Q47. |
| Q3 | Design to 14.6, including upgrade and lifecycle, with the same version in each load-balanced pool. |
| Q4 | All target types are in scope. Onboarding covers all accounts, platforms, Safes, CPM/reconcile, connection components and AD changes; break-glass accounts; and native rotation of application credentials where a CPM plugin or the application's API supports it. |
| Q5 | PVWA *Connect* (native RDP client after the ticket check) and native PSMP SSH; full load-balancing design. |
| Q6 | Build PSM new on Windows Server 2022, rather than Windows Server 2019 (DEC-03). |
| Q7 | Include the RDS CAL model and quantities. |
| Q8 | Full recording lifecycle; the records authority sets the retention period (D13). |
| Q9 | Files are transferred into SECRET through the cross-domain solution (CDS). |
| Q10 | PTA must be included (DEC-05). |
| Q11 | CyberArk → Cribl → Splunk → DSOC, with monitoring, dashboards, alerts and use cases. |
| Q12 | The change is Major. |
| Q13 | Withdrawn. |
| Q16 | The HTML5 Gateway was optional (DEC-06); Q20 then removed it from this change. |
| Q17 | Check-out and check-in for every break-glass account (DEC-10). |
| Q18 | Ansible automation where supported (DEC-11). |
| Q19 | 250 users in PROTECTED, 200 in SECRET and 90 in OFFICIAL, with 2–4 sessions each. |
| Q20 | The HTML5 Gateway is not required at the moment. There are 15 CND analysts, who use all three classifications. |
| Q21 | Database clients are needed for Microsoft SQL Server and PostgreSQL: SQL Server Management Studio and pgAdmin. |
| Q22 | There is no existing PSM; sizing is CyberArk-based. |
| Q23 | Each classification's PVWA can reach its ServiceNow instance. CMDB data must be verified before CI matching is used (Q50). |
| Q24 | PTA is a single node without high availability. Superseded on 2026-12-07: a passive DR PTA is added (DEC-05). |
| Q25 | Each classification has two sites, primary and secondary. |
| Q26 | Existing jump hosts are retired after enforcement. |
| Q27 (part) | There are more than 5 consuming teams. The exact number remains open ([Open questions](#open-questions)). |
| Q28 | F5 load balancers. |
| Q29 | OFFICIAL is in scope. |
| Q30 | ServiceNow is used in each classification. |
| Q31 | Option N1 (DEC-01). |
| Q32 | OFFICIAL has two sites, primary and secondary, and CND pools. |
| Q33 | Not known. The IA assumes that target CI matching is not available (A15). |
| Q34 | One Vault administration VM per classification, administering the Vault and the DR Vault. Superseded on 2026-11-25: two per classification, one at each site (DEC-07). |
| Q35 | The current state is accurate, except that PVWA certificate login (PKIPN) has been tested only in development. Bringing it into production is in scope (DEC-20, WP33). |
| Q36 (part) | Each classification has 4 PVWA nodes (2 per site) and 2 CPM servers (1 per site). Current load remains open. |
| Q39 | The existing non-production Vault, PVWA and CPM are reused (A16). |
| Q41 | Eligible ticket types: Incidents, Problem tasks, Service Requests and Standard Change tasks. |
| Q43 | PSM servers are domain-joined in a dedicated OU, and AD Bridge is supported. The current Linux SOE is RHEL 8, which is used (DEC-19). |
| Q45 (part) | The accreditation lead time is 4 weeks. The project management team engages the accreditation authority. |
| Q46 | Support is 24x7; the Security Operations team provides L2. |
| Q47 | Build a non-production PSM/PSMP/PTA environment in PROTECTED (DEC-17). |
| Q48 | Name governance bodies by generic role; do not name an accreditation framework. |
| Q49 | Recommend the accelerated plan (DEC-18). |


### Superseded and withdrawn items

| Item | Was | Now |
|---|---|---|
| DEC-05 (2026-11-25) | One PTA per classification, no high availability | Revised 2026-12-07: a passive DR PTA is added at the secondary site |
| DEC-13 | External load balancer instead of DNS load balancing | Withdrawn; replaced by DEC-21 |
| DEC-07 (original) | One Vault administration VM per classification | Two, one per site (revised 2026-11-25) |
| DEC-06 (original) | HTML5 Gateway optional, decided at G1 | Not included (Q20) |
| Former KD4 (v0.17 numbering) | HTML5 Gateway decision and build | Closed by DEC-06; WP14 unused |
| A3, A8, A12 | No existing PSM; Cribl and Splunk per classification; jump hosts retired at enforcement | Confirmed and closed (Q22, Q11, Q26) |

### Deliverable renumbering (v0.21)

In v0.21 every build, configuration and integration has a non-production deliverable, proven by the
non-production tests before the authority to operate, and a production deliverable, built only after
it. Some v0.17 deliverables are therefore split in two, and the interim v0.18–v0.20 numbering is
superseded. Comments that cite v0.17 numbers map as follows; elsewhere, including the version history,
this document uses v0.21 numbers.

| v0.17 | v0.21 | v0.17 | v0.21 | v0.17 | v0.21 | v0.17 | v0.21 |
|---|---|---|---|---|---|---|---|
| KD1 | KD21 | KD2 | KD22 | KD3 | KD24 | KD5 | KD9, KD25 |
| KD6 | KD10, KD26 | KD7 | KD11, KD27 | KD8 | KD12, KD32 | KD9 | KD36 |
| KD10 | KD37 | KD11 | KD14 | KD12 | KD15 | KD13 | KD39 |
| KD14 | KD42 | KD15 | KD23 | KD16 | KD1 | KD17 | KD4 |
| KD18 | KD2 | KD19 | KD3 | KD20 | KD5 | KD21 | KD18, KD34 |
| KD22 | KD6 | KD23 | KD7 | KD24 | KD7, KD21 | KD25 | KD29 |
| KD26 | KD8 | KD27 | KD13 | KD28 | KD31 | KD29 | KD41 |
| KD30 | KD16 | KD31 | KD17 | KD32 | KD19 | KD33 | KD20 |
| KD34 | KD35 | KD35 | KD40 | KD36 | KD43 | KD37 | KD44 |
| KD38 | KD45 | KD39 | KD8, KD28 | KD40 | KD13, KD33 | KD41 | KD38 |

### Stakeholder review record

Four reviews found the issues below, each of which is addressed in the document: an independent review
of v0.8 read as each stakeholder group would read it; an architect-level review of v0.11; a final review
of v0.12; and a best-practice review of v0.12–v0.17 against industry and government guidance.

| Group | Finding | Resolution |
|---|---|---|
| Architecture forum | No design approval path; no non-production; load balancing without a decision; figures disagreed with the text | Gates G1, G2; KD1, KD2, KD4; non-production (DEC-17); DEC-21; figures redrawn |
| Network and security architects | Zones, sites and flows unclear; F5 as gateway; resolver-keyed DNS persistence; Vault administration co-located with CPM | Zones Z1–Z9; site placement; flows F1–F29; SNAT with logging; no DNS persistence (LTM persistence kept); Z9 |
| Security and accreditation | No accreditation gate; privacy; emergency path vague; segregation of duties | G4; KD5, KD16, KD18, KD19, KD34; emergency path defined; R24–R26 |
| ServiceNow | Eligible tickets, requester, service tier undefined | Ticketing section; Q41, Q42; R22 |
| Funding approver | Totals not reproducible; no recommendation; schedules ignored gates | Effort rebuilt from work packages; DEC-18; schedules rebuilt with gates |
| Service Operations, test team, consuming teams | No acceptance, hypercare or test criteria; unclear accountability | Delivery plan criteria; test approach; account owners accountable |
| Best-practice review | Break-glass stored inside CyberArk; no numeric RTO/RPO; standing privilege; privileged workstations not stated; Tier 0 sessions on shared pools | Break-glass tiering (DEC-22, DEC-23); numeric targets; DEC-24; A18 and F1–F3; DEC-26 and R33 |
| All readers | Too long; repeated facts; fragments | v0.12: main body for decisions and design; detail in appendices; one home for each fact |

## Appendix 8 — Version history, glossary and references

### Version history

| Version | Date | Change |
|---|---|---|
| 0.1–0.8 | 2026-11-20 to 23 | Outline; sponsor answers; restructure; effort build-up; accelerated option; tone review |
| 0.9 | 2026-11-24 | Stakeholder review: gates, design and assurance deliverables, non-production, recommendation, effort and schedule rebuilt |
| 0.10 | 2026-11-25 | Answers applied: no HTML5, 15 CND users, F5, two sites, RHEL 8, PKIPN in scope, eligible tickets, 4-week accreditation lead time |
| 0.11 | 2026-11-25 | Network and security design: zones, sites, flow matrix, trust boundaries, F5 LTM and DNS, second Vault administration VM, resource summary |
| 0.12 | 2026-11-25 | Baseline rewrite for review: main body cut to decisions and design with detail in appendices; each fact stated once; professional diagrams generated from `tools/build_diagrams.py`. Diagram style accepted by the sponsor as the standard (2026-11-25). Issued for stakeholder review with four owned items open: funding envelope, Vault RTO/RPO, Q15, Q45 |
| 0.13 | 2026-11-30 | Break-glass tiering model: new design section and Figure 10, DEC-22, DEC-23, KD13, KD33, WP34, R30, R31, Q53–Q55; ISM mapping and control responsibility; effort updated |
| 0.14 | 2026-11-30 | Numeric RTO and RPO targets for every component; backup, restore and DR test cadence; replication lag monitoring; industry practices table |
| 0.15 | 2026-11-30 | No standing privilege: DEC-24, KD38, WP35, R32, Q56; use cases and G6 criteria; effort updated |
| 0.16 | 2026-11-30 | Dedicated administration workstations recorded (A18) and enforced at F1–F3; CND pools defined as an evidence-integrity boundary (FR9, DEC-25) with CND dual control over CND Safes |
| 0.17 | 2026-11-30 | Consumer PSM/PSMP pools governed as Tier 0 (DEC-26, R33) |
| 0.18 | 2026-11-30 | Editorial and accuracy review: key deliverables grouped by delivery stage and renumbered in delivery order (mapping in Appendix 7); ambiguous statements replaced with values or owned decisions (Tier 1 cap, Tier 0 rotation, review sample, decision status); outage summary deduplicated; open questions ordered by need; glossary completed and sorted |
| 0.19 | 2026-11-30 | Non-production first (DEC-27): gates G2–G4 redefined (detailed design, test summary report, authority to operate before any production installation); production verification test (KD30, WP36); 'pilot' renamed Wave 1; deliverables re-categorised and renumbered; testing split into non-production and PVT; production-specification non-production PSM nodes; A19, Q57, R34; schedule and effort updated |
| 0.20 | 2026-11-30 | Security risk assessment and system security plan submitted with the LLD at G2 and accepted before G3 (now KD5); only the authority to operate is at G4; KD5, KD6, KD7, KD8, KD15, KD16, KD17, KD20, KD21 renumbered |
| 0.21 | 2026-11-30 | Key deliverables made consistent with the non-production-first rule: every build, configuration and integration (including ServiceNow ticketing) has a non-production deliverable proven before the authority to operate and a production deliverable built after it; privacy impact assessment before G4; gate evidence aligned; 45 deliverables |
| 0.22 | 2026-11-30 | CyberArk SME baseline: Attachment F (platforms, Safes, roles and permissions, CPM policy classes, connection components, baseline promotion and test matrix); Attachment H (application integration intake, connector tiers, custom connector and CPM plugin effort and test scenarios) with the intake workbook; WP37, R35, R36, Q58 |
| 0.23 | 2026-12-01 | Storage: new design section and Table R7 (storage type, tier and protocol for the Vault and every component; no NFS, SMB or S3 for CyberArk components; object storage only for the recording archive); DEC-28, A20, Q59 |
| 0.24 | 2026-12-01 | Phases defined once, each by its start and exit gate (Phase 2 testing and Phase 3 accreditation separated; Phase 5 per wave); workstream and flow tables expressed in gates; phase column removed from the work packages; Figure 12 relabelled |
| 0.25 | 2026-12-07 | Smart-card login (PKIPN) explained, with Figure 7, revocation and MFA (DEC-29, A21, A22, Q60, R37); component resilience table (PVWA 2 per site; Vault administration VMs independent; PTA active and passive DR, DEC-05 revised); 3 DR PTA VMs added; figures 8–12 renumbered |
| 0.26 | 2026-12-07 | PTA DR, PVWA load balancing and PKIPN configuration confirmed against CyberArk documentation ([CA ✓]): PTA manual failover with promote script, single secondary, replication on TCP 27017 and file sync on TCP 22, Vault syslog re-pointed with a Vault restart; PVWA sticky sessions; `pkipn` method, UPN logon name, `ValidatePKICertificate`, TLS 1.3 negotiation; revocation by IIS and Windows |

### Glossary

| Term | Meaning |
|---|---|
| Accreditation authority | The person or body that issues the authority to operate for a classification |
| AD | Active Directory |
| AD Bridge | Software that lets a Linux server authenticate users against Active Directory |
| Architecture forum | The design authority that endorses the HLD (G1) and LLD (G2) |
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
| CRL / OCSP | Certificate revocation list / Online Certificate Status Protocol: how PVWA checks that a smart-card certificate is not revoked |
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
| Gate | A formal approval point (G0–G7, [Governance and gates](#governance-and-gates)) |
| Go-live | The first production use: Wave 1 passing G5 |
| GPO | Group Policy Object |
| HA | High availability |
| HSM | Hardware security module |
| Hypercare | Enhanced support for 4 weeks after a wave goes live and for 4 weeks after its enforcement |
| iControl REST | The F5 management API, used by monitoring to drain a failed node |
| IRAP | Infosec Registered Assessors Program: independent assessment of systems against the ISM |
| ISM | Information Security Manual, published by the Australian Signals Directorate |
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
| Phase | The period between two gates; defined once in [Recommended plan](#recommended-plan) |
| Phishing-resistant MFA | Multi-factor authentication that cannot be relayed by a fake site, such as a smart card whose key never leaves the card |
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
| Records authority | The body that sets how long recordings are kept; records management obtains its decision |
| RTO / RPO | Recovery time objective / recovery point objective |
| Safe | A Vault container for accounts, with its own permissions |
| SAN | Subject alternative name: the certificate field that carries the user's UPN (*Principal Name*) |
| Service life | From the Wave 1 go-live to October 2031, the end of Windows Server 2022 extended support |
| SIEM | Security information and event management (Splunk) |
| SIT | System integration testing |
| SM9 / HPSM | HP (Micro Focus) Service Manager 9, an ITSM tool |
| SNAT | Source network address translation on the F5, so return traffic passes back through it |
| SOE | Standard operating environment (hardened server build) |
| Steering group | The funding approver, CyberArk lead, project manager, and Security, Network and Service Operations leads |
| Test summary report | The report that closes non-production testing: results of every test area, defects and residual risks (KD17, G3) |
| Tier 0 / 1 / 2 (break-glass) | The three break-glass tiers: offline only; in CyberArk with offline escrow; in CyberArk only ([Break-glass tiering and platform outages](#break-glass-tiering-and-platform-outages)) |
| TLS | Transport Layer Security |
| UAT | User acceptance testing |
| UPN | User principal name |
| VIP | A virtual IP address on the load balancer that fronts a pool |
| Virtual server (F5 LTM) | An address and port on the F5 that receives connections and balances them over a pool of nodes |
| Wave | A group of teams, targets and accounts onboarded and enforced together |
| Wave 1 | The first production wave: one PROTECTED team on the tested, accredited and verified platform |
| WebDriver | The browser automation component that PSM web connectors use |
| WORM / object lock | Write once, read many: object storage that prevents deletion or change until a retention date |
| XSL | The stylesheet language the Vault uses to format syslog output |
| Zone | A network segment with its own trust level, separated from other zones by firewalls (Z1–Z9, with Z4 split into Z4a and Z4b) |

### References

- CyberArk system requirements:
  - [PSM system requirements](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pas%20sysreq/system%20requirements%20-%20psm.htm)
  - [PSM for SSH system requirements](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pas%20sysreq/system%20requirements%20-%20psmp.htm)
  - [Recommended server specifications](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pas%20sysreq/recommended%20server%20specifications.htm)
  - [PSM compatibility](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pas%20sysreq/psm-compatibility.htm)
  - [AWS](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pas%20cloud/aws-system-requirements.htm) and [Azure](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pas%20cloud/azure-system-requirements.htm) system requirements (session tiers, 60-session ceiling)
  - [Version 14.6 what's new](https://docs.cyberark.com/pam-self-hosted/latest/en/content/release%20notes/rn-whatsnew14-6.htm)
  - [Known issues](https://docs.cyberark.com/pam-self-hosted/latest/en/content/release%20notes/rn-knownissues-general.htm)
- CyberArk installation:
  - [Install PSM in a load-balancing environment](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pas%20inst/installing-psm-in-a-load-balancing-environment.htm)
  - [Install multiple PSM servers](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pas%20inst/optional-installing-multiple-psm-servers.htm)
  - [Install PSM HTML5 Gateway](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pas%20inst/install_psm_html5.htm)
- CyberArk integrations:
  - [ServiceNow ticketing integration](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/ticketingintegrationservicenow.htm)
  - [Integrate PSM for SSH with enterprise ticketing systems](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/psmp-configureticketing.htm)
  - [Connect through PSM for SSH](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/psso-pmsp.htm)
  - [Configure dual control with ticketing](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/configuring-dual-control-together-with-ticketing-integration.htm)
  - [Version 10.6 what's new](https://docs.cyberark.com/pam-self-hosted/latest/en/content/release%20notes/rn-whatsnew10-6.htm) (requester match)
- CyberArk Marketplace (connection components and CPM plugins) and the CyberArk documentation on the PSM
  Universal Connector, web applications for PSM, and the CPM plugin frameworks (Terminal Plugin Controller,
  .NET and web application plugins) [CA]: links confirmed by the CyberArk lead before G1
- CyberArk documentation used to confirm the [CA ✓] facts (current PAM Self-Hosted documentation, read 2026-12-07):
  - [PTA Disaster Recovery](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pta/disaster-recovery-installing-pta.htm)
  - [PTA network requirements](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pta/pta-network-requirements.htm) and [PTA port usage](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pta/pta-port-usage-outgoing-fixed-ports.htm)
  - [Configure the Vault to forward syslog messages to PTA](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pta/configuring-vault-forward-syslog-messages.htm)
  - [PKI authentication (Personal Certificate) for the PVWA](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pas%20inst/pki-authentication-personal-certificate.htm)
  - [Multiple PVWA installations](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pas%20inst/pvwa-install-multiple-pvwa-env.htm)
  - [Version 14.6 what's new](https://docs.cyberark.com/pam-self-hosted/latest/en/content/release%20notes/rn-whatsnew14-6.htm) (PTA 14.6.0.18; PTA database and queue now run as the `ptadb` and `ptaq` services, which changes DR runbook commands; a security fix in the PTA DR setup)
- CyberArk: [Integrating with SIEM applications](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/integrating-with-siem-applications.htm)
- Microsoft lifecycle: [Windows Server 2019](https://learn.microsoft.com/en-us/lifecycle/products/windows-server-2019), [2022](https://learn.microsoft.com/en-us/lifecycle/products/windows-server-2022), [2025](https://learn.microsoft.com/en-us/lifecycle/products/windows-server-2025)
- Security Services PSD project kick-off notes, 9 November 2026 (internal; SIEM path CyberArk → Cribl → Splunk/DSOC)
- *PVWA Certificate Authentication (PKIPN) Guide*, including the *Certificate Login Options Analysis* (CyberArk team, November 2026)

