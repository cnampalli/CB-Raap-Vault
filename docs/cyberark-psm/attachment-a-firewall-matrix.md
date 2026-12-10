# Attachment A — Firewall and flow matrix

| | |
|---|---|
| **Parent document** | [Detailed Design — CyberArk PSM](detailed-design.md) (RD2; realises [§8.2 Data flows](detailed-design.md#82-data-flows)) |
| **Status** | DRAFT v0.1, issued with Detailed Design v0.2 |
| **Owner** | Network manager (with the CyberArk architect) |
| **Approved by** | Network architect and Security lead (zone-to-VLAN mapping and rule set, before each wave's gate) |
| **Scope** | OFFICIAL, PROTECTED and SECRET production; the PROTECTED non-production environment |

**Conventions.** This attachment is the authoritative, implementable firewall specification. Each design
flow F1–F30 and NP1–NP15 in [§8.2](detailed-design.md#82-data-flows) becomes one or more **rule IDs** here,
one row per source/destination/port group, per classification. **[CA ✓]** marks a CyberArk fact verified
against 14.6; **[CA]** a documentation statement confirmed at baseline; *(fill at build)* marks a value
Network supplies from the real VLAN/subnet plan (Q-NET). Addresses are **objects**, never literals in this
document, so the same matrix instantiates in each classification. The default rule between every zone is
**deny**; only the rules below are permitted.

> **How to use this matrix.** Network creates one firewall change record per classification per wave, each
> record containing the rules whose **Batch** column matches that wave. The **Flow** column ties every rule
> back to the design; the **Test** column ties it to a flow-test case in [Attachment G](attachment-g-test-strategy.md).
> A rule has no business value until its flow test passes.

---

## 1. Zone address objects

Network populates the object table from the real subnet plan before the first build (Q-NET). Every rule
references these objects, not literals, so the matrix is classification-independent.

| Object | Zone | Contents | Source of value |
|---|---|---|---|
| `OBJ-Z1-WKSTN` | Z1 | Dedicated consumer administration and auditor workstation subnets | *(fill at build)* |
| `OBJ-Z2-CND` | Z2 | Dedicated CND workstation subnets | *(fill at build)* |
| `OBJ-Z3-PVWA` | Z3 | PVWA node addresses (4 per classification) | Existing |
| `OBJ-Z3-VS-CONS` | Z3 | F5 LTM consumer virtual servers (RDP, SSH) | *(fill at build)* |
| `OBJ-Z3-VS-CND` | Z3 | F5 LTM CND virtual servers (RDP, SSH) | *(fill at build)* |
| `OBJ-Z3-F5-MGMT` | Z3 | F5 management / iControl REST interface (PAM partition) | *(fill at build)* |
| `OBJ-Z4A-PSM` | Z4a | Consumer PSM nodes (4 + contingency) | *(fill at build)* |
| `OBJ-Z4A-PSMP` | Z4a | Consumer PSMP nodes (4) | *(fill at build)* |
| `OBJ-Z4B-PSM` | Z4b | CND PSM nodes (2) | *(fill at build)* |
| `OBJ-Z4B-PSMP` | Z4b | CND PSMP nodes (2) | *(fill at build)* |
| `OBJ-Z5-VAULT` | Z5 | Vault (primary site) | Existing |
| `OBJ-Z5-VAULTDR` | Z5 | DR Vault (secondary site) | Existing |
| `OBJ-Z6-CPM` | Z6 | CPM (active + standby) | Existing |
| `OBJ-Z6-PTA` | Z6 | PTA (active + passive DR) | *(fill at build)* |
| `OBJ-Z7-WIN` / `-NIX` / `-NET` / `-DB` / `-WEB` / `-OOB` | Z7 | Target estate by type, scoped per wave | Per wave inventory |
| `OBJ-Z8-AD` | Z8 | Active Directory domain controllers | Existing |
| `OBJ-Z8-SNOW` | Z8 | ServiceNow instance (per classification) | Existing |
| `OBJ-Z8-PROXY` | Z8 | Forward proxy for CRL/OCSP (internal CDP in SECRET) | Existing |
| `OBJ-Z8-SIEM` | Z8 | Cribl ingest endpoints | Existing |
| `OBJ-Z8-DNS` | Z8 | Enterprise DNS resolvers | Existing |
| `OBJ-Z8-F5DNS` | Z8 | F5 DNS (GTM) listeners at each site | *(fill at build)* |
| `OBJ-Z8-MON` | Z8 | Monitoring collectors | Existing |
| `OBJ-Z8-OPS` | Z8 | NTP, EDR, patching, backup targets | Existing |
| `OBJ-Z8-ANSIBLE` | Z8 | Ansible control node (offline staging in SECRET) | *(fill at build)* |
| `OBJ-Z9-ADMVM` | Z9 | Vault administration VMs (2) | *(fill at build)* |

**Sites.** Each `OBJ-Z4*`, `OBJ-Z6-*`, `OBJ-Z3-*` object has a primary-site and secondary-site member;
"both sites" in a rule means either site to either site. `OBJ-Z5-VAULT` is primary-site; `OBJ-Z5-VAULTDR`
secondary-site.

---

## 2. Service (port) objects

| Service object | Protocol/port | Used by |
|---|---|---|
| `SVC-HTTPS` | TCP 443 | PVWA portal, ticket validation, PTA→PVWA, F5 mgmt, admin VM→PVWA |
| `SVC-RDP` | TCP 3389 | Sessions to PSM; live monitoring |
| `SVC-SSH` | TCP 22 | Sessions to PSMP; PSMP→targets; PTA file sync |
| `SVC-SSH-ADMIN` | TCP 2222 | PSMP node administration (PSM, Ansible only) |
| `SVC-VAULT` | TCP 1858 | CyberArk Vault protocol [CA ✓] |
| `SVC-PARAGENT` | TCP 9022 | PARAgent remote administration *(to be validated)* |
| `SVC-SYSLOG` | UDP/TCP 514 (CyberArk product default) [CA ✓] | Sources → Cribl; Vault audit → PTA only by approved exception (R17) |
| `SVC-SYSLOG-TLS` | TCP 6514 (syslog over TLS) | Vault audit → PTA (design default); DC events → PTA (preferred, Q-PTADC) |
| `SVC-SIEM` | TCP 6514 or 9997 | Component logging to Cribl |
| `SVC-PTA-REPL` | TCP 27017 | Primary PTA → Secondary/DR PTA replication [CA ✓] |
| `SVC-DNS` | UDP/TCP 53 | Name resolution; wide-IP resolution |
| `SVC-IQUERY` | TCP 4353 | F5 DNS ↔ F5 LTM site health |
| `SVC-WINRM` | TCP 5986 | Ansible to Windows nodes |
| `SVC-AD` | TCP/UDP 53, 88, 389, 636, 464, 445 | AD: DNS, Kerberos, LDAP, LDAPS, kpasswd, SMB/GPO |
| `SVC-OCSP` | TCP 80 (via proxy) | PKIPN revocation checks |
| `SVC-DB-MSSQL` / `-PG` | TCP 1433 / 5432 | CPM and PSM to database targets |
| `SVC-NTP` | UDP 123 | Time |
| `SVC-MON` | Per monitoring platform (RD2 object) | Health polling |

---

## 3. Rule matrix (production)

Direction is source→destination; every rule is **stateful** (reply traffic implicit) and **logged** to
Splunk unless noted. "Both sites" means either site to either site. Rules are grouped by the gate at which
they are implemented: **Pre-cutover** (built and tested before go-live, carrying no production traffic
until the authority to operate), **Per wave** (target-estate flows added as each wave onboards), and
**At enforcement** (bypass blocks and jump-host retirement).

| Rule | Flow | Source → Destination | Service | Batch | Notes | Test |
|---|---|---|---|---|---|---|
| A01 | F1 | `OBJ-Z1-WKSTN`, `OBJ-Z2-CND` → `OBJ-Z3-PVWA` | `SVC-HTTPS` | Pre-cutover | PVWA portal and *Connect*; mutual-TLS PKIPN terminates on IIS (F5 not in path for F1) | T-FW-01 |
| A02 | F2 | `OBJ-Z1-WKSTN` → `OBJ-Z3-VS-CONS` | `SVC-RDP`, `SVC-SSH` | Pre-cutover | User sessions to consumer pools, via F5 VIP | T-FW-02 |
| A03 | F3 | `OBJ-Z2-CND` → `OBJ-Z3-VS-CND` | `SVC-RDP`, `SVC-SSH` | Pre-cutover | User sessions to CND pools | T-FW-03 |
| A04 | F4 | `OBJ-Z1-WKSTN`, `OBJ-Z2-CND` → `OBJ-Z8-DNS`; resolver → `OBJ-Z8-F5DNS` | `SVC-DNS` | Pre-cutover | Resolve wide IPs; delegation to F5 DNS | T-FW-04 |
| A05 | F5 | `OBJ-Z3-VS-CONS`, `OBJ-Z3-VS-CND` → `OBJ-Z4A-*`, `OBJ-Z4B-*` (same site) | `SVC-RDP`, `SVC-SSH` | Pre-cutover | F5 pass-through with SNAT; node sees F5 self-IP as source | T-FW-05 |
| A06 | F6 | `OBJ-Z4A-PSMP`, `OBJ-Z4B-PSMP` → `OBJ-Z3-PVWA` (both sites) | `SVC-HTTPS` | Pre-cutover | PSMP ticket validation; PSMP→PVWA over HTTPS [CA ✓] | T-FW-06 |
| A07 | F7 | `OBJ-Z3-PVWA` → `OBJ-Z8-SNOW` | `SVC-HTTPS` | Pre-cutover | Ticket validation | T-FW-07 |
| A08 | F8 | `OBJ-Z3-PVWA` → `OBJ-Z8-PROXY` → CRL/OCSP (internal CDP in SECRET) | proxy port, then `SVC-OCSP` | Pre-cutover | PKIPN revocation, fail-closed (C9) | T-FW-08 |
| A09 | F9 | `OBJ-Z3-*`, `OBJ-Z4A-*`, `OBJ-Z4B-*`, `OBJ-Z6-*`, `OBJ-Z9-ADMVM` → `OBJ-Z5-VAULT`, `OBJ-Z5-VAULTDR` (cross-site) | `SVC-VAULT` | Pre-cutover | Vault protocol 1858 [CA ✓]; every component reaches both Vault addresses (DR-02) | T-FW-09 |
| A10 | F10 | `OBJ-Z9-ADMVM` → `OBJ-Z5-VAULT`, `OBJ-Z5-VAULTDR` (cross-site) | `SVC-PARAGENT` | Pre-cutover | PARAgent administration *(to be validated: 9022)* | T-FW-10 |
| A11 | F11 | `OBJ-Z5-VAULT` → `OBJ-Z5-VAULTDR` (cross-site) | `SVC-VAULT` | Existing | Vault→DR replication (existing rule reconfirmed) | T-FW-11 |
| A12 | F12 | `OBJ-Z5-VAULT` → `OBJ-Z6-PTA` | `SVC-SYSLOG-TLS`; `SVC-SYSLOG` only by approved exception (R17) | Pre-cutover | Vault audit to PTA; TLS 6514 is the design default (Q-PTASYS); PTA enforces TLS 1.2 from 12.6 [CA] | T-FW-12 |
| A13 | F13 | `OBJ-Z8-SIEM` (Cribl, forwarding DC security events) → `OBJ-Z6-PTA` | `SVC-SYSLOG-TLS` *(to be validated)* | Pre-cutover | DC events for analytics; final source and port fixed under Q-PTADC (impact-assessment Q37, Security lead, G1) | T-FW-13 |
| A14 | F14 | `OBJ-Z6-PTA` → `OBJ-Z3-PVWA` | `SVC-HTTPS` *(to be validated)* | Pre-cutover | PTA alerts shown in PVWA | T-FW-14 |
| A15 | F15 | `OBJ-Z4A-*`, `OBJ-Z4B-*`, `OBJ-Z6-*`, `OBJ-Z9-ADMVM` → `OBJ-Z8-AD` | `SVC-AD` | Pre-cutover | Name resolution, Kerberos, GPO, LDAPS, AD Bridge, password change | T-FW-15 |
| A16 | F16 | `OBJ-Z3-*`, `OBJ-Z4A-*`, `OBJ-Z4B-*`, `OBJ-Z5-*`, `OBJ-Z6-*`, `OBJ-Z9-ADMVM` → `OBJ-Z8-SIEM` | `SVC-SIEM` | Pre-cutover | Logging to Cribl | T-FW-16 |
| A17 | F17 | `OBJ-Z8-MON` → `OBJ-Z3-*`, `OBJ-Z4A-*`, `OBJ-Z4B-*`, `OBJ-Z6-*`, `OBJ-Z9-ADMVM` | `SVC-MON` | Pre-cutover | Health polling | T-FW-17 |
| A18 | F18 | `OBJ-Z8-MON` → `OBJ-Z3-F5-MGMT` | `SVC-HTTPS` (iControl REST) | Pre-cutover | Node drain on failed health check; F5 Operator role limited to PAM partition (R4) | T-FW-18 |
| A19 | F19 | `OBJ-Z8-F5DNS` ↔ `OBJ-Z3-VS-*` (F5 LTM, both sites) | `SVC-IQUERY` | Pre-cutover | Site health for global load balancing | T-FW-19 |
| A20 | F20 | `OBJ-Z8-ANSIBLE` → `OBJ-Z4A-*`, `OBJ-Z4B-*`, `OBJ-Z6-*`, `OBJ-Z9-ADMVM` | `SVC-WINRM`, `SVC-SSH`, `SVC-SSH-ADMIN` | Pre-cutover | Build and configuration; offline staging in SECRET | T-FW-20 |
| A21 | F21 | `OBJ-Z4A-*`, `OBJ-Z4B-*`, `OBJ-Z6-*`, `OBJ-Z9-ADMVM` → `OBJ-Z8-OPS` | `SVC-NTP`, EDR, patching, backup ports | Pre-cutover | Operations; Z5 (Vault) reaches only NTP and backup | T-FW-21 |
| A22 | F22 | `OBJ-Z4A-PSM` (CyberArk admins via PSM) → `OBJ-Z4A-*`, `OBJ-Z4B-*`, `OBJ-Z6-*`, `OBJ-Z9-ADMVM` | `SVC-RDP`, `SVC-SSH-ADMIN`, `SVC-SSH` | Pre-cutover | Server administration through PSM only; the sole Z4a→Z4b flow | T-FW-22 |
| A23 | F23 | `OBJ-Z4A-PSM`, `OBJ-Z4B-PSM` → `OBJ-Z7-*` | `SVC-RDP`, `SVC-DB-MSSQL`, `SVC-DB-PG`, `SVC-HTTPS`, others per inventory | Per wave | PSM sessions to targets | T-FW-23 |
| A24 | F24 | `OBJ-Z4A-PSMP`, `OBJ-Z4B-PSMP` → `OBJ-Z7-*` | `SVC-SSH` | Per wave | PSMP SSH sessions to targets | T-FW-24 |
| A25 | F25 | `OBJ-Z6-CPM` → `OBJ-Z7-*`, `OBJ-Z8-AD` | `SVC-AD`, `SVC-SSH`, `SVC-DB-MSSQL`, `SVC-DB-PG`, 445/RPC | Per wave | Verify, change, reconcile | T-FW-25 |
| A26 | F26 | `OBJ-Z1-WKSTN`, jump hosts → `OBJ-Z7-*` | Administrative ports | At enforcement | **DENY** then jump hosts retired; attempts alert DSOC | T-FW-26 |
| A27 | F27 | `OBJ-Z1-WKSTN` (named monitoring group) → `OBJ-Z4A-PSM`; `OBJ-Z2-CND` (CND monitoring group) → `OBJ-Z4B-PSM` | `SVC-RDP` | Pre-cutover | Live monitoring to the node running the session [CA] | T-FW-27 |
| A28 | F28 | `OBJ-Z9-ADMVM` → `OBJ-Z3-PVWA` | `SVC-HTTPS` | Pre-cutover | PVWA administration from admin VMs | T-FW-28 |
| A29 | F29 | `OBJ-Z3-VS-*` (primary site) → `OBJ-Z4A-*`, `OBJ-Z4B-*` (secondary site) | `SVC-RDP`, `SVC-SSH` | Fallback only | **Enabled only if F5 DNS is unavailable** (Q-GTM, R16); primary VIPs balance secondary nodes | T-FW-29 |
| A30 | F30 | `OBJ-Z6-PTA` (Primary) → `OBJ-Z6-PTA` (Secondary/DR, cross-site) | `SVC-PTA-REPL`, `SVC-SSH` | Pre-cutover | PTA replication 27017 [CA ✓] and file sync on SSH 22; manual promote on failover (C10) | T-FW-30 |

**Deny-and-log sentinels (explicit).** In addition to the default deny, these explicit deny rules are
logged so bypass attempts are visible:

| Rule | Source → Destination | Reason |
|---|---|---|
| A90 | `OBJ-Z1-WKSTN`, `OBJ-Z2-CND` → `OBJ-Z5-VAULT`, `OBJ-Z6-*`, `OBJ-Z9-ADMVM` | No user path to core/management/administration zones |
| A91 | any → `OBJ-Z4A-*`, `OBJ-Z4B-*` **except** via `OBJ-Z3-VS-*` (F5) or F22 | Sessions reach nodes only through the F5; no direct RDP/SSH to a node |
| A92 | between classifications (any ↔ any) | No cross-classification flow (C2) |
| A93 | `OBJ-Z1-WKSTN`, jump hosts → `OBJ-Z7-*` (after enforcement) | Bypass detection feeds the Splunk "direct non-PSM logon" use case ([Attachment E](attachment-e-siem-use-cases.md)) |

---

## 4. Non-production flows (NP1–NP15)

The non-production environment is a single PROTECTED zone holding test data only, with a dedicated F5
partition and route domain and **no route to the production PAM zones** (verified by A92-NP below).

| Rule | Mirrors | Within non-production | Notes |
|---|---|---|---|
| NP01–NP15 | F1–F25 | The same source→destination pattern, re-scoped to the non-production subnets | Uses the non-production ServiceNow instance and the Splunk test index |
| A92-NP | — | **DENY** non-production ↔ any production PAM zone | Proven by a negative flow test (T-FW-NP-DENY) before any production rule carries traffic |

---

## 5. Classification-specific notes

| Classification | Difference |
|---|---|
| OFFICIAL | No contingency PSM; otherwise identical rule set |
| PROTECTED | Contingency PSM objects (+3) included in `OBJ-Z4A-PSM`; hosts the non-production environment |
| SECRET | Revocation uses the internal CDP, not the external proxy (A08); all rule changes and software arrive via the CDS (C2); no external DNS delegation beyond the classification |

---

## 6. Rule lifecycle and evidence

| Step | What happens | Evidence |
|---|---|---|
| 1. Object population | Network fills the address and F5-VIP objects from the VLAN/subnet plan (Q-NET) | Object table signed by Network |
| 2. Change records | One change record per classification per wave, containing that wave's `Batch` rules | CAB change IDs |
| 3. Build | Rules implemented in the firewalls and F5 | Firewall config export |
| 4. Flow test | Each rule's `Test` case passes (positive) and the deny sentinels pass (negative) | [Attachment G](attachment-g-test-strategy.md) flow-test results |
| 5. Enforcement | A26/A93 enabled per wave after onboarding and bypass blocks | Enforcement change record; DSOC confirmation |
| 6. Review | Rule base reviewed each wave and at the PVT for least privilege and drift | PVT report; rule-review record |

---

*End of Attachment A. This matrix is the build specification for every firewall and F5 flow in the
solution; it is maintained by the Network manager in step with the Detailed Design through the delivery
and accreditation gates.*
