# High-level Design — CyberArk PSM, PSM for SSH, PTA and PVWA Smart-card Login

| | |
|---|---|
| **Document type** | High-level design (HLD) |
| **Status** | DRAFT v0.1, issued with Detailed Design v0.2 |
| **Date** | 2026-12-08 |
| **Author** | CyberArk architect |
| **Relationship** | Derived from the [Impact Assessment](impact-assessment.md); elaborated by the [Detailed Design](detailed-design.md) (RD1 in its reference list) |
| **Scope** | OFFICIAL, PROTECTED and SECRET production; a PROTECTED non-production environment |
| **Platform** | CyberArk PAM Self-Hosted 14.6 |

**About this document.** The HLD is the architecture-level view that sits between the strategic
[Impact Assessment](impact-assessment.md) (the *why*, cost, delivery plan and gates) and the
[Detailed Design](detailed-design.md) (the implementable *how* — every port, control and runbook). It
states the drivers, the target architecture, the key decisions and the non-functional requirements at a
level an architecture forum endorses, and points to the detailed design and its attachments for the build
specification. Where the HLD and the Detailed Design differ in detail, the **Detailed Design governs**.

---

## 1. Context and drivers

Privileged access today is predominantly direct (RDP, SSH, database, web) from jump hosts or
administration workstations, with credentials known to or retrievable by administrators; sessions are not
isolated, recorded or tied to an authorised change, and break-glass accounts are inconsistently vaulted.
This exposes standing credential knowledge, unattributable privileged activity, and weak detection of
misuse — the conditions the ASD *Essential Eight* "restrict administrative privileges" strategy and the
ISM privileged-access controls exist to prevent.

**Business drivers:** meet the ISM privileged-access and Essential Eight obligations; remove standing
credential knowledge; make every privileged session authorised, isolated and recorded; detect and block
bypass; and do so resiliently and supportably across three security domains.

![Solution overview](images/fig01-solution-overview.svg)

*Figure 1 — Solution overview (from the Impact Assessment).*

---

## 2. Objectives and scope

| Objective | Measure |
|---|---|
| No standing knowledge of privileged credentials | In-scope accounts used only through PSM/PSMP and rotated by CPM; no end-user *Retrieve* |
| Every session authorised | 100% carry an eligible ServiceNow ticket, or a logged/alerted emergency use |
| Every session recorded | Any recording retrievable for the retention period |
| Bypass prevented and detected | Direct access to onboarded targets blocked; attempts alert DSOC |
| Resilient | No single point of failure in any pool; node or site loss does not stop new sessions |
| Supportable | Supported OS for the service life; one version per pool; a documented upgrade path |

**In scope:** PSM, PSM for SSH (PSMP), PTA and Vault administration VMs in all three classifications; PVWA
smart-card login (PKIPN) in production; a PROTECTED non-production environment; ServiceNow ticketing, SIEM
integration and monitoring; onboarding of in-scope privileged and break-glass accounts; bypass prevention
and jump-host retirement; removal of standing privilege; break-glass tiering; handover to Service
Operations.

