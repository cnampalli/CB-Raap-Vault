# Attachment B — Build sheet (as-built record)

| | |
|---|---|
| **Parent document** | [Detailed Design — CyberArk PSM](detailed-design.md) (RD3; records the build of [§3 Components](detailed-design.md#3-components)) |
| **Status** | DRAFT v0.1, issued with Detailed Design v0.2 |
| **Owner** | CyberArk architect |
| **Completed by** | The build engineer for each VM, as it is built; counter-signed by the CyberArk lead |
| **Platform** | CyberArk PAM Self-Hosted 14.6 |

**Conventions.** This attachment is the **template and standard** for the as-built record of every VM in
the solution. One completed build sheet exists per VM; the planning specification in
[§3.3](detailed-design.md#33-minimum-specifications) is the starting point, and the as-built record
captures what was actually built, including any approved deviation. **[CA]** marks a CyberArk fact
confirmed at baseline; *(record at build)* marks a value filled in as each VM is built. Nothing is
configured by hand in production ([Attachment F](attachment-f-baseline.md), step 5): any setting that
cannot be scripted appears in the **Manual step register** (§4) with its own PVT check.

> **Where the sheets live.** Completed build sheets are held in version control alongside the Ansible
> inventory, one file per VM, named `<classification>-<role>-<site>-<nn>` (for example
> `P-PSM-CONS-S1-01`). The register in §5 lists every VM and links to its sheet.

---

## 1. Per-VM build sheet (template)

Copy this block for each VM.

### Identity

| Field | Value |
|---|---|
| Hostname | *(record at build)* |
| Classification | OFFICIAL / PROTECTED / SECRET / non-production |
| Role | Consumer PSM / Consumer PSMP / CND PSM / CND PSMP / PTA (active/DR) / Vault admin VM |
| Site | Primary / Secondary |
| Pool / wide IP | *(record at build)* |
| CMDB CI ID | *(record at build)* |
| Support group | *(record at build)* |
| Build date / engineer | *(record at build)* |
| Ansible run ID / role version | *(record at build)* |

### Platform and sizing (from [§3.3](detailed-design.md#33-minimum-specifications); record actuals)

| Field | Planned | As built |
|---|---|---|
| OS and build | per role (below) | *(record at build)* |
| vCPU | per role | *(record)* |
| RAM (GB) | per role | *(record)* |
| OS disk (GB) | per role | *(record)* |
| Data disk (GB), tier | per role | *(record)* |
| Host (anti-affinity partner) | no two nodes of a pool share a host | *(record)* |
| Storage type | local block only (DEC-13); NTFS or XFS/ext4 | *(record)* |

### Network

| Field | Value |
|---|---|
| IP address(es) / VLAN / zone | *(record at build)* |
| DNS A record(s) | *(record)* |
| Behind F5 VIP / wide IP | *(record)* |
| Firewall rules applied (Attachment A) | list rule IDs; all `Test` cases passed? Y/N |
| Default route / no route to user zones | confirmed (A91) |

### Identity and hardening

| Field | Value / check |
|---|---|
| Domain join / OU | Tier 0 OU and GPOs (DEC-19); PSMP uses AD Bridge |
| SOE baseline version | *(record)* |
| CyberArk hardening applied (PSM/PSMP) | Y/N, deviations listed in §4 [CA] |
| AppLocker (PSM) / `sshd` restriction (PSMP) | Y/N |
| EDR in block mode | Y/N; exclusions from the proven set (R10) |
| Logon rights (PSM: PSMConnect/PSMAdminConnect/admins only) | confirmed |
| Certificates installed (node + wide-IP SAN; PTA; syslog-TLS) | thumbprints recorded |
| Revocation check (PVWA nodes only) | OCSP+CRL fallback working (C9) |

### CyberArk component

| Field | Value |
|---|---|
| Component + build number | PSM 14.6.0.28 / PSMP 14.6.0.13 / PTA 14.6.0.18 [CA] |
| Vault / DR Vault addresses configured | both, for reconnect (DR-02) |
| Pool host key (PSMP) | shared across pool (C6) |
| Connection components / client tools installed | per [Attachment F](attachment-f-baseline.md); versions pinned and recorded |
| Registered in PVWA / Vault | Y/N; component user created by installer [CA] |

### Backup and monitoring

| Field | Value |
|---|---|
| Configuration backup configured (30-day retention) | Y/N; restore tested for this role? Y/N |
| Monitoring agent / health check registered | Y/N; F5 TCP monitor (session nodes) |
| Log forwarding to Cribl confirmed | Y/N (F16) |

### Sign-off

| Role | Name | Date |
|---|---|---|
| Build engineer | | |
| CyberArk lead (counter-sign) | | |
| Security (hardening deviations only) | | |

---

## 2. Per-role planned specification (reference)

From [§3.3](detailed-design.md#33-minimum-specifications); the per-VM sheet records the actuals against these.

| Role | OS | vCPU | RAM | OS disk | Data disk |
|---|---|---|---|---|---|
| Consumer / CND PSM | Windows Server 2022 | 16 | 32 | 100 | 150 (local SSD, temp recordings) |
| Consumer / CND PSMP | RHEL 8 (8.8+) | 8 | 16 | 40 | 60 |
| PTA | RHEL 8 minimal | 8 | 32 | 100 | 400 *(to be validated vs CyberArk PTA spec)* |
| Vault administration VM | Windows Server 2022 | 4 | 16 | 100 | — |
| Non-production PSM | Windows Server 2022 | 16 | 32 | 100 | 150 (production spec) |
| Non-production PSMP | RHEL 8 | 4 | 8 | 40 | 40 |
| Non-production PTA | RHEL 8 minimal | 4 | 16 | 100 | 200 |
| Non-production Vault admin VM | Windows Server 2022 | 4 | 16 | 100 | — |

---

## 3. VM build register

One row per VM; the firm total is **48 production + up to 5 contingency + 6 non-production** VMs
([§3.3](detailed-design.md#33-minimum-specifications)). Expand per classification.

| VM name | Classification | Role | Site | Build sheet | CMDB CI | Status |
|---|---|---|---|---|---|---|
| e.g. `P-PSM-CONS-S1-01` | PROTECTED | Consumer PSM | Primary | link | *(id)* | Planned / Built / Tested / Live |
| … | | | | | | |

---

## 4. Manual step register

Any setting that cannot be exported or scripted ([Attachment F](attachment-f-baseline.md) step 4/5) is
recorded here with the VM(s) it applies to and its PVT check. The target is zero; each entry is a risk to
repeatable rebuild (R12).

| # | Manual step | VM(s) / role | Why not scripted | PVT check (Attachment G) | Owner |
|---|---|---|---|---|---|
| M1 | *(example)* IIS client-certificate binding re-confirmed after TLS 1.3 negotiation change | PVWA (existing) | Vendor manual step [CA] | T-SEC-PKIPN-04 | CyberArk lead |
| … | | | | | |

---

## 5. Deviation register

Every deviation from the planned specification or hardening baseline, with its approval.

| # | VM / role | Deviation | Reason | Approved by | Concession ID (if any) | Review date |
|---|---|---|---|---|---|---|
| | | | | | | |

---

*End of Attachment B. The completed build sheets are the as-built record (RD3); they match the Detailed
Design or record an approved deviation, and the PVT configuration-compliance scan (R12) reconciles
production against them and the tagged baseline.*
