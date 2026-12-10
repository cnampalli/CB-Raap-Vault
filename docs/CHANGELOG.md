# Changelog

Human-readable record of work on the zero-trust Vault integration for CloudBees CI,
CloudBees CD/RO, and Ansible Automation Platform (AAP). Newest first.

> This file is a durable, version-controlled trail. It is **not** auto-loaded into an AI
> session — to have the next session pick it up, point it here ("read `docs/CHANGELOG.md`").

---

## 2026-12-10 — CyberArk PSM detailed design v0.6: component scope stated in full

- §2.3 In scope now lists only components (PSM, PSMP, PTA, Vault administration VMs, ServiceNow
  ticket-validation integration, SIEM integration, PVWA smart-card authentication). Each reason explains
  why the component is needed instead of citing a decision number.
- Reasons cite the CyberArk PAM Self-Hosted 14.6 documentation, added to the reference table as RD12–RD17
  (architecture, PTA detections, Digital Vault security requirements, Vault remote administration,
  ticketing integration, SIEM integration). Each page was opened and read at version 14.6.
- The non-production environment, account onboarding, bypass prevention, standing-privilege removal,
  break-glass tiering, monitoring and handover are now scope statements, not table rows. The same split
  applies to out of scope, whose reasons are also written out in full.
- The design decisions table (§2.6) is unchanged.

## 2026-12-10 — CyberArk PSM detailed design v0.5: scope, decision, constraint, risk and use-case tables

- §2.3 In scope and Out of scope are now two-column tables (Component | Reason for inclusion / exclusion),
  with every original item kept. Reasons are drawn from the problem statement, current solution,
  decisions, assumptions and the impact assessment.
- §2.6 Design decisions now has ID | Decision | Rationale. 19 of 20 rationales are sourced from this design,
  the HLD or the impact assessment (matched by content, as the impact assessment numbers decisions
  differently). DEC-08 (ticket logic in ServiceNow) says "Rationale to be confirmed by the decision owner".
- §2.7 Constraints: ID | Constraint | Impact. §2.8 Risks and issues: ID | Risk and issue description |
  Mitigation strategy | Likelihood | Impact (High/Medium/Low); each owner is named in the mitigation
  strategy. §2.9.5 Use cases: Use case ID | Name / title | Description.
- Table captions renumbered DD-1 to DD-54 and every lead-in reference updated; figures unchanged.

## 2026-12-10 — CyberArk PSM detailed design v0.4: Word-style table and figure introductions

- Every table (except the title metadata block) now has a numbered caption above it, *Table DD-1* to
  *Table DD-52*, and an introductory sentence that says what it contains (for example "Table DD-7 sets
  out…").
- Every figure has an introductory sentence naming it ("Figure DD-n shows…"). Three "shown below" bullets
  were merged into these.
- Figures are renumbered DD-1 to DD-9 in the order they appear. Image file names keep their old numbers;
  the README lists the new order. In-text figure links were checked and still point to the right sections.
- No existing table content or other prose changed. The bullet-sentence and link checks still pass.

## 2026-12-10 — CyberArk PSM detailed design v0.3: bullet-form prose and Design Authority review

- Every prose paragraph in `docs/cyberark-psm/detailed-design.md` is now a bullet list of complete sentences
  in a consultant tone. Tables, headings, figures, identifiers, links and numbers were checked unchanged
  against the v0.2 text.
- An independent Design Authority review raised 21 findings (8 Major, 13 Minor, no Blocker). All are
  closed in v0.3:
  - NFRs now follow the impact assessment's register (NFR1–NFR7), with a traceability table (requirement →
    section → test) and design targets DT1/DT2.
  - The initial 4-node PSM build's NFR2 shortfall in PROTECTED and SECRET is explicit and risk R2 needs
    formal acceptance.
  - Primary-site and secondary-site loss have separate RTOs.
  - F12 Vault audit to PTA defaults to TLS 6514 (plaintext only by exception, R17). Live monitoring F27 is
    an acknowledged exception (R18).
  - New open items Q-PTASYS, Q-PTADC (= impact-assessment Q37), Q-HSM and Q-LIFE.
  - Ports specified for F8, F13, F15, F25 and F30. Zone table completed. CAL total explained (645 production
    + 10 non-production).
  - Document control and an approvals table added. Authoring notes removed.
- Re-verification verdict: PASS WITH CONDITIONS (R2 acceptance; Q-HSM and Q-LIFE at baseline; Q-PTASYS and
  Q-PTADC before the non-production build; Security approval of R17 and R18). The conditions are recorded
  in the design's Document control section.
- Attachments A (`SVC-SYSLOG-TLS`, A12, A13), C (CAL note) and G (NFR and DT references) are aligned.

## 2026-12-08 — CyberArk PSM intake workbook: unproven Marketplace items give CHECK, not "no build"

- New *Known products* status "Marketplace, 14.6 not confirmed" for items whose public guide states no 14.6
  support: MySQL Workbench and pgAdmin 4. Any row relying on one now gets *CHECK: CyberArk to follow up*
  instead of *NO*, so no team is told "no build" on an unproven component.
- When the CyberArk lead has downloaded and tested an item on 14.6, they change its status to "Marketplace"
  in `build_intake_workbook.py` and rerun it; the verdict then becomes *NO*.
- START HERE, the CyberArk reference rules and Attachment H rule 5 explain this. Tests updated (PostgreSQL
  and MySQL rows now CHECK; summary 25/8/9/0/4/1/1/2); all checks pass, and a second Google Sheets round trip
  gave the same results.

## 2026-12-08 — CyberArk PSM intake workbook: Marketplace PAM versions checked

