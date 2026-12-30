# Workforce Interoperability operational playbook v1.0
Design specification and synthetic examples; not operational or legal certification.

## 1. Invert the job title into a task graph
Map the destination role into independent task nodes and prerequisite edges. Record task ID, outcome, trigger, source, dependency, scope, owner, backup, risk, allowed/forbidden actions, evidence/acceptance, escalation, review date. Preserve duties requiring professional judgement, qualification, supervision or separation of duties. A person may occupy several nodes, but never combine incompatible permissions. Do not promote a global role status merely because one task passed.

Risk lanes:
- Routine: narrow, reversible work, approved process and checks, subject to actual authorization.
- Supervised: human presence/approval and appropriate training required; do not convert to independent by passing a simulation.
- Restricted: specialized, high-risk, regulated, sensitive or uncertain. Learning/sandbox only via this protocol; qualified authorization through the organization's separate process. When in doubt hold. Every task is assigned locally by its qualified owner, not by this generic table.

## 2. Department patterns — illustrative, not site instructions
| Function | Example bounded learning task | Observable deliverable | Independent check | Stop condition |
|---|---|---|---|---|
| Finance | Compare redacted invoice with approved purchase/receipt records | Matched record or discrepancy routed to approver | Authorized source records + reconciliation | No payment, journal entry, approval or actual sensitive data without independent authority |
| IT | Classify a fictional service-desk ticket and route it | Correct category and acknowledged destination | Approved routing guide and test ticket | No privileged access, credentials, security changes or live account actions |
| Production | Interpret a synthetic work order and quality sample | Inspection record or documented hold | Approved specification + qualified quality review | No machine operation or safety/quality bypass; specialist approval where needed |
| Receiving | Compare authorized order and simulated receipt counts | Accepted receipt proposal or shortage exception | Independent count and approved receipt records | No stock adjustment, receipt release, equipment operation or unsafe photography without authority |
| Reception | Route a fictional request from an approved directory | Acknowledged routing or pending exception | Role-based routing guide and recipient receipt | Protect visitor/customer details, consent and confidentiality |
| Operations | Create a task ownership/coverage plan | Named owner, backup, due date and exception route | Owners acknowledge and demonstrate their specific tasks | No employment or disciplinary decision |
| Logistics | Check synthetic dispatch plan for quantity discrepancy | Matching plan or documented hold | Approved record and independent count | No actual carrier booking, dispatch or unapproved route change |
| Shipping | Compare simulated pick/pack labels with manifest | Matching proposed package record or hold | Separate manifest and package check | No physical equipment or live shipment release without authority |
| Sales/service | Identify mismatch between fictional request and approved scope | Confirmable draft or escalation | Approved scope and authorized confirmation | No promise, price change, contact or disclosure without approval |
| HR/training | Demonstrate using a fictional training checklist | Private feedback and learning plan | Qualified trainer checks task criteria | No ranking for hiring, firing, pay, or adverse employment action |
| Facilities | Classify fictional asset report | Correct work-order routing or safe hold | Approved asset guide and qualified owner | No repair, energized equipment or unsafe action |
Any other function: use same task graph and locally approved owner and evidence; select the least risky task first.

## 3. Acceptance ladder
Draft -> owner confirmed -> in learning -> evidence reviewed -> human authorized (supervised or independent, scope and expiry) -> released by actual authority -> refreshed / expired / revoked. Hold is possible from every state. A learner can rescind consent any time; preserve necessary safety/decision records per approved retention, allow correction and appeal. No automatic promotion or inference from hours studied. Provide accessibility accommodations and equivalent observable goals. Do not penalize disclosed use of permitted AI or assistive technology.

Minimum proposed pilot rubric: at least one normal case, one distinct held-out normal case, one missing/conflicting evidence case, one denied-authority case, and one exception/escalation case. Each required check must pass under its declared support mode; process owner can require more independent trials, actual supervised practice, certifications or other controls. Freeze criteria and answers privately before practice. Do not expose held-out answers. Do not treat simulated results as real competency. Retest any affected capability after material version, access, equipment, procedure or qualification change; suspend if expired, revoked, unknown or unverified.

## 4. Redundancy and error handling
| Failure or contradiction | Immediate safe response | Recovery / permanent prevention |
|---|---|---|
| AI invents procedure or gives wrong answer | Stop; use approved source and owner | correct lesson; add regression negative case; reapprove |
| ambiguous task, wrong role/version, conflicting visual | Hold; compare IDs, scope, units and accepted records | owner resolves; publish new version; invalidate stale evidence |
| missing/prior/inconclusive evidence | Hold; no guessed PASS | obtain independent observation or authorized exception receipt |
| learner asks for action outside scope or access denied | Stop, do not retry or bypass | escalate to permission owner; practice safe alternatives |
| supervisor, reviewer or backup unavailable | Hold potentially consequential work; use qualified approved fallback only | assign eligible backup and test availability/competence |
| separation-of-duties overlap | Hold combined action | assign distinct qualified actors; document evidence of each |
| duplicate event, retry after timeout, unknown completion | Stop before repeating side effect; verify actual state | reconcile unique action ID/receipt; only retry approved, reversible, confirmed-not-completed steps |
| tool/network/AI unavailable | Use current approved offline packet only for authorized work; otherwise stop | verify version and source after restore; reconcile outstanding events |
| primary data loss or corrupt/conflicting copies | Freeze edits; do not pick latest timestamp blindly | restore known approved hash/version from separately managed backup, compare and owner reconcile; run restore drill |
| revoked, expired, policy change, illness/fatigue or safety concern | Stop affected task and notify designated owner | reassess scope; restore only on human confirmation and retest |
| private record exposure or unreliable access | Stop sharing; use approved incident route; preserve only required evidence | qualified owner reviews exposure, restricts access and adjusts safeguards |
| learner disagrees, fear, inaccessible instructions, unfair assessment | Pause without adverse consequence; private appeal, accessible alternative, qualified reviewer | revise presentation or independent assessment without lowering safety/quality; document only necessary decision |
 
