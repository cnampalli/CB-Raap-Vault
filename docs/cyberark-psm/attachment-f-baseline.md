# Attachment F — Platform, Safe, role, CPM and connection-component baseline

| | |
|---|---|
| **Parent document** | [Impact Assessment — CyberArk PSM](impact-assessment.md) (KD12, KD32) |
| **Status** | DRAFT v0.1, issued with IA v0.22 |
| **Owner** | CyberArk architect |
| **Approved by** | Architecture forum (model, G2); test lead (tested baseline, G3); Security lead (*proposed* values, G2) |
| **Platform** | CyberArk PAM Self-Hosted 14.6 |

**Conventions.** **[CA]** marks a product fact from the CyberArk documentation, which the CyberArk lead
checks against version 14.6 before G1. *Proposed* marks a value this design recommends; the Security lead
approves it at G2. A product limit, parameter name or menu path that the check finds different is
corrected here, not worked around.

This attachment defines the configuration that is built in the PROTECTED non-production environment
(KD12), proven by the non-production tests (G3), and then promoted unchanged to production in every
classification (KD32). The configuration that passed testing is the only configuration production may
receive.

---

## Baseline lifecycle

| Step | What happens | Evidence |
|---|---|---|
| 1. Design | The Safe, role and platform model in this attachment is endorsed with the LLD | Architecture forum record (G2) |
| 2. Build in non-production | Platforms are duplicated from CyberArk's defaults, Safes and members are created by script, connection components are installed on both non-production PSM nodes and on PSMP | Ansible and REST API run logs |
| 3. Test | Every platform × connection component × CPM action in the test matrix (below) passes | Test evidence (KD15) |
| 4. Freeze and export | Platform packages and connection-component definitions are exported [CA]; Safe, member and account-template definitions are held as code; all are committed to version control with the test reference | Tagged baseline release |
| 5. Promote | After G4, the tagged baseline is imported into each production classification; into SECRET it passes through the CDS | Import logs; CDS record |
| 6. Verify | The PVT compares production with the tagged baseline (configuration compliance scan) | PVT report (KD30), R34 |
| 7. Change | Any change is made in non-production first, re-tested, re-tagged and promoted under change control | Change record; new baseline tag |

Nothing is configured by hand in production. A setting that cannot be exported or scripted is recorded
in the build sheet ([Attachment B](attachment-b-build-sheet.md)) as a manual step with its own check in the PVT.

---

## Naming standards

Names are short, upper case, and carry the classification first, so that objects from different
classifications cannot be confused in reports or in the SIEM. A Safe name is limited to 28 characters
[CA].

| Object | Pattern | Examples |
|---|---|---|
| Safe | `<C>_<TEAM>_<TYPE>_<USE>` where C is O, P or S | `P_PLAT_WIN_ADM`, `P_NET_CISCO_ADM`, `P_DBA_MSSQL_ADM`, `P_PLAT_WIN_BG` (break-glass), `P_CND_SEC_ADM` |
| Platform ID | `<C>-<TARGET>-<ACCOUNT>-<CLASS>` | `P-WIN-LOCAL-STD`, `P-UNIX-ROOT-HIGH`, `P-CISCO-IOS-NET`, `P-WIN-LOCAL-BG` |
| Connection component | CyberArk name where built in; `PSM-<APP>` for added components | `PSM-RDP`, `PSM-SSH`, `PSM-SSMS`, `PSM-VSPHERE-WEB` |
| LDAP group | `CA_<C>_<TEAM>_<ROLE>` | `CA_P_PLAT_USERS`, `CA_P_PLAT_APPROVERS`, `CA_P_AUDITORS` |
| Reconcile and logon accounts | `svc_ca_<c>_rec_<scope>` | `svc_ca_p_rec_srvou1` |

---

## Safe model

A Safe is the unit of access control, CPM assignment and audit. The model keeps the number of Safes small
enough to manage and fine enough that no group sees accounts it does not administer.

