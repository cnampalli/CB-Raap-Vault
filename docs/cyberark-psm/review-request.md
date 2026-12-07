# Review request — Impact Assessment v0.26, CyberArk PSM

**To:** the reviewers listed below · **From:** CyberArk lead · **Respond by:** <date, 10 working days from issue>

The impact assessment for adding CyberArk Privileged Session Manager (PSM, PSM for SSH and PTA) to
OFFICIAL, PROTECTED and SECRET is ready for review: [impact-assessment.md](impact-assessment.md).
After this review it goes to the steering group for approval at G0. The main body takes about 30 minutes
to read; the appendices are for reference.

## What each reviewer is asked to do

| Reviewer | Read | Confirm |
|---|---|---|
| Steering group chair, funding approver | Executive summary, Delivery plan, Costs | The decision sought, the recommendation (accelerated plan) and the funding approach |
| Change authority, CAB chair | Executive summary, Delivery plan | Gates G0, G4, G5 and G6, the non-production-first rule (DEC-27), and the wave and enforcement criteria |
| Architecture forum chair | Scope, Solution design, Appendix 1, [Attachment F](attachment-f-baseline.md) | The design is ready to become the HLD at G1; the proposed decisions DEC-18 and DEC-21 |
| Network architect | Network zones; Sites, HA and load balancing; Appendix 2 | The zone model (Q51), the F5 design (DEC-21, Q52) and the flow matrix |
| Security lead | Ticketing, Security controls, Break-glass tiering, Recording, Risks | The emergency path and session policy (DEC-14), break-glass tiering and internal emergency users (DEC-22, DEC-23), smart-card login and MFA (DEC-29), standing privilege (DEC-24), Tier 0 governance of the consumer pools (DEC-26), the ISM mapping, and the concessions |
| Accreditation authority, per classification | Solution design, Risks, Appendix 2 | That the PROTECTED non-production evidence, with the PVT as a condition, meets your needs for G4 (DEC-27), and your lead time (Q45) |
| Service Operations manager, test lead | Delivery plan, Impact, Resilience and recovery | The acceptance, hypercare and test criteria, and the BAU effort |
| Each workstream lead | Workstream commitments (your row), Appendices 3 and 4; consuming teams also [Attachment H](attachment-h-application-integration.md) | Your commitments and effort, by signing your row before G1 |

## Items the author completes before G0

| Item | Owner | Where |
|---|---|---|
| Phase 0–1 funding envelope and indicative BAU cost | Project manager | Costs; Executive summary |
| Confirm the proposed RTO and RPO targets against the business impact analysis and the existing Vault DR plan | Service Operations manager, with the CyberArk lead | Resilience and recovery |
| Baseline documents and versions (Q15) | CyberArk lead | Requirements and deliverables |
| Accreditation authority for each classification (Q45) | Project manager | Open questions |

## How to respond

Add one row per comment. "Must fix" means you cannot approve without the change.

| Reviewer | Section or figure | Comment | Must fix / Should fix / Note | Author response |
|---|---|---|---|---|
| | | | | |
