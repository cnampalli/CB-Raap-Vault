# CyberArk PSM — design and accreditation document set

The design for adding CyberArk **Privileged Session Manager (PSM)**, **PSM for SSH (PSMP)** and
**Privileged Threat Analytics (PTA)**, with **PVWA smart-card login (PKIPN)**, to **OFFICIAL**,
**PROTECTED** and **SECRET**, on **CyberArk PAM Self-Hosted 14.6**. The solution brokers, isolates,
records and authorises every privileged session; removes standing credential knowledge; blocks and detects
bypass; and is delivered **non-production first**, with the authority to operate obtained before any
production install (DEC-20).

## Reading order

1. **[Impact Assessment](impact-assessment.md)** — the *why*: drivers, scope, cost, delivery plan, gates (G0–G6), risks. Start here for the business and delivery picture.
2. **[High-level Design](high-level-design.md)** (RD1) — the architecture-level view: drivers, target architecture, principles, key decisions, NFRs.
3. **[Detailed Design](detailed-design.md)** — the implementable specification: every component, zone, flow, port, control, certificate and recovery procedure. This is the build baseline on approval.
4. **Attachments A–H** and the **Security annex** — the supporting specifications that realise and prove the design (below).
5. **[Review request](review-request.md)** — who reviews what, and how to respond.

## The document set

| Ref | Document | Owner | Purpose |
|---|---|---|---|
| — | [Impact Assessment](impact-assessment.md) | CyberArk lead | Drivers, cost, delivery plan, gates |
| RD1 | [High-level Design](high-level-design.md) | CyberArk architect | Architecture baseline |
| — | [Detailed Design](detailed-design.md) | CyberArk architect | Implementable low-level design (build baseline) |
| RD2 | [Attachment A — Firewall and flow matrix](attachment-a-firewall-matrix.md) | Network manager | Authoritative firewall/F5 rule set (realises DD §8.2) |
| RD3 | [Attachment B — Build sheet](attachment-b-build-sheet.md) | CyberArk architect | As-built record template and registers |
| RD4 | [Attachment C — Capacity model](attachment-c-capacity-model.md) | CyberArk architect | Sizing, contingency, storage growth math |
| RD5 | [Attachment D — ServiceNow integration specification](attachment-d-servicenow-integration.md) | CyberArk lead | Ticket validation and emergency path |
| RD6 | [Attachment E — SIEM use-case catalogue](attachment-e-siem-use-cases.md) | SIEM lead | PAM security detections and phasing |
| RD7 | [Attachment F — Platform, Safe, role, CPM, connection-component baseline](attachment-f-baseline.md) | CyberArk architect | The configuration promoted unchanged to production |
| RD8 | [Attachment G — Test strategy and plans](attachment-g-test-strategy.md) | Test lead | Non-production campaign + PVT; the G3 evidence |
| RD9 | [Attachment H — Application integration intake and custom connector guide](attachment-h-application-integration.md) | CyberArk lead | Finding and building connectors; the [intake workbook](attachment-h-intake-workbook.xlsx) (one tab per consuming team, automatic "custom build needed?" verdict) |
| RD10 | [Security annex — SRA and SSP control matrix](security-annex-sra-ssp.md) | Security lead | Statement of applicability, responsibility, risk register |
| RD11 | [PKIPN build runbook](../cyberark-pvwa-pkipn/README.md) | CyberArk lead | Smart-card login build and troubleshooting |

## How the documents fit together

```
Impact Assessment  ── why, cost, delivery, gates
        │
   High-level Design (RD1)  ── target architecture, principles, decisions
        │
   Detailed Design  ── the implementable build baseline (§1–§9)
        │
   ┌────┴─────────────────────────────────────────────────────┐
   │ Attachments (the build + proof specifications)            │
   │  A  firewall/F5 rules     (realises §8.2)                 │
   │  B  as-built build sheet  (records §3)                    │
   │  C  capacity model        (derives §2.13, §3.3)           │
   │  D  ServiceNow spec       (realises §8.4)                 │
   │  E  SIEM use cases        (realises §4.6)                 │
   │  F  platform/Safe baseline(configures §2.9, §5)           │
   │  G  test strategy         (proves all of it → G3 + PVT)   │
   │  H  app integration intake(feeds F, G)                    │
   │  SRA/SSP annex (RD10)     (expands §4.7)                  │
   │  PKIPN runbook (RD11)     (builds §5 login)               │
   └───────────────────────────────────────────────────────────┘
```

## Diagrams

- `dd-images/` — Detailed Design figures (Figure DD-1…DD-9, numbered in document order): logical architecture, break-glass outage paths, RDP/database/web session, SSH session, sites/HA, logging/detection, PKIPN login, credential lifecycle, zones/ports. The image file names (`dd-figNN-…`) keep their original numbers.
- `images/` — Impact Assessment figures (solution overview, classification boundaries, zones, sites, sessions, ticket decision, break-glass, delivery schedule).
- `tools/` — diagram and intake-workbook build scripts (`build_dd_diagrams.py`, `build_diagrams.py`, `build_intake_workbook.py`), and `test_intake_workbook.py`, which recalculates the workbook's verdict formulas against edge cases (needs `openpyxl` and `formulas`).

## Status

All documents are **DRAFT** pending the architecture-forum and accreditation review. The Detailed Design
and its attachments are the build baseline **on approval**; the Impact Assessment becomes v1.0 at G0. The
load-bearing CyberArk facts are verified against the version-pinned 14.6 documentation and the ISM controls
verbatim against the ISM (September 2026); see [Detailed Design §1.1](detailed-design.md#11-reference-documents).
