# Attachment H — Application integration intake and custom connector guide

| | |
|---|---|
| **Parent document** | [Impact Assessment — CyberArk PSM](impact-assessment.md) (WP21, WP37) |
| **Status** | DRAFT v0.1, issued with IA v0.22 |
| **Owner** | CyberArk lead |
| **Who completes it** | Each consuming team and CND, for every application or console its administrators use |
| **Return by** | Week 4 of Phase 0 (accelerated plan), with the account inventory ([Appendix 5](impact-assessment.md#appendix-5--account-inventory-template)) |
| **Workbook** | [attachment-h-intake-workbook.xlsx](attachment-h-intake-workbook.xlsx): sheets *Account inventory* and *Application intake*, with drop-down lists |

**Conventions.** **[CA]** marks a product fact from the CyberArk documentation, which the CyberArk lead
checks against version 14.6 before G1. Effort figures are planning values for the CyberArk team. They are
re-based at G1 from the returns.

---

## Why we need this

Every privileged session runs through PSM (Windows, database and web clients) or PSMP (SSH). Standard
targets such as Windows servers and Linux shells work with built-in connection components. Many
applications do not: a thick client with its own login screen, a web console with a non-standard login
page, or a database tool. For each of them, CyberArk has to log in for the user without ever showing the
password, record the session and stop the user breaking out of it. Where no ready-made connector exists,
one has to be built and maintained.

The intake finds those applications early. It is used to:
- plan the connectors and their effort;
- check that each client can run on a multi-user PSM server;
- plan the CPM plugins needed to rotate the application's passwords;
- arrange a test instance in non-production, where every connector is proven before the authority to
  operate.

An application not declared here is not in the plan. It is either added at a later wave, after it has been
proven in non-production, or raised as a concession.

---

## How to complete the intake

1. List every application, console or tool your administrators use with a privileged account. Include
   web consoles, thick clients, database tools, network device managers and vendor appliances.
2. Complete one row per application in the *Application intake* sheet. Use "Unknown" rather than leaving
   a cell blank.
3. List the accounts themselves in the *Account inventory* sheet (Appendix 5). The application name
   links the two sheets.
4. Name an owner who can answer technical questions and provide a test instance.

### Questions for each application

| Group | Question | Why it matters |
|---|---|---|
| Identity | Application name; version; owning team; technical contact; classification(s) | Planning and ownership |
| Access | How do administrators reach it today: thick client, web browser, RDP, SSH, database client, vendor console? | Chooses PSM or PSMP and the connector type |
| Client | Client software name, version, 32- or 64-bit; Java or other runtime; supported browsers | The client must run on Windows Server 2022 with RDSH |
| Client licensing | Is the client licensed for installation on shared, multi-user (Remote Desktop Session Host) servers, on every PSM node that serves it (up to 25 across production, contingency and non-production)? | Many client licences do not allow this; it blocks the connector if missed (R36) |
| Network | Protocols, ports and target addresses | Firewall flows (F23, F24) |
| Authentication | Local account, AD account, SSO or SAML, certificate, MFA on the application | MFA and SSO need a different design |
| Login screen | Standard username and password form? Any extra fields (domain, tenant, captcha, consent banner)? | Sets the connector tier |
| Accounts | Privileged accounts used and how many | Onboarding effort (WP23) |
| Rotation | Can the password be changed by an API, SSH command, database command or web page? Is there a vendor-supported CyberArk plugin? | Chooses the CPM plugin |
| Dependencies | Is the password stored in services, scripts, configuration files or other systems? | Rotation safety (WP29, R19) |
| Session needs | Need for file transfer, clipboard, printing, multiple windows, long-running jobs | Session policy exceptions |
| Users | Number of administrators; how many at the same time | PSM capacity |
| Test instance | Is a non-production instance available in PROTECTED for connector development and testing? | Required: connectors are proven in non-production first |
| Vendor | Vendor support contact; known CyberArk integration; Marketplace item, if any | Marketplace first |

---

## Integration tiers and effort

The CyberArk team assigns each application a tier after reviewing its intake row. The tiers apply to PSM
connection components (and, where noted, PSMP).

| Tier | Typical case | How it is delivered | Effort per application (CyberArk team) |
|---|---|---|---|
| T0 | Windows RDP, SSH, and applications with a built-in or certified Marketplace component for 14.6 | Install and configure the existing component [CA] | 0.5–1 day |
| T1 | Web console with a standard login form; Marketplace component not certified for 14.6 | Configuration only: web connector with WebDriver form auto-login, or adapting the Marketplace package | 1–3 days |
| T2 | Thick client with a standard login dialog | Custom connector built on CyberArk's connector framework (the PSM Universal Connector / AutoIt-based dispatcher) [CA] | 3–8 days |
| T3 | Thick client or web console with MFA, Java or multiple windows, an embedded browser, dynamic controls, or extra login fields | Custom connector with complex automation; may need vendor help or a design change (for example, a service account with MFA exemption under concession) | 8–20 days |
| PSMP | Standard SSH, SCP, SFTP | Built-in [CA] | Included in T0 |

**CPM plugins for applications.**

| Type | Typical case | Effort per plugin (CyberArk team) |
|---|---|---|
| Built-in or Marketplace | Windows, Unix, databases, common network devices | 0.5–1 day to configure and test |
| Terminal Plugin Controller (prompts and process files) [CA] | SSH or Telnet devices with a non-standard dialogue | 2–5 days |
| Web application CPM plugin [CA] | A web console where the password is changed in a web form | 5–10 days |
| .NET or REST API plugin [CA] | An application with a password-change API | 5–15 days |
| None possible | No supported way to change the password | Concession (non-rotatable class, Attachment F) |

**Lifecycle effort.** Every custom connector or plugin (T2, T3 and custom CPM plugins) is re-tested at each
CyberArk, Windows, browser or application upgrade: about 0.5–2 days per item per upgrade. This is part of
the BAU effort.

**Planning allowance.** Until the returns arrive, the impact assessment carries a planning allowance
(WP37): about 25–100 person-days of CyberArk effort, for 3–6 custom connectors and 2–4 custom CPM plugins.
The allowance is re-based at G1.

---

## Decision flow for each application

1. **Built-in or certified Marketplace component exists:** use it (T0).
2. **Configuration can do it** (web form auto-login, adapted Marketplace package): configure it (T1).
3. **Custom build is justified** by the number of users and the risk: build it (T2 or T3), under the
   engineering standards below.
4. **None of these is practical:** raise a concession (for example, access through a PSM-RDP session to
   a jump server where the user signs in themselves, recorded, with the password rotated after use). The
   concession is approved by Security and reviewed every 12 months.

---

## Test scenarios for custom connectors and plugins

Every T1–T3 connector and every custom CPM plugin passes these scenarios in non-production before the test
summary report (G3). They become rows in the test plans ([Attachment G](attachment-g-test-strategy.md)).

**Login and credentials**
- Successful login with a valid ticket.
- Login straight after a CPM password change.
- Passwords with special characters and at the maximum length.
- Expired, locked and disabled accounts give a clear error and no exposure.
- MFA or extra login fields on the target (T3).
- Target unreachable, slow, or showing a certificate warning.

**No credential exposure**
- The password is never displayed, typed visibly or copyable.
- No "show password" control, no "remember me", no cached credentials after logoff.
- The password cannot be pasted or dragged into another field or application.

**Breakout and hardening**
- AppLocker blocks every executable the component does not need.
- File-open and save dialogs, help menus, "about" links, address bars, developer tools, run dialogs and
  keyboard shortcuts cannot start another program or browse the PSM server.

**Session controls**
- The session is recorded (video, and keystrokes or commands where applicable), and the recording
  uploads.
- Clipboard, file transfer and printing follow the platform's policy.
- Idle disconnect, maximum session time and live monitoring with termination work.

**Platform behaviour**
- Several users at once on the same PSM node.
- The component works on every node in the pool, behind the F5.
- Different screen resolutions and multiple monitors.
- Logoff cleans up the user profile, temporary files and browser data.

**Upgrade regression**
- The full set re-runs after any change to CyberArk, Windows, the browser and WebDriver, or the application
  client.

**Custom CPM plugins**
- Change, verify and reconcile succeed.
- The target accepts the platform's password policy.
- Failures (wrong password, timeouts, account locked) are reported and alerted.
- Dependencies are updated.
- Several changes run at once without interfering.

---

## Engineering standards for custom items

| Standard | Requirement |
|---|---|
| Marketplace first | A custom build starts only after the CyberArk lead confirms no supported Marketplace or vendor component exists (Q58). |
| Source control | All connector scripts, plugin code and configuration are in version control, peer-reviewed before use. |
| Security review | The Security lead reviews each custom connector for credential handling and breakout before G3. |
| Packaging | Each item is packaged into the Ansible role, so that every node is built identically ([Attachment F](attachment-f-baseline.md)). |
| Executables | Compiled executables are signed and allowed by AppLocker by publisher or hash. |
| Ownership | Each item has a named owner in the CyberArk team and an application contact. Support and upgrade regression are recorded in the runbooks (KD40). |
| Documentation | Each item has a one-page record: purpose, tier, version, dependencies, test evidence and known limits. |
