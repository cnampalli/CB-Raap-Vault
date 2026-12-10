# Detailed Design — CyberArk Privileged Session Manager (PSM, PSM for SSH, PTA) and PVWA Smart-card Login (PKIPN)

| | |
|---|---|
| **Document type** | Detailed Design (low-level design) |
| **Status** | DRAFT v0.6 for architecture forum and accreditation review |
| **Date** | 2026-12-10 |
| **Author** | CyberArk architect (name to be added before approval) |
| **Scope** | OFFICIAL, PROTECTED and SECRET production; a PROTECTED non-production environment |
| **Platform** | CyberArk PAM Self-Hosted 14.6 — PSM 14.6.0.28, PSM for SSH 14.6.0.13, PTA 14.6.0.18 [CA] |
| **Change type** | Major |
| **Approval sought** | Endorsement of this design as the build baseline for non-production and, after the authority to operate, production |

## Document control

- Table DD-1 records the version history of this document, with the date, change and author of each version.

*Table DD-1 — Version history*

| Version | Date | Change | Author |
|---|---|---|---|
| 0.2 | 2026-12-08 | Complete detailed design with supporting documents RD2–RD10 | CyberArk architect |
| 0.3 | 2026-12-10 | Prose restated as bullet lists of complete sentences; Design Authority review findings DA-01 to DA-21 addressed | CyberArk architect |
| 0.4 | 2026-12-10 | Word-style presentation: numbered table captions (Table DD-1 to DD-52), an introductory sentence for every table and figure, and figures renumbered in document order | CyberArk architect |
| 0.5 | 2026-12-10 | Scope as two-column tables (in scope with reason for inclusion, out of scope with reason for exclusion); decisions with a rationale column; constraints, risks and issues, and use cases restructured to the standard columns; tables renumbered DD-1 to DD-54 | CyberArk architect |
| 0.6 | 2026-12-10 | Component scope rewritten: the in-scope table lists components only, with reasons stated in full and supported by CyberArk 14.6 documentation (RD12 to RD17) rather than decision references; activities, environments and outcomes moved to scope statements; out-of-scope reasons stated in full | CyberArk architect |

- The table below lists the approvers of this design, with each role's responsibility, the named approver and the decision and date (Table DD-2).

*Table DD-2 — Approvals*

| Role | Responsibility | Name | Decision and date |
|---|---|---|---|
| Design Authority / Enterprise Architect | Verifies the design and endorses it as the build baseline | AI-assisted Design Authority review, accepted by the document owner for this stage | PASS WITH CONDITIONS, 2026-12-10 (conditions below) |
| Security lead | Confirms the security controls and the accreditation evidence | To be named | Pending |
| Network manager | Confirms the zones, flows and F5 configuration | To be named | Pending |
| Service Operations manager | Confirms the support model, RTO and RPO | To be named | Pending |
| CyberArk lead | Owns the build against this baseline | To be named | Pending |

**Design Authority review (2026-12-10)**

- The Design Authority review of v0.2 raised 21 findings (DA-01 to DA-21), and v0.3 closes each of them by a design change, an owned risk or an owned open item.
- The re-verification of v0.3 returned the verdict PASS WITH CONDITIONS, so the design may be endorsed as the build baseline subject to the conditions below.
- Condition 1: the system owner formally accepts R2 at the baseline gate, or the contingency PSM nodes are built first.
- Condition 2: Q-HSM and Q-LIFE are closed at the design baseline.
- Condition 3: Q-PTASYS and Q-PTADC are closed before the non-production build.
- Condition 4: the Security lead approves R17 and R18 before any plaintext 514 exception or F27 rule is implemented.

## About this document

- This detailed design is a standalone, implementable specification.
- It states every component, zone, firewall flow, protocol, port, certificate, control and recovery procedure needed to build and accredit the platform.
- "Classification" means one of the three security domains (OFFICIAL, PROTECTED, SECRET).
- Counts are per classification unless stated otherwise.
- Each classification is built identically.
- The PROTECTED non-production environment is built to production specification so that per-node capacity and every integration are proven before the authority to operate.

**Tags**

