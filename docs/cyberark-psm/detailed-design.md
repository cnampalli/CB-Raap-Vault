# Detailed Design — CyberArk Privileged Session Manager (PSM, PSM for SSH, PTA) and PVWA Smart-card Login (PKIPN)

| | |
|---|---|
| **Document type** | Detailed Design (low-level design) |
| **Status** | DRAFT v0.2 for architecture forum and accreditation review |
| **Date** | 2026-12-08 |
| **Author** | CyberArk architect (name to be added before approval) |
| **Scope** | OFFICIAL, PROTECTED and SECRET production; a PROTECTED non-production environment |
| **Platform** | CyberArk PAM Self-Hosted 14.6 — PSM 14.6.0.28, PSM for SSH 14.6.0.13, PTA 14.6.0.18 [CA] |
| **Change type** | Major |
| **Approval sought** | Endorsement of this design as the build baseline for non-production and, after the authority to operate, production |

## About this document

This detailed design is a standalone, implementable specification: every component, specification, zone,
firewall flow, protocol, port, certificate, control and recovery procedure needed to build and accredit
the platform is stated here, so a network engineer, security architect, enterprise architect or build
engineer can deliver it from this document alone.

**Source tags.** **[CA ✓]** marks a CyberArk fact verified against the current CyberArk PAM Self-Hosted
documentation during authoring (2026-12-08); the checks are recorded in
[1.1](#11-reference-documents). **[CA]** marks a CyberArk documentation fact to be confirmed against the
version-pinned 14.6 page before baseline. **[ISM]** cites an Australian Government *Information Security
Manual* control, verified verbatim against the ISM (September 2026) and listed in
[1.1](#11-reference-documents). *(to be validated)* marks
any other unconfirmed statement, with the confirming check named.

**Identifier prefixes.** A assumption, C constraint, DEC design decision, DEP dependency, R risk,
F firewall flow, NP non-production flow, EX/IN external/internal interface, NFR non-functional
requirement, HA/DR test case, Q open item.

**Conventions.** Australian English throughout. "Classification" means one of the three security domains
(OFFICIAL, PROTECTED, SECRET). Counts are per classification unless stated. Each classification is built
identically; the PROTECTED non-production environment is built to production specification so that
per-node capacity and every integration are proven before the authority to operate.

---

# 1. Reference information

## 1.1 Reference documents

| Ref | Document | Owner |
|---|---|---|
| RD1 | High-level design | CyberArk architect |
| RD2 | Attachment A — Firewall and flow matrix (realises [8.2](#82-data-flows)) | Network manager |
| RD3 | Attachment B — Build sheet (as-built record of each VM) | CyberArk architect |
| RD4 | Attachment C — Capacity model | CyberArk architect |
| RD5 | Attachment D — ServiceNow integration specification | CyberArk lead / ServiceNow team |
| RD6 | Attachment E — SIEM use-case catalogue | SIEM lead |
| RD7 | [Attachment F — Platform, Safe, role, CPM and connection-component baseline](attachment-f-baseline.md) | CyberArk architect |
| RD8 | Attachment G — Test strategy and plans | Test lead |
| RD9 | [Attachment H — Application integration intake and custom connector guide](attachment-h-application-integration.md) | CyberArk lead |
| RD10 | Security risk assessment and system security plan (per classification) | Security lead |
| RD11 | *PVWA Certificate Authentication (PKIPN) Guide* and the [PKIPN build runbook](../cyberark-pvwa-pkipn/README.md) | CyberArk lead |

**External references.** CyberArk PAM Self-Hosted 14.6 documentation — system requirements (PSM, PSM for
SSH, recommended server specifications, PSM compatibility), installation (PSM in a load-balancing
environment, multiple PSM servers), integrations (ServiceNow ticketing, PSM for SSH ticketing, dual
control with ticketing, SIEM), PTA (disaster recovery, network and port requirements, Vault syslog
forwarding), and PKI authentication (personal certificate), multiple-PVWA installation; Microsoft Windows
Server lifecycle; Red Hat Enterprise Linux lifecycle; Australian Government *Information Security Manual*
(September 2026) and the ASD *Essential Eight Maturity Model*; Microsoft *Enterprise Access Model*;
NIST SP 800-34; ISO 22301.

**Reference verification (2026-12-08).** The load-bearing facts in this design were checked against
official sources during authoring; the remainder are tagged for confirmation at baseline.

| Fact | Finding | Source |
|---|---|---|
| PSM per-server session ceiling and tier sizing | CyberArk's AWS/Azure sizing caps a PSM server at 60 concurrent sessions (tiers 1–5, 6–30, 31–60; the 31–60 tier is 16 vCPU/32 GB); the on-premises self-hosted guidance states a 100-session ceiling. This design adopts the conservative 60-session basis with a 42-session design limit. | *Recommended Server Specifications*; *AWS / Azure System Requirements* |
| PTA disaster recovery | Primary→secondary replication on TCP 27017; SSH 22 between the DR pair; failover promotes the secondary to primary; PTA reconnects to the active Vault via its local `Vault.ini`; the secondary is upgraded before the primary. | *PTA Network Requirements*; *PTA Disaster Recovery* |
| PKIPN method and certificate validation | Method name `pkipn`; authenticates on the certificate's Principal Name; `ValidatePKICertificate = Yes` performs extended validation, discarding client certificates that use elliptic curves or SHA-1 for hashing or signing; issuer validation (restricting PKIPN to configured issuers) added in 12.6; PKI via the PrivateArk client withdrawn in 12.6, PVWA PKI retained. | *PKI authentication (Personal Certificate)*; 12.6 / 13.2 release notes |
| ISM privileged-access, MFA and logging controls (verbatim) | ISM-0445 "Privileged human users are assigned a dedicated privileged user account to be used solely for duties requiring privileged access" (E8 ML1–3); ISM-1173 "Multi-factor authentication is used to authenticate privileged human users of systems" (ML2–3); ISM-1682 "Multi-factor authentication used for authenticating human users of systems is phishing-resistant" (ML2–3); ISM-1650 "Privileged user account and security group management events are centrally logged" (ML2–3). | ASD ISM (September 2026), *Guidelines for System Access / System Monitoring* |
| ISM break-glass / emergency access controls (verbatim) | ISM-1610 "A method of emergency access to systems and their resources is documented and tested at least once when initially implemented and each time fundamental … infrastructure changes occur"; ISM-1611 "Break glass accounts are only used when normal authentication processes cannot be used"; ISM-1612 "… only used for specific authorised activities"; ISM-1613 "Use of break glass accounts is centrally logged"; ISM-1614 "Break glass account credentials are changed by the account custodian after they are accessed by any other party"; ISM-1615 "Break glass accounts are tested after credentials are changed". ISM-1685 "Credentials for break glass accounts, local administrator accounts and service accounts are long, unique, unpredictable and managed" (ML2–3). | ASD ISM (September 2026), *Guidelines for System Access* |
| Vault→PTA syslog port | Default syslog port 514; PTA enforces TLS 1.2 on incoming syslog from 12.6. | CyberArk Vault `[SYSLOG]` configuration; PTA release notes |
| PSM supported operating systems | Windows Server 2022 and 2025 are both supported for PSM (2019 supported; 2016 support ends 12 Jan 2027). The design uses 2022 as the current SOE. | *PSM system requirements* |
| Vault encryption at rest | FIPS 140-2-aligned hierarchical encryption — per-object AES-256 keys, an RSA-2048 key pair, a server key to start the Vault (HSM-stored where used) and a recovery key for restoration. | CyberArk Vault security and HSM integration documentation |

The ISM controls above are verified verbatim against the ISM (September 2026). Facts tagged **[CA]** are
standard CyberArk documentation statements (for example one version per load-balanced pool, no snapshots
of a running Vault) confirmed by the CyberArk lead against the version-pinned 14.6 pages at baseline. All
load-bearing facts in the table above are verified.

## 1.2 Glossary of terms

| Term | Meaning |
|---|---|
| Accreditation authority | The body that issues the authority to operate for a classification |
| AD Bridge | Software that authenticates a Linux server's users against Active Directory |
| Architecture forum | The design authority that endorses the HLD and this detailed design |
| Authority to operate | The accreditation authority's approval to use the system in production at a classification, issued before any production installation |
| Block storage | Storage presented to a server as a disk (a VM disk or SAN LUN) and formatted with a file system |
| Break-glass | An emergency account for use when normal access fails |
| CDS | Cross-domain solution: the approved path for moving files into SECRET |
| CND | Computer Network Defence team |
| Connection component | How PSM opens a session to a target type (RDP, SSH, a database client, a web connector) |
| CPM | Central Policy Manager: rotates and verifies credentials |
| CRL / OCSP | Certificate revocation list / Online Certificate Status Protocol |
| DSOC | The security operations centre that triages SIEM alerts |
| DSRM | Directory Services Restore Mode: a domain controller's local recovery logon |
| Escrow | An offline copy of a Tier 1 credential, sealed for use when CyberArk is unavailable |
| Essential Eight | The ASD baseline mitigation strategies, assessed in maturity levels |
| F5 / BIG-IP | The load balancer platform |
| F5 DNS (GTM) | F5 DNS-based global load balancing; a *wide IP* is a name it answers with the healthy sites' virtual servers |
| LTM | F5 Local Traffic Manager: the per-site load balancer |
| OOB | Out-of-band management (for example iLO, iDRAC) |
| PARAgent / PARClient | CyberArk tools for remote control and administration of the Vault |
| PKIPN | PVWA certificate login using the Principal Name (UPN) in the certificate |
| Platform | A CyberArk policy for a type of account (rotation, connection and session settings) |
| PSM | Privileged Session Manager (Windows session hosts) |
| PSMP | PSM for SSH (Linux SSH proxies) |
| PTA | Privileged Threat Analytics |
| PVT | Production verification test: the post-authority checks that need production's two sites and Vault pair |
| PVWA | Password Vault Web Access: the CyberArk web portal |
| RDSH | Remote Desktop Session Host (the Windows role PSM uses) |
| RTO / RPO | Recovery time objective / recovery point objective |
| Safe | A Vault container for accounts, with its own permissions |
| SAN | Subject alternative name (the certificate field carrying the UPN *Principal Name*) |
| SNAT | Source network address translation on the F5, so return traffic passes back through it |
| SOE | Standard operating environment (hardened server build) |
| Tier 0 / 1 / 2 (break-glass) | The three break-glass custody tiers: offline only; in CyberArk with offline escrow; in CyberArk only |
| UPN | User principal name |
| Virtual server (F5 LTM) | An address and port on the F5 that receives connections and balances them across a pool |
| Wave / Wave 1 | A group of teams, targets and accounts onboarded and enforced together; Wave 1 is the first production wave |
| WORM / object lock | Write once, read many: storage that prevents change or deletion until a retention date |

---

# 2. Solution Overview

## 2.1 Problem statement

Privileged access today is predominantly direct — RDP, SSH, database and web connections from jump hosts
or administration workstations — with credentials known to, or retrievable by, administrators; sessions
are not isolated, recorded or tied to an approved change or incident; SIEM correlation is partial; and
break-glass accounts are inconsistently vaulted. The consequences are standing knowledge of privileged
credentials, unattributable privileged activity, and weak detection of misuse and bypass — the conditions
the ASD *Essential Eight* "restrict administrative privileges" strategy and the ISM privileged-access
controls exist to prevent. This solution removes standing credential knowledge, requires an authorised
ServiceNow ticket for every session, records every session, blocks and detects bypass, and does so
resiliently and supportably across the three classifications.

## 2.2 Current solution

| Area | Current state |
|---|---|
| CyberArk | Each classification has a Vault (primary site), a DR Vault (secondary site), four PVWA nodes (two per site) and two CPM servers (active primary, standby secondary). A non-production Vault, PVWA and CPM exist in each classification; this change reuses the PROTECTED one. There is no PSM, PSMP or PTA. |
| Login | PVWA smart-card login (PKIPN) is proven only in development. |
| Access | Predominantly direct RDP, SSH, database and web access from jump hosts or dedicated administration workstations; credentials known or retrievable. |
| Sessions / detection | Sessions are not isolated, recorded or ticketed; SIEM correlation is partial. |
| Break-glass | Accounts exist but are not consistently vaulted or checked out. |
| Known defects | A Group Policy Object places an internal sub-CA in Trusted Root; the PVWA client-certificate revocation check is disabled; a `ClientAuthTrustMode = 2` workaround is present. All three are remediated before formal testing. |

The existing Vault, DR Vault, PVWA, CPM, ServiceNow, Cribl, Splunk, Active Directory and PKI are
integrated by this design, not rebuilt.

## 2.3 Component scope

### 2.3.1 In scope

- PSM, PSM for SSH (PSMP), PTA and Vault administration VMs in OFFICIAL, PROTECTED and SECRET.
- PVWA smart-card login (PKIPN) in production.
- A PROTECTED non-production environment in which every component, integration and control is proven.
- ServiceNow ticket validation, SIEM integration and operational monitoring.
- Onboarding of every in-scope privileged and break-glass account, with platforms, Safes, roles and CPM rotation.
- Bypass prevention and jump-host retirement at enforcement.
- Removal of standing privilege from privileged AD groups.
- Break-glass tiering and CyberArk internal emergency users.
- Handover to Service Operations.

### 2.3.2 Out of scope

- Changes to the Vault, PVWA or CPM architecture beyond those this change requires (14.6 alignment is a dependency, A1).
- The PSM HTML5 Gateway (DEC-06).
- New non-production environments in OFFICIAL and SECRET (PROTECTED evidence supports their authorities to operate).
- Direct RDP to PSM without PVWA (DEC-01).
- Application service accounts and migration of application credentials to CyberArk credential providers.
- Application changes to make credentials rotatable (handled as concessions).
- Workstation changes beyond user guidance; access from outside the classification networks; cross-classification access.

## 2.4 Locations and security domains

The solution is deployed in three self-contained security domains. No network flow crosses between
domains; software enters SECRET only through the cross-domain solution (CDS).

| Classification | Privileged users | Sites | Non-production |
|---|---|---|---|
| OFFICIAL | 90 | Primary + secondary | Uses PROTECTED evidence |
| PROTECTED | 250 | Primary + secondary | PROTECTED non-production (production-spec PSM) |
| SECRET | 200 | Primary + secondary | Uses PROTECTED evidence; software via CDS only |

In addition, 15 CND analysts operate across all three classifications from dedicated CND workstations.
Each classification has a primary site (active Vault, active CPM) and a secondary site (DR Vault, standby
CPM); PVWA and the new session pools are active at both sites. Within each classification, components are
placed in ten security zones (Z1–Z9, with Z4 split into Z4a consumer and Z4b CND), described in
[8.1](#81-network-configuration). The zone model is mapped to the existing VLANs and firewalls by Network
before build (Q-NET).

## 2.5 Design assumptions

| # | Assumption | Status (owner) |
|---|---|---|
| A1 | The Vault, DR Vault, PVWA and CPM are healthy and on 14.6. | Open; load measured in discovery (CyberArk lead) |
| A2 | PSM, PSMP and PTA are within the CyberArk entitlement or purchased. | Open (Steering group) |
| A3 | 540 privileged users (250/200/90) with 2–4 concurrent sessions each at peak. | Confirmed |
| A4 | PSM servers are domain-joined in a dedicated OU; PSMP uses AD Bridge and PVWA MFA caching. | Confirmed |
| A5 | Each classification's PVWA can reach its ServiceNow instance. | Confirmed; CMDB quality open (Q-SNOW) |
| A6 | SECRET receives software only through the CDS. | Confirmed; transfer lead time confirmed by DevSecOps |
| A7 | Recording retention is not yet set; recordings are retained without purge until it is. | Open (Records management) |
| A8 | The existing non-production Vault, PVWA and CPM are PROTECTED and on 14.6. | Assumed (CyberArk lead) |
| A9 | Every privileged user operates from a dedicated administration workstation, and only those workstation networks can reach PVWA and the PSM/PSMP entry points. | Confirmed; source ranges confirmed by Network (F1–F3) |
| A10 | The PROTECTED non-production Vault has a DR peer so Vault failover is tested before the authority to operate. | Open (CyberArk lead) |
| A11 | Existing Vault, DR Vault and backup storage is block storage that can grow by the recording volume; the backup server can hold a full Vault copy. | Open (DCE manager) |
| A12 | The existing PVWA F5 virtual servers pass TLS through without decryption, so client certificates reach IIS. | Confirmed as existing; profile re-confirmed by Network |
| A13 | Non-production PKIPN testing uses testers' real cards against a non-production directory with test Safes only. | Agreed (Identity lead) |

## 2.6 Design decisions

| # | Decision |
|---|---|
| DEC-01 | PVWA *Connect* launches the native RDP client after the ticket check; direct RDP to PSM is disabled. |
| DEC-02 | ServiceNow ticketing in each classification; PSMP users enter the ticket at PSMP and PVWA validates it. |
| DEC-03 | PSM on Windows Server 2022 (the organisation's current server SOE), built new. Windows Server 2022 and 2025 are both supported for PSM [CA ✓]; uplift to 2025 remains available within the support window. |
| DEC-04 | OFFICIAL is in scope on the same terms as the others; CND pools exist in all three classifications. |
| DEC-05 | PTA is mandatory: one active PTA at the primary site and one passive DR PTA at the secondary site, per classification. |
| DEC-06 | The PSM HTML5 Gateway is not included. |
| DEC-07 | Two Vault administration VMs per classification, one per site; they hold no state and are not clustered. |
| DEC-08 | Ticket-validation logic lives in ServiceNow. |
| DEC-09 | CyberArk-based sizing: four consumer PSM per classification, plus three (PROTECTED) and two (SECRET) contingency nodes built only when triggered. |
| DEC-10 | Exclusive check-out/check-in for every break-glass account; native rotation where a CPM plugin or the application API supports it, otherwise a concession. |
| DEC-11 | Ansible for build and configuration wherever a validated role exists; offline in SECRET. |
| DEC-12 | Recording retention is set by the records authority; no purge until then. |
| DEC-13 | Local block storage only for every CyberArk component; network file or object storage only outside CyberArk. |
| DEC-14 | RHEL 8 (8.8+) for PSMP and PTA under a concession; uplift to RHEL 9 before May 2029. |
| DEC-15 | PKIPN is the phishing-resistant multi-factor authentication for privileged users, subject to hardware-only certificate issuance, a PIN with lockout, and PVWA trusting only the smart-card issuing CAs. |
| DEC-16 | F5 LTM per site with SNAT, client-address logging and source-address persistence; F5 DNS wide IPs, active-active, without DNS persistence. |
| DEC-17 | Break-glass tiering: Tier 0 offline only; Tier 1 in CyberArk with offline escrow; Tier 2 in CyberArk only. Two to three CyberArk internal (non-LDAP) emergency users per classification. |
| DEC-18 | No standing privilege: personal accounts are removed from privileged AD groups; domain administration uses vaulted accounts through PSM or time-bound membership. |
| DEC-19 | The CND pools form an evidence-integrity boundary for CND-owned tools; the consumer PSM/PSMP pools also serve Tier 0 targets and are therefore governed as Tier 0 assets; there is no separate Tier 0 pool. |
| DEC-20 | Non-production first: production is built only after this design is approved, every test is complete with a test summary report, and the authority to operate is issued. |

## 2.7 Constraints

| # | Constraint | Consequence |
|---|---|---|
| C1 | Non-production first (DEC-20): no CyberArk software is installed in production before the authority to operate. | Governs the build sequence; production flows carry no traffic until cut-over. |
| C2 | No cross-classification flow; software enters SECRET only via the CDS. | SECRET build uses offline Ansible and CDS media; transfer lead time applies. |
| C3 | Local block storage only for CyberArk components (DEC-13), for consistency, performance and supportability; network file and object storage are excluded for CyberArk data (aligned to CyberArk storage guidance; confirmed at baseline). | Storage design per [3.4](#34-virtualisation-specifications) and [4.2](#42-data-at-rest-security). |
| C4 | CyberArk's AWS/Azure sizing caps a PSM server at 60 concurrent sessions (31–60 tier = 16 vCPU/32 GB); on-premises self-hosted guidance states a 100-session ceiling. This design adopts the conservative 60-session basis with a 42-session (70%) design limit per node [CA ✓]. | Node and pool sizing, [2.13](#213-designed-capacity). |
| C5 | Windows Server 2022 for PSM (2022 and 2025 both supported [CA ✓]; 2022 chosen as the current SOE); RHEL 8.8+ for PSMP/PTA; service life ends October 2031. | Lifecycle, [9.1](#91-licence-and-vendor-support). |
| C6 | One CyberArk version per load-balanced pool [CA]; all PSMP nodes in a pool share one SSH host key; PSM certificates carry the wide-IP name. | Build and upgrade, [3.6](#36-configuration-management), [9.2](#92-patch-management). |
| C7 | ServiceNow is a hard dependency for ticket validation. | Emergency path required ([8.4](#84-it-service-management-approach)). |
| C8 | Active Directory is a hard dependency for LDAP/PKIPN login, PSM domain logon and PSMP AD Bridge. | Internal emergency users and Tier 0 offline recovery ([2.14](#214-logical-tiers), [6.2](#62-resilience)). |
| C9 | Revocation checking is fail-closed. | OCSP with CRL fallback, monitored; internal emergency users as the fallback ([5](#5-authentication-authorisation-audit)). |
| C10 | PTA supports only one secondary (DR) and a manual failover [CA ✓]. | Active/passive DR with a promote runbook ([6.2](#62-resilience)). |
| C11 | F5 operates in pass-through only (no TLS or SSH termination; no client-SSL profile on the PVWA path). | Client certificates and session protocols terminate on the nodes, not the F5. |

## 2.8 Risks and issues

| # | Risk | L | I | Mitigation (design section) | Owner |
|---|---|---|---|---|---|
| R1 | Firewall change volume across target networks | H | H | One matrix per classification, batched per wave ([8.2](#82-data-flows)) | Network manager |
| R2 | Peak demand exceeds four PSM nodes | M | H | Design limit 42; contingency nodes; scale-out trigger ([2.13](#213-designed-capacity), [6.3](#63-scalability)) | CyberArk lead |
| R3 | ServiceNow outage or low service tier blocks access | M | H | Deny-by-default plus an alerted emergency path ([8.4](#84-it-service-management-approach)) | ServiceNow owner |
| R4 | Health check passes while PSM is unhealthy | M | H | Monitoring-driven drain via iControl REST ([7.1](#71-fault-management)) | Network manager |
| R5 | Access bypasses PSM; standing privilege remains | H | H | Enforcement blocks, GPOs, `sshd` restrictions; removal of standing membership ([4.5](#45-supporting-security-controls)) | CyberArk / Identity lead |
| R6 | Break-glass unusable when CyberArk or AD is down | L | H | Break-glass tiering; internal emergency users; six-monthly tests ([2.14](#214-logical-tiers), [6.2](#62-resilience)) | CyberArk lead |
| R7 | Rotation breaks hard-coded credentials and scripts | H | H | Dependency discovery and owner sign-off before rotation ([5](#5-authentication-authorisation-audit)) | Consuming-team lead |
| R8 | PKIPN not ready, or a revocation outage blocks login | M | H | Proven in non-production; OCSP with CRL fallback, monitored; internal emergency users ([5](#5-authentication-authorisation-audit)) | CyberArk / Identity lead |
| R9 | Recordings exhaust Vault storage or replication | M | H | Sizing and monitoring; confirmed storage headroom; archive to object storage ([4.2](#42-data-at-rest-security), [6.1](#61-backups)) | CyberArk lead |
| R10 | Hardening or EDR blocks PSM or client tools | M | M | Exclusions proven in non-production ([4.4](#44-solution-hardening-and-modifications)) | DevSecOps lead |
| R11 | A compromised shared-pool node exposes Tier 0 sessions | L | H | Tier 0 governance of the pools; isolated sessions; PTA/DSOC detection ([2.11](#211-system-architecture-alignment)) | Security lead |
| R12 | The production build diverges from the accredited design | M | H | Identical Ansible and versions; PVT configuration compliance scan ([3.6](#36-configuration-management)) | CyberArk lead |
| R13 | Version drift within a pool | M | M | Pool-level upgrades rehearsed in non-production ([9.2](#92-patch-management)) | CyberArk lead |
| R14 | Detection gap while PTA is down | M | M | DR PTA promoted within RTO; Splunk use cases continue ([6.2](#62-resilience), [7.1](#71-fault-management)) | Security lead |
| R15 | Application client not licensed for multi-user RDSH | M | H | Intake question; client licensing confirmed before build; concession path ([9.3](#93-development-lifecycle)) | Procurement |
| R16 | No F5 DNS, so site failover is manual | M | M | Static-name fallback to the primary site; manual DNS step in the runbook (F29) | Network manager |

**Open issues** (owner): current PVWA/CPM load (CyberArk lead, Q-LOAD); zone-to-VLAN mapping, F5
partition/SNAT/logging (Network, Q-NET); F5 DNS licensing per classification (Network, Q-GTM); storage
platform and headroom (DCE, Q-STOR); smart-card facts per classification — hardware-only issuance, PIN
policy and lockout, CRL interval and cache lifetime, OCSP availability (Identity/PKI, Q-CARD);
non-production DR Vault and an isolated recovery host (CyberArk lead, Q-DR); recording archive system
(Records management, Q-ARCH); CMDB quality for CI matching (ServiceNow, Q-SNOW).

## 2.9 Solution use concept and objectives

### 2.9.1 Architecture

A privileged user on a dedicated administration workstation (Z1, or Z2 for CND) logs in to PVWA (Z3) with
a smart card (PKIPN). For an RDP, database or web target the user invokes *Connect* (which validates a
ServiceNow ticket) and launches the native client against an F5 virtual server; the F5 passes the
connection through (SNAT, no decryption) to a consumer PSM node (Z4a), which injects a vaulted credential
the user never sees, opens the session to the target (Z7) and records it. For an SSH target the user
connects with their native SSH client to a PSMP node (Z4b) through the F5; PSMP prompts for the ticket,
PVWA validates it, and PSMP opens the session with a short-lived key. Component roles and site selection
are in [2.14](#214-logical-tiers) and [8.1](#81-network-configuration).

![DD-1 Logical solution architecture](dd-images/dd-fig01-logical-architecture.svg)

*Figure DD-1 — Logical solution architecture (one classification). Links show protocol and TCP port.*

### 2.9.2 Configuration

The orientation is below; the authoritative configuration of each area lives in the section named, and is
not repeated here.

| Area | Configuration |
|---|---|
| Session launch | PVWA *Connect* launches the native RDP client via a one-time token (DEC-01); SSH via the native client through PSMP (DEC-02); direct RDP to PSM disabled. |
| Platforms, Safes, roles | Per Attachment F (RD7); the tested non-production configuration is tagged as the production baseline and imported unchanged; RBAC in [5](#5-authentication-authorisation-audit). |
| Session policy and hardening | [4.4.2](#442-application-hardening) |
| Authentication (PKIPN) | [5](#5-authentication-authorisation-audit) |
| Ticketing | [8.4](#84-it-service-management-approach) |
| Load balancing | [8.1](#81-network-configuration) |

### 2.9.3 Authentication methods

| Actor | Method |
|---|---|
| Privileged user to PVWA | Smart card (PKIPN): the certificate UPN (SAN *Principal Name*) is matched to a directory account whose groups grant access; no CyberArk password exists. |
| Privileged user to an RDP/DB/web target | Vaulted credential injected by PSM; never shown. |
| Privileged user to an SSH target | AD plus PVWA MFA caching: a short-lived SSH key issued after smart-card login; PSMP uses AD Bridge. |
| CyberArk administrator | Smart-card login to PVWA; all target, component and Vault-admin-VM administration is through PSM with a ticket. |
| Internal emergency users | Defined in the Vault (not LDAP), strong authentication, dual control, DSOC-alerted; usable when AD is down. |
| Components | Vaulted component or service-account credentials, least privilege. |

### 2.9.4 Solution objectives

| Objective | Acceptance measure |
|---|---|
| No standing knowledge of privileged credentials | In-scope accounts used only through PSM/PSMP and rotated by CPM; end users hold no *Retrieve*. |
| Every session is authorised | 100% of sessions carry an eligible ServiceNow ticket, or a logged and alerted emergency use. |
| Every session is recorded | Auditors can retrieve any recording for the retention period. |
| Bypass is prevented and detected | Direct administrative access to onboarded targets is blocked and attempts alert DSOC. |
| Resilient | No pool has a single point of failure; loss of a node or a site does not stop new sessions. |
| Supportable | Supported operating systems for the service life; one version per pool; a documented upgrade path. |

### 2.9.5 Use cases

| # | Use case | Summary |
|---|---|---|
| UC1 | RDP session (Windows) | *Connect* → ticket → one-time RDP → F5 → PSM → target; video recorded ([Figure DD-5](#2152-internal-interfaces)) |
| UC2 | Database session | *Connect* → ticket → SQL Server Management Studio / pgAdmin via PSM → target |
| UC3 | Web / virtualisation / OOB session | *Connect* → ticket → web connector (Chromium/Edge, pinned WebDriver) via PSM → target |
| UC4 | SSH session (Linux/network) | Native SSH → F5 → PSMP → ticket prompt (PVWA validates) → short-lived key → target; keystroke recorded ([Figure DD-6](#2152-internal-interfaces)) |
| UC5 | CND administration | As UC1/UC4 but through the CND pools, Safes and roles; no non-CND access |
| UC6 | Live session monitoring / termination | Authorised operator via PVWA *Monitor* connects to the node running the session (F27) |
| UC7 | Break-glass check-out | Exclusive check-out, dual control, ticket, rotation on check-in |
| UC8 | Emergency path (ServiceNow down) | Named emergency group, reason + dual-control approval in PVWA, 4-hour limit, DSOC alert, retrospective ticket |
| UC9 | CPM rotation | Verify, change and reconcile on each platform's schedule; one-time passwords for break-glass |
| UC10 | Threat detection | PTA analyses Vault, session and AD activity; alerts PVWA, Splunk and DSOC |

## 2.10 Support concept

Support is 24×7, delivered through a three-line model.

| Line | Team | Responsibility |
|---|---|---|
| L1 | Service Desk | First contact; KB-driven triage; ≥ 70% first-line resolution at hypercare exit |
| L2 | Security Operations (24×7) | Session and alert handling; break-glass support; emergency-path confirmation |
| L3 | CyberArk team | Platform engineering, onboarding, connectors, upgrades, break-glass tiering |
| Specialist | Network, Identity/PKI, Platform, ServiceNow, SIEM/DSOC, Monitoring, Records, Backup, DevSecOps | Their own components |

Hypercare runs for four weeks after each wave's go-live and four weeks after its enforcement, exiting
when no critical or high incident is open, the Service Desk resolves ≥ 70% at first line, and KB articles
cover the top ten queries. Indicative ongoing run cost is approximately 2.7–4.8 FTE across teams.

## 2.11 System architecture alignment

| Principle | Recognised source | Where applied |
|---|---|---|
| The PAM platform is Tier 0; administration is tiered; hosts running Tier 0 sessions are Tier 0 | Microsoft Enterprise Access Model | Z5, Z9; Vault admin VMs; Tier 0 break-glass; DEC-19 |
| Standalone hardened Vault, not domain-joined, administered from a dedicated host | CyberArk Vault security standard [CA] | Z5, Z9, DEC-07 |
| Isolated, recorded sessions; credentials never shown; access tied to a ticket | CyberArk Blueprint [CA]; Essential Eight | PSM, PSMP, ticketing |
| Emergency access that avoids normal dependencies, with split custody and testing | ISM break-glass controls; Microsoft emergency access guidance | DEC-17 |
| DNS-based global load balancing with pass-through | CyberArk load-balancing guidance [CA] | DEC-16 |
| Default-deny segmentation into security zones | ISM *Guidelines for Networking* | [8.1](#81-network-configuration)–[8.3](#83-security-policies) |
| Separate privileged operating environment | Essential Eight; ISM privileged access | Dedicated workstations (A9), F1–F3 |
| No standing privilege; just-in-time administration | Essential Eight (Maturity Level 3) | DEC-18 |
| Numeric RTO/RPO from a BIA, tested regularly | NIST SP 800-34; ISO 22301 | [6.2](#62-resilience) |
| Authority to operate before production | ISM system authorisation | DEC-20; PVT as a condition |

**Tier 0 governance of shared pools (DEC-19, R11).** Because the consumer pools serve Tier 0 targets
(domain controllers, the Vault, PKI, hypervisors, backup) alongside lower tiers, every consumer node is
governed as a Tier 0 asset: own OU and GPOs; administered only by Tier 0 administrators through the Vault
administration path; no lower-tier management agents or logon rights; patched within the Tier 0 window;
EDR in block mode; every interactive logon alerted to DSOC; monthly hardening re-check. A dedicated
Tier 0 pool is held as the fallback.

## 2.12 Availability and performance needs

### 2.12.1 High availability

Each pool is deployed active-active across both sites with no single point of failure (NFR1). Site
selection is by F5 DNS; local balancing is by an F5 LTM pair per site in TCP pass-through mode. A node
failure ends only that node's sessions and users reconnect to other nodes; a site failure removes the
site from DNS answers and the surviving site retains at least half of each pool. Component resilience
models and the numeric RTO/RPO targets are specified in [6.2](#62-resilience); the site topology is shown
in [Figure DD-3](#33-minimum-specifications).

### 2.12.2 Performance

| # | Requirement | Target |
|---|---|---|
| NFR2 | Peak served with one node out of service, at ≤ 42 sessions per PSM | Verified on a production-spec node at 42 and 60 sessions |
| NFR3 | Session launch time after *Connect* | ≤ 15 s (confirmed by Service Operations at design baseline) |
| NFR4 | Security events reach Splunk | ≤ 5 min (confirmed by DSOC) |
| NFR5 | Health detection and drain | TCP monitors every 10 s; failed node disabled via iControl REST |
| NFR6 | Session persistence and idle | LTM source-address persistence; TCP idle timeout ≥ 3,900 s |

## 2.13 Designed capacity

| Item | Basis |
|---|---|
| Per-node ceiling | Design limit 42 sessions per PSM node — 70% of CyberArk's 60-session AWS/Azure sizing basis (the on-premises self-hosted ceiling is 100) [CA ✓]. PSMP sized to 60 pending the Phase 2 measurement *(to be validated)*. |
| Demand | 30–40% of users active at peak, 2–4 sessions each; 60% PSM / 40% PSMP. Peak PSM demand: PROTECTED 90–240, SECRET 72–192, OFFICIAL 32–86 sessions. |
| Nodes to serve peak with one node out | PROTECTED 7, SECRET 6, OFFICIAL 4. Each classification starts with 4 consumer PSM; the remainder are contingency (DEC-09): +3 PROTECTED, +2 SECRET, +0 OFFICIAL. |
| Site loss | The surviving site retains 2 consumer PSM per classification: 84 sessions at the design limit, 120 at the ceiling. In PROTECTED and SECRET this is below peak, so beyond capacity new sessions are refused and the outage runbook sets priorities; contingency nodes raise this. |
| Scale-out trigger | Any node above 42 sessions on 3 business days in a month triggers a change to build contingency nodes. |
| PVWA / CPM | Current load measured in discovery; 0–3 additional PVWA/CPM nodes per classification may be added at design baseline. |
| Recordings | 1,000–2,000 sessions/day; 12–67 TB a year per copy (Vault and DR Vault) at one-year retention; replication 3–17 Mbit/s average. |

## 2.14 Logical tiers

The solution is organised in logical tiers, each mapped to one or more zones.

| Logical tier | Role | Zones | Components |
|---|---|---|---|
| Presentation | Where privileged users start | Z1, Z2 | Dedicated administration and CND workstations; auditor workstations |
| Access | Authenticate, authorise, select, balance | Z3 | PVWA; F5 LTM virtual servers; F5 DNS |
| Session | Run and record isolated sessions | Z4a, Z4b | PSM, PSMP |
| Core | Hold credentials, audit, recordings | Z5 | Vault, DR Vault |
| Management | Rotate credentials; analytics | Z6 | CPM, PTA |
| Administration | Administer the Vault | Z9 | Vault administration VMs |
| Target | The systems administered | Z7 | Windows, Linux/Unix, network, databases, web/OOB |
| Enterprise services | Shared services | Z8 | AD, DNS, NTP, PKI, F5 DNS, ServiceNow, Cribl, Splunk, monitoring, patching, EDR, backup, Ansible |

**Break-glass custody tiers (DEC-17).** Orthogonal to the network tiers, every break-glass credential is
assigned one of three custody tiers, breaking the two lock-out loops (CyberArk-recovery credentials held
inside CyberArk; AD-recovery credentials unusable when AD is down).

![DD-9 Break-glass tiers and outage paths](dd-images/dd-fig09-breakglass-outage.svg)

*Figure DD-9 — Break-glass custody tiers and the recovery path that applies in each outage.*

| Tier | Membership rule | Custody | Rotation |
|---|---|---|---|
| Tier 0 | Credentials to recover identity, the PAM platform or the infrastructure beneath them (DSRM, emergency domain admin, Vault Master and recovery key, hypervisor/OOB consoles for DCs and the Vault, PAM-zone network/firewall/F5 consoles, backup admin, HSM cards if present) | Offline only: sealed, split-knowledge, tamper-evident envelopes in a physical safe at each site, per classification | On use and ≥ every 12 months; resealed |
| Tier 1 | Credentials for systems whose maximum tolerable downtime is shorter than CyberArk's recovery time (BIA-driven; cap 50 per classification) | In CyberArk with offline escrow (sealed envelopes or an encrypted export refreshed each rotation) | On use (CPM at check-in); escrow refreshed |
| Tier 2 | All other privileged and break-glass accounts | In CyberArk only | CPM on each platform's schedule |

Two to three CyberArk internal emergency users per classification are defined in the Vault, not LDAP, so
they can authenticate when AD is down and retrieve Tier 1/Tier 2 credentials.

## 2.15 Major interfaces

Interfaces are listed here by name and flow identifier; the ports, initiator and gate for each are in the
firewall matrix ([8.2](#82-data-flows)) and the cryptographic protection is in [4.1](#41-tls), so they are
not repeated.

### 2.15.1 External interfaces

To systems outside CyberArk within the same classification (except the CDS): PVWA to **ServiceNow** for
ticket validation (F7); PVWA to the **PKI revocation services** (OCSP/CRL via proxy, internal CDP in
SECRET, F8); components to **Active Directory** (F15); all PAM zones to **Cribl/Splunk** for logging (F16);
**domain-controller event sources** to PTA (F13); components to **operations services** — patching, NTP,
EDR, backup (F21); PSM/PSMP to the **target estate** (F23, F24) and CPM to targets for rotation (F25);
monitoring to the **F5 management API** for node drain (F18); enterprise **DNS** to the F5 DNS listeners
(F4); **software into SECRET** via the CDS; and the **recording archive** on object storage.

### 2.15.2 Internal interfaces

Between CyberArk components: workstation to **PVWA** by smart card (F1); workstation to the **F5 session
virtual servers** (F2, F3); F5 to **session nodes**, pass-through with SNAT (F5); **PSMP to PVWA** for
ticket validation (F6); all components to the **Vault/DR Vault** on the encrypted Vault protocol (F9) and
the admin VMs on PARAgent (F10); **Vault to DR Vault** replication (F11); **Vault audit to PTA** (F12);
**PTA alerts to PVWA** (F14); **active-to-DR PTA** replication on TCP 27017 and file sync on SSH 22 (F30);
**Ansible to nodes** (F20); **CyberArk-admin-through-PSM** to managed nodes (F22); **live monitoring** to
the session node (F27); and the **admin VMs to PVWA** (F28).

![DD-5 RDP, database and web session](dd-images/dd-fig05-rdp-session.svg)

*Figure DD-5 — RDP, database and web session (sequence), with protocols and ports.*

![DD-6 SSH session through PSMP](dd-images/dd-fig06-ssh-session.svg)

*Figure DD-6 — SSH session through PSMP (sequence).*

## 2.16 States and modes alignment

| State / mode | Trigger | Behaviour | Recovery |
|---|---|---|---|
| Normal | — | Both sites active; F5 DNS balances by healthy nodes; active Vault at the primary site | — |
| Node drain / maintenance | Patching or a failed health check | Monitoring disables the node via iControl REST; existing sessions continue, no new sessions routed | Node rejoins when the check passes |
| Node failure | Node lost | Node's sessions end; new sessions to other nodes < 1 min; local recordings upload on return | Rebuild from automation (1 business day) |
| Site failure | Site lost | F5 DNS answers with the surviving site; half capacity | Failed site rebuilt; contingency nodes if required |
| Vault failover | Primary Vault lost | Components reconnect to the DR Vault | RTO 1 h, RPO 15 min |
| CyberArk fully down | Vault + DR lost/corrupted | No credential can be retrieved; running services and sessions continue (no credential change) | Tier 0 envelopes rebuild the Vault; Tier 1 escrow sustains critical services |
| ServiceNow down | Ticketing unreachable/slow/error | Ticket checks deny by default | Emergency path (UC8); immediate DSOC alert |
| AD down | AD / AD-integrated DNS lost | LDAP and PKIPN logins, PSM domain logon and PSMP AD Bridge fail; CPM cannot rotate domain accounts; the Vault keeps running | Tier 0 envelopes recover AD; internal emergency users retrieve Tier 1; IP-based runbooks |
| PTA down | Active PTA or primary site lost | Analytics paused | Manual failover to DR PTA (RTO 4 h); Splunk use cases continue |
| CPM down | Active CPM lost | Rotations wait; sessions unaffected | Activate the standby CPM (RTO 4 h) |
| Recording upload backlog | Vault upload fails | Recordings held on local disk, retried, alerted | Clears on reconnect; ~1 day headroom at full load |

---

# 3. Components

## 3.1 Software/hardware components

Counts are per classification; existing components are integrated, not rebuilt. Totals across three
classifications and non-production are in [3.3](#33-minimum-specifications).

| Component | New / existing | Per classification | Sites | Purpose |
|---|---|---|---|---|
| Consumer PSM pool | New | 4 Windows Server 2022 nodes (+3 PROTECTED, +2 SECRET contingency) | 2 + 2 | RDP, database and web sessions |
| Consumer PSMP pool | New | 4 RHEL 8 nodes | 2 + 2 | SSH sessions |
| CND PSM pool | New | 2 nodes | 1 + 1 | CND-owned Windows tools |
| CND PSMP pool | New | 2 nodes | 1 + 1 | CND-owned SSH tools |
| PTA | New | 1 active + 1 passive DR | 1 + 1 | Threat analytics and bypass detection |
| Vault administration VM | New | 2 | 1 + 1 | Sole administration path to the Vault/DR Vault |
| F5 load balancing | New config on existing F5 | 8 LTM virtual servers; 4 wide IPs | Both | Site selection and local balancing |
| Vault, DR Vault | Existing | 1 + 1 | Both | Credentials, audit, recordings |
| PVWA | Existing | 4 (2 per site) | Both | Portal, *Connect*, PKIPN, ticket validation |
| CPM | Existing | 2 (active/standby) | Both | Rotate and verify credentials |
| ServiceNow, Cribl, Splunk, AD, PKI | Existing | — | Both | Integrated enterprise services |

**Software versions.** CyberArk 14.6 on every node (PSM 14.6.0.28, PSMP 14.6.0.13, PTA 14.6.0.18 [CA]);
Windows Server 2022 for PSM and Vault administration VMs (2022 and 2025 both supported for PSM [CA ✓];
2022 is the current SOE; extended support to October 2031); RHEL 8.8+ for PSMP/PTA (maintenance to May 2029 *(to be validated)*; RHEL 9 uplift
before then); Per-User RDS CALs matching or newer than the PSM operating system.

## 3.2 Installed roles and functions

| Component | Roles / software | Function |
|---|---|---|
| PSM | RDSH; CyberArk PSM 14.6; client tools (RDP, SQL Server Management Studio, pgAdmin, Chromium/Edge + pinned WebDriver); AppLocker | Launch and record isolated RDP/DB/web sessions; inject vaulted credentials |
| PSMP | CyberArk PSM for SSH 14.6; AD Bridge; `psmpsrv`, `sshd` (administration on 2222); shared pool host key | Proxy and record SSH sessions; validate tickets via PVWA; use short-lived keys |
| PTA | CyberArk PTA 14.6; analytics database and message-queue services | Analyse Vault/session/AD activity; alert PVWA, Splunk, DSOC; detect bypass |
| Vault administration VM | PrivateArk Client / PARClient; PARAgent remote control | Administer the Vault and DR Vault (DEC-07) |
| PVWA (existing) | IIS with client-certificate binding; `pkipn`; ServiceNow integration | Smart-card login; *Connect*; ticket validation; PTA alert display |
| CPM (existing) | CyberArk CPM; platform plugins | Verify, change and reconcile credentials |
| Vault / DR Vault (existing) | PrivateArk Server; DR replication | Hold credentials, audit, metadata and recordings; encrypt data at rest |
| F5 (existing platform) | LTM virtual servers; F5 DNS (GTM) wide IPs | Pass-through load balancing, SNAT, source persistence; DNS site selection |

## 3.3 Minimum specifications

Per-VM build specification (planning values; the build sheet, RD3, is the as-built record).

| Role | OS | vCPU | RAM (GB) | OS disk (GB) | Data disk (GB) | Basis |
|---|---|---|---|---|---|---|
| PSM | Windows Server 2022 | 16 | 32 | 100 | 150 (local block, SSD, temporary recordings) | CyberArk 31–60 session tier, 16 vCPU/32 GB [CA ✓]; design limit 42 |
| PSMP | RHEL 8 | 8 | 16 | 40 | 60 (temporary workspace) | Above CyberArk minimum (4 cores, 8 GB) [CA] |
| PTA | RHEL 8, minimal | 8 | 32 | 100 | 400 | *To be validated* against CyberArk's PTA spec |
| Vault administration VM | Windows Server 2022 | 4 | 16 | 100 | — | Administration tools only |
| Non-production PSM | Windows Server 2022 | 16 | 32 | 100 | 150 (local block, SSD) | Production specification, so per-node capacity is proven before the authority to operate |
| Non-production PSMP | RHEL 8 | 4 | 8 | 40 | 40 | CyberArk minimum [CA] |
| Non-production PTA | RHEL 8, minimal | 4 | 16 | 100 | 200 | Reduced for test volumes |
| Non-production Vault administration VM | Windows Server 2022 | 4 | 16 | 100 | — | As production |

**VM counts and totals.**

| Role | Each classification | Production (×3) | Non-production |
|---|---|---|---|
| Consumer PSM | 4 | 12 | 2 |
| Consumer PSMP | 4 | 12 | 2 |
| CND PSM | 2 | 6 | — |
| CND PSMP | 2 | 6 | — |
| PTA (active + DR) | 2 | 6 | 1 |
| Vault administration VM | 2 | 6 | 1 |
| **Firm total** | **16** | **48** | **6** |
| Contingency PSM (when triggered) | PROTECTED 3, SECRET 2 | 5 | — |

Firm totals across 48 production VMs, up to 5 contingency PSM and 6 non-production VMs: **632 vCPU,
1,424 GB RAM, ≈ 12.2 TB VM disk**, plus **24–134 TB a year of recording storage** (Vault and DR Vault
combined). Site topology and load balancing:

![DD-3 Site topology, HA and load balancing](dd-images/dd-fig03-sites-ha-lb.svg)

*Figure DD-3 — Site topology, high availability and load balancing (one classification), with failover behaviour and RTO/RPO.*

## 3.4 Virtualisation specifications

| Design point | Design |
|---|---|
| Platform | VMs on the existing virtualisation platform in each classification, built to the build sheet (RD3) |
| Placement | Pools split across the two sites with host anti-affinity: no two nodes of a pool share a host |
| Storage | Local block storage only (DEC-13): a VM disk on a datastore or a SAN LUN, NTFS (Windows) or XFS/ext4 (RHEL); no NFS, SMB or object storage mounted at runtime |
| Recording volumes | PSM temporary recordings on a separate local SSD-tier volume; PSMP on local disk; never a network share, so a file-server outage cannot stop recording [CA] |
| Snapshots | No array or VM snapshots of a running Vault as backup or DR — they can capture an inconsistent Vault [CA]; session nodes are rebuilt from automation, not restored from snapshot |
| Profiles | PSM uses local, temporary profiles cleaned up at logoff; no roaming profiles or folder redirection [CA] |
| Storage outside CyberArk | The enterprise backup target, the recording archive (on-premises S3-compatible object storage with object lock) and Ansible software staging; each accredited at its classification |

## 3.5 Physical specifications

The CyberArk components are virtual; the physical elements are the custody and storage items that support
the design.

| Item | Requirement |
|---|---|
| Tier 0 break-glass custody | A physical safe at each site, per classification, holding sealed, tamper-evident, split-knowledge envelopes; at least two cleared custodians per site |
| HSM (if confirmed) | HSM and operator cards for Tier 0 secrets; cards held offline in Tier 0 custody |
| Recording archive | On-premises S3-compatible object storage (WORM/object lock) hardware, or an archive NAS, per classification |
| Underlying storage | Block storage (SAN LUN or local datastore) with performance-tier headroom for the Vault and DR Vault; platform, tier and growth headroom confirmed before build |
| Network hardware | Existing F5 BIG-IP (LTM and DNS/GTM module); existing firewalls between every zone |

No new rack, power or cooling requirement beyond the virtualisation and storage capacity provisioned by
DCE.

## 3.6 Configuration management

| Area | Approach |
|---|---|
| Build and configuration | Ansible for every CyberArk component where a validated role exists (DEC-11), using CyberArk's published roles once validated against 14.6; offline in SECRET. Any node of any role rebuilds from automation |
| Baseline | Platforms, Safes, roles, CPM policies and connection components built to Attachment F (RD7); the tested non-production configuration is tagged as the production baseline and imported with no manual change |
| Drift control | A configuration-compliance scan against this design runs in the PVT; the drift check must match the tagged baseline before a wave goes live; deviations go through design change control (R12) |
| Version consistency | One CyberArk version per pool [CA]; all PSMP nodes in a pool share one SSH host key; PSM certificates carry the wide-IP name (C6) |
| Configuration backup | Every new server's configuration backed up with 30-day retention; a configuration restore tested for each role |
| Records | As-built records (RD3) match this design or record approved deviations; risk, decision, concession and defect registers maintained through to handover |

---

# 4. Security management

Security controls are mapped to the ISM in [4.7](#47-ism-control-alignment-and-essential-eight-mapping).
Inline ISM citations are verified against the ISM (September 2026).

## 4.1 TLS

Cryptographic standards follow the ISM *Guidelines for Cryptography*: ASD-approved algorithms only;
TLS 1.2 or 1.3 (TLS 1.0/1.1, SHA-1 and MD5 disabled). Per-boundary encryption is consolidated in the
control matrix at [8.3](#83-security-policies); the points that need design attention are:

- **PKIPN (F1)** is mutual TLS. The F5 passes it through without decryption (no client-SSL profile) so the
  client certificate reaches IIS (A12, C11); under TLS 1.3 the IIS binding negotiates the client
  certificate post-handshake [CA].
- **Vault protocol (F9)** is encrypted on 1858 [CA]; PARAgent uses 9022 *(to be validated)*.
- **Vault audit to PTA (F12)** uses syslog over TLS 6514 where supported, else 514 by exception (default
  514 [CA]); PTA enforces TLS 1.2 on incoming syslog from 12.6 [CA].

Certificates are issued by the internal CA — PSM RDP (node plus wide-IP name in the SAN), PTA, and
syslog-TLS for every new server, 91 in total including non-production and contingency. PKIPN adds the
smart-card issuing CAs to the PVWA trust stores; existing PVWA server certificates are retained.
**[ISM]** *Guidelines for Cryptography*; *Guidelines for System Hardening* (authentication).

## 4.2 Data at rest security

| Data | Protection |
|---|---|
| Credentials, audit, metadata, recordings | Held in Safes on the Vault's own block volumes, encrypted at rest under CyberArk's hierarchical model — per-object AES-256 keys, an RSA-2048 key pair, a server key that starts the Vault (held in an HSM where one is used, Q-STOR) and a recovery key for restoration [CA ✓] |
| Recording storage | Growth of the Vault and DR Vault block storage on a performance tier, with separate volumes for the OS, the Vault software and Safe data [CA] |
| Temporary recordings on nodes | Local SSD-tier volume (PSM) or local disk (PSMP), cleaned up after upload; never a network share [CA] |
| Backups | Made by CyberArk's replication utility to a dedicated local-disk backup server, then copied onward by the enterprise backup; no array/VM snapshots of a running Vault [CA] |
| Recording archive | On-premises S3-compatible object storage with object lock (WORM); accredited at the classification; legal hold by object lock |
| Tier 0 / Tier 1 escrow | Offline sealed envelopes with split knowledge (Tier 0); sealed envelopes or an encrypted export refreshed each rotation (Tier 1) |

**[ISM]** *Guidelines for Database Systems* and *Guidelines for Cryptography* — protection of stored
credentials and audit; *Guidelines for Data Transfers and Content Filtering* — the CDS and media handling
for SECRET.

## 4.3 Data in transit security

All in-transit protection is specified in [4.1](#41-tls) and the trust-boundary table in
[8.3](#83-security-policies). Principles: every management, logging and session hop uses TLS, SSH or the
Vault's encrypted protocol; the F5 is pass-through only (no decryption of session or PVWA client-cert
traffic); credentials are injected into sessions and never shown; no flow crosses classifications and
software enters SECRET only through the CDS.

## 4.4 Solution hardening and modifications

### 4.4.1 Network, OS and process hardening

| Area | Hardening |
|---|---|
| Network | Default-deny between every zone; only the flows in [8.2](#82-data-flows) are permitted. Session traffic reaches nodes only via the F5 (SNAT), so no node has a route to the user zones and the firewall remains the zone boundary |
| OS (Windows) | Windows Server 2022 SOE with CyberArk PSM hardening and AppLocker; the RDSH role permitted; each deviation recorded for Security; only PSMConnect, PSMAdminConnect and administrators through PSM may log on |
| OS (Linux) | RHEL 8 SOE (minimal for PTA); PSMP `sshd` restricted, administration on 2222 from PSM and Ansible only; target `sshd` restrictions applied at enforcement |
| Process | EDR in block mode on Tier 0 nodes; exclusions proven in non-production so EDR/AppLocker do not block PSM or client tools (R10); monthly hardening re-check on Tier 0 nodes |
| Tier 0 governance | Consumer nodes in their own OU and GPOs; no lower-tier management agents or logon rights; patched within the Tier 0 window; every interactive logon alerted to DSOC (DEC-19) |
| Known-defect remediation | Sub-CA removed from Trusted Root (GPO fixed at source); PVWA revocation check re-enabled; `ClientAuthTrustMode = 2` workaround removed |

### 4.4.2 Application hardening

| Area | Hardening |
|---|---|
| Session policy | 12-hour maximum; 60-minute idle disconnect; clipboard disabled except approved platforms; no drive, printer or USB redirection; file transfer only by each platform's logged method; up to four sessions per user; NLA and TLS to targets |
| PVWA | `pkipn` enabled (matches the certificate Principal Name); `ValidatePKICertificate = Yes` performs extended validation, discarding client certificates that use elliptic curves or SHA-1 for hashing or signing, with issuer validation restricting PKIPN to the configured issuers (12.6+) [CA ✓]; IIS requires client certificates; only the smart-card issuing CAs trusted for client login |
| PSM | Direct RDP disabled (DEC-01); sessions launched only via PVWA *Connect* with a one-time token; recording always on |
| PSMP | Ticket prompt enforced; validation only through PVWA; shared host key; MFA-caching short-lived keys |
| Break-glass platforms | Exclusive access and dual control for break-glass and high-risk accounts; one-time passwords |
| CND isolation | CND Safes, roles and pools; no non-CND access; any CND Safe membership change requires CND dual control and alerts CND and DSOC |

**[ISM]** *Guidelines for System Hardening* — operating system, application and authentication hardening;
*Guidelines for System Management* — the administration network and jump-server model.

## 4.5 Supporting security controls

| Control | Design | ISM mapping |
|---|---|---|
| Bypass prevention | At enforcement: firewall blocks (F26), Windows target GPOs, Linux `sshd` restrictions, jump-host retirement; PTA and Splunk detect attempts | *Restrict administrative privileges*; *Guidelines for Networking* |
| No standing privilege (DEC-18) | Privileged AD groups hold no permanent personal members; domain administration via vaulted accounts through PSM or time-bound membership; monthly attestation; changes alert DSOC | ISM-0445 (dedicated privileged account, used only for privileged duties); *restrict administrative privileges* (Essential Eight ML3) |
| Privileged workstations (A9) | Only dedicated administration-workstation networks (Z1/Z2) may reach PVWA and the PSM/PSMP entry points (F1–F3) | *Secure administration*; privileged operating environment |
| Segregation of duties | Administrators work only through PSM to the Vault admin VMs and cannot delete recordings or audit; Security reviews a monthly sample of administrator sessions; CyberArk administrators are not members of CND Safes | *Guidelines for Personnel Security*; *Guidelines for System Monitoring* |
| Break-glass custody and assurance | ≥ 2 cleared custodians per site; no envelope opened alone; every opening logged with an incident ticket; Tier 0/Tier 1 logons alert DSOC; rotate-and-reseal after use; six-monthly "AD down"/"CyberArk down" tests; one register per classification | ISM-1610 (documented and tested), ISM-1611 (only when normal authentication cannot be used), ISM-1612 (authorised activities only), ISM-1613 (centrally logged), ISM-1614 (custodian changes credentials after any other party's access), ISM-1615 (tested after credential change), ISM-1685 (long, unique, unpredictable, managed credentials) |

## 4.6 Auditing and log management

| Item | Design |
|---|---|
| Sources | Vault audit (XSL syslog), PSM/PSMP, PVWA, CPM, PTA, F5, ServiceNow validation and OS logs |
| Path | Sources → Cribl → Splunk over TLS; DSOC triages 24×7; SECRET content copied via the CDS |
| Client-address join | The F5 logs each connection's original client address (behind SNAT) to Splunk, joined to the session logs |
| Use cases (minimum) | Revocation-check login spikes; emergency path used; break-glass check-out; *Retrieve* outside break-glass; direct non-PSM logon to an onboarded target; PTA high-risk alert; repeated failed authentication; CPM failure; recording upload failure; PSM/PSMP/PTA down; out-of-hours session; dormant account use; Safe permission change; privileged AD group change; privileged logon by a personal account; Vault administration session. Catalogue in Attachment E (RD6); core set live before Wave 1, full set before the first enforcement |
| Recording access | Only the Auditor role retrieves recordings; every retrieval audited; requests met within 5 business days; purge, disposal register and legal hold at end of retention |
| Log retention | Per the SIEM platform policy; recordings per the records authority (no purge until set) |

![DD-8 Logging, monitoring and detection pipeline](dd-images/dd-fig08-logging-detection.svg)

*Figure DD-8 — Logging, monitoring and detection pipeline.*

**[ISM]** *Guidelines for System Monitoring* — event logging and auditing; ISM-1650 (privileged account
and security-group management events centrally logged); centralised, time-synchronised logging with
protected integrity.

## 4.7 ISM control alignment and Essential Eight mapping

*(This subsection maps the design to the ISM. The cited controls (ISM-0445, 1173, 1682, 1650, 1610–1615
and 1685) are verified verbatim against the ISM (September 2026); see [1.1](#11-reference-documents). The
full statement of applicability and the control-responsibility matrix — inherited, shared, this system —
form part of the system security plan, RD10.)*

| Security objective | Design element | ISM guideline / control | Responsibility |
|---|---|---|---|
| Restrict administrative privileges | Vaulted, brokered, recorded access; no standing privilege (DEC-18); privileged workstations (A9) | *Restrict administrative privileges* (Essential Eight ML3); ISM-0445 | This system |
| Phishing-resistant MFA for privileged users | PKIPN smart-card login (DEC-15): hardware-only issuance, PIN with lockout, trust only smart-card issuing CAs | ISM-1173 (MFA for privileged users); ISM-1682 (MFA is phishing-resistant) | This system + PKI |
| Credentials protected and rotated | Vault encryption; CPM rotation; credentials never shown; break-glass one-time passwords | ISM-1685 (long, unique, unpredictable, managed credentials); *Guidelines for System Hardening* (authentication) | This system |
| Privileged event logging and monitoring | Full source set to Splunk; DSOC use cases; PTA analytics; admin-session recording | *Guidelines for System Monitoring*; ISM-1650 | Shared: SIEM collects; this system defines use cases |
| Network segmentation | Ten zones, default-deny, pass-through F5, SNAT (DEC-16) | *Guidelines for Networking* | This system + Network |
| Transport and at-rest cryptography | ASD-approved TLS; Vault at-rest encryption; object-lock archive | *Guidelines for Cryptography* | This system |
| Emergency (break-glass) access | Tiered custody (DEC-17); internal emergency users; split knowledge; six-monthly tests; custodian rotates after use; central DSOC logging | ISM-1610–1615 (emergency access documented/tested, used only when normal auth fails, authorised activities, centrally logged, custodian-changed after access, tested after change); ISM-1685 | This system |
| Patching and currency | Node-by-node drain patching; vendor upgrade order; supported OS for the service life | *Patch operating systems / applications* (Essential Eight); *Guidelines for System Management* | Shared: Platform, CyberArk |
| Data backup and recovery | Daily Vault backup; DR Vault; quarterly restore test; numeric RTO/RPO | *Regular backups* (Essential Eight); *Guidelines for System Management*; NIST SP 800-34 | This system |
| Media handling and cross-domain | CDS into SECRET; classification-bound storage; object lock | *Guidelines for Data Transfers*; *Guidelines for Media* | Inherited + this system |
| Personnel and physical security | Cleared custodians; safes; separation of duties | *Guidelines for Personnel / Physical Security* | Inherited |
| System authorisation | Non-production-first; authority to operate before production; PVT condition (DEC-20) | ISM system authorisation | This system + accreditation authority |

---

# 5. Authentication, Authorisation, Audit

**Authentication.** Privileged users authenticate to PVWA by smart card (PKIPN, DEC-15). The certificate
carries the user's UPN in the SAN (*Principal Name*), which PKIPN authenticates on [CA ✓]. The LDAP
profile's `UserLogonName` is set to `userPrincipalName` [CA]; the Vault resolves the LDAP user by UPN, and
access is granted only if that account's groups confer it. The full build and test steps are in the
[PKIPN runbook](../cyberark-pvwa-pkipn/README.md) (RD11). The login sequence is shown below.

![DD-4 PKIPN smart-card login](dd-images/dd-fig04-pkipn-login.svg)

*Figure DD-4 — PKIPN smart-card login to PVWA (sequence). Revocation is fail-closed; UPN is resolved against the classification's directory.*

*Revocation (fail-closed, C9, R8).* Each PVWA node checks every login against OCSP with CRL fallback,
through the proxy (F8); SECRET uses the internal CDP. Revocation is validated by IIS and Windows
certificate-chain validation on each node; the non-production test proves it by refusing a revoked
certificate. If a node can reach neither OCSP nor a valid cached CRL, smart-card login on that node fails;
CRL freshness and OCSP reachability are monitored so an alert is raised well before a cached CRL expires,
and internal emergency users remain as the revocation-outage path.

*Multi-factor (DEC-15).* A smart-card login is two factors — the card (non-exportable key) and the PIN
(verified by the card; never seen by PVWA). It qualifies as phishing-resistant MFA (ISM-1682) only when:
certificates are issued only to hardware cards under a template or issuance policy that forbids software
keys; the card requires the PIN and locks after a small number of failures; and PVWA trusts only the
smart-card issuing CAs, so a software-held certificate is refused. Because `ValidatePKICertificate = Yes`
discards certificates that use elliptic curves or SHA-1 [CA ✓], the smart-card issuing CA must issue RSA
certificates signed with SHA-256. These are confirmed per classification (Q-CARD) and proven in
non-production. PSMP users authenticate with AD plus PVWA MFA caching (a short-lived SSH key issued after
smart-card login).

**Authorisation (RBAC).** Access is by Safe, per team and classification.

| Role | Permissions |
|---|---|
| End user | *Use*, *List*; **no** *Retrieve* |
| Approver | Approves dual-control and break-glass requests |
| Safe Manager | Manages Safe membership |
| Auditor | Retrieves recordings and reviews session audit (retrieval audited) |
| CyberArk Administrator | Administers the platform through PSM; not a member of CND Safes |
| CND | Administers CND-owned tools through the CND pools and Safes only |

CPM rotates credentials at onboarding and on each platform's schedule; break-glass accounts use exclusive
check-out, dual control, a ticket and rotation on check-in, with one-time passwords. Rotation is applied
only after the account owner signs the dependency checklist, because rotation can break hard-coded
credentials and scripts (R7). The credential lifecycle is shown below.

![DD-7 Credential lifecycle and CPM rotation](dd-images/dd-fig07-credential-rotation.svg)

*Figure DD-7 — Credential lifecycle: onboarding, CPM verify/change/reconcile, and break-glass check-out.*

**Audit.** Logging, use cases and recording access are specified in
[4.6](#46-auditing-and-log-management). Every privileged action is attributable through the combination
of the PVWA smart-card login, the ticket, the session recording, the F5 client-address join, the Vault
audit (to PTA and Splunk) and the DSOC use cases. Tier 0/Tier 1 break-glass logons and Vault
administration sessions are always-alerted use cases.

---

# 6. Backups, Resiliency and Scalability

## 6.1 Backups

| Item | Design |
|---|---|
| Vault backup | Daily to a dedicated backup server using CyberArk's replication utility, in addition to the DR Vault (which protects against corruption replicated to the DR copy) *(to be validated against the existing Vault backup)*; every backup monitored |
| Restore test | In the PVT and quarterly thereafter, a backup is restored to an isolated recovery host in the same classification (Q-DR), never to non-production; elapsed time recorded (DR-03) |
| Configuration backup | Every new server's configuration backed up with 30-day retention; a restore tested for each role |
| Recording protection | Recordings uploaded to recording Safes and replicated to the DR Vault; archived to object storage at end of active period or when storage runs short |
| Exclusion | No array or VM snapshot of a running Vault is used as backup or DR [CA] |

## 6.2 Resilience

Component resilience uses the model CyberArk supports and that Tier 0 practice expects. The numeric
targets below are confirmed by Service Operations against the BIA. Vault failover is measured in
non-production before the authority to operate; site failover, production Vault failover and backup
recovery are measured in the PVT; all are re-measured annually.

| Component | Model | Failure → recovery | RTO | RPO |
|---|---|---|---|---|
| Session pool node | Active-active behind F5 | Other nodes take new sessions; node rebuilt from automation | New sessions < 1 min; rebuild 1 business day | Credentials: none lost; node sessions end; local recordings upload on return *(HA-04)* |
| Session pools, one site | Active-active, both sites | F5 DNS answers with the other site | New sessions < 5 min, half capacity | As for a node |
| PVWA | Active-active, 2 per site | Other nodes/site continue | < 5 min | None (state in the Vault) |
| Vault | Active / passive (DR Vault) | Components hold both addresses and reconnect (DR-02) | 1 hour | 15 min (credentials/audit); 1 hour (recordings) |
| Vault + DR Vault | — | Rebuild from backup using Tier 0 envelopes; Tier 1 escrow sustains critical services | 24 hours | 24 hours (daily backup) |
| CPM | Active / standby | Activate the standby CPM | 4 hours (rotations wait; sessions unaffected) | None |
| PTA | Active / passive DR | Manual failover by runbook: promote the secondary to primary; PTA reconnects to the active Vault via its local `Vault.ini` [CA ✓]; the Vault's audit-syslog destination is re-pointed to the promoted PTA [CA]; Splunk use cases continue meanwhile | 4 hours (incl. the approved Vault restart); rebuild 2 business days | Near zero for analytics (continuously replicated on TCP 27017 [CA ✓]); config daily |
| Vault administration VM | Two independent hosts | The other site's VM continues | Immediate; rebuild 1 business day | 24 hours (daily config backup) |
| ServiceNow | — | Emergency path | Immediate via the emergency path | — |
| Recording upload | Local retry | Held on the PSM disk, retried, alerted | — | None while the 150 GB disk lasts (~1 day at full load) |

DR test cadence: Vault failover (DR-02) — non-production before the authority to operate, PVT, annual;
backup restore (DR-03) — PVT then quarterly; site failover (HA-03) — PVT then annual; break-glass /
"AD down" / "CyberArk down" — six-monthly.

## 6.3 Scalability

| Dimension | Design |
|---|---|
| Session capacity | Each classification starts with 4 consumer PSM; contingency nodes (PROTECTED +3, SECRET +2) are pre-approved and built when the scale-out trigger fires (any node > 42 sessions on 3 business days in a month) |
| Horizontal scale | Pools are active-active behind F5; adding a node is an Ansible rebuild plus an F5 pool-member add, maintaining one version per pool (C6) |
| PVWA / CPM | 0–3 additional PVWA/CPM nodes per classification may be added after the discovery load measurement |
| Recording storage | Block-storage growth on the Vault and DR Vault, monitored; archive to object storage when short; replication lag alerts above 15 minutes |
| New targets / connectors | Standard connectors first; niche and custom connectors added in later waves after passing the non-production test matrix (Attachment H, RD9) |
| New waves | Each wave adds platforms, accounts, target flows and, at enforcement, bypass blocks; waves are capped at ≤ 300 accounts and ≤ 60 users |

---

# 7. Monitoring and Control Concept

Monitoring is delivered by the Monitoring and Control team with DSOC for security detection. Health and
capacity alerts reach the owning support group; security use cases reach DSOC via Splunk. Events reach
Splunk within 5 minutes (NFR4). The logging and detection pipeline is shown in
[Figure DD-8](#46-auditing-and-log-management).

## 7.1 Fault management

| Item | Design |
|---|---|
| Health checks | F5 TCP monitors every 10 s; a failed node is disabled through the F5 (iControl REST) with an F5 Operator role limited to the PAM partition (R4) |
| Component health | PSM, RDS, PSMP (`psmpsrv`, `sshd`, AD Bridge), PTA, Vault administration VMs and non-production monitored for service state |
| Fault alerts | PSM/PSMP or PTA down; CPM failure; recording upload failure; Vault replication lag > 15 min; certificate expiry 60 days ahead; daily backup success; CRL freshness and OCSP reachability per PVWA node |
| Routing | Each alert routed to its support group; security-relevant faults also become DSOC use cases |
| PTA detection | Alert-only initially; each automatic response needs Security approval after four weeks of tuning; while PTA is down the Splunk use cases continue (R14) |

## 7.2 Performance management

| Item | Design |
|---|---|
| Session metrics | Sessions per node (alert at 42), CPU, RAM, disk per node |
| Launch time | ≤ 15 s after *Connect* (NFR3); measured in non-production and monitored in production |
| Log latency | ≤ 5 min to Splunk (NFR4) |
| Replication | Vault → DR Vault lag monitored and alerted above 15 min (average 3–17 Mbit/s) |
| F5 | Virtual-server health, drain state and connection counts; connection log with client address to Splunk |

## 7.3 Capacity management

| Item | Design |
|---|---|
| Scale-out trigger | Any node above 42 sessions on 3 business days in a month triggers a change for contingency nodes |
| Capacity model | Attachment C (RD4); Wave 1 real usage replaces the estimates after go-live |
| Storage | Recording-storage growth monitored (12–67 TB a year per copy); archive to object storage when short |
| PVWA / CPM | Load measured in discovery; nodes added if required |
| Licence headroom | Session (CAL), Splunk ingest (measured in non-production; Cribl filtering) and CyberArk entitlement tracked against demand |

---

# 8. Network integrations

## 8.1 Network configuration

Every component sits in one of ten security zones; a firewall separates every zone from every other, and
the default rule is deny.

| Zone | Contains | Trust | Accepts from |
|---|---|---|---|
| Z1 User | Dedicated consumer administration and auditor workstations | Low–medium | — (users initiate) |
| Z2 CND | Dedicated CND workstations | Low–medium | — |
| Z3 PAM access | F5 virtual servers; PVWA | Medium | Z1, Z2; ticket checks from Z4; PTA and admin VMs; monitoring |
| Z4a Session, consumer | Consumer PSM and PSMP | Highest (Tier 0) | F5 only; live monitoring group; monitoring, Ansible |
| Z4b Session, CND | CND PSM and PSMP | High | F5 CND virtual servers; CND monitoring group; administration from Z4a; monitoring, Ansible |
| Z5 PAM core | Vault, DR Vault | Highest | 1858 from Z3/Z4/Z6/Z9; 9022 from Z9 |
| Z6 PAM management | CPM, PTA | High | Vault audit syslog; DC events; administration through PSM |
| Z7 Targets | Windows, Linux/Unix, network, SQL Server, PostgreSQL, web, OOB | Varies | Z4 sessions and Z6 CPM only, after enforcement |
| Z8 Enterprise services | AD, DNS, NTP, PKI, F5 DNS, ServiceNow, Cribl, Splunk, monitoring, patching, EDR, backup, Ansible | High | As each service requires |
| Z9 PAM administration | Vault administration VMs | Highest | Administration through PSM; monitoring, Ansible |

![DD-2 Network segmentation and firewall flows](dd-images/dd-fig02-network-zones-ports.svg)

*Figure DD-2 — Network segmentation (one classification): default-deny zones with the permitted flows, ports and initiators.*

**Addressing, DNS and load balancing (DEC-16).** 85 new IP addresses in total (59 VMs, 26 F5 LTM virtual
servers); 103 DNS records (VM and virtual-server A records, 12 F5 DNS wide-IP service names, 6 delegation
records). F5 LTM: one virtual server per service per site (8 per classification), TCP pass-through, SNAT,
source-address persistence, TCP idle timeout ≥ 3,900 s. F5 DNS: 4 wide IPs per classification, active-
active, 30-second TTL, no DNS persistence; the wide-IP subdomain is delegated from enterprise DNS to the
F5 DNS listeners at each site; iQuery (4353) for site health. Inter-site replication bandwidth (Vault →
DR Vault) averages 3–17 Mbit/s and is confirmed by Network before build. Fallback: if F5 DNS is
unavailable (Q-GTM), a static name points at the primary site (whose pool includes secondary nodes) and
site failover is a manual DNS change (F29, R16).

## 8.2 Data flows

The firewall rule matrix below is the authoritative build specification; Attachment A (RD2) realises it
as rules, each flow-tested. "Both sites" means either site to either site.

| # | From → To | Ports | Initiator | Purpose | Implemented by |
|---|---|---|---|---|---|
| F1 | Z1/Z2 (workstation networks) → Z3 (PVWA) | TCP 443 | User | PVWA portal and *Connect* | Pre-cutover |
| F2 | Z1 → Z3 (F5 consumer virtual servers) | TCP 3389, 22 | User | Sessions to the consumer pools | Pre-cutover |
| F3 | Z2 → Z3 (F5 CND virtual servers) | TCP 3389, 22 | User | Sessions to the CND pools | Pre-cutover |
| F4 | Z1/Z2 → Z8 (enterprise DNS → F5 DNS listeners) | UDP/TCP 53 | Workstation, then resolver | Resolve wide IPs | Pre-cutover |
| F5 | Z3 (F5) → Z4a/Z4b (same site) | TCP 3389, 22 | F5 (pass-through, SNAT) | Load-balanced sessions to local nodes | Pre-cutover |
| F6 | Z4a/Z4b (PSMP) → Z3 (PVWA), both sites | TCP 443 | PSMP | Ticket validation for SSH [CA] | Pre-cutover |
| F7 | Z3 (PVWA) → Z8 (ServiceNow) | TCP 443 | PVWA | Ticket validation | Pre-cutover |
| F8 | Z3 (PVWA) → Z8 (proxy → CRL/OCSP; internal CDP in SECRET) | Proxy port, then TCP 80 | PVWA | PKIPN revocation checks | Pre-cutover |
| F9 | Z3, Z4, Z6, Z9 → Z5 (Vault/DR Vault), cross-site | TCP 1858 | Component | Vault protocol | Pre-cutover |
| F10 | Z9 (admin VMs) → Z5, cross-site | TCP 9022 *(to be validated)* | Admin VM | PARAgent remote administration | Pre-cutover |
| F11 | Z5 (Vault) → Z5 (DR Vault), cross-site | TCP 1858 | Vault | Replication (existing) | Existing |
| F12 | Z5 (Vault) → Z6 (PTA) | TCP 6514 if TLS listener supported, else 514 by exception (default 514 [CA]) | Vault | Vault audit, incl. session activity, for analytics | Pre-cutover |
| F13 | Z8 (DCs or SIEM) → Z6 (PTA) | Per design baseline | Source | DC events for analytics | Pre-cutover |
| F14 | Z6 (PTA) → Z3 (PVWA) | TCP 443 *(to be validated)* | PTA | PTA alerts in PVWA | Pre-cutover |
| F15 | Z4, Z6, Z9 → Z8 (AD) | 53, 88, 389, 636, 464, 445 | Component | Name resolution, Kerberos, GPO, password change, LDAPS, AD Bridge | Pre-cutover |
| F16 | Z3, Z4, Z5, Z6, Z9 → Z8 (Cribl) | TCP 6514 or 9997 | Component | Logging | Pre-cutover |
| F17 | Z8 (monitoring) → Z3, Z4, Z6, Z9 | Monitoring ports (RD2) | Monitoring | Health | Pre-cutover |
| F18 | Z8 (monitoring) → Z3 (F5 management) | TCP 443 (iControl REST), Operator role on the PAM partition | Monitoring | Drain a failed node (R4) | Pre-cutover |
| F19 | Z8 (F5 DNS) → Z3 (F5 LTM), both sites | TCP 4353 (iQuery) | F5 DNS | Site health for global load balancing | Pre-cutover |
| F20 | Z8 (Ansible) → Z4, Z6, Z9 | TCP 5986 (WinRM), 22 (2222 on PSMP) | Ansible | Build and configuration | Pre-cutover |
| F21 | Z4, Z6, Z9 → Z8 (patching, NTP, CRL/OCSP, EDR, backup) | Per service | Component | Operations (Z5 reaches only NTP and backup) | Pre-cutover |
| F22 | Z4a (consumer PSM, CyberArk admins) → Z4, Z6, Z9 | TCP 3389 (PSM/admin VMs), 2222 (PSMP), 22 (PTA) | Admin, through PSM | Server administration | Pre-cutover |
| F23 | Z4a/Z4b (PSM) → Z7 | TCP 3389; 1433; 5432; 443; others per inventory | PSM | Sessions to targets | Before each wave |
| F24 | Z4a/Z4b (PSMP) → Z7 | TCP 22 | PSMP | SSH sessions to targets | Before each wave |
| F25 | Z6 (CPM) → Z7, Z8 (AD for domain accounts) | Per platform (445/RPC, 22, DB ports, LDAPS 636) | CPM | Verify, change, reconcile | Before each wave |
| F26 | Z1, jump hosts → Z7 | Administrative ports | — | **Denied**, then jump hosts retired | At enforcement |
| F27 | Z1 (named monitoring group) → Z4a; Z2 (CND monitoring group) → Z4b | TCP 3389 | Operator, via PVWA *Monitor* | Live monitoring to the node running the session [CA] | Pre-cutover |
| F28 | Z9 (admin VMs) → Z3 (PVWA) | TCP 443 | Admin VM | PVWA administration | Pre-cutover |
| F29 | Z3 (primary-site F5) → Z4a/Z4b at the secondary site | TCP 3389, 22 | F5 | **Fallback only** (no F5 DNS): primary virtual servers balance secondary nodes | Only if F5 DNS unavailable |
| F30 | Z6 (active PTA) → Z6 (DR PTA), cross-site | TCP 27017 (DB replication), 22 (file sync) [CA ✓] | PTA | Keep the DR PTA synchronised | Pre-cutover |

No user or session flow runs between Z4a and Z4b, or between Z6 and Z9; the only Z4a→Z4b flow is F22. No
flow runs from Z1/Z2 to Z5, Z6 or Z9, or, after enforcement, from Z1/Z2 to Z7.

**Non-production flows.** The non-production environment is a single PROTECTED zone holding test data
only, with a dedicated F5 partition and route domain and **no route to the production PAM zones**. Its
flows (NP1–NP15) mirror F1–F25 within that zone, plus a non-production ServiceNow instance and the Splunk
test index; production flows are prepared before cut-over but carry no traffic until the authority to
operate.

## 8.3 Security policies

Default-deny segmentation; only the listed flows are permitted. Trust-boundary controls:

| Boundary | Authentication | Encryption | Inspection | Logging |
|---|---|---|---|---|
| Z1/Z2 → Z3 (PVWA, F1) | Smart card (PKIPN) with revocation | TLS 1.2+/1.3 | None (TLS end to end to PVWA) | PVWA and F5 logs to Splunk |
| Z1/Z2 → Z4 sessions (F2/F3/F5) | RDP: one-time PVWA token; SSH: AD + MFA-caching key | RDP TLS/NLA; SSH | F5 pass-through, no decryption | F5 client-address log; session log and recording |
| Z3/Z4/Z6/Z9 → Z5 (Vault, F9/F10) | Component/admin credentials | Vault protocol 1858; PARAgent 9022 | Vault firewall | Vault audit to PTA and Splunk |
| Z4/Z6 → Z7 (targets, F23–F25) | Vaulted credential, never shown | RDP TLS, SSH, TLS where supported | None | Target logs; bypass use cases in Splunk |
| Z4a → Z4b/Z6/Z9 (admin, F22) | CyberArk admin through PSM, with a ticket | RDP TLS, SSH | None | Recorded PSM session; "Vault administration session" use case |
| Z8 → PAM zones (F17/F18/F20) | Least-privilege service accounts (F5 Operator on the PAM partition only) | TLS, WinRM/HTTPS, SSH | None | Change/access logs to Splunk |
| Between classifications | None: no flows | — | — | — |
| Into SECRET (media only) | CDS approval | As the CDS defines | CDS content checks | CDS records |

## 8.4 IT Service management approach

| Item | Design |
|---|---|
| Ticketing integration | CyberArk's ServiceNow integration on PVWA (DEC-02); PSMP validates through PVWA (443 only); specified in Attachment D (RD5) |
| Eligible tickets | Incidents, Problem tasks, Service Requests and Standard Change tasks; Normal Changes in *Implement* inside their window. Eligible states and the requester field fixed in Attachment D before build |
| Validation logic | In ServiceNow (DEC-08): a computed eligibility flag true only for an eligible type and state, inside the Change window, assigned to a person, with a CI set; refreshed every 5 minutes. PVWA confirms the connecting user is the ticket's assignee. The exact field match, supported ticket types and requester logic are fixed in Attachment D (RD5) against the deployed ServiceNow and CyberArk versions, as the native integration's out-of-the-box fields and types are version-dependent; the computed flag (DEC-08) carries any types beyond the native set |
| Target CI | Not in the baseline; may be added later if the integration supports it and CMDB data is verified (Q-SNOW) |
| Failure handling | Unreachable, slow (> 10 s), error or invalid → denied |
| Emergency path | Named emergency group (≤ 10 per classification, Security-approved); reason plus dual-control approval in PVWA (works when ServiceNow is down); 4-hour limit; immediate DSOC alert; retrospective ticket and Security review next business day |
| Change governance | Production changes go through the CAB at cut-over, each wave and each enforcement; new servers registered in the CMDB with their support group; assignment groups and a standard change template built by the ServiceNow team |
| Service tier | ServiceNow service tier reviewed before build because it is a hard dependency (C7, R3); non-production instance confirmed |

---

# 9. Lifecycle management

## 9.1 Licence and vendor support

| Item | Design |
|---|---|
| CyberArk entitlement | PSM, PSMP, PTA and non-production within the CyberArk entitlement or purchased (A2); vendor professional services available for peak demand |
| Windows Server | 32 VMs (24 production, 5 contingency, 3 non-production); per-VM or per-host licensing confirmed before build (456 cores if per VM) |
| RHEL | 27 subscriptions (24 production, 3 non-production) |
| RDS and Windows CALs | ≈ 655 of each (Per-User RDS CALs: 292 PROTECTED, 237 SECRET, 116 OFFICIAL, including 17 CND each); enterprise-agreement coverage confirmed |
| F5 | 26 LTM virtual servers; 3 F5 DNS modules (one per classification), availability confirmed (Q-GTM) |
| Support window | CyberArk 14.6 supported for the service life; Windows Server 2022 extended support to October 2031; RHEL 8 maintenance to May 2029 *(to be validated)* |

## 9.2 Patch management

| Item | Design |
|---|---|
| Node patching | Node by node with drain: monitoring disables the node via iControl REST, the node is patched, then returned to the pool; other nodes unaffected |
| Upgrade order | CyberArk upgrades follow the vendor order (Vault, PVWA, CPM, PSM/PSMP, PTA), validated in non-production first, a pool upgraded as a whole (a ~4-hour drained window or a parallel pool); each upgrade needs CAB approval |
| OS patching | Monthly, with drain (Windows and Linux Platform); Tier 0 nodes within the Tier 0 window |
| Hardening-safe | DevSecOps provides scanning and patching that preserves hardening; EDR/AppLocker exclusions re-validated |
| Recurring updates | WebDriver and client-tool updates; CAL and certificate renewals (expiry alerted 60 days ahead) |
| Version consistency | One CyberArk version per pool maintained through patching (C6); drift mitigated by pool-level upgrades rehearsed in non-production (R13) |

## 9.3 Development lifecycle

| Item | Design |
|---|---|
| Environments | PROTECTED non-production (production-spec PSM) is the development and test environment; it holds test data only, has no route to the production PAM zones, runs the same versions and automation as production, and is upgraded at least two weeks earlier |
| Non-production first | Every component, integration and control is built and tested in non-production before anything is installed in production (DEC-20); production follows only after this design is approved, every test is run with a test summary report, and the authority to operate is issued |
| Automation | Ansible roles are the unit of change; offline in SECRET; any node rebuilds from automation |
| Connectors and plugins | Standard connectors from the Marketplace first; custom connectors and CPM plugins built, security-reviewed, packaged into Ansible and tested in non-production (Attachment H, RD9); each custom item has a named owner and is regression-tested at every upgrade; client multi-user RDSH licensing confirmed before build (R15) |
| Change control | Production matches the accredited design; deviations go through design change control and a PVT configuration-compliance scan (R12) |
| Testing | The non-production campaign (smoke, functional, ticketing, security, HA, Vault failover/DR, performance, operational) runs before the authority to operate; the PVT runs the checks that need production's two sites and Vault pair (RD8) |

## 9.4 Transition to support

| Item | Design |
|---|---|
| Support model | L1 Service Desk, L2 Security Operations (24×7), L3 CyberArk team ([2.10](#210-support-concept)); assignment groups, categories and KB articles created |
| Handover artefacts | Operational runbooks (drafts validated in non-production testing), as-built records, Ansible automation (support rebuilds a node of each role), the upgrade procedure (rehearsed in non-production) |
| Service transition | Service transition package and hypercare plan; hypercare four weeks after each wave's go-live and enforcement |
| CMDB | New servers registered with their support group |
| Acceptance | Operational acceptance certificate and closure report at handover, when all waves are out of hypercare, alerts reach support groups, the support model and CMDB are in place, BAU funding is confirmed, and every open defect and concession is owned |

## 9.5 Training considerations

| When | Audience | What |
|---|---|---|
| Discovery | Team leads | Scope, commitments, inventory template |
| Before Wave 1 | All privileged users | Workforce notice on session recording |
| 4 weeks and 2 weeks before each wave | Wave users | Announcement and user guide; practical training (≥ 90% trained) |
| Go-live | Wave users | Floor-walking and a hypercare channel |
| ≥ 4 weeks before enforcement | Users and account owners | The date direct access is removed |
| At handover | Service Operations (L1/L2/L3) | Runbook walk-throughs, KB articles, upgrade and break-glass procedures |

User-facing change: PVWA login, a ticket for every session, no known credentials, recorded sessions, and
the session policy (clipboard/file-transfer limits and the 12-hour maximum, so long jobs run on the
target). A target type with no connector is raised through the inventory and either receives a connector
or a concession.

## 9.6 Decommissioning and disposal

*(This subsection completes section 9; the design authority's format list was truncated at 9.6. Added by
the author to cover end-of-life, pending confirmation of the intended heading.)*

| Item | Design |
|---|---|
| Jump-host retirement | Legacy jump hosts and direct administrative paths are retired at each wave's enforcement, after the wave is onboarded and bypass blocks are in place (F26) |
| Node decommissioning | A node removed from service is drained, removed from the F5 pool and DNS, and its VM and local recording volume sanitised per the classification's media-handling policy; any un-uploaded recording is uploaded first |
| OS uplift and retirement | RHEL 8 → RHEL 9 before May 2029; Windows Server 2022 uplift before October 2031; the superseded build is retired under change control |
| Recording disposal | Recordings are purged at end of the retention period set by the records authority, with a disposal register and legal-hold handling; no purge until the period is set |
| Break-glass disposal | On rotation or decommissioning, offline envelopes are destroyed under dual control and the tier register updated |
| Data sanitisation | Decommissioned Vault, backup and archive media are sanitised per the classification's media-security controls; object-lock (WORM) archives are disposed of only after the retention date |
| Service decommissioning | If the service is retired, credentials are returned to owners under dual control, direct paths are reopened under approved change, and all components are removed from the CMDB and monitoring |

---

*End of Detailed Design. This is a standalone low-level design for the CyberArk PSM, PSMP, PTA and PKIPN
solution across OFFICIAL, PROTECTED and SECRET; it is the build baseline on approval and is maintained
through the delivery and accreditation gates by the CyberArk architect.*