| Rule | Design |
|---|---|
| Granularity | One Safe per classification × team × target type × use. A team that administers Windows servers and SQL Server has separate Safes for each. |
| Break-glass | Break-glass accounts sit in their own `_BG` Safes, never alongside daily-use accounts, because those Safes carry different confirmation and access settings. |
| Tier 0 | Tier 0 credentials are offline only (DEC-22). No Vault Safe holds a Tier 0 password; the Tier 0 register is a document held by Security. |
| Tier 1 | Tier 1 accounts sit in `_BG` Safes with escrow procedures (KD13, KD33). |
| CND | CND Safes (`<C>_CND_*`) have no CyberArk administrator as a member. A change to CND Safe membership needs CND dual control and alerts CND and DSOC (FR9, DEC-25). |
| Recordings | Consumer and CND recordings go to separate recording Safes. Only the Auditor role (and, for CND, the CND auditor group) can view them (the location of the recordings Safe setting is confirmed against 14.6 [CA]). |
| Members | Members are LDAP groups only, never named individuals. The only individual members are the Vault's built-in and component users. |
| CPM | Each Safe is assigned to the classification's active CPM at creation. |
| Versions | Each Safe keeps at least 5 previous password versions (*proposed*), so that a failed change can be recovered. |
| Object-level access control | Off. Access is granted at Safe level only, which keeps the model auditable. |
| Confirmation | Daily-use Safes need no confirmation (the ServiceNow ticket is the authorisation). `_BG` Safes require dual control: one approver from `CA_<C>_<TEAM>_APPROVERS` (level 1) for Tier 2, and two approvers for Tier 1 (*proposed*). |

**Expected volume.** About 6–10 teams × 3–6 target types × 2 uses gives roughly 40–120 Safes in each
classification, re-based from the Appendix 5 and Attachment H returns at G1.

---

## Role and permission matrix

Safe permissions use the 14.6 names [CA]. "Y" means the permission is granted to the group in that role;
blank means it is not.

| Safe permission | End user | Break-glass user | Approver | Safe Manager | Auditor | CyberArk Administrator | CND user | CND Safe manager |
|---|---|---|---|---|---|---|---|---|
| Use accounts | Y | Y | | | | | Y | |
| Retrieve accounts | | Y (break-glass Safes only, with dual control) | | | | | | |
| List accounts | Y | Y | Y | Y | Y | Y | Y | Y |
| Add accounts | | | | Y | | Y | | Y |
| Update account content | | | | | | | | |
| Update account properties | | | | Y | | Y | | Y |
| Initiate CPM account management operations | | | | Y | | Y | | Y |
| Specify next account content | | | | | | | | |
| Rename accounts | | | | Y | | Y | | Y |
| Delete accounts | | | | | | Y (with change record) | | |
| Unlock accounts | | | | Y | | Y | | Y |
| Manage Safe | | | | | | Y | | |
| Manage Safe members | | | | | | Y (except CND Safes) | | Y (CND Safes, dual control) |
| Backup Safe | | | | | | | | |
| View audit log | | | | Y | Y | Y | | Y |
| View Safe members | | | | Y | Y | Y | | Y |
| Access without confirmation | Y (daily-use Safes) | | | | | | Y | |
| Authorize requests, level 1 | | | Y | | | | | Y (CND) |
| Authorize requests, level 2 | | | Y (Tier 1 second approver) | | | | | |
| Move accounts and folders | | | | | | Y | | |

**Design notes.**
- Nobody holds *Update account content* or *Specify next account content*. Passwords are set only by
  the CPM. A non-rotatable account under concession is the only exception, and it is approved one by
  one.
- *Retrieve* exists only for break-glass, behind dual control and a ticket (FR6). The use case
  "*Retrieve* outside break-glass" alerts DSOC.
- The Auditor role can view, not change. Recordings are viewed through PVWA, and every view is
  audited.
- CyberArk administrators are not members of CND Safes (DEC-25).

**Vault-level groups and component users.**

| Object | Purpose | Rule |
|---|---|---|
| Vault Admins | Vault and platform administration | Membership: the CyberArk Administrator LDAP group plus the internal emergency users (DEC-23). Logons only from the Vault administration VMs. |
| Auditors | Read-only Vault-wide audit | The Auditor LDAP group |
| PVWA Monitor (or the 14.6 equivalent [CA]) | Live session monitoring and termination | The named monitoring groups only (F27) |
| PSMApp_*, PSMGw_* | PSM component users created by the installer [CA] | Never used interactively; passwords managed by CyberArk |
| PasswordManager | CPM component user [CA] | Never used interactively |
| PTA and PVWA application users | Component users [CA] | Never used interactively |
| PSMConnect, PSMAdminConnect | Domain accounts used by PSM to open sessions (A5) | Rotated by CPM; logon rights limited to the PSM servers |

---

## Platform catalogue

Every platform is duplicated from the CyberArk default for its target type and never edited in place, so
that CyberArk upgrades do not overwrite local settings [CA]. One platform exists per target type ×
account type × policy class; teams share platforms, not Safes.