- **[CA ✓]** denotes a CyberArk fact verified against current CyberArk PAM Self-Hosted documentation during authoring, recorded in [1.1](#11-reference-documents).
- **[CA]** denotes a CyberArk documentation statement to be confirmed against the version-pinned 14.6 page at baseline.
- **[ISM]** denotes a control verified verbatim against the ISM (September 2026).
- *(to be validated)* denotes any other unconfirmed statement, with its check named.

**Identifier prefixes**

- The identifier prefixes are: A assumption, C constraint, DEC decision, DEP dependency, R risk, F firewall flow, NP non-production flow, EX/IN external/internal interface, NFR non-functional requirement, HA/DR test case, and Q open item.

---

# 1. Reference information

## 1.1 Reference documents

- Table DD-3 lists the reference documents that support this design and the owner of each; RD12 to RD17 are the CyberArk 14.6 pages cited in the component scope.

*Table DD-3 — Reference documents*

| Ref | Document | Owner |
|---|---|---|
| RD1 | [High-level design](high-level-design.md) | CyberArk architect |
| RD2 | [Attachment A — Firewall and flow matrix](attachment-a-firewall-matrix.md) (realises [8.2](#82-data-flows)) | Network manager |
| RD3 | [Attachment B — Build sheet](attachment-b-build-sheet.md) (as-built record of each VM) | CyberArk architect |
| RD4 | [Attachment C — Capacity model](attachment-c-capacity-model.md) | CyberArk architect |
| RD5 | [Attachment D — ServiceNow integration specification](attachment-d-servicenow-integration.md) | CyberArk lead / ServiceNow team |
| RD6 | [Attachment E — SIEM use-case catalogue](attachment-e-siem-use-cases.md) | SIEM lead |
| RD7 | [Attachment F — Platform, Safe, role, CPM and connection-component baseline](attachment-f-baseline.md) | CyberArk architect |
| RD8 | [Attachment G — Test strategy and plans](attachment-g-test-strategy.md) | Test lead |
| RD9 | [Attachment H — Application integration intake and custom connector guide](attachment-h-application-integration.md) | CyberArk lead |
| RD10 | [Security risk assessment and system security plan](security-annex-sra-ssp.md) (per classification) | Security lead |
| RD11 | *PVWA Certificate Authentication (PKIPN) Guide* and the [PKIPN build runbook](../cyberark-pvwa-pkipn/README.md) | CyberArk lead |
| RD12 | CyberArk PAM Self-Hosted 14.6: [*Privileged Access Manager - Self-Hosted Architecture*](https://docs.cyberark.com/pam-self-hosted/14.6/en/content/pasimp/privileged-account-security-solution-architecture.htm) | CyberArk (vendor) |
| RD13 | CyberArk PAM Self-Hosted 14.6: [*What detections does PTA report?*](https://docs.cyberark.com/pam-self-hosted/14.6/en/content/pta/what-does-pta-detect.htm) | CyberArk (vendor) |
| RD14 | CyberArk PAM Self-Hosted 14.6: [*Digital Vault Security Requirements*](https://docs.cyberark.com/pam-self-hosted/14.6/en/content/security/cyberark-dv-server-security-standards-requirements.htm) | CyberArk (vendor) |
| RD15 | CyberArk PAM Self-Hosted 14.6: [*Remote Administration for the Vault/DR Vault*](https://docs.cyberark.com/pam-self-hosted/14.6/en/content/pasimp/remote-administration-for-the-vault-dr-vault.htm) | CyberArk (vendor) |
| RD16 | CyberArk PAM Self-Hosted 14.6: [*Integrate with Enterprise Ticketing Systems*](https://docs.cyberark.com/pam-self-hosted/14.6/en/content/pasimp/integrating-with-ticketing-systems.htm) | CyberArk (vendor) |
| RD17 | CyberArk PAM Self-Hosted 14.6: [*Security Information and Event Management applications*](https://docs.cyberark.com/pam-self-hosted/14.6/en/content/pasimp/integrating-with-siem-applications.htm) | CyberArk (vendor) |

**External references**

- The CyberArk PAM Self-Hosted 14.6 documentation is referenced for system requirements (PSM, PSM for SSH, recommended server specifications, PSM compatibility).
- It is also referenced for installation (PSM in a load-balancing environment, multiple PSM servers) and integrations (ServiceNow ticketing, PSM for SSH ticketing, dual control with ticketing, SIEM).
- It is further referenced for PTA (disaster recovery, network and port requirements, Vault syslog forwarding), PKI authentication (personal certificate) and multiple-PVWA installation.
- The Microsoft Windows Server lifecycle and the Red Hat Enterprise Linux lifecycle are referenced.
- The Australian Government *Information Security Manual* (September 2026) and the ASD *Essential Eight Maturity Model* are referenced.
- The Microsoft *Enterprise Access Model*, NIST SP 800-34 and ISO 22301 are referenced.

**Reference verification (2026-12-08)**

- The load-bearing CyberArk facts were verified against the **version-pinned 14.6** PAM Self-Hosted documentation, rendered in a browser.
- The ISM controls were verified against the supplied ISM (September 2026).
- Residual **[CA]** items are standard documentation statements for confirmation at baseline.

- Table DD-4 summarises each load-bearing fact that was verified, the finding and the source against which it was verified.

*Table DD-4 — Reference verification findings*

| Fact | Finding | Source (14.6) |
|---|---|---|
| PSM supported OS | Windows Server 2022 and 2019 only; 2025 not listed for PSM in 14.6 (appears v15.x); 2019 needs per-device RDS CALs or domain-level PSM users. | *PSM system requirements* |
| PSM load balancing | "The same version of PSM must be installed on all PSM servers" behind a load balancer. | *Install PSM in a Load-Balancing Environment* |
| PSM for SSH ticketing | PSMP sends the ticket ID to PVWA; PVWA validates it and returns the credential; PSMP needs HTTPS to PVWA. | *Integrate PSM for SSH with Enterprise Ticketing Systems* |
| PTA disaster recovery | Manual promote of Secondary→Primary on failover; fail-back demotes; single Secondary standby. | *PTA Disaster Recovery* |
| PTA ports | TCP 27017 (Primary→Secondary replication); syslog 514. | *PTA Port Usage: Outgoing Fixed Ports* |
| PKIPN / certificate validation | `pkipn` authenticates on the certificate Principal Name; `ValidatePKICertificate = Yes` rejects elliptic-curve and SHA-1/MD5 certificates; `PKIAuthorizedIssuer` restricts the issuer. | *PKI authentication (Personal Certificate) for the PVWA* |
| PSM concurrency basis | CyberArk cloud cap 60 sessions/PSM; self-hosted sizing higher. Design limit 42/node (16 vCPU/32 GB) conservatively. | *Recommended Server Specifications*; *AWS/Azure System Requirements* |
| ISM privileged / MFA / logging (verbatim) | ISM-0445 "dedicated privileged user account … solely for … privileged access" (ML1–3); ISM-1173 "MFA … to authenticate privileged human users" (ML2–3); ISM-1682 "MFA … is phishing-resistant" (ML2–3); ISM-1650 "Privileged user account and security group management events are centrally logged" (ML2–3). | ASD ISM (Sep 2026) |
| ISM break-glass (verbatim) | ISM-1610 "emergency access … documented and tested …"; ISM-1611 "only used when normal authentication … cannot be used"; ISM-1612 "specific authorised activities"; ISM-1613 "Use … centrally logged"; ISM-1614 "credentials … changed by the … custodian after … accessed by any other party"; ISM-1615 "tested after credentials are changed"; ISM-1685 credentials "long, unique, unpredictable and managed". | ASD ISM (Sep 2026) |
| Vault at-rest encryption | FIPS 140-2-aligned hierarchy: per-object AES-256, RSA-2048, server key to start the Vault (HSM where used), recovery key. | CyberArk Vault security / HSM integration |

- Every load-bearing fact above is verified.
- The CyberArk facts are verified against the version-pinned 14.6 documentation (rendered in a browser).
- The ISM controls are verified verbatim against the ISM (September 2026).
- The few remaining **[CA]** tags mark standard documentation statements (such as component build numbers) and the explicit design rules in the text (local block storage; no snapshots of a running Vault).
- The CyberArk lead reconfirms these items at baseline.

## 1.2 Glossary of terms

- Table DD-5 defines the terms and abbreviations used in this document.

*Table DD-5 — Glossary of terms*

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
| G0–G6 | The delivery gates defined in the impact assessment's delivery plan: G0 before Phase 0; G1 end of Phase 0 (architecture forum); G2 end of Phase 1; G3 end of non-production testing; G4 accreditation, before any production installation; G5 start of each wave; G6 before each wave's enforcement |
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

- Privileged access today is predominantly direct, using RDP, SSH, database and web connections from jump hosts or administration workstations.
- Credentials are known to, or retrievable by, administrators.
- Sessions are not isolated, recorded or tied to an approved change or incident.
- SIEM correlation is partial.
- Break-glass accounts are inconsistently vaulted.
- The consequences are standing knowledge of privileged credentials, unattributable privileged activity, and weak detection of misuse and bypass.
- These are the conditions that the ASD *Essential Eight* "restrict administrative privileges" strategy and the ISM privileged-access controls exist to prevent.
- This solution removes standing credential knowledge, requires an authorised ServiceNow ticket for every session, records every session, and blocks and detects bypass.
- It does so resiliently and supportably across the three classifications.

## 2.2 Current solution

- Table DD-6 describes the current state of each area of the existing solution.

*Table DD-6 — Current solution by area*

| Area | Current state |
|---|---|
| CyberArk | Each classification has a Vault (primary site), a DR Vault (secondary site), four PVWA nodes (two per site) and two CPM servers (active primary, standby secondary). A non-production Vault, PVWA and CPM exist in each classification; this change reuses the PROTECTED one. There is no PSM, PSMP or PTA. |
| Login | PVWA smart-card login (PKIPN) is proven only in development. |
| Access | Predominantly direct RDP, SSH, database and web access from jump hosts or dedicated administration workstations; credentials known or retrievable. |
| Sessions / detection | Sessions are not isolated, recorded or ticketed; SIEM correlation is partial. |
| Break-glass | Accounts exist but are not consistently vaulted or checked out. |
| Known defects | A Group Policy Object places an internal sub-CA in Trusted Root; the PVWA client-certificate revocation check is disabled; a `ClientAuthTrustMode = 2` workaround is present. All three are remediated before formal testing. |

- This design integrates the existing Vault, DR Vault, PVWA, CPM, ServiceNow, Cribl, Splunk, Active Directory and PKI rather than rebuilding them.

## 2.3 Component scope

- The scope of this change is set out in two parts.
- The first part lists the components that this change installs or integrates, and explains why each one is needed.
- The second part lists the activities, environments and outcomes that this change also delivers, which are not components in their own right.
- The reasons draw on the problem statement in [2.1](#21-problem-statement) and on the CyberArk PAM Self-Hosted 14.6 documentation (RD12 to RD17 in [1.1](#11-reference-documents)).

### 2.3.1 In scope

- Table DD-7 lists the components in scope and the reason each is included.

*Table DD-7 — Components in scope*

| Component | Reason for inclusion |
|---|---|
| Privileged Session Manager (PSM) | Administrators currently connect directly from jump hosts, know or can retrieve the credentials they use, and their sessions are neither isolated nor recorded (§2.1). CyberArk describes PSM as a central control point for initiating privileged sessions, which enforces which users may access each privileged account, when and for what purpose, and which connection protocols they may use (RD12). PSM records all activity in the session with DVR-like playback, stores the recordings in the Vault for authorised auditors, and gives access to targets without disclosing passwords or keys (RD12). PSM therefore provides the isolation, recording and credential protection that this change requires for Windows (RDP), database and web sessions. |
| PSM for SSH (PSMP) | Linux, Unix and network-device administration is performed over SSH, and administrators expect to keep using their native SSH clients. CyberArk describes PSM for SSH as providing the same central control point for SSH sessions, identifying which users may start a privileged session, when and for what purpose (RD12). It records all session activity as compact text recordings that are stored in the Vault, and connects users to targets without exposing the privileged password or key (RD12). PSMP therefore extends isolation, recording and credential protection to SSH targets without changing how administrators start a session. |
| Privileged Threat Analytics (PTA) | The problem statement identifies weak detection of misuse and bypass (§2.1). Isolation and recording show what happened in sessions that pass through CyberArk, but they cannot reveal a connection that avoids CyberArk altogether. CyberArk describes PTA as an additional security layer that continuously monitors the use of privileged accounts, both those managed in the Vault and those not yet managed, and raises an alert when activity departs from each user's normal profile (RD12). Its detections include *Suspected credentials theft*, where a user connects to a machine without first retrieving the credentials from the Vault, and *Unmanaged privileged account*, where a connection uses a privileged account that is not stored in the Vault (RD13). These are the indicators of bypass and misuse that this change must detect. |
| Vault administration VMs | CyberArk's Digital Vault security standard requires the Vault to run on a dedicated, hardened machine that is not a member of any enterprise domain and whose firewall is managed by the Vault software (RD14). The Vault therefore cannot be administered from general-purpose or domain-joined workstations. Vault administration uses the PrivateArk Client, which can reach the Vault only from IP addresses defined in the Vault's network area (RD12), and the Remote Control Client (PARClient), which sends commands to the Remote Control Agent on the Vault and DR Vault (RD15). Dedicated administration VMs give these tools a small, fixed and controlled set of source addresses in the most restricted zone (Z9), and they are reached only through PSM so that every Vault administration session is itself recorded (§4.5). One VM at each site keeps Vault administration available if a site is lost (§6.2). |
| ServiceNow ticket-validation integration | The problem statement requires every privileged session to be tied to an approved change or incident (§2.1). CyberArk's ticketing integration allows PVWA to validate an open ticket before it releases access to a privileged account, and ServiceNow is supported out of the box (RD16). For SSH sessions, PSMP passes the ticket number to PVWA, which validates it before the session proceeds (Table DD-4). The integration is specified in RD5. |
| SIEM integration (Cribl and Splunk) | SIEM correlation of privileged activity is currently partial (§2.1). CyberArk documents that the Vault sends audit records of user and Safe activity to SIEM applications over syslog, including over TLS, to create a complete audit picture of privileged account activity (RD17). Forwarding Vault audit records and PTA alerts to Splunk through Cribl allows the DSOC to correlate privileged activity with other security events and to act on PTA alerts. The use cases are catalogued in RD6. |
| PVWA smart-card authentication (PKIPN) | The ISM requires privileged users to use phishing-resistant multi-factor authentication, and PVWA smart-card login is currently proven only in development (§2.2). PKIPN authenticates the user on the certificate's principal name, and with certificate validation enabled PVWA rejects weak certificates and accepts only certificates from authorised issuers (Table DD-4). Bringing PKIPN into production gives privileged users a phishing-resistant login to PVWA, which is the entry point to every PSM and PSMP session. |

- In addition to the components above, the following activities, environments and outcomes are in scope.
- The components are deployed in OFFICIAL, PROTECTED and SECRET, at both sites in each classification, because the privileged-access weaknesses in §2.1 apply equally in each classification.
- A PROTECTED non-production environment is built, in which every component, integration and control is proven before any production installation, so that defects are found and accreditation evidence is produced without risk to production.
- Every in-scope privileged and break-glass account is onboarded, with platforms, Safes, roles and CPM rotation, so that administrators no longer know or hold the credentials they use.
- Bypass prevention and the retirement of jump hosts at enforcement are included, so that the direct access paths described in §2.2 are closed.
- Standing privilege is removed from privileged Active Directory groups, because personal administration accounts that keep standing privilege could reach targets without passing through PSM (R5).
- Break-glass tiering and CyberArk internal emergency users are included, so that CyberArk and Active Directory can still be recovered when either of them, or ServiceNow, is unavailable (§2.14).
- Operational monitoring of every new component is included, so that Service Operations can see the health of the service.
- Handover to Service Operations is included, so that the solution is operated and supported as business as usual across the three classifications.

### 2.3.2 Out of scope

- Table DD-8 lists the components out of scope and the reason each is excluded.

*Table DD-8 — Components out of scope*

| Component | Reason for exclusion |
|---|---|
| Vault, PVWA and CPM architecture (beyond the changes this design requires) | This design integrates the existing Vault, DR Vault, PVWA and CPM rather than rebuilding them (§2.2). Aligning them to version 14.6 is a dependency of this change rather than part of it (A1). |
| PSM HTML5 Gateway | The HTML5 Gateway provides browser-based access to PSM sessions without a native RDP client. Administrators in each classification already work from dedicated administration workstations with a native RDP client, and the sponsor has advised that browser-based access is not required at present. |
| CyberArk credential providers for application credentials | This change addresses privileged access by people (§2.1). Moving application service-account credentials to CyberArk's credential providers is a separate application-integration activity with its own owners and testing. |

- The following activities and outcomes are also out of scope.
- New non-production environments in OFFICIAL and SECRET are out of scope, because the evidence from the PROTECTED non-production environment supports the authorities to operate in all three classifications.
- Direct RDP to PSM without going through PVWA is out of scope, because a session launched from PVWA is the only path on which the ServiceNow ticket is checked for every session.
- Changes to applications to make their credentials rotatable are out of scope; credentials that cannot be rotated natively are vaulted and recorded under a documented concession.
- Changes to administration workstations beyond user guidance are out of scope, because privileged users already work from dedicated administration workstations (A9).
- Access from outside the classification networks is out of scope, because only the administration workstation networks within each classification can reach PVWA and the PSM and PSMP entry points (A9).
- Cross-classification access is out of scope, because each classification is a self-contained security domain and no flow crosses between them (§2.4, C2).

## 2.4 Locations and security domains

- The solution is deployed in three self-contained security domains.
- No network flow crosses between domains.
- Software enters SECRET only through the cross-domain solution (CDS).

- Table DD-9 summarises the privileged users, sites and non-production environment of each classification.

*Table DD-9 — Security domains*

| Classification | Privileged users | Sites | Non-production |
|---|---|---|---|
| OFFICIAL | 90 | Primary + secondary | Uses PROTECTED evidence |
| PROTECTED | 250 | Primary + secondary | PROTECTED non-production (production-spec PSM) |
| SECRET | 200 | Primary + secondary | Uses PROTECTED evidence; software via CDS only |

- In addition, 15 CND analysts operate across all three classifications from dedicated CND workstations.
- Each classification has a primary site (active Vault, active CPM) and a secondary site (DR Vault, standby CPM).
- PVWA and the new session pools are active at both sites.
- Within each classification, components are placed in ten security zones (Z1–Z9, with Z4 split into Z4a consumer and Z4b CND), described in [8.1](#81-network-configuration).
- Network maps the zone model to the existing VLANs and firewalls before build (Q-NET).

## 2.5 Design assumptions

- Table DD-10 sets out the design assumptions, with the status and owner of each.

*Table DD-10 — Design assumptions*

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

- Table DD-11 records the design decisions on which this design is based, with the rationale for each.

*Table DD-11 — Design decisions*

| ID | Decision | Rationale |
|---|---|---|
| DEC-01 | PVWA *Connect* launches the native RDP client after the ticket check; direct RDP to PSM is disabled. | Of the direct-RDP options considered in the impact assessment, this option enforces the ticket on every session. The alternatives enforced it only once per request window, only if supported (to be validated), or only after the fact by detection. |
| DEC-02 | ServiceNow ticketing in each classification; PSMP users enter the ticket at PSMP and PVWA validates it. | ServiceNow is used in each classification, and CyberArk's ServiceNow integration validates the ticket live at connect time. Each classification's PVWA can reach its ServiceNow instance (A5). |
| DEC-03 | PSM on Windows Server 2022, built new (the organisation's current server SOE). | In 14.6, PSM is supported on Windows Server 2022 and 2019 only; Windows Server 2025 is not a supported PSM platform in 14.6 (it appears from v15.x) [CA ✓]. Windows Server 2022 is the organisation's current server SOE. |
| DEC-04 | OFFICIAL is in scope on the same terms as the others; CND pools exist in all three classifications. | The sponsor confirmed that OFFICIAL is in scope, with two sites and CND pools. The 15 CND analysts operate across all three classifications (§2.4). |
| DEC-05 | PTA is mandatory: one active PTA at the primary site and one passive DR PTA at the secondary site, per classification. | PTA provides threat analytics and bypass detection, which the problem statement in §2.1 requires. PTA supports only one secondary (DR) server with manual failover and has no active-active option [CA ✓]. |
| DEC-06 | The PSM HTML5 Gateway is not included. | The sponsor advised that the HTML5 Gateway is not required at present, so it was removed from this change. |
| DEC-07 | Two Vault administration VMs per classification, one per site; they hold no state and are not clustered. | The Vault is standalone, hardened, not domain-joined and administered only from a dedicated host [CA]. Because the VMs hold no state, nothing fails over; if one is lost, administrators use the other. |
| DEC-08 | Ticket-validation logic lives in ServiceNow. | Rationale to be confirmed by the decision owner. |
| DEC-09 | CyberArk-based sizing: four consumer PSM per classification, plus three (PROTECTED) and two (SECRET) contingency nodes built only when triggered. | There is no existing PSM from which to measure load, so sizing is CyberArk-based. Serving peak with one node out of service needs 7 PSM in PROTECTED, 6 in SECRET and 4 in OFFICIAL (§2.13); the shortfall until the contingency nodes are built is risk R2. |
| DEC-10 | Exclusive check-out/check-in for every break-glass account; native rotation where a CPM plugin or the application API supports it, otherwise a concession. | Break-glass accounts are inconsistently vaulted today and credentials are known to, or retrievable by, administrators (§2.1). Applications that cannot rotate credentials are vaulted and recorded under a concession. |
| DEC-11 | Ansible for build and configuration wherever a validated role exists; offline in SECRET. | Building from automation allows any node of any role to be rebuilt (§3.6). SECRET receives software only through the CDS, so its automation runs offline (A6, C2). |
| DEC-12 | Recording retention is set by the records authority; no purge until then. | The retention period is not yet set (A7) and is the records authority's decision. Recordings are retained without purge until it is set. |
| DEC-13 | Local block storage only for every CyberArk component; network file or object storage only outside CyberArk. | Local block storage is used for consistency, performance and supportability (C3). The Vault does not support network file or object storage for its data [CA]. |
| DEC-14 | RHEL 8 (8.8+) for PSMP and PTA under a concession; uplift to RHEL 9 before May 2029. | RHEL 8 is the organisation's current Linux SOE. RHEL 8 maintenance ends in May 2029, so a concession records the uplift to RHEL 9 before then. |
| DEC-15 | PKIPN is the phishing-resistant multi-factor authentication for privileged users, subject to hardware-only certificate issuance, a PIN with lockout, and PVWA trusting only the smart-card issuing CAs. | The ISM requires multi-factor authentication for privileged users (ISM-1173) that is phishing-resistant (ISM-1682). A smart-card login qualifies only when the three stated conditions hold (§5). |
| DEC-16 | F5 LTM per site with SNAT, client-address logging and source-address persistence; F5 DNS wide IPs, active-active, without DNS persistence. | This follows CyberArk's DNS load-balancing and pass-through recommendation [CA]. Resolver-keyed DNS persistence was removed following the network and security architects' review, while LTM persistence is retained. |
| DEC-17 | Break-glass tiering: Tier 0 offline only; Tier 1 in CyberArk with offline escrow; Tier 2 in CyberArk only. Two to three CyberArk internal (non-LDAP) emergency users per classification. | The custody tiers break two lock-out loops: CyberArk-recovery credentials held inside CyberArk, and AD-recovery credentials that are unusable when AD is down (§2.14). Internal emergency users can still log in to PVWA when AD is down; the model implements the ISM emergency access controls (ISM-1610–1615). |
| DEC-18 | No standing privilege: personal accounts are removed from privileged AD groups; domain administration uses vaulted accounts through PSM or time-bound membership. | Personal administration accounts with standing privilege would bypass PSM (R5). This implements the Essential Eight "restrict administrative privileges" strategy at Maturity Level 3. |
| DEC-19 | The CND pools form an evidence-integrity boundary for CND-owned tools; the consumer PSM/PSMP pools also serve Tier 0 targets and are therefore governed as Tier 0 assets; there is no separate Tier 0 pool. | The CND pools ensure that only CND staff administer CND-owned security and investigation tools, so that no one outside CND can alter investigation records. Under the Microsoft Enterprise Access Model, hosts that run Tier 0 sessions are Tier 0, so the consumer pools are governed as Tier 0 assets (§2.11, R11). |
| DEC-20 | Non-production first: production is built only after this design is approved, every test is complete with a test summary report, and the authority to operate is issued. | ISM system authorisation requires an authority to operate before production (§2.11). Every component, integration and control is therefore built and tested in non-production before any production install (§9.3). |

## 2.7 Constraints

- Table DD-12 lists the constraints on the design and the impact of each.

*Table DD-12 — Constraints*

| ID | Constraint | Impact |
|---|---|---|
| C1 | Non-production first (DEC-20): no CyberArk software is installed in production before the authority to operate. | Governs the build sequence; production flows carry no traffic until cut-over. |
| C2 | No cross-classification flow; software enters SECRET only via the CDS. | SECRET build uses offline Ansible and CDS media; transfer lead time applies. |
| C3 | Local block storage only for CyberArk components (DEC-13), for consistency, performance and supportability; network file and object storage are excluded for CyberArk data (aligned to CyberArk storage guidance; confirmed at baseline). | Storage design per [3.4](#34-virtualisation-specifications) and [4.2](#42-data-at-rest-security). |
| C4 | PSM sized conservatively to a 42-session design limit per node (16 vCPU/32 GB). CyberArk's cloud (AWS/Azure) guidance caps a PSM at 60 concurrent sessions; the self-hosted recommended specifications provide for higher concurrency [CA ✓]. | Node and pool sizing, [2.13](#213-designed-capacity). |
| C5 | Windows Server 2022 for PSM (14.6 supports 2022 and 2019 for PSM, not 2025 [CA ✓]); RHEL 8.8+ for PSMP/PTA; service life ends October 2031. | Lifecycle, [9.1](#91-licence-and-vendor-support). |
| C6 | The same PSM version must be installed on all PSM servers behind a load balancer [CA ✓]; all PSMP nodes in a pool share one SSH host key; PSM certificates carry the wide-IP name. | Build and upgrade, [3.6](#36-configuration-management), [9.2](#92-patch-management). |
| C7 | ServiceNow is a hard dependency for ticket validation. | Emergency path required ([8.4](#84-it-service-management-approach)). |
| C8 | Active Directory is a hard dependency for LDAP/PKIPN login, PSM domain logon and PSMP AD Bridge. | Internal emergency users and Tier 0 offline recovery ([2.14](#214-logical-tiers), [6.2](#62-resilience)). |
| C9 | Revocation checking is fail-closed. | OCSP with CRL fallback, monitored; internal emergency users as the fallback ([5](#5-authentication-authorisation-audit)). |
| C10 | PTA supports only one secondary (DR) and a manual failover [CA ✓]. | Active/passive DR with a promote runbook ([6.2](#62-resilience)). |
| C11 | F5 operates in pass-through only (no TLS or SSH termination; no client-SSL profile on the PVWA path). | Client certificates and session protocols terminate on the nodes, not the F5. |

## 2.8 Risks and issues

- This table is the design risk register, and its identifiers are local to this document.
- The impact assessment keeps the programme risk register, which uses its own numbering; an identifier such as R17 therefore refers to a different risk in each document.
- Design risks that need programme visibility or formal acceptance (R2, R17, R18) are raised in the programme register by the CyberArk lead at the design baseline gate.

- Table DD-13 sets out the design risks and issues, with the mitigation strategy, likelihood and impact of each; the owner of each mitigation is named in the mitigation strategy.

*Table DD-13 — Design risks and issues*

| ID | Risk and issue description | Mitigation strategy | Likelihood | Impact |
|---|---|---|---|---|
| R1 | Firewall change volume across target networks | One matrix per classification, batched per wave ([8.2](#82-data-flows)). Owner: Network manager. | High | High |
| R2 | Peak demand exceeds four PSM nodes; the initial build does not meet NFR2 in PROTECTED and SECRET until the contingency nodes are built | Design limit 42; contingency nodes; scale-out trigger ([2.13](#213-designed-capacity), [6.3](#63-scalability)). Residual risk to be formally accepted by the system owner before the build baseline, or the contingency nodes built first. Owner: CyberArk lead. | Medium | High |
| R3 | ServiceNow outage or low service tier blocks access | Deny-by-default plus an alerted emergency path ([8.4](#84-it-service-management-approach)). Owner: ServiceNow owner. | Medium | High |
| R4 | Health check passes while PSM is unhealthy | Monitoring-driven drain via iControl REST ([7.1](#71-fault-management)). Owner: Network manager. | Medium | High |
| R5 | Access bypasses PSM; standing privilege remains | Enforcement blocks, GPOs, `sshd` restrictions; removal of standing membership ([4.5](#45-supporting-security-controls)). Owner: CyberArk / Identity lead. | High | High |
| R6 | Break-glass unusable when CyberArk or AD is down | Break-glass tiering; internal emergency users; six-monthly tests ([2.14](#214-logical-tiers), [6.2](#62-resilience)). Owner: CyberArk lead. | Low | High |
| R7 | Rotation breaks hard-coded credentials and scripts | Dependency discovery and owner sign-off before rotation ([5](#5-authentication-authorisation-audit)). Owner: Consuming-team lead. | High | High |
| R8 | PKIPN not ready, or a revocation outage blocks login | Proven in non-production; OCSP with CRL fallback, monitored; internal emergency users ([5](#5-authentication-authorisation-audit)). Owner: CyberArk / Identity lead. | Medium | High |
| R9 | Recordings exhaust Vault storage or replication | Sizing and monitoring; confirmed storage headroom; archive to object storage ([4.2](#42-data-at-rest-security), [6.1](#61-backups)). Owner: CyberArk lead. | Medium | High |
| R10 | Hardening or EDR blocks PSM or client tools | Exclusions proven in non-production ([4.4](#44-solution-hardening-and-modifications)). Owner: DevSecOps lead. | Medium | Medium |
| R11 | A compromised shared-pool node exposes Tier 0 sessions | Tier 0 governance of the pools; isolated sessions; PTA/DSOC detection ([2.11](#211-system-architecture-alignment)). Owner: Security lead. | Low | High |
| R12 | The production build diverges from the accredited design | Identical Ansible and versions; PVT configuration compliance scan ([3.6](#36-configuration-management)). Owner: CyberArk lead. | Medium | High |
| R13 | Version drift within a pool | Pool-level upgrades rehearsed in non-production ([9.2](#92-patch-management)). Owner: CyberArk lead. | Medium | Medium |
| R14 | Detection gap while PTA is down | DR PTA promoted within RTO; Splunk use cases continue ([6.2](#62-resilience), [7.1](#71-fault-management)). Owner: Security lead. | Medium | Medium |
| R15 | Application client not licensed for multi-user RDSH | Intake question; client licensing confirmed before build; concession path ([9.3](#93-development-lifecycle)). Owner: Procurement. | Medium | High |
| R16 | No F5 DNS, so site failover is manual | Static-name fallback to the primary site; manual DNS step in the runbook (F29). Owner: Network manager. | Medium | Medium |
| R17 | Vault audit syslog to PTA cannot use TLS and runs as plaintext 514 | TLS 6514 is the design default; plaintext only by approved, time-limited exception within Z5 to Z6; flow restricted to the Vault and PTA addresses ([4.1](#41-tls), F12, Q-PTASYS). Owner: Security lead. | Low | Medium |
| R18 | Live monitoring opens a direct RDP path from user zones to session nodes | Restricted to named monitoring groups; launched only through PVWA *Monitor*; source-restricted rule F27; monitoring actions recorded in the Vault audit ([4.4.1](#441-network-os-and-process-hardening)). Owner: Security lead. | Low | High |

**Open issues** (owner)

- Current PVWA/CPM load is open (CyberArk lead, Q-LOAD).
- Zone-to-VLAN mapping and F5 partition/SNAT/logging are open (Network, Q-NET).
- F5 DNS licensing per classification is open (Network, Q-GTM).
- Storage platform and headroom are open (DCE, Q-STOR).
- Smart-card facts per classification are open: hardware-only issuance, PIN policy and lockout, CRL interval and cache lifetime, and OCSP availability (Identity/PKI, Q-CARD).
- The non-production DR Vault and an isolated recovery host are open (CyberArk lead, Q-DR).
- The recording archive system is open (Records management, Q-ARCH).
- CMDB quality for CI matching is open (ServiceNow, Q-SNOW).
- TLS syslog configuration for Vault audit to PTA (F12) is open (CyberArk lead, Q-PTASYS, before the non-production build).
- The source, protocol and port for domain-controller events to PTA (F13) are open (Security lead, Q-PTADC, decided at G1; this is impact-assessment item Q37).
- Whether an HSM holds the Vault server key is open (Security lead, Q-HSM, at design baseline).
- The CyberArk 14.6 end-of-support date and the planned major-version upgrade within the service life are open (CyberArk lead, Q-LIFE, at design baseline).

## 2.9 Solution use concept and objectives

### 2.9.1 Architecture

- A privileged user on a dedicated administration workstation (Z1, or Z2 for CND) logs in to PVWA (Z3) with a smart card (PKIPN).
- For an RDP, database or web target, the user invokes *Connect*, which validates a ServiceNow ticket.
- The user then launches the native client against an F5 virtual server.
- The F5 passes the connection through (SNAT, no decryption) to a consumer PSM node (Z4a).
- The PSM node injects a vaulted credential that the user never sees, opens the session to the target (Z7) and records it.
- For an SSH target, the user connects with their native SSH client to a PSMP node (Z4a, or Z4b for CND) through the F5.
- PSMP prompts for the ticket, PVWA validates it, and PSMP opens the session with a short-lived key.
- Component roles and site selection are described in [2.14](#214-logical-tiers) and [8.1](#81-network-configuration).

- Figure DD-1 shows the logical solution architecture for one classification, with the protocol and TCP port of each link.

![DD-1 Logical solution architecture](dd-images/dd-fig01-logical-architecture.svg)

*Figure DD-1 — Logical solution architecture (one classification). Links show protocol and TCP port.*

### 2.9.2 Configuration

- Table DD-14 below provides an orientation to the configuration of each area.
- The authoritative configuration of each area resides in the section named and is not repeated here.

*Table DD-14 — Configuration orientation*

| Area | Configuration |
|---|---|
| Session launch | PVWA *Connect* launches the native RDP client via a one-time token (DEC-01); SSH via the native client through PSMP (DEC-02); direct RDP to PSM disabled. |
| Platforms, Safes, roles | Per Attachment F (RD7); the tested non-production configuration is tagged as the production baseline and imported unchanged; RBAC in [5](#5-authentication-authorisation-audit). |
| Session policy and hardening | [4.4.2](#442-application-hardening) |
| Authentication (PKIPN) | [5](#5-authentication-authorisation-audit) |
| Ticketing | [8.4](#84-it-service-management-approach) |
| Load balancing | [8.1](#81-network-configuration) |

### 2.9.3 Authentication methods

- Table DD-15 describes the authentication method used by each actor.

*Table DD-15 — Authentication methods*

| Actor | Method |
|---|---|
| Privileged user to PVWA | Smart card (PKIPN): the certificate UPN (SAN *Principal Name*) is matched to a directory account whose groups grant access; no CyberArk password exists. |
| Privileged user to an RDP/DB/web target | Vaulted credential injected by PSM; never shown. |
| Privileged user to an SSH target | AD plus PVWA MFA caching: a short-lived SSH key issued after smart-card login; PSMP uses AD Bridge. |
| CyberArk administrator | Smart-card login to PVWA; all target, component and Vault-admin-VM administration is through PSM with a ticket. |
| Internal emergency users | Defined in the Vault (not LDAP), strong authentication, dual control, DSOC-alerted; usable when AD is down. |
| Components | Vaulted component or service-account credentials, least privilege. |

### 2.9.4 Solution objectives

- Table DD-16 maps each solution objective to its acceptance measure.

*Table DD-16 — Solution objectives*

| Objective | Acceptance measure |
|---|---|
| No standing knowledge of privileged credentials | In-scope accounts used only through PSM/PSMP and rotated by CPM; end users hold no *Retrieve*. |
| Every session is authorised | 100% of sessions carry an eligible ServiceNow ticket, or a logged and alerted emergency use. |
| Every session is recorded | Auditors can retrieve any recording for the retention period. |
| Bypass is prevented and detected | Direct administrative access to onboarded targets is blocked and attempts alert DSOC. |
| Resilient | No pool has a single point of failure; loss of a node or a site does not stop new sessions. |
| Supportable | Supported operating systems for the service life; one version per pool; a documented upgrade path. |

### 2.9.5 Use cases

- Table DD-17 lists the use cases, with an identifier, a title and a description of each.

*Table DD-17 — Use cases*

| Use case ID | Name / title | Description |
|---|---|---|
| UC1 | RDP session (Windows) | *Connect* → ticket → one-time RDP → F5 → PSM → target; video recorded ([Figure DD-3](#2152-internal-interfaces)) |
| UC2 | Database session | *Connect* → ticket → SQL Server Management Studio / pgAdmin via PSM → target |
| UC3 | Web / virtualisation / OOB session | *Connect* → ticket → web connector (Chromium/Edge, pinned WebDriver) via PSM → target |
| UC4 | SSH session (Linux/network) | Native SSH → F5 → PSMP → ticket prompt (PVWA validates) → short-lived key → target; keystroke recorded ([Figure DD-4](#2152-internal-interfaces)) |
| UC5 | CND administration | As UC1/UC4 but through the CND pools, Safes and roles; no non-CND access |
| UC6 | Live session monitoring / termination | Authorised operator via PVWA *Monitor* connects to the node running the session (F27) |
| UC7 | Break-glass check-out | Exclusive check-out, dual control, ticket, rotation on check-in |
| UC8 | Emergency path (ServiceNow down) | Named emergency group, reason + dual-control approval in PVWA, 4-hour limit, DSOC alert, retrospective ticket |
| UC9 | CPM rotation | Verify, change and reconcile on each platform's schedule; one-time passwords for break-glass |
| UC10 | Threat detection | PTA analyses Vault, session and AD activity; alerts PVWA, Splunk and DSOC |

## 2.10 Support concept

- Support is provided 24×7 through a three-line model.

- Table DD-18 sets out the support lines, the team at each line and its responsibility.

*Table DD-18 — Support model*

| Line | Team | Responsibility |
|---|---|---|
| L1 | Service Desk | First contact; KB-driven triage; ≥ 70% first-line resolution at hypercare exit |
| L2 | Security Operations (24×7) | Session and alert handling; break-glass support; emergency-path confirmation |
| L3 | CyberArk team | Platform engineering, onboarding, connectors, upgrades, break-glass tiering |
| Specialist | Network, Identity/PKI, Platform, ServiceNow, SIEM/DSOC, Monitoring, Records, Backup, DevSecOps | Their own components |

- Hypercare runs for four weeks after each wave's go-live and for four weeks after its enforcement.
- Hypercare exits when no critical or high incident is open, the Service Desk resolves ≥ 70% at first line, and KB articles cover the top ten queries.
- The indicative ongoing run cost is approximately 2.7–4.8 FTE across teams.

## 2.11 System architecture alignment

- Table DD-19 maps each architecture principle to its recognised source and to where it is applied in this design.

*Table DD-19 — Architecture principles*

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

**Tier 0 governance of shared pools (DEC-19, R11)**

- The consumer pools serve Tier 0 targets (domain controllers, the Vault, PKI, hypervisors, backup) alongside lower tiers.
- Every consumer node is therefore governed as a Tier 0 asset.
- Each consumer node has its own OU and GPOs.
- Each consumer node is administered only by Tier 0 administrators through the Vault administration path.
- No lower-tier management agents or logon rights are present on consumer nodes.
- Consumer nodes are patched within the Tier 0 window.
- EDR runs in block mode.
- Every interactive logon is alerted to DSOC.
- Hardening is re-checked monthly.
- A dedicated Tier 0 pool is held as the fallback.

## 2.12 Availability and performance needs

### 2.12.1 High availability

- Each pool is deployed active-active across both sites with no single point of failure (NFR1).
- Site selection is performed by F5 DNS.
- Local balancing is performed by an F5 LTM pair per site in TCP pass-through mode.
- A node failure ends only that node's sessions, and users reconnect to other nodes.
- A site failure removes the site from DNS answers, and the surviving site retains at least half of each pool.
- Loss of the secondary site leaves session launch unaffected beyond the reduced capacity.
- Loss of the primary site also takes the active Vault, CPM and PTA, so new sessions launch only once the DR Vault is active, within the Vault RTO.
- Component resilience models and the numeric RTO/RPO targets are specified in [6.2](#62-resilience).
- The site topology is shown in [Figure DD-5](#33-minimum-specifications).

### 2.12.2 Performance

- The non-functional requirements are those of the impact assessment's requirement register (NFR1–NFR7), which is the single authoritative register.
- The table below traces each requirement to the design section that meets it and to the test that verifies it in [Attachment G](attachment-g-test-strategy.md).
- DT1 and DT2 are design targets that support NFR1; they are not separate requirements.

*Table DD-20 — Non-functional requirements traceability*

| # | Requirement | Design response | Verified by |
|---|---|---|---|
| NFR1 | No single point of failure in any pool; losing one site leaves at least half of each pool | Active-active pools across both sites ([2.12.1](#2121-high-availability), [6.2](#62-resilience)) | HA-03, HA-04, PVT-02 |
| NFR2 | Peak served with one node out of service, at ≤ 42 sessions per PSM | Initial build of 4 consumer PSM per classification meets OFFICIAL; PROTECTED and SECRET meet NFR2 only once their contingency nodes are built (DEC-09, R2) ([2.13](#213-designed-capacity)) | T-PERF-01, T-PERF-02 |
| NFR3 | Session launch ≤ 15 s after *Connect* (confirmed by Service Operations at design baseline) | Pass-through F5, local balancing, sized nodes ([7.2](#72-performance-management)) | T-PERF-03 |
| NFR4 | Hardened to CyberArk guidance and the SOE; no logon to PSM/PSMP outside sessions | [4.4](#44-solution-hardening-and-modifications) | PVT-01, T-SEC-BYPASS-01, T-SEC-BREAKOUT |
| NFR5 | Security events reach Splunk ≤ 5 min (confirmed by DSOC) | [4.6](#46-auditing-and-log-management) | T-PERF-04 |
| NFR6 | One CyberArk version per pool, on an operating system supported for the service life | [9.1](#91-licence-and-vendor-support), [9.2](#92-patch-management) | PVT-01, T-OPS-02 |
| NFR7 | Components meet the RTO and RPO | [6.2](#62-resilience) | DR-02, DR-03, DR-PTA, DR-CPM |
| DT1 | Health detection and drain: TCP monitors every 10 s; failed node disabled via iControl REST | [7.1](#71-fault-management) | T-PERF-05 |
| DT2 | Session persistence and idle: LTM source-address persistence; TCP idle timeout ≥ 3,900 s | [8.1](#81-network-configuration) | T-PERF-06 |

## 2.13 Designed capacity

- Table DD-21 summarises the designed capacity and the basis for each item.

*Table DD-21 — Designed capacity*

| Item | Basis |
|---|---|
| Per-node ceiling | Design limit 42 concurrent sessions per PSM node (16 vCPU/32 GB), conservative against CyberArk's 60-session cloud cap and the higher self-hosted sizing [CA ✓]. PSMP sized to 60 pending the Phase 2 measurement (T-PERF-07; Phase 2 is the production-infrastructure phase of the impact assessment's delivery plan) *(to be validated)*. |
| Demand | 30–40% of users active at peak, 2–4 sessions each; 60% PSM / 40% PSMP. Peak PSM demand: PROTECTED 90–240, SECRET 72–192, OFFICIAL 32–86 sessions. |
| Nodes to serve peak with one node out | PROTECTED 7, SECRET 6, OFFICIAL 4. Each classification starts with 4 consumer PSM; the remainder are contingency (DEC-09): +3 PROTECTED, +2 SECRET, +0 OFFICIAL. Until the contingency nodes are built, the initial build serves 126 sessions with one node out (3 × 42), which meets the OFFICIAL peak (86) but not the PROTECTED (240) or SECRET (192) peak; this shortfall is risk R2, which requires formal acceptance before the build baseline or the contingency nodes are built before the demand arrives. |
| Site loss | The surviving site retains 2 consumer PSM per classification: 84 sessions at the design limit, 120 at the ceiling. In all three classifications this is below peak (OFFICIAL 86, SECRET 192, PROTECTED 240), so beyond capacity new sessions are refused and the outage runbook sets priorities; contingency nodes raise this. |
| Scale-out trigger | Any node above 42 sessions on 3 business days in a month triggers a change to build contingency nodes. |
| PVWA / CPM | Current load measured in discovery; 0–3 additional PVWA/CPM nodes per classification may be added at design baseline. |
| Recordings | 1,000–2,000 sessions/day; 12–67 TB a year per copy (Vault and DR Vault) at one-year retention; replication 3–17 Mbit/s average. |

## 2.14 Logical tiers

- The solution is organised in logical tiers, each mapped to one or more zones.

- Table DD-22 describes the role, zones and components of each logical tier.

*Table DD-22 — Logical tiers*

| Logical tier | Role | Zones | Components |
|---|---|---|---|
| Presentation | Where privileged users start | Z1, Z2 | Dedicated administration and CND workstations; auditor workstations |
| Access | Authenticate, authorise, select, balance | Z3 (F5 DNS in Z8) | PVWA; F5 LTM virtual servers; F5 DNS site selection |
| Session | Run and record isolated sessions | Z4a, Z4b | PSM, PSMP |
| Core | Hold credentials, audit, recordings | Z5 | Vault, DR Vault |
| Management | Rotate credentials; analytics | Z6 | CPM, PTA |
| Administration | Administer the Vault | Z9 | Vault administration VMs |
| Target | The systems administered | Z7 | Windows, Linux/Unix, network, databases, web/OOB |
| Enterprise services | Shared services | Z8 | AD, DNS, NTP, PKI, F5 DNS, ServiceNow, Cribl, Splunk, monitoring, patching, EDR, backup, Ansible |

**Break-glass custody tiers (DEC-17)**

- Orthogonal to the network tiers, every break-glass credential is assigned one of three custody tiers.
- The custody tiers break the two lock-out loops: CyberArk-recovery credentials held inside CyberArk, and AD-recovery credentials that are unusable when AD is down.

- Figure DD-2 shows the break-glass custody tiers and the recovery path that applies in each outage.

![DD-2 Break-glass tiers and outage paths](dd-images/dd-fig09-breakglass-outage.svg)

*Figure DD-2 — Break-glass custody tiers and the recovery path that applies in each outage.*

- Table DD-23 defines the membership rule, custody and rotation for each break-glass custody tier.

*Table DD-23 — Break-glass custody tiers*

| Tier | Membership rule | Custody | Rotation |
|---|---|---|---|
| Tier 0 | Credentials to recover identity, the PAM platform or the infrastructure beneath them (DSRM, emergency domain admin, Vault Master and recovery key, hypervisor/OOB consoles for DCs and the Vault, PAM-zone network/firewall/F5 consoles, backup admin, HSM cards if present) | Offline only: sealed, split-knowledge, tamper-evident envelopes in a physical safe at each site, per classification | On use and ≥ every 12 months; resealed |
| Tier 1 | Credentials for systems whose maximum tolerable downtime is shorter than CyberArk's recovery time (BIA-driven; cap 50 per classification) | In CyberArk with offline escrow (sealed envelopes or an encrypted export refreshed each rotation) | On use (CPM at check-in); escrow refreshed |
| Tier 2 | All other privileged and break-glass accounts | In CyberArk only | CPM on each platform's schedule |

- Two to three CyberArk internal emergency users per classification are defined in the Vault, not LDAP.
- These users can therefore authenticate when AD is down and retrieve Tier 1/Tier 2 credentials.

## 2.15 Major interfaces

- Interfaces are listed here by name and flow identifier.
- The ports, initiator and gate for each interface are in the firewall matrix ([8.2](#82-data-flows)).
- The cryptographic protection is in [4.1](#41-tls), so these details are not repeated.

### 2.15.1 External interfaces

- The external interfaces connect to systems outside CyberArk within the same classification (except the CDS).
- PVWA connects to **ServiceNow** for ticket validation (F7).
- PVWA connects to the **PKI revocation services** (OCSP/CRL via proxy, internal CDP in SECRET, F8).
- Components connect to **Active Directory** (F15).
- All PAM zones send logs to **Cribl/Splunk** (F16).
- **Domain-controller event sources** send events to PTA (F13).
- Components connect to **operations services**, namely patching, NTP, EDR and backup (F21).
- PSM/PSMP connect to the **target estate** (F23, F24), and CPM connects to targets for rotation (F25).
- Monitoring connects to the **F5 management API** for node drain (F18).
- Enterprise **DNS** connects to the F5 DNS listeners (F4).
- **Software into SECRET** enters via the CDS.
- The **recording archive** resides on object storage.

### 2.15.2 Internal interfaces

- The internal interfaces connect CyberArk components.
- The workstation connects to **PVWA** by smart card (F1).
- The workstation connects to the **F5 session virtual servers** (F2, F3).
- The F5 connects to the **session nodes** in pass-through mode with SNAT (F5).
- **PSMP connects to PVWA** for ticket validation (F6).
- All components connect to the **Vault/DR Vault** on the encrypted Vault protocol (F9), and the admin VMs connect on PARAgent (F10).
- The **Vault replicates to the DR Vault** (F11).
- **Vault audit** is sent **to PTA** (F12).
- **PTA sends alerts to PVWA** (F14).
- The **active PTA replicates to the DR PTA** on TCP 27017, with file sync on SSH 22 (F30).
- **Ansible connects to nodes** (F20).
- **CyberArk administration through PSM** reaches managed nodes (F22).
- **Live monitoring** connects to the session node (F27).
- The **admin VMs connect to PVWA** (F28).

- Figure DD-3 shows the sequence of an RDP, database or web session, with protocols and ports.

![DD-3 RDP, database and web session](dd-images/dd-fig05-rdp-session.svg)

*Figure DD-3 — RDP, database and web session (sequence), with protocols and ports.*

- Figure DD-4 shows the sequence of an SSH session through PSMP.

![DD-4 SSH session through PSMP](dd-images/dd-fig06-ssh-session.svg)

*Figure DD-4 — SSH session through PSMP (sequence).*

## 2.16 States and modes alignment

- Table DD-24 describes the trigger, behaviour and recovery for each state and mode of the solution.

*Table DD-24 — States and modes*

| State / mode | Trigger | Behaviour | Recovery |
|---|---|---|---|
| Normal | — | Both sites active; F5 DNS balances by healthy nodes; active Vault at the primary site | — |
| Node drain / maintenance | Patching or a failed health check | Monitoring disables the node via iControl REST; existing sessions continue, no new sessions routed | Node rejoins when the check passes |
| Node failure | Node lost | Node's sessions end; new sessions to other nodes < 1 min; local recordings upload on return | Rebuild from automation (1 business day) |
| Site failure, secondary | Secondary site lost | F5 DNS answers with the primary site; half capacity; Vault, CPM and PTA unaffected | Failed site rebuilt; contingency nodes if required |
| Site failure, primary | Primary site lost | F5 DNS answers with the secondary site; sessions launch once the DR Vault is active; CPM and PTA fail over as in their rows | Vault failover (RTO 1 h), then CPM and PTA (RTO 4 h); failed site rebuilt |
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

- Counts are per classification.
- Existing components are integrated, not rebuilt.
- Totals across the three classifications and non-production are in [3.3](#33-minimum-specifications).

- Table DD-25 lists each component, whether it is new or existing, its count per classification, its sites and its purpose.

*Table DD-25 — Software and hardware components*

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

**Software versions**

- CyberArk 14.6 is installed on every node (PSM 14.6.0.28, PSMP 14.6.0.13, PTA 14.6.0.18 [CA]).
- Windows Server 2022 is used for PSM and the Vault administration VMs (14.6 supports Windows Server 2022 and 2019 for PSM, not 2025 [CA ✓]; extended support to October 2031).
- RHEL 8.8+ is used for PSMP/PTA (maintenance to May 2029 *(to be validated)*; RHEL 9 uplift before then).
- Per-User RDS CALs match or are newer than the PSM operating system.

## 3.2 Installed roles and functions

- Table DD-26 sets out the roles and software installed on each component and the function it performs.

*Table DD-26 — Installed roles and functions*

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

- The per-VM build specification below contains planning values; the build sheet (RD3) is the as-built record.

*Table DD-27 — Per-VM build specification*

| Role | OS | vCPU | RAM (GB) | OS disk (GB) | Data disk (GB) | Basis |
|---|---|---|---|---|---|---|
| PSM | Windows Server 2022 | 16 | 32 | 100 | 150 (local block, SSD, temporary recordings) | Conservative sizing; 42-session design limit per node [CA ✓] |
| PSMP | RHEL 8 | 8 | 16 | 40 | 60 (temporary workspace) | Above CyberArk minimum (4 cores, 8 GB) [CA] |
| PTA | RHEL 8, minimal | 8 | 32 | 100 | 400 | *To be validated* against CyberArk's PTA spec |
| Vault administration VM | Windows Server 2022 | 4 | 16 | 100 | — | Administration tools only |
| Non-production PSM | Windows Server 2022 | 16 | 32 | 100 | 150 (local block, SSD) | Production specification, so per-node capacity is proven before the authority to operate |
| Non-production PSMP | RHEL 8 | 4 | 8 | 40 | 40 | CyberArk minimum [CA] |
| Non-production PTA | RHEL 8, minimal | 4 | 16 | 100 | 200 | Reduced for test volumes |
| Non-production Vault administration VM | Windows Server 2022 | 4 | 16 | 100 | — | As production |

**VM counts and totals**

- Table DD-28 summarises the VM count for each role in each classification, across production and in non-production, with the firm total and the contingency PSM.

*Table DD-28 — VM counts and totals*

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

- The firm totals across 48 production VMs, up to 5 contingency PSM and 6 non-production VMs are **632 vCPU, 1,424 GB RAM, ≈ 12.2 TB VM disk**.
- Recording storage adds **24–134 TB a year of recording storage** (Vault and DR Vault combined).
- Figure DD-5 below shows the site topology, high availability and load balancing for one classification.

![DD-5 Site topology, HA and load balancing](dd-images/dd-fig03-sites-ha-lb.svg)

*Figure DD-5 — Site topology, high availability and load balancing (one classification), with failover behaviour and RTO/RPO.*

## 3.4 Virtualisation specifications

- Table DD-29 sets out each virtualisation design point and the design adopted for it.

*Table DD-29 — Virtualisation specifications*

| Design point | Design |
|---|---|
| Platform | VMs on the existing virtualisation platform in each classification, built to the build sheet (RD3) |
| Placement | Pools split across the two sites with host anti-affinity: no two nodes of a pool share a host |
| Storage | Local block storage only (DEC-13): a VM disk on a datastore or a SAN LUN, NTFS (Windows) or XFS/ext4 (RHEL); no NFS, SMB or object storage mounted at runtime |
| Recording volumes | PSM temporary recordings on a separate local SSD-tier volume; PSMP on local disk; never a network share, so a file-server outage cannot stop recording [CA] |
| Snapshots | Design rule: array and VM snapshots of a running Vault are not used as backup or DR (risk of an inconsistent capture); session nodes are rebuilt from automation, not restored from snapshot |
| Profiles | PSM uses local, temporary profiles cleaned up at logoff; no roaming profiles or folder redirection [CA] |
| Storage outside CyberArk | The enterprise backup target, the recording archive (provisionally on-premises S3-compatible object storage with object lock, pending Q-ARCH) and Ansible software staging; each accredited at its classification |

## 3.5 Physical specifications

- The CyberArk components are virtual.
- The physical elements are the custody and storage items that support the design.

- Table DD-30 lists the physical items and the requirement for each.

*Table DD-30 — Physical specifications*

| Item | Requirement |
|---|---|
| Tier 0 break-glass custody | A physical safe at each site, per classification, holding sealed, tamper-evident, split-knowledge envelopes; at least two cleared custodians per site |
| HSM (if confirmed under Q-HSM) | HSM and operator cards for Tier 0 secrets; cards held offline in Tier 0 custody |
| Recording archive | Provisional, pending Q-ARCH: on-premises S3-compatible object storage (WORM/object lock) hardware, or an archive NAS, per classification |
| Underlying storage | Block storage (SAN LUN or local datastore) with performance-tier headroom for the Vault and DR Vault; platform, tier and growth headroom confirmed before build |
| Network hardware | Existing F5 BIG-IP (LTM and DNS/GTM module); existing firewalls between every zone |

- There is no new rack, power or cooling requirement beyond the virtualisation and storage capacity provisioned by DCE.

## 3.6 Configuration management

- Table DD-31 describes the configuration management approach for each area.

*Table DD-31 — Configuration management*

| Area | Approach |
|---|---|
| Build and configuration | Ansible for every CyberArk component where a validated role exists (DEC-11), using CyberArk's published roles once validated against 14.6; offline in SECRET. Any node of any role rebuilds from automation |
| Baseline | Platforms, Safes, roles, CPM policies and connection components built to Attachment F (RD7); the tested non-production configuration is tagged as the production baseline and imported with no manual change |
| Drift control | A configuration-compliance scan against this design runs in the PVT; the drift check must match the tagged baseline before a wave goes live; deviations go through design change control (R12) |
| Version consistency | One CyberArk version per pool; all PSMP nodes in a pool share one SSH host key; PSM certificates carry the wide-IP name (C6) |
| Configuration backup | Every new server's configuration backed up with 30-day retention; a configuration restore tested for each role |
| Records | As-built records (RD3) match this design or record approved deviations; risk, decision, concession and defect registers maintained through to handover |

---

# 4. Security management

- Security controls are mapped to the ISM (September 2026) in the consolidated matrix at [4.7](#47-ism-control-alignment-and-essential-eight-mapping).

## 4.1 TLS

- Cryptographic standards follow the ISM *Guidelines for Cryptography*.
- Only ASD-approved algorithms are used.
- TLS 1.2 or 1.3 is used, with TLS 1.0/1.1, SHA-1 and MD5 disabled.
- Per-boundary encryption is consolidated in the control matrix at [8.3](#83-security-policies).
- The points that need design attention are listed below.

**Points that need design attention**

- **PKIPN (F1)** is mutual TLS.
- The F5 passes **PKIPN (F1)** through without decryption (no client-SSL profile), so the client certificate reaches IIS (A12, C11).
- Under TLS 1.3, the IIS binding negotiates the client certificate post-handshake [CA].
- The **Vault protocol (F9)** is encrypted on 1858 [CA].
- PARAgent uses 9022 *(to be validated)*.
- **Vault audit to PTA (F12)** uses syslog over TLS on TCP 6514 as the design default.
- CyberArk's product default for this flow is plaintext syslog on 514 [CA ✓], so TLS must be configured explicitly on the Vault and PTA (Q-PTASYS).
- Plaintext 514 is permitted only as an approved, time-limited exception recorded against risk R17, and only within the PAM zones (Z5 to Z6).
- PTA enforces TLS 1.2 on incoming syslog from 12.6 [CA].

**Certificates**

- The internal CA issues the certificates for PSM RDP (node plus wide-IP name in the SAN), PTA, and syslog-TLS for every new server.
- These total 91 certificates, including non-production and contingency.
- PKIPN adds the smart-card issuing CAs to the PVWA trust stores.
- Existing PVWA server certificates are retained.

## 4.2 Data at rest security

- Table DD-32 sets out how each category of data is protected at rest.

*Table DD-32 — Data-at-rest protection*

| Data | Protection |
|---|---|
| Credentials, audit, metadata, recordings | Held in Safes on the Vault's own block volumes, encrypted at rest under CyberArk's hierarchical model — per-object AES-256 keys, an RSA-2048 key pair, a server key that starts the Vault (held in an HSM if one is adopted, Q-HSM) and a recovery key for restoration [CA ✓] |
| Recording storage | Growth of the Vault and DR Vault block storage on a performance tier, with separate volumes for the OS, the Vault software and Safe data [CA] |
| Temporary recordings on nodes | Local SSD-tier volume (PSM) or local disk (PSMP), cleaned up after upload; never a network share [CA] |
| Backups | Made by CyberArk's replication utility to a dedicated local-disk backup server, then copied onward by the enterprise backup; no array/VM snapshots of a running Vault |
| Recording archive | Provisional, pending Q-ARCH: on-premises S3-compatible object storage with object lock (WORM); accredited at the classification; legal hold by object lock |
| Tier 0 / Tier 1 escrow | Offline sealed envelopes with split knowledge (Tier 0); sealed envelopes or an encrypted export refreshed each rotation (Tier 1) |


## 4.3 Data in transit security

- All in-transit protection is specified in [4.1](#41-tls) and the trust-boundary table in [8.3](#83-security-policies).
- Every management, logging and session hop uses TLS, SSH or the Vault's encrypted protocol.
- The only permitted exception is plaintext Vault audit syslog to PTA (F12), which is allowed solely under the approved exception described in [4.1](#41-tls) and risk R17.
- The F5 is pass-through only, with no decryption of session or PVWA client-cert traffic.
- Credentials are injected into sessions and never shown.
- No flow crosses classifications.
- Software enters SECRET only through the CDS.

## 4.4 Solution hardening and modifications

### 4.4.1 Network, OS and process hardening

- Table DD-33 lists the network, operating system and process hardening applied in each area.

*Table DD-33 — Network, OS and process hardening*

| Area | Hardening |
|---|---|
| Network | Default-deny between every zone; only the flows in [8.2](#82-data-flows) are permitted. Session traffic reaches nodes only via the F5 (SNAT), so no node has a route to the user zones and the firewall remains the zone boundary. The single exception is live monitoring (F27): RDP 3389 from the named monitoring groups to the session nodes, launched through PVWA *Monitor* and accepted as risk R18 |
| OS (Windows) | Windows Server 2022 SOE with CyberArk PSM hardening and AppLocker; the RDSH role permitted; each deviation recorded for Security; only PSMConnect, PSMAdminConnect and administrators through PSM may log on |
| OS (Linux) | RHEL 8 SOE (minimal for PTA); PSMP `sshd` restricted, administration on 2222 from PSM and Ansible only; target `sshd` restrictions applied at enforcement |
| Process | EDR in block mode on Tier 0 nodes; exclusions proven in non-production so EDR/AppLocker do not block PSM or client tools (R10); monthly hardening re-check on Tier 0 nodes |
| Tier 0 governance | Consumer nodes in their own OU and GPOs; no lower-tier management agents or logon rights; patched within the Tier 0 window; every interactive logon alerted to DSOC (DEC-19) |
| Known-defect remediation | Sub-CA removed from Trusted Root (GPO fixed at source); PVWA revocation check re-enabled; `ClientAuthTrustMode = 2` workaround removed |

### 4.4.2 Application hardening

- Table DD-34 lists the application hardening applied in each area.

*Table DD-34 — Application hardening*

| Area | Hardening |
|---|---|
| Session policy | 12-hour maximum; 60-minute idle disconnect; clipboard disabled except approved platforms; no drive, printer or USB redirection; file transfer only by each platform's logged method; up to four sessions per user; NLA and TLS to targets |
| PVWA | `pkipn` enabled (authenticates on the certificate Principal Name); `ValidatePKICertificate = Yes` performs extended validation, requiring that client and CA certificates do not use elliptic curves and that SHA-1/MD5 are not used in the signature algorithm, with `PKIAuthorizedIssuer` restricting PKIPN to the configured issuer [CA ✓]; IIS requires client certificates; only the smart-card issuing CAs trusted for client login |
| PSM | Direct RDP disabled (DEC-01); sessions launched only via PVWA *Connect* with a one-time token; recording always on |
| PSMP | Ticket prompt enforced; validation only through PVWA; shared host key; MFA-caching short-lived keys |
| Break-glass platforms | Exclusive access and dual control for break-glass and high-risk accounts; one-time passwords |
| CND isolation | CND Safes, roles and pools; no non-CND access; any CND Safe membership change requires CND dual control and alerts CND and DSOC |


## 4.5 Supporting security controls

- Table DD-35 describes the design of each supporting security control and its ISM mapping.

*Table DD-35 — Supporting security controls*

| Control | Design | ISM mapping |
|---|---|---|
| Bypass prevention | At enforcement: firewall blocks (F26), Windows target GPOs, Linux `sshd` restrictions, jump-host retirement; PTA and Splunk detect attempts | *Restrict administrative privileges*; *Guidelines for Networking* |
| No standing privilege (DEC-18) | Privileged AD groups hold no permanent personal members; domain administration via vaulted accounts through PSM or time-bound membership; monthly attestation; changes alert DSOC | ISM-0445 (dedicated privileged account, used only for privileged duties); *restrict administrative privileges* (Essential Eight ML3) |
| Privileged workstations (A9) | Only dedicated administration-workstation networks (Z1/Z2) may reach PVWA and the PSM/PSMP entry points (F1–F3) | *Secure administration*; privileged operating environment |
| Segregation of duties | Administrators work only through PSM to the Vault admin VMs and cannot delete recordings or audit; Security reviews a monthly sample of administrator sessions; CyberArk administrators are not members of CND Safes | *Guidelines for Personnel Security*; *Guidelines for System Monitoring* |
| Break-glass custody and assurance | ≥ 2 cleared custodians per site; no envelope opened alone; every opening logged with an incident ticket; Tier 0/Tier 1 logons alert DSOC; rotate-and-reseal after use; six-monthly "AD down"/"CyberArk down" tests; one register per classification | ISM-1610 (documented and tested), ISM-1611 (only when normal authentication cannot be used), ISM-1612 (authorised activities only), ISM-1613 (centrally logged), ISM-1614 (custodian changes credentials after any other party's access), ISM-1615 (tested after credential change), ISM-1685 (long, unique, unpredictable, managed credentials) |

## 4.6 Auditing and log management

- Table DD-36 sets out the design for each auditing and log management item.

*Table DD-36 — Auditing and log management*

| Item | Design |
|---|---|
| Sources | Vault audit (XSL syslog), PSM/PSMP, PVWA, CPM, PTA, F5, ServiceNow validation and OS logs |
| Path | Sources → Cribl → Splunk over TLS; DSOC triages 24×7; SECRET content copied via the CDS |
| Client-address join | The F5 logs each connection's original client address (behind SNAT) to Splunk, joined to the session logs |
| Use cases (minimum) | Revocation-check login spikes; emergency path used; break-glass check-out; *Retrieve* outside break-glass; direct non-PSM logon to an onboarded target; PTA high-risk alert; repeated failed authentication; CPM failure; recording upload failure; PSM/PSMP/PTA down; out-of-hours session; dormant account use; Safe permission change; privileged AD group change; privileged logon by a personal account; Vault administration session. Catalogue in Attachment E (RD6); core set live before Wave 1, full set before the first enforcement |
| Recording access | Only the Auditor role retrieves recordings; every retrieval audited; requests met within 5 business days; purge, disposal register and legal hold at end of retention |
| Log retention | Per the SIEM platform policy; recordings per the records authority (no purge until set) |

- Figure DD-6 shows the logging, monitoring and detection pipeline.

![DD-6 Logging, monitoring and detection pipeline](dd-images/dd-fig08-logging-detection.svg)

*Figure DD-6 — Logging, monitoring and detection pipeline.*

## 4.7 ISM control alignment and Essential Eight mapping

- This subsection maps the design to the ISM.
- The cited controls (ISM-0445, 1173, 1682, 1650, 1610–1615 and 1685) are verified verbatim against the ISM (September 2026), as recorded in [1.1](#11-reference-documents).
- The full statement of applicability and the control-responsibility matrix (inherited, shared, this system) form part of the system security plan, RD10.

- Table DD-37 maps each security objective to its design element, the ISM guideline or control, and the responsibility.

*Table DD-37 — ISM control alignment and Essential Eight mapping*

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

**Authentication**

- Privileged users authenticate to PVWA by smart card (PKIPN, DEC-15).
- The certificate carries the user's UPN in the SAN (*Principal Name*), which PKIPN authenticates on [CA ✓].
- The LDAP profile's `UserLogonName` is set to `userPrincipalName` [CA].
- The Vault resolves the LDAP user by UPN, and access is granted only if that account's groups confer it.
- The full build and test steps are in the [PKIPN runbook](../cyberark-pvwa-pkipn/README.md) (RD11).
- Figure DD-7 below shows the PKIPN smart-card login sequence to PVWA.

![DD-7 PKIPN smart-card login](dd-images/dd-fig04-pkipn-login.svg)

*Figure DD-7 — PKIPN smart-card login to PVWA (sequence). Revocation is fail-closed; UPN is resolved against the classification's directory.*

*Revocation (fail-closed, C9, R8)*

- Each PVWA node checks every login against OCSP with CRL fallback, through the proxy (F8).
- SECRET uses the internal CDP.
- Revocation is validated by IIS and Windows certificate-chain validation on each node.
- The non-production test proves revocation checking by refusing a revoked certificate.
- If a node can reach neither OCSP nor a valid cached CRL, smart-card login on that node fails.
- CRL freshness and OCSP reachability are monitored so that an alert is raised well before a cached CRL expires.
- Internal emergency users remain as the revocation-outage path.

*Multi-factor (DEC-15)*

- A smart-card login is two factors: the card (non-exportable key) and the PIN (verified by the card; never seen by PVWA).
- It qualifies as phishing-resistant MFA (ISM-1682) only when three conditions hold.
- First, certificates are issued only to hardware cards under a template or issuance policy that forbids software keys.
- Second, the card requires the PIN and locks after a small number of failures.
- Third, PVWA trusts only the smart-card issuing CAs, so a software-held certificate is refused.
- `ValidatePKICertificate = Yes` discards certificates that use elliptic curves or SHA-1/MD5 [CA ✓].
- The smart-card issuing CA must therefore issue RSA certificates signed with SHA-256.
- These conditions are confirmed per classification (Q-CARD) and proven in non-production.
- PSMP users authenticate with AD plus PVWA MFA caching (a short-lived SSH key issued after smart-card login).

**Authorisation (RBAC)**

- Access is granted by Safe, per team and classification.

- Table DD-38 lists each role and its permissions.

*Table DD-38 — Roles and permissions*

| Role | Permissions |
|---|---|
| End user | *Use*, *List*; **no** *Retrieve* |
| Approver | Approves dual-control and break-glass requests |
| Safe Manager | Manages Safe membership |
| Auditor | Retrieves recordings and reviews session audit (retrieval audited) |
| CyberArk Administrator | Administers the platform through PSM; not a member of CND Safes |
| CND | Administers CND-owned tools through the CND pools and Safes only |

- CPM rotates credentials at onboarding and on each platform's schedule.
- Break-glass accounts use exclusive check-out, dual control, a ticket and rotation on check-in, with one-time passwords.
- Rotation is applied only after the account owner signs the dependency checklist, because rotation can break hard-coded credentials and scripts (R7).
- Figure DD-8 below shows the credential lifecycle and CPM rotation.

![DD-8 Credential lifecycle and CPM rotation](dd-images/dd-fig07-credential-rotation.svg)

*Figure DD-8 — Credential lifecycle: onboarding, CPM verify/change/reconcile, and break-glass check-out.*

**Audit**

- Logging, use cases and recording access are specified in [4.6](#46-auditing-and-log-management).
- Every privileged action is attributable through the combination of the PVWA smart-card login, the ticket, the session recording, the F5 client-address join, the Vault audit (to PTA and Splunk) and the DSOC use cases.
- Tier 0/Tier 1 break-glass logons and Vault administration sessions are always-alerted use cases.

---

# 6. Backups, Resiliency and Scalability

## 6.1 Backups

- Table DD-39 sets out the backup design for each item.

*Table DD-39 — Backups*

| Item | Design |
|---|---|
| Vault backup | Daily to a dedicated backup server using CyberArk's replication utility, in addition to the DR Vault; the backup, not the DR Vault, protects against corruption that replicates to the DR copy *(to be validated against the existing Vault backup)*; every backup monitored |
| Restore test | In the PVT and quarterly thereafter, a backup is restored to an isolated recovery host in the same classification (Q-DR), never to non-production; elapsed time recorded (DR-03) |
| Configuration backup | Every new server's configuration backed up with 30-day retention; a restore tested for each role |
| Recording protection | Recordings uploaded to recording Safes and replicated to the DR Vault; archived to object storage at end of active period or when storage runs short |
| Exclusion | No array or VM snapshot of a running Vault is used as backup or DR |

## 6.2 Resilience

- Service Operations confirms the targets against the business impact analysis.
- Vault failover is measured in non-production before the authority to operate.
- Site failover, production Vault failover and backup recovery are measured in the PVT.
- All are re-measured annually.

- Table DD-40 summarises the resilience model, failure and recovery behaviour, RTO and RPO of each component.

*Table DD-40 — Resilience, RTO and RPO*

| Component | Model | Failure → recovery | RTO | RPO |
|---|---|---|---|---|
| Session pool node | Active-active behind F5 | Other nodes take new sessions; node rebuilt from automation | New sessions < 1 min; rebuild 1 business day | Credentials: none lost; node sessions end; local recordings upload on return *(HA-04)* |
| Session pools, secondary site lost | Active-active, both sites | F5 DNS answers with the primary site; the Vault, CPM and PTA are unaffected | New sessions < 5 min, half capacity | As for a node |
| Primary site lost | Active-active pools; Vault, CPM and PTA fail over to the secondary site | F5 DNS answers with the secondary site; session launch resumes when the DR Vault is active (DR-02); rotation resumes when the standby CPM is activated; detection continues in Splunk until the DR PTA is promoted | New sessions within the Vault RTO (1 hour), half capacity; rotation 4 hours; PTA analytics per the PTA row | As for the Vault row |
| PVWA | Active-active, 2 per site | Other nodes/site continue | < 5 min | None (state in the Vault) |
| Vault | Active / passive (DR Vault) | Components hold both addresses and reconnect (DR-02) | 1 hour | 15 min (credentials/audit); 1 hour (recordings) |
| Vault + DR Vault | — | Rebuild from backup using Tier 0 envelopes; Tier 1 escrow sustains critical services | 24 hours | 24 hours (daily backup) |
| CPM | Active / standby | Activate the standby CPM | 4 hours (rotations wait; sessions unaffected) | None |
| PTA | Active / passive DR | Manual failover by runbook: promote the secondary to primary; PTA reconnects to the active Vault via its local `Vault.ini` [CA ✓]; the Vault's audit-syslog destination is re-pointed to the promoted PTA [CA]; Splunk use cases continue meanwhile | 4 hours (incl. the approved Vault restart); rebuild 2 business days | Near zero for analytics (continuously replicated on TCP 27017 [CA ✓]); config daily |
| Vault administration VM | Two independent hosts | The other site's VM continues | Immediate; rebuild 1 business day | 24 hours (daily config backup) |
| ServiceNow | — | Emergency path | Immediate via the emergency path | — |
| Recording upload | Local retry | Held on the PSM disk, retried, alerted | — | None while the 150 GB disk lasts (~1 day at full load) |

**DR test cadence**

- Vault failover (DR-02) is tested in non-production before the authority to operate, in the PVT, and annually.
- Backup restore (DR-03) is tested in the PVT and then quarterly.
- Site failover (HA-03) is tested in the PVT and then annually.
- Break-glass, "AD down" and "CyberArk down" are tested six-monthly.

## 6.3 Scalability

- Table DD-41 describes how the design scales in each dimension.

*Table DD-41 — Scalability*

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

- Monitoring is delivered by the Monitoring and Control team, with DSOC providing security detection.
- Health and capacity alerts reach the owning support group.
- Security use cases reach DSOC via Splunk.
- Events reach Splunk within 5 minutes (NFR5).
- The logging and detection pipeline is shown in [Figure DD-6](#46-auditing-and-log-management).

## 7.1 Fault management

- Table DD-42 sets out the fault management design, from health checks to alert routing.

*Table DD-42 — Fault management*

| Item | Design |
|---|---|
| Health checks | F5 TCP monitors every 10 s; a failed node is disabled through the F5 (iControl REST) with an F5 Operator role limited to the PAM partition (R4) |
| Component health | PSM, RDS, PSMP (`psmpsrv`, `sshd`, AD Bridge), PTA, Vault administration VMs and non-production monitored for service state |
| Fault alerts | PSM/PSMP or PTA down; CPM failure; recording upload failure; Vault replication lag > 15 min; certificate expiry 60 days ahead; daily backup success; CRL freshness and OCSP reachability per PVWA node |
| Routing | Each alert routed to its support group; security-relevant faults also become DSOC use cases |
| PTA detection | Alert-only initially; each automatic response needs Security approval after four weeks of tuning; while PTA is down the Splunk use cases continue (R14) |

## 7.2 Performance management

- Table DD-43 sets out the performance management design, including the metrics and thresholds monitored.

*Table DD-43 — Performance management*

| Item | Design |
|---|---|
| Session metrics | Sessions per node (alert at 42), CPU, RAM, disk per node |
| Launch time | ≤ 15 s after *Connect* (NFR3); measured in non-production and monitored in production |
| Log latency | ≤ 5 min to Splunk (NFR5) |
| Replication | Vault → DR Vault lag monitored and alerted above 15 min (average 3–17 Mbit/s) |
| F5 | Virtual-server health, drain state and connection counts; connection log with client address to Splunk |

## 7.3 Capacity management

- Table DD-44 sets out the capacity management design.

*Table DD-44 — Capacity management*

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

- Every component sits in one of ten security zones.
- A firewall separates every zone from every other zone.
- The default rule is deny.

- Table DD-45 lists each network zone, what it contains, its trust level and the sources from which it accepts connections.

*Table DD-45 — Network zones*

| Zone | Contains | Trust | Accepts from |
|---|---|---|---|
| Z1 User | Dedicated consumer administration and auditor workstations | Low–medium | — (users initiate) |
| Z2 CND | Dedicated CND workstations | Low–medium | — |
| Z3 PAM access | F5 virtual servers; PVWA | Medium | Z1, Z2; ticket checks from Z4; PTA and admin VMs; monitoring; F5 DNS iQuery (F19) |
| Z4a Session, consumer | Consumer PSM and PSMP | Highest (Tier 0) | F5 only; live monitoring group; monitoring, Ansible |
| Z4b Session, CND | CND PSM and PSMP | High | F5 CND virtual servers; CND monitoring group; administration from Z4a; monitoring, Ansible |
| Z5 PAM core | Vault, DR Vault | Highest | 1858 from Z3/Z4/Z6/Z9; 9022 from Z9 |
| Z6 PAM management | CPM, PTA | High | Vault audit syslog (F12); DC events (F13); PTA replication (F30); administration through PSM; monitoring (F17); Ansible (F20) |
| Z7 Targets | Windows, Linux/Unix, network, SQL Server, PostgreSQL, web, OOB | Varies | Z4 sessions and Z6 CPM only, after enforcement |
| Z8 Enterprise services | AD, DNS, NTP, PKI, F5 DNS, ServiceNow, Cribl, Splunk, monitoring, patching, EDR, backup, Ansible | High | As each service requires |
| Z9 PAM administration | Vault administration VMs | Highest | Administration through PSM; monitoring, Ansible |

- Figure DD-9 shows the network segmentation and firewall flows for one classification.

![DD-9 Network segmentation and firewall flows](dd-images/dd-fig02-network-zones-ports.svg)

*Figure DD-9 — Network segmentation (one classification): default-deny zones with the permitted flows, ports and initiators.*

**Addressing, DNS and load balancing (DEC-16)**

- The design requires 85 new IP addresses in total (59 VMs, 26 F5 LTM virtual servers).
- The design requires 103 DNS records (VM and virtual-server A records, 12 F5 DNS wide-IP service names, 6 delegation records).
- F5 LTM provides one virtual server per service per site (8 per classification), with TCP pass-through, SNAT, source-address persistence and a TCP idle timeout ≥ 3,900 s.
- F5 DNS provides 4 wide IPs per classification, active-active, with a 30-second TTL and no DNS persistence.
- The wide-IP subdomain is delegated from enterprise DNS to the F5 DNS listeners at each site.
- iQuery (4353) is used for site health.
- Inter-site replication bandwidth (Vault → DR Vault) averages 3–17 Mbit/s and is confirmed by Network before build.
- As a fallback, if F5 DNS is unavailable (Q-GTM), a static name points at the primary site (whose pool includes secondary nodes).
- In that fallback, site failover is a manual DNS change (F29, R16).

## 8.2 Data flows

- The firewall rule matrix below is the authoritative build specification.
- Attachment A (RD2) realises the matrix as rules, and each flow is tested.
- "Both sites" means either site to either site.

- Table DD-46 lists each permitted data flow, with its source and destination, ports, initiator, purpose and how it is implemented.

*Table DD-46 — Data flow matrix*

| # | From → To | Ports | Initiator | Purpose | Implemented by |
|---|---|---|---|---|---|
| F1 | Z1/Z2 (workstation networks) → Z3 (PVWA) | TCP 443 | User | PVWA portal and *Connect* | Pre-cutover |
| F2 | Z1 → Z3 (F5 consumer virtual servers) | TCP 3389, 22 | User | Sessions to the consumer pools | Pre-cutover |
| F3 | Z2 → Z3 (F5 CND virtual servers) | TCP 3389, 22 | User | Sessions to the CND pools | Pre-cutover |
| F4 | Z1/Z2 → Z8 (enterprise DNS → F5 DNS listeners) | UDP/TCP 53 | Workstation, then resolver | Resolve wide IPs | Pre-cutover |
| F5 | Z3 (F5) → Z4a/Z4b (same site) | TCP 3389, 22 | F5 (pass-through, SNAT) | Load-balanced sessions to local nodes | Pre-cutover |
| F6 | Z4a/Z4b (PSMP) → Z3 (PVWA), both sites | TCP 443 | PSMP | Ticket validation for SSH (PSMP → PVWA over HTTPS) [CA ✓] | Pre-cutover |
| F7 | Z3 (PVWA) → Z8 (ServiceNow) | TCP 443 | PVWA | Ticket validation | Pre-cutover |
| F8 | Z3 (PVWA) → Z8 (proxy → CRL/OCSP; internal CDP in SECRET) | TCP to the enterprise proxy port (fixed under Q-NET), then TCP 80 from the proxy to CRL/OCSP | PVWA | PKIPN revocation checks | Pre-cutover |
| F9 | Z3, Z4, Z6, Z9 → Z5 (Vault/DR Vault), cross-site | TCP 1858 | Component | Vault protocol | Pre-cutover |
| F10 | Z9 (admin VMs) → Z5, cross-site | TCP 9022 *(to be validated)* | Admin VM | PARAgent remote administration | Pre-cutover |
| F11 | Z5 (Vault) → Z5 (DR Vault), cross-site | TCP 1858 | Vault | Replication (existing) | Existing |
| F12 | Z5 (Vault) → Z6 (PTA) | Syslog over TLS, TCP 6514 (design default); plaintext 514 (CyberArk product default [CA ✓]) only by approved exception (R17) | Vault | Vault audit, incl. session activity, for analytics | Pre-cutover |
| F13 | Z8 (Cribl, forwarding DC security events) → Z6 (PTA) | Syslog over TLS, TCP 6514 (preferred) *(to be validated)*; the final source and port are fixed under Q-PTADC | Source | DC events for analytics | Pre-cutover |
| F14 | Z6 (PTA) → Z3 (PVWA) | TCP 443 *(to be validated)* | PTA | PTA alerts in PVWA | Pre-cutover |
| F15 | Z4, Z6, Z9 → Z8 (AD) | TCP/UDP 53, TCP/UDP 88, TCP/UDP 389, TCP 636, TCP/UDP 464, TCP 445 | Component | Name resolution, Kerberos, GPO, password change, LDAPS, AD Bridge | Pre-cutover |
| F16 | Z3, Z4, Z5, Z6, Z9 → Z8 (Cribl) | TCP 6514 or 9997 | Component | Logging | Pre-cutover |
| F17 | Z8 (monitoring) → Z3, Z4, Z6, Z9 | Monitoring ports (RD2) | Monitoring | Health | Pre-cutover |
| F18 | Z8 (monitoring) → Z3 (F5 management) | TCP 443 (iControl REST), Operator role on the PAM partition | Monitoring | Drain a failed node (R4) | Pre-cutover |
| F19 | Z8 (F5 DNS) → Z3 (F5 LTM), both sites | TCP 4353 (iQuery) | F5 DNS | Site health for global load balancing | Pre-cutover |
| F20 | Z8 (Ansible) → Z4, Z6, Z9 | TCP 5986 (WinRM), 22 (2222 on PSMP) | Ansible | Build and configuration | Pre-cutover |
| F21 | Z4, Z6, Z9 → Z8 (patching, NTP, CRL/OCSP, EDR, backup) | Per service | Component | Operations (Z5 reaches only NTP and backup) | Pre-cutover |
| F22 | Z4a (consumer PSM, CyberArk admins) → Z4, Z6, Z9 | TCP 3389 (PSM/admin VMs), 2222 (PSMP), 22 (PTA) | Admin, through PSM | Server administration | Pre-cutover |
| F23 | Z4a/Z4b (PSM) → Z7 | TCP 3389; 1433; 5432; 443; others per inventory | PSM | Sessions to targets | Before each wave |
| F24 | Z4a/Z4b (PSMP) → Z7 | TCP 22 | PSMP | SSH sessions to targets | Before each wave |
| F25 | Z6 (CPM) → Z7, Z8 (AD for domain accounts) | Per platform: Windows TCP 445, TCP 135 and the RPC dynamic range TCP 49152–65535; SSH TCP 22; database listener ports per Attachment F; LDAPS TCP 636 | CPM | Verify, change, reconcile | Before each wave |
| F26 | Z1, jump hosts → Z7 | Administrative ports | — | **Denied**, then jump hosts retired | At enforcement |
| F27 | Z1 (named monitoring group) → Z4a; Z2 (CND monitoring group) → Z4b | TCP 3389 | Operator, via PVWA *Monitor* | Live monitoring to the node running the session [CA] | Pre-cutover |
| F28 | Z9 (admin VMs) → Z3 (PVWA) | TCP 443 | Admin VM | PVWA administration | Pre-cutover |
| F29 | Z3 (primary-site F5) → Z4a/Z4b at the secondary site | TCP 3389, 22 | F5 | **Fallback only** (no F5 DNS): primary virtual servers balance secondary nodes | Only if F5 DNS unavailable |
| F30 | Z6 (Primary PTA) → Z6 (Secondary/DR PTA), cross-site | TCP 27017 (outgoing replication, Primary → Secondary) [CA ✓]; TCP 22 (file sync) | PTA | Keep the DR PTA synchronised; manual promote on failover | Pre-cutover |

- No user or session flow runs between Z4a and Z4b, or between Z6 and Z9.
- The only Z4a→Z4b flow is F22.
- No flow runs from Z1/Z2 to Z5, Z6 or Z9.
- After enforcement, no flow runs from Z1/Z2 to Z7.

**Non-production flows**

- The non-production environment is a single PROTECTED zone holding test data only.
- It has a dedicated F5 partition and route domain and **no route to the production PAM zones**.
- Its flows (NP1–NP15) mirror F1–F25 within that zone, plus a non-production ServiceNow instance and the Splunk test index.
- Production flows are prepared before cut-over but carry no traffic until the authority to operate.

## 8.3 Security policies

- Segmentation is default-deny.
- Only the listed flows are permitted.
- The trust-boundary controls are set out below.

*Table DD-47 — Trust-boundary security policies*

| Boundary | Authentication | Encryption | Inspection | Logging |
|---|---|---|---|---|
| Z1/Z2 → Z3 (PVWA, F1) | Smart card (PKIPN) with revocation | TLS 1.2+/1.3 | None (TLS end to end to PVWA) | PVWA and F5 logs to Splunk |
| Z1/Z2 → Z4 sessions (F2/F3/F5) | RDP: one-time PVWA token; SSH: AD + MFA-caching key | RDP TLS/NLA; SSH | F5 pass-through, no decryption | F5 client-address log; session log and recording |
| Z1/Z2 monitoring groups → Z4 (live monitoring, F27) | Named monitoring group, launched through PVWA *Monitor* | RDP TLS/NLA | None (exception to F5-only access; R18) | Vault audit of the monitoring action |
| Z5 → Z6 (Vault audit to PTA, F12) | Vault and PTA addresses only | Syslog over TLS 6514; plaintext 514 only by approved exception (R17) | None | PTA and Splunk |
| Z8 → Z6 (DC events to PTA, F13) | Cribl forwarding source only | Syslog over TLS 6514 (preferred; Q-PTADC) | None | Cribl and PTA |
| Z3/Z4/Z6/Z9 → Z5 (Vault, F9/F10) | Component/admin credentials | Vault protocol 1858; PARAgent 9022 | Vault firewall | Vault audit to PTA and Splunk |
| Z4/Z6 → Z7 (targets, F23–F25) | Vaulted credential, never shown | RDP TLS, SSH, TLS where supported | None | Target logs; bypass use cases in Splunk |
| Z4a → Z4b/Z6/Z9 (admin, F22) | CyberArk admin through PSM, with a ticket | RDP TLS, SSH | None | Recorded PSM session; "Vault administration session" use case |
| Z8 → PAM zones (F17/F18/F20) | Least-privilege service accounts (F5 Operator on the PAM partition only) | TLS, WinRM/HTTPS, SSH | None | Change/access logs to Splunk |
| Between classifications | None: no flows | — | — | — |
| Into SECRET (media only) | CDS approval | As the CDS defines | CDS content checks | CDS records |

## 8.4 IT Service management approach

- Table DD-48 describes the IT service management design, including the ServiceNow ticketing integration.

*Table DD-48 — IT service management*

| Item | Design |
|---|---|
| Ticketing integration | CyberArk's ServiceNow integration on PVWA (DEC-02); PSMP validates through PVWA (443 only); specified in Attachment D (RD5) |
| Eligible tickets | Incidents, Problem tasks, Service Requests and Standard Change tasks; Normal Changes in *Implement* inside their window. Eligible states and the requester field fixed in Attachment D before build |
| Validation logic | In ServiceNow (DEC-08): a computed eligibility flag, true only for an eligible type/state, inside the Change window, assigned to a person, with a CI set; refreshed every 5 minutes. PVWA confirms the connecting user is the ticket assignee. Exact fields, ticket types and requester logic are fixed in Attachment D (RD5) per the deployed versions (the native integration's out-of-the-box fields/types are version-dependent) |
| Target CI | Not in the baseline; may be added later if the integration supports it and CMDB data is verified (Q-SNOW) |
| Failure handling | Unreachable, slow (> 10 s), error or invalid → denied |
| Emergency path | Named emergency group (≤ 10 per classification, Security-approved); reason plus dual-control approval in PVWA (works when ServiceNow is down); 4-hour limit; immediate DSOC alert; retrospective ticket and Security review next business day |
| Change governance | Production changes go through the CAB at cut-over, each wave and each enforcement; new servers registered in the CMDB with their support group; assignment groups and a standard change template built by the ServiceNow team |
| Service tier | ServiceNow service tier reviewed before build because it is a hard dependency (C7, R3); non-production instance confirmed |

---

# 9. Lifecycle management

## 9.1 Licence and vendor support

- Table DD-49 summarises the licensing and vendor support requirements.

*Table DD-49 — Licence and vendor support*

| Item | Design |
|---|---|
| CyberArk entitlement | PSM, PSMP, PTA and non-production within the CyberArk entitlement or purchased (A2); vendor professional services available for peak demand |
| Windows Server | 32 VMs (24 production, 5 contingency, 3 non-production); per-VM or per-host licensing confirmed before build (456 cores if per VM) |
| RHEL | 27 subscriptions (24 production, 3 non-production) |
| RDS and Windows CALs | ≈ 655 of each: 645 production (Per-User RDS CALs: 292 PROTECTED, 237 SECRET, 116 OFFICIAL, including 17 CND each) plus 10 non-production; enterprise-agreement coverage confirmed |
| F5 | 26 LTM virtual servers; 3 F5 DNS modules (one per classification), availability confirmed (Q-GTM) |
| Support window | CyberArk 14.6 end-of-support date to be confirmed against CyberArk's published product lifecycle (Q-LIFE); the design assumes at least one major-version upgrade within the service life, performed pool by pool as in [9.2](#92-patch-management) (NFR6); Windows Server 2022 extended support to October 2031; RHEL 8 maintenance to May 2029 *(to be validated)* |

## 9.2 Patch management

- Table DD-50 sets out the patch management design.

*Table DD-50 — Patch management*

| Item | Design |
|---|---|
| Node patching | Node by node with drain: monitoring disables the node via iControl REST, the node is patched, then returned to the pool; other nodes unaffected |
| Upgrade order | CyberArk upgrades follow the vendor order (Vault, PVWA, CPM, PSM/PSMP, PTA), validated in non-production first, a pool upgraded as a whole (a ~4-hour drained window or a parallel pool); each upgrade needs CAB approval |
| OS patching | Monthly, with drain (Windows and Linux Platform); Tier 0 nodes within the Tier 0 window |
| Hardening-safe | DevSecOps provides scanning and patching that preserves hardening; EDR/AppLocker exclusions re-validated |
| Recurring updates | WebDriver and client-tool updates; CAL and certificate renewals (expiry alerted 60 days ahead) |
| Version consistency | One CyberArk version per pool maintained through patching (C6); drift mitigated by pool-level upgrades rehearsed in non-production (R13) |

## 9.3 Development lifecycle

- Table DD-51 describes the development lifecycle, from environments to testing.

*Table DD-51 — Development lifecycle*

| Item | Design |
|---|---|
| Environments | PROTECTED non-production (production-spec PSM) is the development and test environment; it holds test data only, has no route to the production PAM zones, runs the same versions and automation as production, and is upgraded at least two weeks earlier |
| Non-production first | Every component, integration and control is built and tested in non-production before any production install (DEC-20); production follows only after this design is approved, all tests pass with a test summary report, and the authority to operate is issued |
| Automation | Ansible roles are the unit of change; offline in SECRET; any node rebuilds from automation |
| Connectors and plugins | Marketplace connectors first; custom connectors/CPM plugins built, security-reviewed, packaged into Ansible and tested in non-production (Attachment H, RD9); each has a named owner and is regression-tested at every upgrade; client multi-user RDSH licensing confirmed before build (R15) |
| Change control | Production matches the accredited design; deviations go through design change control and a PVT configuration-compliance scan (R12) |
| Testing | The non-production campaign (smoke, functional, ticketing, security, HA, Vault failover/DR, performance, operational) runs before the authority to operate; the PVT runs the checks that need production's two sites and Vault pair (RD8) |

## 9.4 Transition to support

- Table DD-52 sets out the arrangements for transition to support.

*Table DD-52 — Transition to support*

| Item | Design |
|---|---|
| Support model | L1 Service Desk, L2 Security Operations (24×7), L3 CyberArk team ([2.10](#210-support-concept)); assignment groups, categories and KB articles created |
| Handover artefacts | Operational runbooks (drafts validated in non-production testing), as-built records, Ansible automation (support rebuilds a node of each role), the upgrade procedure (rehearsed in non-production) |
| Service transition | Service transition package and hypercare plan; hypercare four weeks after each wave's go-live and enforcement |
| CMDB | New servers registered with their support group |
| Acceptance | Operational acceptance certificate and closure report at handover, when all waves are out of hypercare, alerts reach support groups, the support model and CMDB are in place, BAU funding is confirmed, and every open defect and concession is owned |

## 9.5 Training considerations

- Table DD-53 lists the training to be delivered, when it is delivered and to which audience.

*Table DD-53 — Training plan*

| When | Audience | What |
|---|---|---|
| Discovery | Team leads | Scope, commitments, inventory template |
| Before Wave 1 | All privileged users | Workforce notice on session recording |
| 4 weeks and 2 weeks before each wave | Wave users | Announcement and user guide; practical training (≥ 90% trained) |
| Go-live | Wave users | Floor-walking and a hypercare channel |
| ≥ 4 weeks before enforcement | Users and account owners | The date direct access is removed |
| At handover | Service Operations (L1/L2/L3) | Runbook walk-throughs, KB articles, upgrade and break-glass procedures |

**User-facing change**

- Users log in through PVWA.
- Users require a ticket for every session.
- Users hold no known credentials.
- Sessions are recorded.
- The session policy applies, including clipboard/file-transfer limits and the 12-hour maximum, so long jobs run on the target.
- A target type with no connector is raised through the inventory and receives either a connector or a concession.

## 9.6 Decommissioning and disposal

- This subsection defines how the platform's components are retired and disposed of at end of life.

- Table DD-54 sets out how each element of the platform is retired, decommissioned or disposed of.

*Table DD-54 — Decommissioning and disposal*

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

*End of Detailed Design.*

- This is a standalone low-level design for the CyberArk PSM, PSMP, PTA and PKIPN solution across OFFICIAL, PROTECTED and SECRET.
- It becomes the build baseline on approval.
- The CyberArk architect maintains it through the delivery and accreditation gates.