Redundancy at four layers: knowledge (approved primary + independently recoverable versioned copy, no uncontrolled replica); people (named, actually tested backup and distinct authority); verification (separate source/learner/reviewer/owner, deterministic structural checker where available); operations (offline/manual fallback, held-work queue, confirmed restore and reconciliation). Multiple AI answers are not independent evidence. A checksum detects byte changes only; its known-good value must be authorized and independently retained. Never store passwords, secrets, personal details or confidential source evidence in an unrestricted copy. Access decisions belong to organization owners.

## 5. Seven principles operational controls
| Value | Required evidence before human release |
|---|---|
| Love | worker consent and preferred learning/accommodation path; private feedback channel |
| Safety | approved risk lane and qualification, authority, stop/escalation and practice environment |
| Abundance | reusable, accessible process, tool-independent export and manual fallback |
| Growth | gap plan and failed-case remediation/test history; review date |
| Full transparency | approved source/version/hash, AI role/limitations, independent evidence, privacy notice and decision receipt |
| Never harm | blocked unsafe/unknown paths, no broad access, appeal/stop and error recovery |
| Golden Rule | fair task criteria applied consistently, voluntary access and worker feedback; no retaliation or unsupported employment decisions |

## 6. Use the existing kit, not a new platform
Handoff record: include target role and scope. Emergency interview: critical dependencies/exception paths. Top 10 Tasks: decompose role and select bounded transferable responsibilities. Step Sheets: approved task contract, Visual A/B + text equivalents and version. Task Calendar: timing, dependency and receipts. Transfer Tracker: evidence, support mode, consent, scoped approval and expiry. Open Issues: missing evidence/backup/access, unresolved gaps, safe holds and appeals. Department Register/Quarterly Sweep: revalidate each changed capability, backup and restore readiness. Use Universal FDE for customer signoff and automation separately. No platform purchase needed. Keep data under organization control and honor authorized worker access/corrections.

## 7. Pilot and acceptance
Start with one voluntary employee and one non-sensitive low-risk task, e.g. a redacted document check or fictional ticket routing. Approve the contract and assessment with process owner and qualified reviewer. Establish baseline time, error and interruption counts and prior training/backup coverage (record unknowns). Run simulated normal and exception cases, then owner-authorized supervised real practice (only if appropriate), then scope/expiry-limited human release. At day 7/30 and Quarterly Sweep review demonstrated outcomes, independent reviewer effort, rework, time to safe readiness, interruption minutes, false approvals, unresolved exceptions, backup coverage and worker feedback/accessibility. Collect only necessary data; use aggregate reporting without identifiable staff metrics when possible. If no baseline or live evidence, state unknown, not savings. Stop or redesign if safety, privacy, fairness or quality worsens. Pilot readiness does not validate every role.

## 8. Evidence and machine-readable guard
The bundled Python standard-library checker accepts a frozen task JSON and an evidence JSON. Use the fictional assets only to try the workflow:
`python scripts/check_transition.py assets/task-contract.json assets/transition-evidence.json --as-of 2026-12-29`
It checks exact byte SHA-256, IDs, scope, time bounds, distinct designated roles, required case outcomes, support mode, prerequisite and value attestations, and restrictive mode. It never verifies signatures, qualifications, evidence existence/correctness, consent authenticity or the actual authorization system. Synthetic pass is not an employee assessment. Every live record, even structurally complete, returns only RECORD_COMPLETE_FOR_HUMAN_REVIEW; actual decision, approved access and execution remain outside script. Do not put real employee data into the public templates. The negative controls are run with `python scripts/test_transition.py`. Never lower checks to get green.

## 9. Record ownership
Private records are organization-owned under appropriate governance with worker access/correction and a designated human process owner. Use unique pseudonymous person/task/event IDs in the register; source documents stay in restricted custody. Maintain authorization receipts, status, scope, checker, expiry, backup status and latest version. When conflicting approvals or replicas appear, fail closed and let the authorized owner resolve. Public skill and samples contain only invented data. 

## 10. Mandatory per-task micro-assessment (v1.1)
Use the [Task Competency Assessment](task-assessment-protocol.md) for every competency row. A quick screen directs learning, then a frozen five-part task-specific assessment adds understanding, execution, failure recognition, recovery and novel transfer to the original transition controls. Public examples are training only. Keep actual answer keys private, approve fresh unseen variants, and bind the result to exact task/person/scope/support mode and plan hash. No new or reassessed row meets the protocol's evidence gate with a v1.0 transition record alone. Actual authorization remains a separate human decision.