| Target type | Base platform [CA] | CPM plugin | Logon or reconcile account | Connection components | Pool |
|---|---|---|---|---|---|
| Windows server, local administrator | Windows Server Local Account | Windows (built in) | Domain reconcile account per OU | PSM-RDP | Consumer or CND |
| Windows, domain administrative account | Windows Domain Account | Windows domain (built in) | Domain reconcile account with delegated reset | PSM-RDP | Consumer |
| Linux/Unix, root and admin, password | Unix via SSH | Unix SSH (built in) | Unprivileged logon account, then `su`/`sudo` to root; reconcile with a dedicated reconcile account | PSMP-SSH, PSMP-SCP/SFTP; PSM-SSH as fallback | Consumer or CND |
| Linux/Unix, SSH key | Unix via SSH Keys | Unix SSH keys (built in) | As above | PSMP-SSH | Consumer or CND |
| Cisco IOS/NX-OS | Cisco via SSH | Terminal Plugin Controller (TPC) plugin [CA] | Device local reconcile account | PSMP-SSH | Consumer |
| Juniper, F5, Palo Alto, Fortinet | Vendor platforms where provided; otherwise from the Marketplace [CA] | TPC or vendor plugin | Device local reconcile account | PSMP-SSH; web console through PSM where needed | Consumer |
| SQL Server | MSSQL | ODBC-based plugin (built in) [CA] | `sa` or a reconcile login | PSM-SSMS (Attachment H tier set at intake) | Consumer |
| PostgreSQL | PostgreSQL | ODBC-based plugin [CA] | Superuser or reconcile role | pgAdmin through PSM (thick or web, chosen at G2) | Consumer |
| VMware ESXi and vCenter | VMware ESX/vCenter platforms [CA] | Built-in or Marketplace | Local or SSO reconcile account | Web console through PSM (WebDriver) | Consumer |
| iLO, iDRAC | Out-of-band platforms where provided, otherwise Marketplace or TPC [CA] | As provided | Local reconcile account | Web console through PSM | Consumer |
| Web consoles (other) | Generic web application platform [CA] | Web application CPM plugin where rotation is possible, otherwise concession | Per application | Web connector (WebDriver auto-login) | Consumer or CND |
| CND security tools | Per tool | Per tool | CND-owned reconcile accounts | Per tool | CND |
| Break-glass variants | Duplicate of each platform above with the break-glass class | As the parent | As the parent | As the parent, plus *Retrieve* under dual control | As the parent |

The platform catalogue is final when the Appendix 5 and Attachment H returns are in (G1). Each new target
type found later is added in non-production first.

---

## Policy classes and baseline values

The values below are *proposed*. Parameter names follow the platform's policy settings [CA].

| Setting | Standard | High risk | Break-glass | Network device | Non-rotatable (concession) |
|---|---|---|---|---|---|
| Periodic change | Every 30 days | Every 14 days | On every check-in, and every 30 days | Every 30 days | Off |
| Change after use (one-time password) | No (session-only use never exposes the password) | Yes | Yes | No | No |
| Exclusive access (check-out and check-in) | No | Yes | Yes | No | No |
| Dual control | No | No | Yes (Tier 2: one approver; Tier 1: two) | No | Yes |
| Ticket required | Yes (ServiceNow) | Yes | Yes, or the emergency path | Yes | Yes |
| Verification | Every 7 days | Every 7 days | Every 7 days | Every 7 days | Every 7 days (verify only) |
| Reconcile when unsynchronised | Yes | Yes | Yes | Yes | No |
| Change window | Business-agreed window per platform; none for break-glass | As Standard | Any time | Network change window | — |
| Minimum validity period | 60 minutes | 60 minutes | 0 (rotate on check-in) | 60 minutes | — |
| Password length | 24 | 32 | 32 | Device maximum, at least 16 | Owner's policy |
| Complexity | Upper, lower, digit, special; forbidden characters per target | As Standard | As Standard | Characters the device accepts | — |
| Session recording | Video (PSM); keystrokes and commands (PSMP) | As Standard | As Standard | As Standard | As Standard |
| Concurrent sessions per account | Unlimited for shared local accounts | 1 | 1 | Unlimited | 1 |
| Failure notification | CPM failure use case (DSOC) and Safe Manager e-mail | As Standard | Immediate DSOC alert | As Standard | — |

---

## CPM design

