# Attachment D — ServiceNow integration specification

| | |
|---|---|
| **Parent document** | [Detailed Design — CyberArk PSM](detailed-design.md) (RD5; realises [§8.4 IT Service management approach](detailed-design.md#84-it-service-management-approach)) |
| **Status** | DRAFT v0.1, issued with Detailed Design v0.2 |
| **Owner** | CyberArk lead (with the ServiceNow team) |
| **Approved by** | ServiceNow owner and Security lead, before build (G2 draft, G3 final/tested) |
| **Platform** | CyberArk PAM Self-Hosted 14.6; ServiceNow *(instance version per classification — record at build)* |

**Conventions.** This attachment specifies ticket validation for every PSM and PSMP session. **[CA]**
marks a CyberArk fact confirmed against 14.6 at baseline; *(fix at build)* marks a field, type or state
that depends on the deployed ServiceNow version and is fixed in this attachment before build. The
native integration's out-of-the-box fields and ticket types are version-dependent, so this document — not
the product default — is the authoritative list once signed. The validation **logic lives in ServiceNow**
(DEC-08); CyberArk consumes a yes/no eligibility result plus the assignee.

---

## 1. Design intent

Every session (RDP/DB/web through PSM; SSH through PSMP) requires an **authorised, eligible ServiceNow
ticket**, or a logged-and-alerted emergency use ([§4 Emergency path](#4-emergency-path)). Deny by default:
any failure to confirm eligibility denies the session.

| Decision | Statement |
|---|---|
| DEC-02 | ServiceNow ticketing in each classification; PSMP users enter the ticket at PSMP and PVWA validates it |
| DEC-08 | Ticket-validation logic lives in ServiceNow; PVWA consumes the result |

---

## 2. Integration mechanism

| Item | Design |
|---|---|
| Connector | CyberArk's native ServiceNow ticketing integration, configured on PVWA [CA] |
| Transport | PVWA → ServiceNow over HTTPS (443) only (A05/F7). PSMP never calls ServiceNow directly: it calls PVWA (F6), and PVWA calls ServiceNow |
| Instance per classification | Each classification's PVWA reaches **its own** ServiceNow instance (A5); no cross-classification calls (C2). SECRET uses the SECRET instance only |
| Service account | A dedicated, least-privilege ServiceNow integration account; read access to the eligibility field and assignee on the in-scope tables only; credential vaulted and CPM-rotated |
| Non-production | A non-production ServiceNow instance is confirmed and used for all testing (C7); test tickets per §6 |

---

## 3. Validation design

### 3.1 Eligible ticket types and states

*(fix at build — these are the proposed values; confirm against the deployed version and process)*

| Ticket type | Eligible state(s) | Notes |
|---|---|---|
| Incident | In Progress / On Hold (work note) | Active incident work |
| Problem task | In Progress | Diagnosis/fix work |
| Service Request (task) | Work in Progress | Approved request fulfilment |
| Standard Change (task) | Implement | Pre-authorised standard change |
| Normal Change | **Implement, within the change window only** | Not eligible outside the planned start/end window |

Emergency and Normal changes outside their window, draft/new/closed/cancelled tickets, and tickets with
no assignee are **not** eligible.

### 3.2 Eligibility flag (computed in ServiceNow, DEC-08)

ServiceNow computes a single boolean **`u_pam_eligible`** *(fix at build — field name)* per ticket,
**true only when all** hold:

1. the ticket **type** is in §3.1;
2. the ticket **state** is an eligible state for that type;
3. for a change, **now is inside the change window** (planned start ≤ now ≤ planned end);
4. the ticket is **assigned to a person** (not a group only);
5. a **configuration item / affected CI is set** *(where CMDB quality allows — otherwise this clause is
   deferred, see §3.4, Q-SNOW)*.

The flag is recomputed on ticket update and on a schedule so it never lags reality by more than **5
minutes**. PVWA reads `u_pam_eligible` and the **assignee** for the ticket the user supplies.

### 3.3 PVWA-side check

| Check | Rule |
|---|---|
| Flag | `u_pam_eligible` must be true |
| Assignee match | The connecting user (resolved from the PKIPN smart-card UPN) **is** the ticket assignee |
| PSMP | PSMP prompts for the ticket ID; PVWA performs the same checks and returns the credential only on success [CA ✓]. Ticket IDs cannot contain `( ) = ,` [CA] — the prompt rejects these before the call |
| Result | On success PVWA injects the vaulted credential (never shown) and the session is recorded; on any failure the session is denied and the attempt logged |

### 3.4 Target CI (deferred)

Matching the ticket's CI to the **target system** is **not in the baseline** (Q-SNOW): it is added later
only if the integration supports it and CMDB data is verified accurate. Until then, eligibility does not
assert that the ticket names the specific target, only that it is a valid, assigned, in-window ticket for
the connecting user. This limitation is recorded as a residual risk and a SIEM use case
([Attachment E](attachment-e-siem-use-cases.md): ticket/target mismatch review once CI matching is live).

---

## 4. Emergency path

When ServiceNow is unreachable, slow or returning errors, ticket checks **deny by default** — so an
emergency path that does **not** depend on ServiceNow is required (R3, C7).

| Item | Design |
|---|---|
| Who | A named emergency group, **≤ 10 per classification**, Security-approved |
| How | The user selects the emergency path in PVWA, gives a **reason**, and a **second approver** authorises it in PVWA (dual control works even when ServiceNow is down) |
| Limit | **4-hour** authorisation; session recorded as normal |
| Alert | **Immediate DSOC alert** ([Attachment E](attachment-e-siem-use-cases.md): emergency path used) |
| After | A **retrospective ticket** is raised and Security reviews the use the **next business day** |

---

## 5. Failure handling

| Condition | PVWA behaviour |
|---|---|
| ServiceNow unreachable | Deny; alert; emergency path available |
| Response slow (> 10 s) | Deny (treated as unreachable) |
| Error / malformed response | Deny; alert |
| Ticket not found / not eligible / wrong assignee | Deny with a clear message; log |
| Ticket eligible | Allow; inject credential; record |

---

## 6. Test tickets and acceptance

Built and run in the non-production ServiceNow instance before G3; these become rows in
[Attachment G](attachment-g-test-strategy.md).

| # | Scenario | Expected |
|---|---|---|
| D-T01 | Eligible incident, assigned to the connecting user | Session allowed |
| D-T02 | Eligible change inside its window | Allowed |
| D-T03 | Change outside its window | Denied |
| D-T04 | Ticket assigned to a different user | Denied |
| D-T05 | Closed / cancelled / draft ticket | Denied |
| D-T06 | Group-only assignment (no person) | Denied |
| D-T07 | ServiceNow unreachable | Denied; emergency path works; DSOC alerted |
| D-T08 | Slow response (> 10 s simulated) | Denied |
| D-T09 | Flag refresh within 5 minutes of a state change | Eligibility reflects the new state within 5 min |
| D-T10 | PSMP ticket prompt with an eligible ticket | SSH session allowed; invalid characters rejected at prompt |

---

## 7. Change governance and operations

| Item | Design |
|---|---|
| Assignment groups and templates | The ServiceNow team builds the PAM assignment groups, categories and a standard change template |
| CMDB | New PAM servers registered with their support group; target CI matching gated on CMDB quality (§3.4) |
| Service tier | ServiceNow is a hard dependency (C7); its service tier is reviewed before build |
| Versioning | Field names, eligible types and states, and the requester/assignee logic are frozen in this attachment at G2 per the deployed version, and re-confirmed if ServiceNow is upgraded |

---

*End of Attachment D. This specification is the authoritative definition of ticket validation and the
emergency path; the eligibility logic is built in ServiceNow and proven in non-production before the
authority to operate.*
