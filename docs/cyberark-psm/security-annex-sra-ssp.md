# Security annex — Security risk assessment and System Security Plan control matrix

| | |
|---|---|
| **Parent document** | [Detailed Design — CyberArk PSM](detailed-design.md) (RD10; expands [§4.7 ISM control alignment](detailed-design.md#47-ism-control-alignment-and-essential-eight-mapping)) |
| **Status** | DRAFT v0.1, issued with Detailed Design v0.2 |
| **Owner** | Security lead |
| **Approved by** | Security lead and the accreditation authority (per classification, at G4) |
| **Scope** | OFFICIAL, PROTECTED and SECRET; a System Security Plan (SSP) instance per classification |

**Conventions.** This annex is the security-accreditation companion to the design: a **statement of
applicability (SoA)**, a **control-responsibility matrix** (inherited / shared / this system) and the
**security risk assessment (SRA)** register. **[ISM]** marks a control verified verbatim against the ISM
(September 2026), as recorded in [DD §1.1](detailed-design.md#11-reference-documents). Implementation
statements marked *proposed* are endorsed by the Security lead at G2 and confirmed by non-production test
evidence at G3. A full SSP per classification is produced on this skeleton; residual-risk acceptance is
the accreditation authority's decision at G4 (DEC-20).

> This annex **states where each control is met in the design and how it is proven**; it does not restate
> the design. Control implementations live in the Detailed Design sections and attachments cited.

---

## 1. Statement of applicability — privileged-access and emergency controls

| Control | Statement (verbatim where [ISM]) | Applicable | Responsibility | Implemented in | Proven by |
|---|---|---|---|---|---|
| ISM-0445 [ISM] | "dedicated privileged user account … solely for … privileged access" | Yes | This system | DEC-18 no standing privilege; RBAC ([Attachment F](attachment-f-baseline.md)) | T-SEC-STANDING; E05/E06 |
| ISM-1173 [ISM] | "MFA … to authenticate privileged human users" | Yes | This system + PKI | PKIPN smart-card login (DEC-15) | T-FUN-01; T-SEC-PKIPN-01/02 |
| ISM-1682 [ISM] | "MFA … is phishing-resistant" | Yes | This system + PKI | Hardware-only issuance, PIN+lockout, trust only smart-card CAs (DEC-15) | T-SEC-PKIPN-01/02 |
| ISM-1650 [ISM] | "Privileged user account and security group management events are centrally logged" | Yes | Shared (SIEM collects; this system defines use cases) | Full source set → Splunk; E06/E07/E08 | T-SEC-SIEM-* |
| ISM-1685 [ISM] | credentials "long, unique, unpredictable and managed" | Yes | This system | CPM rotation; break-glass one-time passwords; policy classes ([Attachment F](attachment-f-baseline.md)) | T-FUN-09; E14 |
| ISM-1610 [ISM] | "emergency access … documented and tested …" | Yes | This system | Break-glass tiering (DEC-17); six-monthly tests | BG-AD, BG-CA |
| ISM-1611 [ISM] | "only used when normal authentication … cannot be used" | Yes | This system | Emergency path triggers only on ServiceNow/AD failure (DEC-02) | D-T07; E01 |
| ISM-1612 [ISM] | "specific authorised activities" | Yes | This system | Named emergency group, Security-approved, 4-hour limit | [Attachment D](attachment-d-servicenow-integration.md) §4 |
| ISM-1613 [ISM] | "Use … centrally logged" | Yes | Shared | Immediate DSOC alert on emergency/break-glass use | E01/E02 |
| ISM-1614 [ISM] | "credentials … changed by the custodian after … accessed by any other party" | Yes | This system | Rotate-and-reseal after use; CPM rotate on check-in | T-FUN-08; BG-* |
| ISM-1615 [ISM] | "tested after credentials are changed" | Yes | This system | Six-monthly test includes post-rotation validation | BG-AD, BG-CA |

---

## 2. Statement of applicability — supporting guidelines

| ISM guideline / Essential Eight | Applicable | Responsibility | Implemented in | Proven by |
|---|---|---|---|---|
| Restrict administrative privileges (E8 ML3) | Yes | This system | Vaulted, brokered, recorded access; JIT; privileged workstations (A9) | T-FUN-02/05; T-SEC-BYPASS-* |
| Guidelines for Networking | Yes | This system + Network | Ten default-deny zones; pass-through F5 ([Attachment A](attachment-a-firewall-matrix.md)) | T-FW-* |
| Guidelines for Cryptography | Yes | This system | ASD-approved TLS; Vault at-rest AES-256; object lock | DD §4.1/§4.2; T-SEC-PKIPN-02 |
| Guidelines for System Monitoring | Yes | Shared | PTA + SIEM use cases; admin-session recording | T-SEC-SIEM-*; E07 |
| Patch operating systems / applications (E8) | Yes | Shared (Platform, CyberArk) | Drain patching; vendor upgrade order | T-OPS-01/02 |
| Regular backups (E8) | Yes | This system | Daily Vault backup; DR Vault; quarterly restore | DR-03 |
| Guidelines for Data Transfers / Media | Yes | Inherited + this system | CDS into SECRET; classification-bound storage; WORM | DD §4.2; CDS records |
| Guidelines for Personnel / Physical Security | Yes | Inherited | Cleared custodians; safes; separation of duties | DD §4.5 |
| System authorisation | Yes | This system + accreditation authority | Non-production-first; ATO before production; PVT condition (DEC-20) | Test summary report; PVT |

---

## 3. Control-responsibility summary

| Responsibility | Meaning | Examples |
|---|---|---|
| **This system** | The design implements and owns the control | RBAC, no standing privilege, bypass blocks, break-glass tiering, PKIPN enforcement |
| **Shared** | Delivered jointly with an existing service | Logging (SIEM collects; this system defines use cases); patching (Platform patches; CyberArk sequences) |
| **Inherited** | Provided by an accredited existing service or the environment | Physical/personnel security; the CDS; the enterprise PKI; the data-centre facilities |

A per-classification control-responsibility matrix (one row per in-scope ISM control, with the inherited
controls referenced to their source accreditation) forms part of each SSP instance.

---

## 4. Security risk assessment (register)

Likelihood (L) and impact (I): H/M/L. **Residual** is the rating after the design treatment, for the
accreditation authority to accept at G4. Carried from [DD §2.8](detailed-design.md#28-risks-and-issues)
and assessed for residual security risk.

| # | Risk | L | I | Treatment (design) | Residual | Owner |
|---|---|---|---|---|---|---|
| R1 | Firewall change volume across target networks | H | H | One matrix per classification, batched per wave ([Attachment A](attachment-a-firewall-matrix.md)) | M | Network manager |
| R2 | Peak demand exceeds four PSM nodes | M | H | 42 design limit; contingency; scale-out trigger ([Attachment C](attachment-c-capacity-model.md)) | L–M | CyberArk lead |
| R3 | ServiceNow outage blocks access | M | H | Deny-by-default + alerted emergency path ([Attachment D](attachment-d-servicenow-integration.md)) | L | ServiceNow owner |
| R4 | Health check passes while PSM unhealthy | M | H | Monitoring-driven drain via iControl REST | L | Network manager |
| R5 | Access bypasses PSM; standing privilege remains | H | H | Enforcement blocks, GPOs, sshd restrictions; standing-privilege removal; detection (E04/E05) | M | CyberArk / Identity |
| R6 | Break-glass unusable when CyberArk/AD down | L | H | Tiering; internal emergency users; six-monthly tests | L | CyberArk lead |
| R7 | Rotation breaks hard-coded credentials | H | H | Dependency discovery + owner sign-off before rotation | M | Consuming-team lead |
| R8 | PKIPN not ready / revocation outage blocks login | M | H | Proven in non-production; OCSP+CRL fallback monitored; internal emergency users | L–M | CyberArk / Identity |
| R9 | Recordings exhaust Vault storage/replication | M | H | Sizing, monitoring, headroom, archive to object storage ([Attachment C](attachment-c-capacity-model.md)) | L–M | CyberArk lead |
| R10 | Hardening/EDR blocks PSM or client tools | M | M | Exclusions proven in non-production | L | DevSecOps lead |
| R11 | Compromised shared-pool node exposes Tier 0 sessions | L | H | Tier 0 governance; isolated sessions; PTA/DSOC detection (DEC-19) | L | Security lead |
| R12 | Production diverges from the accredited design | M | H | Identical Ansible/versions; PVT compliance scan (PVT-01) | L | CyberArk lead |
| R13 | Version drift within a pool | M | M | Pool-level upgrades rehearsed in non-production | L | CyberArk lead |
| R14 | Detection gap while PTA is down | M | M | DR PTA promoted within RTO; Splunk use cases continue | L | Security lead |
| R15 | Application client not licensed for multi-user RDSH | M | H | Intake question; licensing confirmed before build; concession path ([Attachment H](attachment-h-application-integration.md)) | L–M | Procurement |
| R16 | No F5 DNS, so site failover is manual | M | M | Static-name fallback to the primary site; manual DNS step (F29) | M | Network manager |

**Residual acceptance.** The accreditation authority accepts the residual rating per classification at G4.
Any open high or critical defect at G3 is either closed or accepted as a documented, owned risk before the
authority to operate ([Attachment G](attachment-g-test-strategy.md) §9).

---

## 5. Classification-specific residuals

| Classification | Notes |
|---|---|
| OFFICIAL | PROTECTED non-production evidence supports this ATO; no classification-specific residual beyond the common set |
| PROTECTED | Hosts non-production; A92-NP (no route to production PAM zones) is a specific, tested control |
| SECRET | Software/rules via the CDS only (transfer lead time is a schedule risk); internal CDP for revocation; no external DNS delegation — each is a design accommodation, not a residual weakness |

---

## 6. SSP structure (per classification)

Each SSP instance is built on this skeleton: system description and boundary (from the HLD/DD); the SoA
(§1–§2) with per-control implementation detail and evidence links; the control-responsibility matrix (§3)
with inherited-control source accreditations; the SRA register (§4) with the authority's residual
acceptance; the incident-response and continuity references ([DD §6](detailed-design.md#6-backups-resiliency-and-scalability),
[§7](detailed-design.md#7-monitoring-and-control-concept)); and the authorisation decision (DEC-20).

---

*End of Security annex. This annex is the security-accreditation companion to the Detailed Design; the
full SSP and the residual-risk acceptance are produced per classification by the Security lead and the
accreditation authority at G4.*