| Item | Design |
|---|---|
| Topology | One active CPM per classification at the primary site, with a standby at the secondary (existing). Every Safe is assigned to the active CPM. |
| Load | Threads and the interval between runs are set from the account volume returned at G1. The non-production test measures change and verify throughput, so that the production schedule fits within the change windows. |
| Logon and reconcile accounts | Windows: one domain reconcile account per OU, with delegated reset only on that OU. Linux/Unix: an unprivileged logon account plus `sudo` for the change; a separate reconcile account. Network devices: a local reconcile account per device class. Databases: a reconcile login with only the rights needed to change passwords. Every reconcile account is itself in a Safe, rotated, and monitored. |
| Dependencies | Usages are created for Windows services, scheduled tasks and IIS application pools found by WP29; configuration-file usages only where the file format is supported [CA]. Accounts with unknown dependencies are not rotated until the owner signs the checklist (R19). |
| Failures | A failed change, verify or reconcile raises the "CPM failure" use case. The Safe Manager fixes it within 2 business days (*proposed*). Repeated failures are reviewed at the monthly service review. |
| Exclusions | An account that cannot be rotated is placed on the non-rotatable class under a concession, with an expiry no later than 12 months away. |
| Plugins | Built-in plugins first; Marketplace plugins next; custom plugins last, under the standards in [Attachment H](attachment-h-application-integration.md). |

---

## Connection-component baseline

| Component | Use | Configuration baseline |
|---|---|---|
| PSM-RDP | Windows servers | NLA and TLS to the target; RDP file from PVWA *Connect* (DEC-01); drive, printer, USB and clipboard redirection off (session policy, DEC-14). |
| PSM-SSH | SSH fallback through PSM (Appendix 6, P2) | Used only where PSMP cannot be. |
| PSMP-SSH, PSMP-SCP, PSMP-SFTP | Linux/Unix and network devices from the user's own SSH client | Ticket prompt; MFA caching; shared host key across the pool; keystroke and command audit. File transfer only on platforms that allow it. |
| PSM-SSMS | SQL Server Management Studio | The client is installed on every PSM node in the pool; automated login; AppLocker allows only the SSMS executables. |
| pgAdmin | PostgreSQL | Thick client or web, chosen at G2 from the Attachment H return. |
| Web connectors | vCenter, iLO, iDRAC, other web consoles | Chromium or Edge with a pinned WebDriver of the matching version; automatic update disabled; the login form fields are defined per application; certificate trust set for the internal CA; no address bar or developer tools. |

**Rules for every connection component.**
- RemoteApp is the default, so the user sees only the application, never a desktop. A full desktop is
  allowed only where the target needs one.
- AppLocker allows only the executables the component needs. Every new component brings its own
  AppLocker rules, which are tested for breakout (Attachment H scenarios).
- Session settings come from the platform: recording, idle disconnect, maximum session time.
- Live monitoring and termination work for the component.
- The component and its client are installed identically on every node of the pool, through the
  Ansible role. A component missing from one node fails behind the F5 (R14).
- Client software and user profiles stay on the PSM node's local disk: no client run from a network
  share, and no roaming profiles or folder redirection (Storage, DEC-28).
- Client versions are pinned and recorded in the baseline. An update is a change: non-production
  first.

---

## PSMP specifics

| Item | Design |
|---|---|
| Authentication | AD Bridge for user authentication; PVWA MFA caching issues a short-lived SSH key after smart-card login (A6). |
| Ticket | PSMP prompts for the ticket, and PVWA validates it (DEC-02). Ticket IDs cannot contain `( ) = ,` [CA]. |
| Host key | One SSH host key shared across the pool, so that users are not warned when the F5 moves them. |
| Protocols | SSH, SCP and SFTP to Linux/Unix and network devices [CA]. A target that needs a graphical or non-SSH client goes through PSM instead. |
| Administration | Port 2222 from PSM and Ansible only. |

---

## Baseline acceptance: the test matrix

KD12 is accepted when every row of the matrix passes in non-production. The matrix is generated from the
platform catalogue and kept in the test plans ([Attachment G](attachment-g-test-strategy.md)).

| Dimension | Every combination tested |
|---|---|
| Platform × connection component | Session opens from PVWA *Connect* (and native SSH for PSMP) with a valid ticket; recording captured; credentials never shown |
| Platform × CPM action | Change, verify and reconcile succeed; the target accepts the password policy; a failure alerts |
| Platform × policy class | Exclusive access, one-time password, dual control and ticket rules behave as the class defines |
| Safe × role | Each role can do exactly what the permission matrix allows, and no more |
| Pool × node | Each connection component works on every node in the pool, behind the F5 |
| Promotion | The exported baseline imports cleanly into a clean non-production rebuild, which proves it can be promoted |