- Read each Marketplace item's public implementation guide or readme for the CyberArk versions it supports:
  PostgreSQL ODBC 9.1+, vCenter Web 7 CPM 14+, HP iLO CPM 9.1+, HP iLO 5 PSM 10.2+, Dell iDRAC CPM 12+
  (v1.1.2, iDRAC 10 over SSH on the TPC engine), Dell DRAC 9 PSM 10.2+. All are "or higher" and at or below
  14, so they cover 14.6.
- No version stated: pgAdmin 4 (readme) and MySQL Workbench (guide written for CyberArk 10.x in 2019, uses a
  compiled dispatcher). Both are flagged "test on 14.6 in non-production first".
- MySQL Workbench is listed "By: Community", certification Trusted, supported by Oracle.
- Known products guidance and Attachment H's Marketplace table now carry these versions; the 52 checks still
  pass.

## 2026-12-08 — CyberArk PSM intake workbook: tested in Google Sheets

- Excel is not installed here, so Google Sheets stood in for it. The regression-test copy of the workbook
  (21 edge-case rows plus the example) was uploaded to Google Drive, converted to a Google Sheet and
  exported back to .xlsx, so the values in the export are Google's own calculation.
- All 49 expected values matched the `formulas` test (verdicts, tiers, plugin and component text,
  reference lists, example rows, summary counts). No cell showed an error. All 7,483 formulas, 9 drop-down
  lists and 7 verdict colour rules survived the round trip.
- Attachment H's Verification paragraph now records this and says plainly that Excel itself is still
  untested: open the file once in Excel before sending it to teams.
- Test copy in Drive: "CyberArk PSM intake workbook (Google Sheets test)" (scratch; safe to delete).

## 2026-12-08 — CyberArk PSM intake workbook: Marketplace checked

The CyberArk Marketplace has moved to `marketplace.idira.pan.dev`, and its catalogue can now be browsed
without a login (downloads still need one). Every product the workbook marks as not out-of-the-box was
searched there, so the workbook now knows the Marketplace items as well as the built-in ones.

### Changed
- **Known products** has a third status, *Marketplace*, alongside *Built-in* and *Not available*. It also
  has a column linking each Marketplace listing. Findings:
  - **PostgreSQL:** ODBC plugin (Trusted) and pgAdmin 4 component (Community).
  - **MySQL:** Workbench component (Trusted).
  - **vCenter:** local-account CPM plugin (Community).
  - **HPE iLO:** CPM plugin (Certified) and iLO 5 PSM component (Trusted).
  - **Dell iDRAC:** CPM plugin (Certified) and DRAC 9 PSM component (Trusted).
  - **HashiCorp Vault:** nothing. A search for "HashiCorp" returns only Terraform providers.
  - iLO and iDRAC are now separate rows.
- **Rules:** a Marketplace item on *Known products* means no custom build. The connector tier is T0 if the
  item is *Certified*, otherwise T1.
- **Verdict label:** "NO: built-in or configuration only" is now "NO: built-in, Marketplace or
  configuration".
- **REF-8** points to the new public catalogue.

### Verified
- `test_intake_workbook.py`: 52 checks, all passing, now with 21 edge cases (adds iLO, Neo4j and Vault
  `userpass`).
- Reopened in Apple Numbers: no import warnings. An iLO row typed into a blank tab gives *Marketplace* for
  both session and plugin, *NO*, tier T1, REF-8.

## 2026-12-08 — CyberArk PSM intake workbook: verified 14.6 catalogue, tested in Apple Numbers

The intake workbook's catalogue and references are now taken from the 14.6 documentation pages, read in a
browser, instead of search snippets. The workbook has also been opened and filled in a real spreadsheet
app.

### Changed
- **Known products** now records, for 13 products, the out-of-the-box 14.6 session component and CPM
  plugin, each marked *Built-in* or *Not out-of-the-box*. Sources are the 14.6 *Target account plugins* and
  *Connection components* lists. Examples:
  - Microsoft SQL Server: PSM-SQLServerMgmtStudio and the SQL Server plugin, both built in.
  - MySQL and SAP HANA: built-in plugins, but no session component.
  - PostgreSQL: nothing out of the box; a plugin is built with the ODBC framework.
  - Cisco: built-in Cisco Router plugin.
  - vCenter: PSM-VSPHERE is built in, but there is no plugin for SSO accounts.
  - HashiCorp Vault: nothing out of the box.
- **Rules:**
  - A built-in component or plugin on *Known products* gives a built-in verdict.
  - A database with no built-in plugin gives "custom ODBC plugin".
  - The unverified "Marketplace flag" override is removed. Every *YES* row lists REF-8, so the build starts
    with a Marketplace search.
- **References** REF-1–REF-11 are all version-pinned 14.6 pages (no more *latest* or 14.0 links). Added
  *Target account plugins*, *Connection components* and *Web applications for PSM*. The Marketplace
  catalogue needs a CyberArk Technical Community login and couldn't be read: the CyberArk lead checks it at
  G1.

### Fixed (found by opening the workbook in Apple Numbers)
- **Drop-downs were lost outside Excel:** the list sources were written as `=Lists!…`. They are now plain
  references, and every answer cell imports as a pop-up menu.
- **Verdict colours were dropped** (formula-type rules). They are now *begins with* rules. *NOT FOR PSM* no
  longer takes the *NO* colour.
- **Formula warnings:** Numbers flags every `ISNUMBER(...)`. Those checks are now written as `IFERROR(SEARCH(..),0)>0`
  and `COUNT(..)=2`.
- **The reference column repeated REF-8.**