**Out of scope:** changes to the existing Vault/PVWA/CPM beyond those this change requires; the PSM HTML5
Gateway; new non-production in OFFICIAL and SECRET; direct RDP to PSM without PVWA; application service
accounts and credential-provider migration; cross-classification access. (Full lists:
[DD §2.3](detailed-design.md#23-component-scope).)

---

## 3. Architecture principles

| Principle | Source | Applied |
|---|---|---|
| The PAM platform is Tier 0; administration is tiered; hosts running Tier 0 sessions are Tier 0 | Microsoft Enterprise Access Model | Shared session pools governed as Tier 0 (DEC-19) |
| Standalone hardened Vault, not domain-joined, administered from a dedicated host | CyberArk Vault security | Vault admin VMs (DEC-07) |
| Isolated, recorded sessions; credentials never shown; access tied to a ticket | CyberArk Blueprint; Essential Eight | PSM/PSMP + ServiceNow |
| Phishing-resistant MFA for privileged users | ISM-1173/1682 | PKIPN smart-card login (DEC-15) |
| Default-deny segmentation into security zones | ISM *Guidelines for Networking* | Ten zones, pass-through F5 (DEC-16) |
| No standing privilege; just-in-time administration | Essential Eight ML3 | DEC-18 |
| Emergency access that avoids normal dependencies, split custody, tested | ISM-1610–1615 | Break-glass tiering (DEC-17) |
| Numeric RTO/RPO from a BIA, tested regularly | NIST SP 800-34; ISO 22301 | [DD §6.2](detailed-design.md#62-resilience) |
| Authority to operate before production | ISM system authorisation | Non-production-first (DEC-20) |

---

## 4. Logical architecture

A privileged user on a dedicated administration workstation logs in to **PVWA** by smart card (PKIPN).
For RDP/database/web targets the user invokes *Connect* (which validates a ServiceNow ticket) and launches
the native client against an **F5 virtual server**, which passes the connection through (SNAT, no
decryption) to a **consumer PSM** node that injects a vaulted credential, opens the session to the target
and records it. For SSH targets the user connects with their native SSH client to a **PSMP** node through
the F5; PSMP prompts for the ticket, PVWA validates it, and PSMP opens the session with a short-lived key.
**CPM** rotates credentials; **PTA** analyses Vault/session/AD activity and detects bypass; the **Vault**
and **DR Vault** hold credentials, audit and recordings.

Logical tiers (each mapped to zones in [DD §2.14](detailed-design.md#214-logical-tiers)): Presentation
(workstations) → Access (PVWA, F5) → Session (PSM, PSMP) → Core (Vault, DR Vault) → Management (CPM, PTA)
→ Administration (Vault admin VMs), with Targets and Enterprise services alongside.

![Logical solution architecture](dd-images/dd-fig01-logical-architecture.svg)

*Figure 2 — Logical solution architecture, one classification (from the Detailed Design).*

---

## 5. Physical and deployment architecture

Three self-contained security domains (OFFICIAL, PROTECTED, SECRET); **no flow crosses between domains**,
and software enters SECRET only through the cross-domain solution. Each classification has a **primary**
and a **secondary** site; pools are active-active across both sites with host anti-affinity. New
components are virtual (per [DD §3.3](detailed-design.md#33-minimum-specifications)); the existing Vault,
DR Vault, PVWA and CPM are integrated, not rebuilt. **Local block storage only** for CyberArk components
(DEC-13). Firm total **48 production VMs** (+ up to 5 contingency PSM, + 6 non-production). Sizing and
contingency are in [Attachment C](attachment-c-capacity-model.md).

![Network zones](images/fig03-network-zones.svg)

*Figure 3 — Security zones (from the Impact Assessment); the implementable zone/flow model is [DD §8](detailed-design.md#8-network-integrations) and [Attachment A](attachment-a-firewall-matrix.md).*

---

## 6. Security architecture

- **Authentication:** PKIPN smart-card login to PVWA (phishing-resistant MFA, DEC-15); vaulted credentials
  injected into sessions and never shown; PSMP uses AD Bridge plus a short-lived MFA-cached key.
- **Authorisation:** Safe-level RBAC per team and classification; no end-user *Retrieve*; break-glass
  behind exclusive check-out and dual control ([Attachment F](attachment-f-baseline.md)).
- **Segmentation:** ten default-deny zones; pass-through F5 with SNAT; revocation fail-closed
  ([Attachment A](attachment-a-firewall-matrix.md)).
- **Cryptography:** ASD-approved TLS 1.2/1.3; Vault at-rest AES-256 hierarchy; object-lock archive.
- **Detection:** full source set → Cribl → Splunk; PTA analytics; DSOC 24×7 use cases
  ([Attachment E](attachment-e-siem-use-cases.md)).
- **Emergency access:** break-glass custody tiers (DEC-17) and CyberArk internal emergency users; a
  ServiceNow-independent emergency path (DEC-02/08).
- **Assurance:** non-production-first; authority to operate before production; PVT as a condition (DEC-20).

The full ISM / Essential Eight mapping is [DD §4.7](detailed-design.md#47-ism-control-alignment-and-essential-eight-mapping)
and the [Security annex (SRA/SSP)](security-annex-sra-ssp.md) (RD10).

---

## 7. Integration architecture

| System | Integration | Where specified |
|---|---|---|
| ServiceNow | Ticket validation on PVWA; PSMP validates via PVWA; emergency path | [Attachment D](attachment-d-servicenow-integration.md) |
| Active Directory | LDAP/PKIPN login, PSM domain logon, PSMP AD Bridge | [DD §5](detailed-design.md#5-authentication-authorisation-audit) |
| PKI | PKIPN trust and revocation (OCSP/CRL, internal CDP in SECRET) | [DD §5](detailed-design.md#5-authentication-authorisation-audit); [PKIPN runbook](../cyberark-pvwa-pkipn/README.md) |
| F5 (LTM + DNS) | Pass-through load balancing, SNAT, site selection, node drain | [DD §8.1](detailed-design.md#81-network-configuration) |
| Cribl / Splunk | Logging and detection | [Attachment E](attachment-e-siem-use-cases.md) |
| Backup / object storage | Vault backup; recording archive (WORM) | [DD §6.1](detailed-design.md#61-backups) |
| Ansible | Build and configuration (offline in SECRET) | [DD §3.6](detailed-design.md#36-configuration-management) |

---

## 8. Availability, DR and non-functional requirements

| Component | Model | RTO | RPO |
|---|---|---|---|
| Session pools | Active-active behind F5 | New sessions < 1 min (node), < 5 min (site) | Node sessions end; recordings upload on return |
| Vault | Active / passive (DR Vault) | 1 hour | 15 min |
| PTA | Active / passive DR (manual promote) | 4 hours | ~0 analytics (replicated on 27017) |
| CPM | Active / standby | 4 hours | None |
| Vault + DR lost | Rebuild from backup via Tier 0 envelopes | 24 hours | 24 hours |

Key NFRs: 42-session design limit per PSM (ceiling 60); session launch ≤ 15 s; events to Splunk ≤ 5 min;
health drain via iControl REST. Full set and test cadence: [DD §6.2](detailed-design.md#62-resilience),
[Attachment G](attachment-g-test-strategy.md).

---

## 9. Key design decisions (summary)

DEC-01 *Connect*-launched RDP, direct RDP disabled · DEC-02/08 ServiceNow ticketing, logic in ServiceNow ·
DEC-03 PSM on Windows Server 2022 · DEC-05 PTA mandatory (active + DR) · DEC-06 no HTML5 Gateway · DEC-07
Vault admin VMs · DEC-09 four consumer PSM + triggered contingency · DEC-13 local block storage only ·
DEC-15 PKIPN as phishing-resistant MFA · DEC-16 F5 pass-through with DNS site selection · DEC-17
break-glass tiering · DEC-18 no standing privilege · DEC-19 shared pools governed as Tier 0 · DEC-20
non-production first, authority to operate before production. Full rationale:
[DD §2.6](detailed-design.md#26-design-decisions).

---

## 10. Delivery approach

Non-production first in PROTECTED (production-spec PSM); build and prove every component, integration and
control; freeze and tag the tested baseline; obtain the authority to operate per classification; then
build production from the tagged baseline and onboard in waves, each ending in enforcement (bypass blocks
and jump-host retirement). Phases, gates (G0–G6), costs and effort are in the
[Impact Assessment](impact-assessment.md).

---

## 11. Document set

| Ref | Document |
|---|---|
| — | [Impact Assessment](impact-assessment.md) — drivers, cost, delivery plan, gates |
| RD1 | **This high-level design** |
| — | [Detailed Design](detailed-design.md) — the implementable specification |
| RD2 | [Attachment A — Firewall and flow matrix](attachment-a-firewall-matrix.md) |
| RD3 | [Attachment B — Build sheet](attachment-b-build-sheet.md) |
| RD4 | [Attachment C — Capacity model](attachment-c-capacity-model.md) |
| RD5 | [Attachment D — ServiceNow integration specification](attachment-d-servicenow-integration.md) |
| RD6 | [Attachment E — SIEM use-case catalogue](attachment-e-siem-use-cases.md) |
| RD7 | [Attachment F — Platform, Safe, role, CPM and connection-component baseline](attachment-f-baseline.md) |
| RD8 | [Attachment G — Test strategy and plans](attachment-g-test-strategy.md) |
| RD9 | [Attachment H — Application integration intake and custom connector guide](attachment-h-application-integration.md) |
| RD10 | [Security annex — SRA and SSP control matrix](security-annex-sra-ssp.md) |
| RD11 | [PKIPN build runbook](../cyberark-pvwa-pkipn/README.md) |

---

*End of High-level Design. This HLD is endorsed by the architecture forum as the architecture baseline;
the Detailed Design and its attachments carry the build specification and govern where detail differs.*
