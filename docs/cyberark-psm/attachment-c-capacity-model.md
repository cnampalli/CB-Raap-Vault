# Attachment C — Capacity model

| | |
|---|---|
| **Parent document** | [Detailed Design — CyberArk PSM](detailed-design.md) (RD4; derives [§2.13 Designed capacity](detailed-design.md#213-designed-capacity) and the sizing in [§3.3](detailed-design.md#33-minimum-specifications)) |
| **Status** | DRAFT v0.1, issued with Detailed Design v0.2 |
| **Owner** | CyberArk architect |
| **Approved by** | Architecture forum (model); re-based at design baseline from the discovery load measurement (Q-LOAD) and at Wave 1 from real usage |
| **Platform** | CyberArk PAM Self-Hosted 14.6 |

**Conventions.** This attachment states every assumption and the arithmetic behind the node counts,
contingency, site-loss behaviour, scale-out trigger and recording-storage growth. **[CA ✓]** marks a
CyberArk sizing fact verified against 14.6; *(to be validated)* marks a value confirmed by the
non-production performance test (NFR2) or by discovery. Planning values are deliberately conservative;
Wave 1 real usage replaces the estimates after go-live ([§7.3](detailed-design.md#73-capacity-management)).

---

## 1. Demand model

| Input | Value | Source |
|---|---|---|
| Privileged users | PROTECTED 250, SECRET 200, OFFICIAL 90 (plus 15 CND across all three) | A3 |
| Active at peak | 30–40% of users | A3 |
| Concurrent sessions per active user | 2–4 | A3 |
| Protocol split | 60% PSM (RDP/DB/web), 40% PSMP (SSH) | Design assumption *(to be validated at Wave 1)* |

**Total peak sessions** = users × active% × sessions/user. **PSM peak** = total × 60%; **PSMP peak** =
total × 40%.

| Classification | Total peak (low–high) | PSM peak (×60%) | PSMP peak (×40%) |
|---|---|---|---|
| PROTECTED | 250 × 0.30–0.40 × 2–4 = 150–400 | 90–240 | 60–160 |
| SECRET | 200 × 0.30–0.40 × 2–4 = 120–320 | 72–192 | 48–128 |
| OFFICIAL | 90 × 0.30–0.40 × 2–4 = 54–144 | 32–86 | 22–58 |

CND demand (15 analysts across all classifications, 2–4 sessions) is served by the dedicated 2+2 CND
pools, sized with the same per-node ceiling and kept separate from the consumer pools (DEC-19).

---

## 2. Per-node ceiling

| Node type | Design limit | Basis |
|---|---|---|
| PSM (16 vCPU / 32 GB) | **42** concurrent sessions | Conservative against CyberArk's AWS/Azure cloud cap of 60 sessions/PSM and the higher self-hosted *Recommended Server Specifications* [CA ✓]; validated on a production-spec node at 42 and 60 sessions (NFR2) |
| PSMP (8 vCPU / 16 GB) | **60** concurrent sessions *(to be validated)* | Above the CyberArk minimum (4 cores/8 GB) [CA]; confirmed by the Phase 2 measurement |

The **alert** threshold is set at the design limit (42 for PSM), not the ceiling, so capacity action
begins before any node is saturated ([§7.2](detailed-design.md#72-performance-management)).

---

## 3. Node counts to serve peak (N+1)

Nodes must serve the **upper-bound** PSM peak with **one node out of service** (NFR2): required active
nodes = ⌈PSM peak ÷ 42⌉, plus one spare.

| Classification | PSM peak (high) | ⌈peak ÷ 42⌉ | + 1 (one node out) | **Nodes to serve peak** | Firm base | Contingency (DEC-09) |
|---|---|---|---|---|---|---|
| PROTECTED | 240 | 6 | 7 | **7** | 4 | **+3** |
| SECRET | 192 | 5 | 6 | **6** | 4 | **+2** |
| OFFICIAL | 86 | 3 | 4 | **4** | 4 | **+0** |

Each classification is built with a **firm base of 4 consumer PSM nodes** (2 per site); the balance to
reach the peak figure is **pre-approved contingency** built only when the scale-out trigger fires (§5).
PSMP: 4 nodes per classification serve the PSMP peak with one node out (3 × 60 = 180 ≥ 160, the PROTECTED
high) *(to be validated)*.

---

## 4. Site-loss behaviour

Pools are active-active, 2 consumer PSM per site at the firm base. A site loss removes that site from F5
DNS answers; the surviving site keeps **2 consumer PSM**.

| Surviving capacity | At design limit (42) | At ceiling (60) |
|---|---|---|
| 2 PSM nodes | 84 sessions | 120 sessions |

- **OFFICIAL** (peak 32–86): 84 covers the low–mid demand; at the high peak the ceiling (120) carries it.
- **PROTECTED** (peak 90–240) and **SECRET** (peak 72–192): 84–120 is **below** the high peak, so beyond
  that capacity new sessions are refused and the [outage runbook](detailed-design.md#216-states-and-modes-alignment)
  sets priorities (break-glass and incident response first). Contingency nodes, when built, raise the
  surviving-site figure.

This is the designed, accepted degradation (R2): a site loss is a major incident, and privileged access
continues at reduced capacity rather than failing entirely.

---

## 5. Scale-out trigger

| Item | Rule |
|---|---|
| Trigger | Any single node exceeds **42 sessions on 3 business days within one month** |
| Action | Raise a change to build the pre-approved contingency nodes (PROTECTED +3, SECRET +2) via Ansible plus an F5 pool-member add |
| Lead time | One build cycle; contingency specs and licences are pre-approved so no procurement delay |
| Review | Capacity reviewed monthly; Wave 1 real usage re-bases the active% and protocol-split assumptions |

---

## 6. PVWA and CPM

| Component | Design |
|---|---|
| PVWA | Existing 4 nodes (2 per site) per classification. Current load measured in discovery (Q-LOAD); **0–3 additional PVWA nodes** per classification may be added at design baseline if the measured login + *Connect* + ticket-validation + PSMP-validation load approaches headroom |
| CPM | Existing active + standby. Threads and run interval set from the account volume returned at G1; the non-production test measures change/verify throughput so the production schedule fits the change windows ([Attachment F](attachment-f-baseline.md), CPM design) |

---

## 7. Recording-storage growth

| Input | Value | Note |
|---|---|---|
| Session volume | 1,000–2,000 recorded sessions/day per classification | Planning estimate; re-based at Wave 1 |
| Average recording size | ~30–90 MB/session | PSM video + PSMP keystroke/command; confirmed in non-production *(to be validated)* |
| Annual growth per copy | **12–67 TB/year** | sessions/day × size × 365, held on the Vault **and** replicated to the DR Vault (two copies) |
| Replication bandwidth | 3–17 Mbit/s average | Vault → DR Vault; confirmed by Network before build; lag alerted above 15 min |
| Retention | Until the records authority sets it (A7); no purge until then | Drives the archive-to-object-storage trigger |

**Storage actions.**
- Vault and DR Vault block-storage headroom confirmed before build (Q-STOR, A11); growth monitored
  ([§7.3](detailed-design.md#73-capacity-management)).
- When storage runs short, completed recordings are archived to on-premises S3-compatible object storage
  with object lock (WORM), per classification ([§4.2](detailed-design.md#42-data-at-rest-security)).
- The node-local recording volume (150 GB on PSM) gives roughly **one day** of upload-failure headroom at
  full load before the recording-upload-backlog state applies.

---

## 8. Compute and licence totals (reference)

Totals across 48 production VMs, up to 5 contingency PSM and 6 non-production VMs
([§3.3](detailed-design.md#33-minimum-specifications)):

| Resource | Total |
|---|---|
| vCPU | ≈ 632 |
| RAM | ≈ 1,424 GB |
| VM disk | ≈ 12.2 TB |
| Recording storage | 24–134 TB/year (Vault + DR Vault combined, all classifications) |
| Windows Server VMs | 32 (24 production + 5 contingency + 3 non-production) |
| RHEL subscriptions | 27 (24 production + 3 non-production) |
| Per-User RDS CALs | ≈ 655: 645 production (PROTECTED 292, SECRET 237, OFFICIAL 116, incl. 17 CND each) plus 10 non-production |

Licence headroom (CALs, Splunk ingest measured in non-production with Cribl filtering, CyberArk
entitlement) is tracked against demand ([§7.3](detailed-design.md#73-capacity-management), [§9.1](detailed-design.md#91-licence-and-vendor-support)).

---

*End of Attachment C. This model is the basis for the node counts, contingency and storage figures in the
Detailed Design; it is re-based at the discovery load measurement and again from Wave 1 real usage.*