### Verified
- `test_intake_workbook.py`: 38 checks, all passing. They cover 18 edge cases, the session, plugin and
  reference columns, the absence of `ISNUMBER`, the drop-down sources and the colour rule types.
- In Apple Numbers:
  - all 7,483 formulas import with no warnings;
  - the EXAMPLE verdicts are correct;
  - rows typed into a blank team tab (PostgreSQL → *YES: custom connector + custom plugin*, SQL Server →
    *NO*, T0) give the same verdicts and summary counts as the test.

## 2026-12-08 — CyberArk PSM intake workbook: one tab per consuming team, automatic verdict

Rebuilt the **Attachment H intake workbook** (`docs/cyberark-psm/attachment-h-intake-workbook.xlsx`) so one
spreadsheet is sent to every consuming team and each team fills its own tab. The CyberArk team reads off
whether each application needs a custom build, without having to interpret the answers.

### Changed
- **Workbook layout:** *START HERE* (seven plain steps; what each question and verdict means), an
  *EXAMPLE - Secrets Mgmt* tab (capability *Secrets Management*, application *HashiCorp Vault*, four
  rows), *Team 01*–*Team 12*, a *CyberArk summary* that collects every team's rows with verdict counts,
  *Known products*, and *CyberArk reference*. Replaces the two-sheet *Account inventory* / *Application
  intake* layout.
- **Plain drop-down questions** with "Not sure" always available. Team tabs are protected without a
  password, so the formulas can't be overwritten by accident.
