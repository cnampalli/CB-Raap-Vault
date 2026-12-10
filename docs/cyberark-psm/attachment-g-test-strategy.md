# Attachment G — Test strategy and plans

| | |
|---|---|
| **Parent document** | [Detailed Design — CyberArk PSM](detailed-design.md) (RD8; proves the design before the authority to operate, [§9.3](detailed-design.md#93-development-lifecycle)) |
| **Status** | DRAFT v0.1, issued with Detailed Design v0.2 |
| **Owner** | Test lead (with the CyberArk lead) |
| **Approved by** | Architecture forum and the accreditation authority (test summary report is the G3 evidence; PVT is a condition of the authority to operate, DEC-20) |
| **Platform** | CyberArk PAM Self-Hosted 14.6 |

**Conventions.** This attachment defines **how the solution is proven**. The non-production campaign runs
**before any production install** (DEC-20); its **test summary report** is the evidence that the design
works. The **PVT** (production verification test) runs the checks that need production's two sites and
Vault pair, as a **condition of the authority to operate**. Test case IDs here are referenced by the other
attachments: firewall flow tests `T-FW-*` ([Attachment A](attachment-a-firewall-matrix.md)); ServiceNow
`D-T*` ([Attachment D](attachment-d-servicenow-integration.md)); SIEM `T-SEC-SIEM-*`
([Attachment E](attachment-e-siem-use-cases.md)); baseline matrix ([Attachment F](attachment-f-baseline.md));
connector scenarios ([Attachment H](attachment-h-application-integration.md)). Every requirement
(NFR, DEC, HA/DR, flow, use case) traces to at least one test (§8).

---

## 1. Test strategy

| Principle | Statement |
|---|---|
| Non-production first | Every component, integration and control is built and tested in the PROTECTED non-production environment (production-spec PSM) before any production install (DEC-20) |
| One baseline | The configuration that passes testing is tagged and promoted unchanged ([Attachment F](attachment-f-baseline.md)); production receives no untested configuration |
| Evidence-based gates | A gate is passed only on recorded evidence (logs, recordings, screenshots, SIEM alerts, timed measurements), not assertion |
| Repeatability | Any node rebuilds from Ansible; a clean-rebuild import test proves the baseline is portable |
| Negative testing | Deny, failure and outage paths are tested as rigorously as the happy path (bypass blocked, ticket denied, revocation refused, site lost) |
| Risk-driven | Test depth follows the risk register (R1–R16); bypass (R5), rotation safety (R7), PKIPN/revocation (R8) and capacity (R2) get dedicated campaigns |

### Environments and entry/exit

| Environment | Use | Entry | Exit |
|---|---|---|---|
| Non-production (PROTECTED) | Full campaign (§3–§7) | Build complete per [Attachment B](attachment-b-build-sheet.md); baseline built per [Attachment F](attachment-f-baseline.md) | Test summary report signed (G3) |
| Production (per classification) | PVT only (§7) | Authority to operate issued; production built from the tagged baseline | PVT report accepted; wave may go live |

---

## 2. Test phases and gates

| Phase | What is proven | Gate |
|---|---|---|
| Smoke | Components up, registered, reachable | Build acceptance |
| Functional | Sessions, ticketing, RBAC, CPM, PKIPN, baseline matrix | G3 (part) |
| Security | Hardening, breakout, bypass blocks, SIEM use cases, revocation fail-closed | G3 (part) |
| HA / DR | Node loss, site loss, Vault failover, PTA failover, backup restore | G3 (part) + PVT |
| Performance | Per-node ceiling, launch time, log latency, health detection and persistence (NFR2, NFR3, NFR5, DT1, DT2) | G3 (part) |
| Operational | Runbooks, monitoring, patch/drain, break-glass tests | G3 (part) |
| **Test summary report** | All of the above, consolidated | **G3 — evidence for the authority to operate** |
| **PVT** | Two-site and Vault-pair checks in production; configuration-compliance scan | **Condition of the authority to operate (DEC-20); per wave** |

---

## 3. Functional tests

| ID | Test | Expected | Traces to |
|---|---|---|---|
| T-FUN-01 | PKIPN smart-card login to PVWA | UPN resolved to the directory user; access by group only; no CyberArk password | §5, DEC-15 |
| T-FUN-02 | *Connect* RDP session with a valid ticket | One-time RDP via F5 → PSM → target; credential injected, never shown; video recorded | UC1, DEC-01 |
| T-FUN-03 | Database session (SSMS / pgAdmin) | Auto-login; recorded; AppLocker confines the client | UC2 |
| T-FUN-04 | Web / OOB session (vCenter, iLO) | Web connector auto-login, pinned WebDriver; no address bar/dev tools | UC3 |
| T-FUN-05 | SSH session via PSMP with ticket prompt | PVWA validates; short-lived key; keystroke/command recorded | UC4, DEC-02 |
| T-FUN-06 | CND session through CND pool | CND Safes/roles only; no non-CND access | UC5, DEC-19 |
| T-FUN-07 | Live monitor and terminate a session | Authorised operator connects to the running node (F27); can terminate | UC6 |
| T-FUN-08 | Break-glass check-out | Exclusive access, dual control, ticket; rotate on check-in | UC7, DEC-10 |
| T-FUN-09 | CPM verify/change/reconcile per platform | Succeeds on schedule; one-time passwords for break-glass | UC9 |
| T-FUN-10 | Baseline matrix (every platform × component × CPM action × role) | Every row of the [Attachment F](attachment-f-baseline.md) matrix passes | KD12 / baseline acceptance |
| T-FUN-11 | Clean-rebuild import of the tagged baseline | Imports into a clean non-production rebuild with no manual change | Promotion test |
| D-T01…D-T10 | ServiceNow validation scenarios | Per [Attachment D](attachment-d-servicenow-integration.md) §6 | DEC-02/08, §8.4 |

---

## 4. Security tests

| ID | Test | Expected | Traces to |
|---|---|---|---|
| T-SEC-PKIPN-01 | Software-held certificate presented | Refused (PVWA trusts only smart-card issuing CAs) | DEC-15, ISM-1682 |
| T-SEC-PKIPN-02 | EC or SHA-1/MD5 certificate | Refused (`ValidatePKICertificate = Yes`) [CA ✓] | §5 |
| T-SEC-PKIPN-03 | Revoked certificate (fail-closed) | Login refused; alert | C9, R8 |
| T-SEC-PKIPN-04 | IIS client-cert binding under TLS 1.3 | Client cert reaches IIS post-handshake; login works | §4.1, Attachment B M1 |
| T-SEC-REVOUT | OCSP and CRL both unreachable | Login on that node fails; monitored; internal emergency users work | C9, E10 |
| T-SEC-BREAKOUT | Connector breakout attempts (file dialogs, help, shortcuts, run) | AppLocker/hardening block all; no new process, no server browse | [Attachment H](attachment-h-application-integration.md) scenarios |
| T-SEC-NOEXPOSE | Credential exposure attempts | Password never shown, typed visibly, copied or pasted | Attachment H |
| T-SEC-BYPASS-01 | Direct RDP to a PSM node (no PVWA) | Blocked (DEC-01) | R5 |
| T-SEC-BYPASS-02 | Direct admin logon to an enforced target | Firewall block (A26/A93); DSOC alert | R5, E04 |
| T-SEC-BYPASS-03 | Node reachable only via F5 | Direct-to-node session refused (A91) | §8.2 |
| T-SEC-STANDING | Personal account privileged logon after DEC-18 | Detected and alerted | E05 |
| T-SEC-SIEM-\* | Each SIEM use case E01–E20 | Trigger generated; alert fires with correct severity/routing | [Attachment E](attachment-e-siem-use-cases.md) |
| T-SEC-DEFECT | Known-defect remediation | Sub-CA removed from Trusted Root; revocation re-enabled; `ClientAuthTrustMode=2` removed | §4.4.1 |

---

## 5. HA and DR tests

| ID | Test | Expected | RTO/RPO | When |
|---|---|---|---|---|
| HA-04 | Session-pool node loss | Other nodes take new sessions < 1 min; failed node's sessions end; local recordings upload on return | New < 1 min | Non-prod, PVT |
| HA-03 | Site loss (one site removed) | F5 DNS answers with the surviving site; half capacity; priorities per runbook | New < 5 min | **PVT** (needs two sites) + annual |
| DR-02 | Vault failover to DR Vault | Components reconnect to the DR Vault | RTO 1 h, RPO 15 min | **Non-prod before ATO**, PVT, annual |
| DR-03 | Backup restore to an isolated recovery host | Vault restored; elapsed time recorded | RTO 24 h | **PVT** then quarterly |
| DR-PTA | PTA manual failover (promote secondary) | PTA reconnects to the active Vault; audit-syslog re-pointed; Splunk continues meanwhile | RTO 4 h | Non-prod, PVT |
| DR-CPM | Standby CPM activation | Rotations resume; sessions unaffected | RTO 4 h | Non-prod |
| BG-AD | "AD down" break-glass test | Internal emergency users authenticate; Tier 0 envelopes recover AD; IP-based runbooks work | — | Six-monthly |
| BG-CA | "CyberArk down" break-glass test | Tier 1 escrow sustains critical services; Tier 0 envelopes rebuild the Vault | — | Six-monthly |

---

## 6. Performance tests

| ID | Test | Target | Traces to |
|---|---|---|---|
| T-PERF-01 | PSM node at 42 and 60 concurrent sessions (production-spec) | Stable at 42 (design limit); behaviour characterised at 60 (ceiling) | NFR2, [Attachment C](attachment-c-capacity-model.md) |
| T-PERF-02 | Peak served with one node out of service | No session loss at ≤ 42/node | NFR2 |
| T-PERF-03 | Session launch time after *Connect* | ≤ 15 s | NFR3 |
| T-PERF-04 | Security event to Splunk latency | ≤ 5 min | NFR5 |
| T-PERF-05 | Health detection and drain | TCP monitor 10 s; failed node disabled via iControl REST | DT1 (supports NFR1), R4 |
| T-PERF-06 | Session persistence and idle timeout | Source-address persistence; TCP idle ≥ 3,900 s | DT2 (supports NFR1) |
| T-PERF-07 | PSMP node concurrency | Characterise toward the 60-session planning figure | §2.13 *(to be validated)* |
| T-PERF-08 | CPM change/verify throughput | Fits within the agreed change windows at the G1 account volume | [Attachment F](attachment-f-baseline.md) |

---

## 7. Flow, operational and PVT tests

| ID | Test | Expected | When |
|---|---|---|---|
| T-FW-01…T-FW-30 | Each firewall rule (positive) | Permitted flow works | Non-prod (NP mirror) + pre-cutover per classification |
| T-FW-NP-DENY | Non-production ↔ production PAM zones | **Denied** (negative) | Before any production rule carries traffic |
| T-OPS-01 | Node drain-patch-rejoin | Other nodes unaffected; version consistency held | Non-prod |
| T-OPS-02 | Pool-level CyberArk upgrade (drained window or parallel pool) | One version per pool maintained (C6) | Non-prod |
| T-OPS-03 | Runbook walk-throughs (failover, break-glass, emergency path, node rebuild) | Each runbook executes as written; gaps fixed | Non-prod (validates handover drafts) |
| T-OPS-04 | Recording retrieval by the Auditor role | Retrieval works and is itself audited; others cannot retrieve | Non-prod |
| **PVT-01** | Configuration-compliance scan: production vs the tagged baseline | No drift; deviations go through change control (R12) | **PVT, per wave** |
| **PVT-02** | Two-site and Vault-pair checks (HA-03, DR-02 in production, DR-03) | Pass in production topology | **PVT** |
| **PVT-03** | End-to-end session in production with a real ticket | Full happy path works before the wave goes live | **PVT, per wave** |

---

## 8. Traceability (summary)

| Requirement class | Covered by |
|---|---|
| NFR2, NFR3, NFR5, DT1, DT2 | T-PERF-01…06 (NFR1, NFR4, NFR6 and NFR7 are traced in the detailed design, §2.12.2) |
| DEC-01/02/08/10/15/18/19/20 | T-FUN-02/05, D-T*, T-FUN-08, T-SEC-PKIPN-*, T-SEC-STANDING, T-FUN-06, PVT-01 |
| HA/DR models (§6.2) | HA-03/04, DR-02/03, DR-PTA, DR-CPM, BG-AD, BG-CA |
| Firewall flows F1–F30, NP | T-FW-01…30, T-FW-NP-DENY |
| SIEM use cases E01–E20 | T-SEC-SIEM-* |
| Baseline (Attachment F) / connectors (Attachment H) | T-FUN-10/11, T-SEC-BREAKOUT, T-SEC-NOEXPOSE |
| Known defects (§4.4.1) | T-SEC-DEFECT |

A full traceability matrix (one row per requirement to its test case and evidence) is maintained by the
test lead and is an appendix to the test summary report.

---

## 9. Test summary report (G3 artifact)

The test summary report consolidates all non-production evidence and is the artifact the accreditation
authority relies on for the authority to operate. It contains: the traceability matrix with pass/fail and
evidence links; the defect and concession registers with owners; the measured RTO/RPO against targets; the
performance curves; the SIEM use-case evidence; and the tagged baseline reference. Any open high or
critical defect blocks G3 unless the accreditation authority accepts it as a documented, owned risk.

---

*End of Attachment G. The non-production campaign and its test summary report are the evidence for the
authority to operate; the PVT proves the production topology and reconciles it against the accredited
baseline, as a condition of that authority (DEC-20).*
