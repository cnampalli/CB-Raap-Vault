# Attachment E — SIEM use-case catalogue

| | |
|---|---|
| **Parent document** | [Detailed Design — CyberArk PSM](detailed-design.md) (RD6; realises the use cases in [§4.6 Auditing and log management](detailed-design.md#46-auditing-and-log-management)) |
| **Status** | DRAFT v0.1, issued with Detailed Design v0.2 |
| **Owner** | SIEM lead (with DSOC and the Security lead) |
| **Approved by** | Security lead and DSOC (core set before Wave 1; full set before the first enforcement) |
| **Pipeline** | Sources → **Cribl** → **Splunk** over TLS; DSOC triages 24×7; SECRET content copied via the CDS |

**Conventions.** Each use case has an ID, the **source** events it reads, the **detection logic** (stated
in words; the SIEM lead implements the search/correlation), a **severity**, the **response** and owner,
and the **ISM / Essential Eight** objective it supports. **Core** use cases are live before Wave 1; the
**Full** set is complete and tuned before the first enforcement. Severity: **P1** immediate DSOC action;
**P2** DSOC review within the shift; **P3** reviewed at the daily/weekly service review. Detection values
marked *(tune)* are baselined during the four-week PTA/SIEM tuning window ([§7.1](detailed-design.md#71-fault-management)).

---

## 1. Detection catalogue

| ID | Use case | Source(s) | Detection logic | Sev | Set | Response / owner | ISM objective |
|---|---|---|---|---|---|---|---|
| E01 | Emergency path used | PVWA | Any emergency-path authorisation event | P1 | Core | Immediate DSOC alert; confirm dual-control approver; retrospective ticket next business day (DSOC, Security) | ISM-1610/1611/1613 (emergency access) |
| E02 | Break-glass check-out (Tier 0/Tier 1) | PVWA, Vault audit | Any check-out of an account in a `_BG` Safe, or a Tier 0/Tier 1 logon | P1 | Core | Immediate DSOC alert; verify ticket + dual control; confirm rotate-on-check-in (DSOC) | ISM-1610–1615 |
| E03 | *Retrieve* outside break-glass | Vault audit | A `Retrieve` on any non-`_BG` Safe (should never occur — only break-glass grants *Retrieve*) | P1 | Core | Immediate DSOC alert; treat as credential exposure (DSOC, CyberArk) | ISM-0445, ISM-1685 |
| E04 | Direct non-PSM logon to an onboarded target | Target OS logs, AD, firewall (A93) | Interactive/privileged logon to an onboarded target **not** sourced from a PSM/PSMP node, after that target's enforcement | P1 | Full | Immediate DSOC alert; bypass investigation; confirm firewall block (DSOC, Security) | Restrict admin privileges (E8); *Guidelines for Networking* |
| E05 | Privileged logon by a personal account | AD, target logs | A personal (non-vaulted, non-service) account used for a privileged logon after standing privilege is removed (DEC-18) | P1 | Full | Immediate DSOC alert; standing-privilege regression (DSOC, Identity) | ISM-0445; restrict admin privileges (E8 ML3) |
| E06 | Privileged AD group change | AD (event 4728/4732/4756 etc.) | Add/remove on any monitored privileged AD group | P1 | Core | Immediate DSOC alert; confirm change record; no standing membership (DSOC, Identity) | ISM-1650; restrict admin privileges |
| E07 | Vault administration session | PSM recording, Vault audit | Any administration session to a Vault admin VM (Z9) via PSM (F22) | P2 | Core | Logged and always-alerted; monthly sample reviewed by Security (DSOC, Security) | *Guidelines for System Monitoring*; ISM-1650 |
| E08 | Safe permission / membership change | Vault audit | Any Safe member add/remove or permission change | P2 | Core | Review authorisation; CND Safe changes require CND dual control and alert CND + DSOC (DSOC, CyberArk/CND) | ISM-1650 |
| E09 | PTA high-risk alert | PTA → PVWA → Splunk | Any PTA high-risk detection (anomalous access, suspected credential theft, bypass) | P1 | Core | Immediate DSOC action per the PTA alert type; PTA response actions enabled only after Security sign-off post-tuning (DSOC) | *Guidelines for System Monitoring* |
| E10 | Revocation-check login spikes | PVWA, OCSP/CRL | Spike in failed PKIPN logins due to revocation-check failure, or CRL nearing expiry / OCSP unreachable per node | P2 | Core | Investigate PKI/proxy health; internal emergency users remain the fallback (DSOC, Identity/PKI) | ISM-1682 (phishing-resistant MFA integrity) |
| E11 | Repeated failed authentication | PVWA, AD | > N failed PKIPN/AD authentications per user or source in M minutes *(tune)* | P2 | Core | Possible card/PIN abuse or misconfiguration (DSOC) | *System hardening* (authentication) |
| E12 | Out-of-hours privileged session | PVWA, PSM/PSMP | A session started outside the user's/team's agreed hours *(tune per team)* | P3 | Full | Service-review check; escalate if correlated with other alerts (DSOC) | *Guidelines for System Monitoring* |
| E13 | Dormant account use | Vault audit, target logs | First use of an account dormant for > X days *(tune)* | P2 | Full | Confirm legitimacy; candidate for off-boarding (DSOC, account owner) | ISM-0445 |
| E14 | CPM failure | CPM, Vault audit | Change/verify/reconcile failure, or repeated failures on one account | P3 | Core | Safe Manager fixes within 2 business days; repeated failures to the monthly review (CyberArk) | ISM-1685 (managed credentials) |
| E15 | Recording upload failure | PSM/PSMP, Vault | A recording fails to upload / local backlog on a node | P2 | Core | Confirm retry; watch the ~1-day local-disk headroom; investigate Vault/storage (CyberArk) | *Guidelines for System Monitoring* |
| E16 | PSM / PSMP / PTA down | Monitoring, F5 | A session node drained unexpectedly, or PTA not reporting | P1/P2 | Core | PSM/PSMP: confirm F5 drained it and capacity holds; PTA: manual failover to DR PTA (RTO 4 h), Splunk use cases continue (owning group, Security) | Availability; *System monitoring* |
| E17 | Vault replication lag | Vault, monitoring | Vault → DR Vault lag > 15 min | P2 | Core | Investigate link/bandwidth; protects RPO (CyberArk, Network) | *Regular backups*; availability |
| E18 | Certificate expiry approaching | Monitoring | Any node/PTA/syslog-TLS/PKIPN certificate within 60 days of expiry | P3 | Core | Renew under change (expiry alerted 60 days ahead) (CyberArk) | *Guidelines for Cryptography* |
| E19 | Scale-out trigger | Performance metrics | Any node > 42 sessions on 3 business days in a month | P3 | Full | Raise a change to build contingency nodes ([Attachment C](attachment-c-capacity-model.md)) (CyberArk) | Capacity management |
| E20 | Ticket / target mismatch (deferred) | PVWA, ServiceNow, session | Once CI matching is live (Q-SNOW): session target not matching the ticket CI | P2 | Full (deferred) | Enabled only after CI matching and CMDB verification ([Attachment D](attachment-d-servicenow-integration.md) §3.4) (DSOC, ServiceNow) | *System monitoring* |

---

## 2. Coverage and phasing

| Set | Use cases | Gate |
|---|---|---|
| **Core** (live before Wave 1) | E01, E02, E03, E06, E07, E08, E09, E10, E11, E14, E15, E16, E17, E18 | Built and tested in non-production (G3); live before the first wave onboards |
| **Full** (before first enforcement) | add E04, E05, E12, E13, E19 | Bypass and standing-privilege detections depend on enforcement being in place |
| **Deferred** | E20 | Enabled only when CI matching and CMDB quality allow |

---

## 3. Data sources and retention

| Source | Content | To SIEM |
|---|---|---|
| Vault audit | XSL syslog incl. session activity, check-out/in, *Retrieve*, Safe changes | → PTA (F12) and → Cribl (F16) |
| PSM / PSMP | Session start/stop, recording status, upload | → Cribl |
| PVWA | Login (PKIPN), *Connect*, ticket validation, emergency path, PTA alerts | → Cribl |
| CPM | Change/verify/reconcile outcomes | → Cribl |
| PTA | High-risk detections | → PVWA and → Cribl |
| F5 | Connection log with **original client address** (behind SNAT), drain state | → Cribl; joined to session logs |
| ServiceNow | Validation outcome | → Cribl |
| AD / targets | Privileged logons, group changes | → Cribl |

Log retention follows the SIEM platform policy; recordings follow the records authority (no purge until
set, A7). SECRET SIEM content is copied via the CDS. The **F5 client-address join** is the control that
attributes a session behind SNAT to its originating workstation.

---

## 4. Testing

Each use case is proven in non-production (G3) by generating its trigger and confirming the alert fires
with the right severity and routing; these become rows in [Attachment G](attachment-g-test-strategy.md)
(T-SEC-SIEM-\*). PTA response actions stay **alert-only** until four weeks of tuning and Security sign-off
([§7.1](detailed-design.md#71-fault-management)).

---

*End of Attachment E. This catalogue is the authoritative list of PAM security detections; the core set is
live before Wave 1 and the full set before the first enforcement, each proven in non-production.*