- **Automatic verdict per row:** session connector, password-rotation method, *CUSTOM BUILD NEEDED?*,
  tier, effort and official reference. Fixed rules: INCOMPLETE → BLOCKED (client licence) → CHECK ("Not
  sure", SSO, certificate) → NOT FOR PSM (tokens) → session and password rules. An AD login always gets the
  built-in Domain plugin. A product flagged on *Known products* as having a Marketplace plugin overrides a
  team's "No", so it can't cause a false custom build.
- **Official sources:** CyberArk docs for CPM plugins, ODBC, web-app and TPC/.NET plugins, PSM connectors,
  and the 14.6 release notes (REF-1–REF-9). **HashiCorp Vault:** no official CyberArk CPM plugin or PSM
  connector was found (docs and Marketplace searched 2026-12-08). Vault-local `userpass` accounts need a
  custom REST plugin, while LDAP/AD logins use the built-in plugin. Products that aren't fully verified are
  marked "Confirm 14.6 package at G1".
- **Attachment H** documents the tabs, questions, decision rules, the Vault worked example and the official
  references. **IA Appendix 5** now points to the team tabs: servers × accounts on each gives the account
  count.

### Added
- `docs/cyberark-psm/tools/test_intake_workbook.py`: builds a test copy, recalculates every formula with
  the `formulas` engine and checks 14 edge cases, the Vault example, the summary counts and blank rows
  (20 checks, all passing).

## 2026-12-08 — CyberArk PSM detailed design completed: supporting documents

Completed the **CyberArk PSM / PSMP / PTA / PKIPN** design package under `docs/cyberark-psm/`. The
Detailed Design referenced a set of supporting documents (RD1–RD11) as the artefacts that realise and
prove it; most did not yet exist. Produced the missing ones so the package is self-consistent and the
Detailed Design's reference list now resolves end to end.

### Added
- **[High-level Design](cyberark-psm/high-level-design.md)** (RD1) — architecture-level view between the Impact Assessment and the Detailed Design: drivers, target architecture, principles, key decisions, NFRs.
- **[Attachment A — Firewall and flow matrix](cyberark-psm/attachment-a-firewall-matrix.md)** (RD2) — the authoritative, implementable firewall/F5 rule set: every design flow F1–F30 and the non-production mirror expanded to rule IDs with address/service objects, batching per gate, deny sentinels, and a flow-test reference. Realises DD §8.2.
- **[Attachment B — Build sheet](cyberark-psm/attachment-b-build-sheet.md)** (RD3) — the as-built record template per VM, per-role planned specs, and the VM/manual-step/deviation registers. Records DD §3.
- **[Attachment C — Capacity model](cyberark-psm/attachment-c-capacity-model.md)** (RD4) — the demand model, per-node ceiling, N+1 node counts, site-loss behaviour, scale-out trigger and recording-storage growth math behind DD §2.13 and §3.3.
- **[Attachment D — ServiceNow integration specification](cyberark-psm/attachment-d-servicenow-integration.md)** (RD5) — eligible ticket types/states, the ServiceNow-side eligibility flag, PVWA/PSMP checks, the emergency path, failure handling and test tickets. Realises DD §8.4.
- **[Attachment E — SIEM use-case catalogue](cyberark-psm/attachment-e-siem-use-cases.md)** (RD6) — 20 detections (E01–E20) with source, detection logic, severity, response and ISM mapping; core/full/deferred phasing; the data-source and client-address-join design. Realises DD §4.6.
- **[Attachment G — Test strategy and plans](cyberark-psm/attachment-g-test-strategy.md)** (RD8) — the non-production campaign and the PVT: functional, security, HA/DR, performance, flow and operational test tables with IDs cross-referenced from A/D/E/F/H, a traceability summary, and the test-summary-report definition (the G3 evidence for the authority to operate).
- **[Security annex — SRA and SSP control matrix](cyberark-psm/security-annex-sra-ssp.md)** (RD10) — statement of applicability (ISM controls verified verbatim), the inherited/shared/this-system responsibility matrix, the risk register with residuals, and the per-classification SSP skeleton. Expands DD §4.7.
- **[Folder README](cyberark-psm/README.md)** — reading order, the full document set with owners, how the documents fit together, and the diagram/tool inventory.

### Changed
- **Detailed Design** reference list (§1.1): RD1–RD10 rows now link to the documents above (previously plain text).
- **Attachments F and H**: cross-links to the now-created sibling attachments (B, G, and F↔G).

## 2026-11-17 — CyberArk PVWA PKIPN certificate login

Added **`docs/cyberark-pvwa-pkipn/`**: set up and troubleshoot PVWA **PKIPN** login on CyberArk
Self-Hosted **14.6**, where users' certificates come from an **external** CA and CyberArk's own
certificates from an internal CA. Seven chunks (certificate check, PVWA server trust and revocation, IIS
client certificates incl. TLS 1.3, PKIPN method, UPN-to-Vault-user mapping, end-to-end test,
troubleshooting by stage with IIS 403 sub-statuses). Lines that must be copied verbatim from the 14.6
CyberArk page (web.config entry, issuer key, DLL name) are marked 📋.

## 2026-11-05 — Venafi PKI runbook split into an instructions manual

Split `09-venafi-pki-team-runbook.md` into **17 independent chunks** under
`vault-integrations/venafi-pki-runbook/`. Each chunk has Who / Needs / Gives, numbered manual (🖱) and
command (⌨) steps, an **Expected** result per step, *Done when* and *If it fails*.

### Added
- **Chunk 02 — AD admin access to TPP.** A local TPP account (`tpp_admin`) cannot add AD users or groups
  to permissions or API integrations, and AD accounts never appear in the TPP Users list. The chunk
  covers checking the AD connector and Search Roots in VCC, creating an AD admin group, making it a
  Master Admin, and signing in as AD.
- **Chunk 05a — CA template.** Microsoft CA certificate template (subject supplied in the request), CA
  and template rights for TPP's CA account, optional requester end date, and the TPP Microsoft CA template
  object field by field. Chunk 06 now lists every field of the folder **Settings ► Certificate** tab
  (Venafi TPP 25.1 labels), with value, lock and reason.
- AD (ADUC) and local options for the service account (chunk 04), a login test for the service
  account (chunk 05), and Aperture click-paths for folders, permissions, policy locks and the
  negative/positive tests (chunk 06).

### Changed
- `09-venafi-pki-team-runbook.md` is now a map from the old step IDs (P/V/K) to chunks. Guide 08,
  `00` and `venafi-pki-install-node.sh` point to the chunks.

## 2026-11-05

Re-targeted the **Venafi PKI secrets engine** work (PR #6) to **Vault Enterprise 1.20.8+ent** with
`venafi-pki-backend` **v0.16.0** already placed on the VMs by **Ansible**, added the **team-by-team
runbook**, the **Kubernetes (cert-manager / Agent Injector) path** and a **proof-of-integration tool**.
Matching Terraform is in `vault-enterprise-config` (`docs/VENAFI_PKI.md`).

### Added
- **`vault-integrations/09-venafi-pki-team-runbook.md`** — agreement sheet, RACI, and exact steps for the
  Venafi team (P1–P11), Vault team (V1–V14) and Kubernetes team (K1–K8 + Agent-Injector alternative),
  plus the evidence pack **E1–E14** and a sign-off checklist.
- **`tools/venafi_pki_proof.py`** — evidence report (Markdown + JSON): chain to an out-of-band enterprise
  root, TPP inventory by thumbprint under the expected folder, TPP `Origin = HashiCorp Vault`, refused
  out-of-policy name, revoke; `--cert-file` mode for cert-manager secrets. Python 3.6+, stdlib only.
- **Examples:** `ansible/venafi-pki-verify.yml` and `venafi-pki-verify-node.sh` (prove the Ansible-placed
  binary on every node, incl. TLS to TPP with the trust bundle), `venafi-pki-bootstrap-secret.sh`
  (Venafi team writes the TPP tokens through a wrapped, write-only, 30-minute token),
  `k8s/00–04` (RBAC, ClusterIssuer, demo Certificate, approver-policy, Agent Injector) and
  `k8s/verify-cert-manager.sh`.
- **Firewall flows #12–#14** (Vault → K8s API TokenReview; K8s → Vault; bootstrap host → Vault) in `00` §4
  and `shared/targets.conf` (with per-node `flow12-*` hops).

### Changed
- **Guide 08** rewritten as the reference: Vault **1.20.8+ent** (was 1.21.0); binary **verified, not
  installed** (Ansible owns placement; the installer is now a fallback); Terraform path via
  `vault-enterprise-config`; Kubernetes consumers; tested/not-tested section.
- `venafi-pki-configure.sh` no longer writes TPP tokens (moved to the bootstrap script); adds the
  `k8s-cert-manager` role and the cert-manager policy; `host-csr-aut` uses `key_type=any`.

### Fixed (were wrong in the 2026-10-08 version)
- **`vcert getcred --password-prompt` does not exist.** Omit `--password` and vcert prompts. Also
  `--client-id` must be passed — vcert's default is `vcert-cli`.
- **`chain_option` is the root's position**, not "leaf first". `last` is required for cert-manager.
- **`refresh_interval` is clamped**, not rejected, to (access-token lifetime − 30 s). Writing the secret
  spends the first refresh token immediately. Refresh is lazy and leader-only; the grant's
  `refresh_until` is a hard stop that needs a re-bootstrap.
- **The ACL does not restrict names reliably** — tested: `alt_names="evil.com,x.aut…"` passes a
  `*.aut…` glob and the cert gets `DNS:evil.com`; on `sign/` names come from the CSR. TPP domain
  whitelisting is the control; approver-policy adds one for Kubernetes.
- The plugin does **not** copy the CN into the SANs — consumers must send `alt_names`.
- `alt_names = []` (any value) in the consumer policy replaced with a glob plus the caveat.

### Tested / not tested
- Tested on Vault **Community 1.20.4** (Enterprise needs a licence): Terraform apply + idempotent re-plan
  of the `vault-enterprise-config` modules, 12 ACL cases with real tokens incl. cert-manager's exact
  `sign/` payload, the proof tool (11 checks, 7 failure scenarios, cert-file mode), the node-verify,
  bootstrap and configure scripts.
- **Not run:** the `venafi-pki-backend` binary itself (executing a third-party plugin was not permitted
  in the test environment), namespaces, a real TPP, Ansible, Kubernetes, Sentinel.

---

## 2026-10-08

Added the **Venafi PKI secrets engine** integration: Vault Enterprise **1.21.0** plus
`venafi-pki-backend` **v0.16.0**. Vault issues TLS certificates through TPP policy folders and
never holds a CA key.

### Added
- **`vault-integrations/08-venafi-pki-secrets-engine.md`** — the full path: TPP prerequisites
  (API integration `hashicorp-vault-by-venafi`, scope `certificate:manage,revoke`, folder
  permissions and policy locks), per-node install, catalog registration pinned with `-version`,
  mount in `AUT`, two-refresh-token bootstrap, roles, least-privilege policy, Enterprise 1.21
  operational notes, troubleshooting and a 9-step verification.
- **`examples/venafi-pki-install-node.sh`** — per-node installer. Checks the zip against the
  published hash and the binary against the in-zip `SHA256SUM` and the pinned hash. Rejects a
  symlinked or `noexec` plugin directory.
- **`examples/venafi-pki-configure.sh`** and **`examples/venafi-pki-consumer.hcl`** — one-shot
  configuration, plus the consumer policy.
- **Firewall flow #11** (every Vault node → TPP `/vedsdk`, `/vedauth`) in `00` §4, and
  `tpp-vault` targets with per-node `flow11-*` hops in `shared/targets.conf`.

### Why these choices
- **v0.16.0 is the floor**, because it fixes cross-role private-key disclosure and cross-role
  revoke. v0.17.0 (2026-08-26) exists; the upgrade path is documented, not applied.
- **Catalog pinned to the *binary* hash** (`48eec755…c99ec`, verified from the release zip). The
  release page lists only zip hashes, and registering one of those fails at mount time.
- **Names are restricted in the Vault ACL** (`allowed_parameters`) as well as by TPP domain
  whitelisting, because the plugin's roles have no `allowed_domains`.
- **`store_pkey=false` by default**, so private keys do not sit in Vault storage unless
  prevent-re-issue is needed.
- **One token set per Venafi secret per cluster.** Refresh tokens are single-use. Performance
  replication of the mount is flagged *[Verify]*.

### Not verified
- The install script passed `bash -n` but was not executed on a Linux host (no Docker daemon
  available). Nothing was run against a live Vault or TPP.

---

## 2026-08-27

Made the **firewall matrix runnable**. The matrix is restated in three guides
(`vault-integrations/00-architecture-overview.md` §4, `05-operations-appendix.md` §1,
`getting-started/00-before-you-begin.md` §3) and the troubleshooting guide opens with "most
'it won't authenticate' problems are a closed firewall path, not bad config" — but there was no
way to *prove* a flow was open. The only validator, `tools/check_oidc_discovery.py`, covers
flow #1 alone and is Python, which cannot run on the hardened VMs where the check has to happen.

### Added
- **`docs/shared/conn_check.sh`** — connectivity checker whose only hard dependency is **bash
  3.2+**. DNS via `getent`, TCP via the `/dev/tcp` shell builtin (no binary at all), TLS via
  `openssl` (reports cert subject + expiry, flags certs expiring within 7 days), HTTP via
  `curl`/`wget`/a raw request over `/dev/tcp`. Every optional tool degrades to `SKIP` **with the
  reason printed**, never to a false failure. `timeout` is used when present; a pure-bash
  watchdog takes over when it is not. Exit codes: `0` pass, `1` findings, `2` misconfigured,
  `3` could-not-be-run.
- **The distinction the whole thing exists for:** `TIMEOUT` (firewall DROP) is reported
  separately from `REFUSED` (path open, nothing listening) and from `SKIP`. Collapsing those
  into "failed" would send people to the firewall team for problems they cannot fix.
- **`docs/shared/targets.conf`** — pipe-delimited catalog seeded with this repo's real flows
  (#1–#10 plus the container-signing egress to Venafi TPP / Harbor / Prisma). Pipe-delimited
  rather than JSON because parsing JSON in shell would mean `jq` — the exact dependency being
  avoided. `hosts` × `ports` expand as a cartesian product; malformed rows are rejected with
  file and line number.
- **Hop mode** — `--hop <name>` SSHes to a via-host and runs the checks *from there*. Flows #1
  (Vault → CI `/oidc/**`) and #9 (Vault → SIEM) originate on a Vault node and cannot be
  validated any other way. The script is streamed over the SSH connection and targets are passed
  as arguments, so nothing is written to the via-host's disk. An unreachable via-host yields
  exit `3` and an explicit "could NOT be tested" warning — never a false "closed".
- **`docs/AAP/`** — `firewall-connectivity.yml` (three modes: controller / per-inventory-host /
  hop), `inventory.example.ini`, README. No collections. Uses `ansible.builtin.script`, one of
  the few modules needing **no Python on the managed node**; the catalog is expanded once on the
  controller and passed as `--inline` args rather than copied.
- **`docs/CI/`** — `Jenkinsfile.firewall-connectivity` + README. Core Pipeline steps only;
  Credentials Binding and JUnit are both bundled and both optional. Emits JUnit XML so a flow
  that breaks after a firewall change shows as a trend. Parameters are validated against
  `[A-Za-z0-9_,.-]` before reaching a shell.
- **`docs/CDRO/`** — `firewall-connectivity.dsl` + README. Plain bash command step, no plugin
  and no `ectool`. Builds its argument list with `set --` rather than `eval`, and validates
  parameters in-step (verified: `vault;rm -rf /` exits `2` without executing).

### Changed
- `vault-integrations/05-operations-appendix.md` §1 and
  `getting-started/05-verify-and-troubleshoot.md` §2 now point at the runnable check. Both kept
  their existing `curl | jq` and `check_oidc_discovery.py` instructions, now labelled with the
  dependencies they need, since the new harness is the one that works on a stripped host.

### Notes / limitations
- Verified end to end on the engine: every result class (PASS / REFUSED / TIMEOUT / DNS-fail
  cascade / SKIP), all exit codes, catalog filters and malformed-row handling, TSV and JUnit
  output, the SSH-failure path, and the streamed remote invocation. Playbook YAML structure and
  the embedded shell of both the Jenkinsfile and the DSL were syntax-checked and the DSL step
  body was executed; **the Jenkinsfile and DSL have not been run on a live controller** — no
  CI/CD-RO instance was available.
- Targets assume bash on Linux; the `nc` fallback covers busybox/dash. AIX/Solaris untested.
- `targets.conf` ships with `*.corp.example.com` placeholders. Replace them, and decide whether
  real hostnames should be committed if this repo is shared outside the Automation team.

---

## 2026-07-14

Added the **module-uplift runbook** that makes CDRO's static-key JWT auth expressible in Prescient
Solutions' `vault-enterprise-terraform` (v2.0) repo. That repo's reusable `vault-auth-jwt` module only
supported OIDC/JWKS **discovery**, so a discovery-less issuer like the CDRO **ZeroTrust** plugin
(`iss=ZeroTrust`, locally-signed) could not be configured — and `configs/towers/cnd.yaml` even pointed
the `cdro` provider at a non-existent `/.well-known/openid-configuration`.

### Added
- **New reference guide** `docs/vault-integrations/06-static-key-jwt-module-uplift.md`: root-cause table,
  a **backward-compatible** rewrite of the `vault-auth-jwt` module (adds `jwt_validation_pubkeys` /
  `jwks_url` / `jwks_ca_pem` / `jwt_supported_algs` to the backend behind a one-trust-root `precondition`,
  and `role_type` / `bound_subject` / `bound_claims_type` / `token_max_ttl` to the role), the `try(...)`
  pass-throughs for both callers (`tower-namespaces` + `root-namespace`), the schema `anyOf` trust-root
  change, the `validate-yaml.py` one-of-trust-roots change, and the corrected static-key `cnd.yaml`
  `jwt.cdro` block. Includes static-check / plan / apply / end-to-end-login / rollback / rotation steps.
- Linked from `00-architecture-overview.md` §9 guide index.

### Changed / Decisions
- **Static-key JWT is now a first-class, schema-validated config** alongside OIDC/JWKS. The existing OIDC
  providers (Jenkins CI, GitLab) are unaffected — they still supply `oidc_discovery_url`.
- Confirmed **no Vault provider bump** needed: `hashicorp/vault 3.23.0` already supports all the new
  attributes.

### Open follow-ups
- Confirm the CDRO token's exact `aud` + `alg`/PEM from a real decoded token (still placeholders:
  `aud=https://vault.prescient-solutions.internal:8200` per Prescient convention, `RS256`).
- Flag the unrelated pre-existing `tests/validate-yaml.py` namespace-regex bug (`re.match(r'^[a-z0-9-]+, namespace)`
  is missing its closing `$'`) to the CND team.

---

## 2026-07-09 — CD/RO visual user guides (infographics)

Added an **infographic-first, multi-skill-level** end-user guide series for the CD/RO use cases:
configuring the ZeroTrust plugin and running one release across **every** CD/RO ⇄ Vault use case
(Pattern A in-CD/RO read, Pattern B hand-off to AAP for dynamic secrets + signed SSH, key rotation,
CI-broker fallback). Built on the existing reference/beginner content — no technical decisions changed.

### Added
- **New series** `docs/cdro-user-guides/`:
  - `README.md` — landing page with a **three-track model** (👀 Explorer / 🔧 Operator / ⚙️ Engineer),
    the big-picture infographic, prerequisites, and an index.
  - `01-configure-zerotrust-plugin.md` — the signing/validation "crux," the plugin config fields, token
    capture, and the Vault mount/role/policy, with per-track callouts.
  - `02-release-all-use-cases.md` — one release wired across all use cases: Pattern A (three tiers),
    Pattern B (AAP hand-off), zero-downtime key rotation, fallback, end-to-end verification, and a
    symptom→cause→fix troubleshooting map.
- **Eight self-contained SVG infographics** under `docs/cdro-user-guides/assets/` (theme-safe, no
  external assets, rendered/inspected for layout): `big-picture`, `skill-tracks`, `signing-validation`,
  `plugin-config`, `release-pipeline`, `pattern-a-b`, `key-rotation`, `troubleshooting`.
- **Discoverability cross-links** from `getting-started/03-cloudbees-cdro.md` and
  `vault-integrations/03-cdro-zerotrust-jwt.md` into the new visual series.

### Notes
- Content only — reuses the confirmed environment/versions and the already-documented plugin behavior;
  the same open items apply (confirm real `aud`/algorithm/PEM from a captured token; automate rotation).

---

## 2026-07-09

Documented the **CloudBees CD/RO → Vault** integration via the custom, CloudBees-built **ZeroTrust**
JWT plugin (`v1.0`), and reconciled it against the former CI-broker docs. CD/RO now proves its **own**
identity to Vault (direct JWT); the CI broker is retained only as a fallback.

### Added
- **How the ZeroTrust plugin works** (primary deliverable) — new reference guide
  `docs/vault-integrations/03-cdro-zerotrust-jwt.md` (**renamed** from `03-cdro-ci-broker.md`): plugin
  behavior from KNOWN FACTS, the `jwt-cdro` mount (static `jwt_validation_pubkeys` + `bound_issuer=ZeroTrust`,
  **no discovery**), release-scoped `cdro-zerotrust` role + KV-v2-read-only templated policy for
  `cdr/<release>/*` (bash + Terraform 1.13.1 + self-service YAML), **Pattern A** (in-CDRO read:
  `UpdateCdroCredentialThroughJwtRequest` / `getCdroCredentialAndRunStep` / `getAuthorizedTokenAndRunStep`)
  and **Pattern B** (mint-and-hand-off via `IssueJwtAndStoreInProperty` → AAP for dynamic secrets), a
  manual key-rotation runbook, and a Limitations / Risks / Non-functional section.
- **Beginner guide rewritten** — `docs/getting-started/03-cloudbees-cdro.md` now leads with the direct-JWT
  flow: plugin configuration (Step 1), token capture + `inspect_jwt_claims.py` decode (Step 2), Vault mount
  (Step 3), role + policy (Step 4), **three code tiers** (curl / native plugin / vault CLI), Pattern B
  hand-off (Step 6), key-rotation runbook (Step 7), CI-broker **fallback** (Step 8). Concurrency-clobber and
  `debugLevel` cautions added as callouts.
- **Tiered example templates** under `docs/vault-integrations/examples/`: `cdro-zerotrust-curl.sh` (Tier 1),
  `cdro-zerotrust-native.dsl` (Tier 2, plugin-native, no shell binaries), `cdro-zerotrust-cli.sh` (Tier 3).
  Each: assumptions header, private-CA `--cacert`, `set +x`, JWT via stdin, self-revoke.
- **Vault foundation** (`01-vault-foundation-AUT.md`, getting-started `01`): new `jwt-cdro` auth method,
  `cdro-zerotrust-ro.hcl` templated policy, plus YAML + Terraform blocks and a Step 4b enable step.
- **Signing key-pair runbook** — new `docs/getting-started/03a-zerotrust-key-generation.md`: airgap-safe
  **`openssl`** commands (RSA/RS256 default; EC/ES; Ed25519/EdDSA), an algorithm↔key-type table, verify
  steps, and where each half goes (private → CD/RO Credential, public → Vault `jwt_validation_pubkeys`).
  Linked from guide `03` (Steps 1/3/7), the reference guide (§2/§7), the §2.1 matrix, and the README.
  Added `*.pem`/`*.key` to `.gitignore` so generated keys can't be committed.
- **Matrix/table rows**: `00-before-you-begin.md` §2.1 CD/RO ZeroTrust tier table + §3 direct-login flow #3;
  `getting-started/05` + `vault-integrations/05` troubleshooting + TTL rows (signature/issuer/audience
  mismatch, concurrency clobber, debug-leak; ZeroTrust JWT + token + signing-key TTLs).

### Changed / Decisions
- **CD/RO → own ZeroTrust JWT is now primary; CI broker is fallback.** Supersedes the prior "CD/RO has no
  OIDC issuer" premise for KV reads. Vault audit now attributes CD/RO reads to **CD/RO's own identity**
  (`user_claim=sub`), not a CI broker. Updated the `00-architecture-overview.md` §2 trust-roots row, §3
  topology, §4 firewall matrix (added direct login; marked broker flows fallback; **no Vault→CD/RO
  discovery flow**), §5 TTLs, §6 mount tree, **§8 decision record**, §9 index, §10 follow-ups.
- **Secret-path convention `cdro/<app>` → `cdr/<release>`** reconciled repo-wide (mount trees, path
  conventions, `cdro-broker.hcl` glob `secret/data/cdr/*`, example values).
- **Tooling:** reuse `inspect_jwt_claims.py` to decode a captured token; `check_oidc_discovery.py` is
  **not** used for CD/RO (no JWKS/discovery endpoint). No new Python helper added.

### Research (source-verified)
- Built on the operators' **KNOWN FACTS** for the ZeroTrust plugin (authoritative). Local signing with a
  Credential-held key, `Issuer=ZeroTrust`, asymmetric algorithm, static-pubkey validation in Vault, KV-v2
  reads scoped by `job_name`/release, two documented usage patterns, and the concurrency-clobber limitation.

### Open follow-ups
- **Confirm `aud` + algorithm/PEM from a real token** — no sample token was available this session, so the
  docs use labeled placeholders (`aud=vault-AUT`, `Algorithm=RS256`). Decode a captured token to set the
  role's `bound_audiences` and the `jwt_validation_pubkeys` PEM exactly (guide `03` §1–§2).
- **Automate ZeroTrust key rotation** — currently a manual, coordinated step (guide `03` §7).
- **Enforce credential-per-release** in CD/RO to avoid the concurrency clobber.
- **Propose (pending go-ahead):** update `workflows/build_vault_integration_guides.md` to reflect the direct
  ZeroTrust JWT path and its plugin quirks (no JWKS, manual rotation, clobber, debug-leak).

---

## 2026-07-07

Built the beginner + reference documentation set, the WAT tool/workflow layers, and worked
through a series of fixes surfaced while the customer ran the pipelines.

### Added
- **WAT scaffolding**: `workflows/`, `tools/`, `.tmp/` with READMEs; `.env.example`; `.gitignore`.
- **Beginner series** `docs/getting-started/`:
  - `README.md`, `00-before-you-begin.md` (concepts, prerequisites, **Requirements & Compatibility
    matrix §2.1**, firewall flows, glossary),
  - `01-vault-setup.md` (AUT foundation incl. hardened AppRole),
  - `02-cloudbees-ci.md` (three pipeline methods with Requirements boxes; **JWT claim inspection**;
    **project-scoped secrets §6.5**; **CloudBees CI Folders explainer**; `inspect_jwt_claims.py`
    in-pipeline usage),
  - `03-cloudbees-cdro.md` (CI broker), `04-aap-approle-ssh.md` (hardened AppRole + signed SSH),
    `05-verify-and-troubleshoot.md`.
- **Reference series** edits across `docs/vault-integrations/` (00–05) to match the above.
- **Tools** (`tools/`): `inspect_jwt_claims.py` (decode OIDC ID token → claims) and
  `check_oidc_discovery.py` (validate firewall flow #1). Standard-library only, **Python 3.6+**.
- **Workflow SOP**: `workflows/build_vault_integration_guides.md`.
- **Project-scoped secrets feature**: emit `group_name`/`job_name` claims → Vault role
  `claim_mappings` → templated policy `ci-project-ro` on
  `secret/data/project/<group_name>/<job_name>/*`.

### Changed / Decisions
- **AAP corrected to 2.4** (automation controller `4.5.25`; 2.5 ships controller 4.6.x).
- **AAP auth = hardened AppRole** (changed from mTLS cert-auth) — avoids the unsolved AD CS
  enrollment/renewal automation; cert-auth kept as a documented alternative; native OIDC is the
  2.7 end-state. Hardening: `secret_id_num_uses=1`, `secret_id_ttl=10m`, response-wrapped
  `secret_id` delivery, `secret_id_bound_cidrs`/`token_bound_cidrs` pinned to AAP hosts.
- **Confirmed versions**: CloudBees CI `2.528.3.35200-rolling`; OIDC Provider plugin
  `111.v29fd614b_3617`; CD/RO `2024.x`; Vault Enterprise `1.20.8+ent`; namespace `AUT`.
- **Example Jenkinsfiles made plugin-free**: `cleanWs()` → `deleteDir()` (core step);
  `timestamps()` removed. **Timestamper** and **Workspace Cleanup (`ws-cleanup`)** documented as
  *optional* plugins (`docs/getting-started/00-before-you-begin.md` §2.1).

### Fixed (bugs)
- **`withCredentials` binding**: `oidcIdToken(...)` → `string(...)` across all examples/docs
  (13 sites). The OIDC Provider plugin's ID token is a `StringCredentials`; there is **no**
  `oidcIdToken` step.
- **JCasC symbol**: `idTokenCredential` → **`idToken`** (both CI docs).
- **`Jenkinsfile.vault-oidc-nocli` DEBUG stage**: `Math.ceil(BigDecimal)` was rejected by the
  Jenkins script-security sandbox → now uses the file's Math-free `b64urlDecode` helper (no
  script approval).
- **SECURITY-3574 guidance corrected**: plugin `111.v29fd614b_3617` **is** the fix
  (CVE-2025-47884); no security upgrade needed. `212.v7657c4d7b_29f` is optional maintenance.
- **Python tools 3.6.8 compatibility**: `inspect_jwt_claims.py` `-> tuple[dict,dict]` (PEP 585,
  3.9+) → `typing.Tuple`; `check_oidc_discovery.py` `str | None` (PEP 604, 3.10+) → `typing.Optional`.
- **Claim-template Build-vs-Global trap documented**: a build-minted token uses `claimTemplates`
  + `buildClaimTemplates` and **ignores `globalClaimTemplates`** — so custom claims (e.g.
  `group_name`) must go in **Build claim templates**. Root cause of a "missing claim" report.

### Research (source-verified)
- **AAP 2.4 ↔ automation controller 4.5.25** (Red Hat release notes; 2.5 = controller 4.6.x).
- **SECURITY-3574 = CVE-2025-47884**, fixed in `111.v29fd614b_3617` (affected `96.vee8ed882ec4d`
  and earlier).
- **Vault AppRole hardening** parameters + response-wrapped `secret_id` (`-wrap-ttl`) flow
  (HashiCorp docs, Vault 1.20).
- **AAP Vault credential-plugin AppRole fields** (AWX `hashivault.py`): `role_id`/`secret_id`,
  Path to Auth `approle`, Namespace, API Version `v2`; Signed SSH uses "Path to Secret" as the
  sign path.
- **OIDC Provider plugin** (tag `111.v29fd614b_3617`): pipeline binding `string(...)`/`file(...)`;
  JCasC symbol `idToken`/`idTokenFile`; custom claims are global under `security: idToken:` via
  `claimTemplates` (always) / `buildClaimTemplates` (in a build) / `globalClaimTemplates` (outside
  a build); default in-build claims `iss, aud, iat, exp, sub(=${JOB_URL}), build_number`.

### Open follow-ups
- Vault **self-service YAML schema** to be shared → reshape guide 01 YAML.
- Confirm **mandated TTL / rotation SLA** (guides ship overridable zero-trust defaults).
- Decide **AAP `secret_id` rotation** mechanism (wrapped one-shot per run vs. CIDR-locked stored
  `secret_id` rotated on SLA).
- Finalize **CDRO→CI trigger-token** scope/storage.
- **AAP 2.7 upgrade** → cut over to native OIDC (drops AppRole).
