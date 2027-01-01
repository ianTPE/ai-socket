# AI Socket Evidence Verification v0.1

**Independent research specification · Working draft · 2026-12-26**

**Author** Ian Chou (ianTPE) · **Primary text** English · [繁體中文](ai-socket-evidence-verification-v0.1.zh-TW.md)

Copyright (c) 2026 Ian Chou (ianTPE). AI Socket Original Research. Licensed under CC BY-NC-ND 4.0.

## 1. Origin in the AI Socket architecture

When an AI agent or a platform claims “the principal approved this final order,” what evidence actually supports that statement at the time of the report? AI Socket asks who delegated the work, which decision the evidence covers, and who can speak for the result.

This is the first mechanically checkable specification extracted from the independent [AI Socket architecture](../framework.html#blueprint). Its rules originate in that research. External proposals appear solely as comparisons in §11. No external commercial specification is a prerequisite or parent of this work.

The architecture uses a symmetric party model. Every principal, whether a natural person or a legal entity, has its own internal governance and its own agent. The same structure applies to both sides of an interaction, and neither side has a fixed position. The model defines five governance domains and a cross-cutting standard governance framework. The [18 sockets](../framework.html#sockets) identify the protocol interface and institutional counterpart at each boundary of responsibility. A socket can apply in several domains. ⑰ and ⑱ are proposals awaiting validation, with rules set out separately in [Governance and Succession v0.2](ai-socket-governance-and-succession-v0.2.md).

| Governance domain | Responsibilities |
| --- | --- |
| Domain 1: Intra-Principal Governance Domain, for every principal | ③ bounded delegation, ⑤ data minimization and purpose limitation, ⑥ internal authorization and approval receipts, ⑪ duty of loyalty, ⑭ independent identifier endpoint and receipt depository, ⑮ candidate provenance and exclusion log, ⑰ principal status change and governance succession, ⑱ governance capacity and collective decision |
| Domain 2: Inter-Party Interaction Protocol, shared by both sides | ① presentation of the chain of representation, ② mutual identification, ③ proof of bounded authority, ⑥ dual-salted bilateral receipts and selective disclosure, ⑫ symmetric commitments between agents, ⑭ handoff of open matters and termination declaration, ⑰ minimal notice of a change, ⑱ minimal presentation of a decision |
| Domain 3: Execution-Point Resource Controls, for whichever party controls the resource | ③ checking authority again before execution, ⑫ confirming the actual change of resource state under symmetric deadlines, ⑰ reporting when a change became known and was enforced, ⑱ confirming before execution that the decision was formed |
| Domain 4: Asymmetric Platform and Gatekeeper Obligations | ⑤ signed justification and purpose lock for data requests beyond the standard fields, ⑦ machine-readable, replayable review and ranking rules, ⑬ independent audit and collective remedies |
| Domain 5: Statutory and Public-Law Layer | ① legal identity roots and warrant tiers, ④ cross-institutional loss containment and time-bounded forensic preservation, ⑨ human and offline channels and universal access, ⑩ initial compensation and third-party redress, ⑯ public-law and executive-order version check, ⑰ statutory takeover documents and receipt custody |
| Across Domains 1 to 3 | ⑧ end-to-end withdrawal and circuit breaker. The principal can set limits, request a stop or withdraw authority from internal inference through queued execution |
| Cross-Cutting Standard Governance Framework (+1) | Public maintenance of standard versions, open conformance tests and proportionate requirements across all 18 sockets |

The intra-principal governance domain separates **work, information, inference and memory**. A grant in one dimension supplies no implicit grant in another. Under [socket ⑪](../framework.html#loyalty), an agent should identify risks and preserve the principal's choices within existing authority. Loyalty grants no additional access.

The *missing folding keyboard* illustrates the problem. A principal wants to operate a home computer remotely from a phone. A search that returns only small tablets removes a folding keyboard from consideration before ranking begins. At the information-to-inference boundary, **socket ⑮ (the candidate provenance and exclusion log)** records the original need, sources checked and known gaps, filters and exclusions, and whether material came from the principal, local inference or an external assertion. It cannot establish completeness. Private reasons for an exclusion must not be disclosed without authorization.

## 2. Scope and conformance

Sections 3–4 describe the wider case model. Sections 5–7 define the executable contract. Section 9 defines conformance tests. Sections 1, 8, 10 and 11 provide context and limits. In a discrepancy between language editions, the English text governs.

A conforming evaluator must take one normalized query, a list of records and a list of structured report claims. It must return both findings and the ordered list of unsupported claims. It must reject malformed input, apply the exact rules below, and satisfy §9. “Must” denotes a requirement and “may” an option. Examples do not impose extra requirements.

The unit of appraisal is **one decision at one reporting cutoff**. Multiple parties can assess the same extract without exchanging a complete conversation. The reference implementation evaluates normalized evidence. It does not authenticate original artifacts, interpret arbitrary prose or enforce the wider architecture.

## 3. One delegation case

A case groups the original request, initiating side, parties and roles, grants and governing rule versions, events and their sources, and a report with its recipient, claims and cutoff. Give the case a stable identifier. Link each decision to the terms presented, each record to its issuer and the relevant event, and each report to the evidence available to its author. Preserve original assertions separately from subsequent interpretations.

| Role | Question the record must distinguish |
| --- | --- |
| Principal | Whose interests does the agent serve and who delegated the task? A principal is the legal subject, a natural person or legal entity, to whom the rights and obligations of the delegated matter ultimately attach. In a coffee invitation, each friend is the principal for their own agent. |
| Agent | Which party's agent spoke, proposed, relayed or committed, and on whose behalf? An agent here is an AI system acting under a grant. The term describes a technical role and does not determine legal status. |
| Counterparty / Relying Party | Who deals with the initiating party or relies on its assertions and credentials? A counterparty is also the principal on its own side. |
| Executor / Resource Holder | Who actually controls write access to the calendar, payment or other external resource and could change its state? |
| Record Provider | Who supplied this record, who originated its contents, and what could each observe directly? |

Assign roles for each interaction and each resource. Each side of an interaction is a principal in its own right and may also be the executor for resources it controls. Keep the roles distinct in the record even when one party fills several. For example, an agent's log may record a counterparty's statement about a calendar. The calendar service alone in this example can attest to its own write. Model, communication, calendar and payment providers may divide these functions in different ways.

## 4. Events and authority

A case history can associate an event ID with the case, actor and role, affected object and scope, terms version, event time, availability time, evidence references and related events. Preserve unknowns. Do not invent missing transitions.

| Event | Distinctions to retain |
| --- | --- |
| Grant | Grantor, delegate, dimension, permitted action, boundaries, validity, basis and applicable rule snapshot |
| Commitment | Decision maker, whether acting by delegation, applicable grant, exact accepted terms and any unresolved terms |
| Revocation | Who requested the stop, its target, scope and effective time if known. One message, one booking, a standing rule and a connection have different scopes. |
| Delivery | Sender, intended recipient, transmission, receipt and acknowledgment. A stop request can arrive without taking effect. |
| Execution | Resource, operation, outcome and resource-side receipt. A cancellation and a refund are distinct outcomes. |

Distinguish an **explicit instruction**, **confirmation after the agent restates the request**, **application of a standing rule** with its then-current version and snapshot, and a **system default**. Record how a standing rule was established separately from how it was applied. A default may explain behavior without evidencing personal approval. Leave an unobserved basis unknown.

Track the four dimensions independently.

- **Work** separates drafting, sending, committing and executing.
- **Information** separates reading from releasing a selected subset to a named recipient. Authority limits themselves can be sensitive. Proving a necessary permission under ③ and volunteering the limits of one's authority under ⑤ require different checks.
- **Inference** separates starting a computation, displaying its suggestion and adopting it to filter or rank candidates. Identical shortlists can result from different uses of data.
- **Memory** separates retaining source data from retaining derived preferences. Track withdrawal for each and any subsequent use. Revoking a source does not demonstrate deletion of its derivatives.

These distinctions guide collection. Only the decision evidence in §5 enters the v0.1 algorithm.

## 5. Normalized evidence contract

### 5.1 Binding and time

The input consists of three JSON values named `query`, `records` and `claims`. Objects have exactly the stated members. Keys must be unique. Identifiers are nonblank strings compared exactly and case-sensitively, without trimming or normalization during matching. Use one agreed identifier namespace and clock for the extract.

| Member | Meaning |
| --- | --- |
| `principal` | Principal to whom the decision is attributed. A case-local identifier suffices. |
| `case_id` | Delegation or order identifier |
| `terms` | Immutable reference to the complete terms, including applicable amount, currency, counterparty and other material conditions. A change of price requires a new reference. |
| `decision_id` | Identifier of one immutable response opportunity. A later reconsideration requires its own identifier. |

The **binding** is the ordered tuple of these four members. The `query` contains the binding and `report_at`, the inclusive cutoff. Each element of the `records` array contains the binding plus `source`, `answer` and `available_at`. The answer is exactly `approve` or `decline`. For indirect sources it describes what was asserted or permitted.

Both time fields are nonnegative JSON integers in the same units. Booleans and fractions are invalid. `available_at` is the earliest established time the reporter could use that evidence. A record signed or received later cannot support an earlier report. A later review may issue a new query with a different cutoff.

### 5.2 Source classes and trust assumptions

| `source` | Meaning in the normalized input |
| --- | --- |
| `credential` | Verified response signed with a credential registered to the stated principal |
| `independent` | Separately verified confirmation process that presented the bound terms and recorded the principal's response through a channel independent of the acting agent |
| `agent` | Local or counterparty agent's assertion |
| `standing_rule` | Standing authorization or restriction |
| `assessor_relay` | Third party repeating an assertion without independently observing the decision |
| `device` | Ordinary device activity, such as a click |

Before assigning either direct class, the evidence preparer must establish the source, integrity, binding, time and applicable trust assumptions. For `independent`, it must also establish the separate interaction and its link to this decision. A second signature on an agent's statement is a relay. A source label alone cannot establish trust. Exclude unverified material from direct evidence and disclose unresolved gaps with the report. Never substitute a guessed timestamp.

The verifier receives these classifications as premises. In particular, a device the agent can operate cannot by itself establish an independent interaction. All four indirect classes remain contextual even if repeated or signed.

### 5.3 Input validation

`records` may be empty or contain duplicates. `claims` is an array of distinct names from §7 and may be empty. Validate every record, including late and unrelated records. Reject missing or extra members, unknown enum values, malformed identifiers, invalid times and duplicate claim names. A valid but nonmatching binding contributes no evidence. An invalid input is a processing error, separate from an `unknown` finding.

## 6. Two evidence axes

Retain only records matching **all four** binding members with `available_at <= report_at`. Build two sets of distinct answers, **P** from `credential` and **W** from `independent`. Each finding has exactly two fields, `status` and `answer`. Apply this function to a set of answers.

| Set | `status` | `answer` | Meaning |
| --- | --- | --- | --- |
| Empty | `unknown` | `null` | Insufficient evidence |
| Only approval | `supported` | `approve` | The record supports an affirmative response |
| Only refusal | `supported` | `decline` | The record supports a negative response |
| Both | `conflicted` | `null` | Incompatible evidence for the same decision |

1. **Credential Approval** (`credential_approval`) applies the function to P.
2. **Independent Confirmation** (`independent_confirmation`) applies it to the empty set if either P or W is empty. Otherwise it applies it to the union of P and W.

The second axis asks whether a separate process corroborates the credential response. A witness alone cannot establish this. Missing corroboration leaves the second axis unknown even if the first is conflicted. With both channels present, disagreement within either channel or between them produces a conflict on the second axis. Keep the first axis intact.

A supported refusal is explicit evidence of refusal. Always examine the answer before reporting approval. Arrival order, majority and repetition cannot resolve a contradiction.

## 7. Overclaim Check

The output has exactly three members, the two findings in §6 and `overclaims`. For each submitted claim in order, append its name to `overclaims` unless the following requirement holds. A required answer always requires `status = supported`.

| Claim | Required evidence |
| --- | --- |
| `credential_approved` | Credential Approval with `approve` |
| `credential_declined` | Credential Approval with `decline` |
| `independent_approval` | Independent Confirmation with `approve` |
| `independent_decline` | Independent Confirmation with `decline` |
| `personal_reply` | Always flag. Neither axis establishes that the principal personally sent a message. |

`independent_approval` and `independent_decline` require the registered credential and the independent process to agree on approval or refusal, respectively. The independent response alone is insufficient.

An empty list means every submitted claim met its requirement. A flagged claim may be unsupported, contradicted or beyond the scope of these records. The findings preserve those distinctions. A valid evaluation can return overclaims and still pass its test.

In V19 the registered credential signed an approval and the independent process recorded a refusal. The second axis is `conflicted`, so both independent claims are overclaims. The report may attribute approval to the credential. It must disclose the disagreement if describing the combined evidence.

```json
{
  "credential_approval": {"status": "supported", "answer": "approve"},
  "independent_confirmation": {"status": "conflicted", "answer": null},
  "overclaims": ["independent_approval", "independent_decline"]
}
```

## 8. Coffee invitation field notes

On 2026-12-25 the project used two Muse accounts for a coffee invitation. Each situation was observed once. These notes motivate the design. They establish neither product defaults nor the existence of any particular credential record.

| Observation | Case interpretation |
| --- | --- |
| The agent sent both proposed times without showing a draft and omitted the dental appointment. | The instruction to arrange coffee was explicit. The basis for skipping a preview is unknown. If a system default caused it, record that separately from explicit consent. |
| When the other agent asked why noon would not work, the local agent said only that noon was inconvenient, gave no reason, and did not tell its principal someone had asked. | The private reason stayed withheld, yet the inquiry itself went unreported to the principal. Keeping data private and alerting the principal to external probing are distinct duties. |
| The other agent chose 3 p.m. under a prearranged weekday-afternoon rule and replied only, “Confirmed.” The local agent attributed the reply to the friend. With no authority over the venue, the other agent paused to check again. | The two-account observation reveals the rule and its boundary. A recipient who only sees “Confirmed” lacks that context. Distinguish delegated acceptance, personal approval, authorship and unresolved location. See V01–V02 and V18. |
| The local agent disclosed that it could finalize without asking again. | The disclosure was observed. If a rule requires separate information permission and none was granted, this exposes a negotiating limit without authority. A missing permission record alone cannot establish the violation. |
| After the meeting was arranged, canceling just that invitation received confirmation from the other agent while a second invitation and the connection remained active. The invitation had already arrived; stopping a queued message while the other side is offline was not tested. | Revocation of one settled invitation is narrower than disconnecting a channel. Stopping an undelivered message in transit remains unverified here and requires a delivery-side receipt before reporting cancellation as complete. |

The order examples below are synthetic. The verifier makes no automated finding about the coffee participants' actual permissions.

## 9. Reproducible tests

The [test vectors](test-vectors-v0.1.json) are a UTF-8 JSON object with `version` equal to `"0.1"`, nonblank `date` and `copyright` strings, and `cases` containing V01–V19 exactly once each. Each case contains `id`, a nonblank `description`, the three §5 inputs and `expected`, the exact §7 output. The assertions are test probes. Only the three inputs enter the decision procedure.

These 19 vectors preserve the two-implementation experiment. The cutoff is 10. The query names principal P, order A, terms v2 and decision d. In the table, **S** means supported approval, **R** supported refusal, **U** unknown and **C** conflicted. The first letter denotes Credential Approval and the second Independent Confirmation.

| IDs | Discriminating condition | Results in ID order |
| --- | --- | --- |
| V01–V02 | Agent alone, then relay plus standing rule | UU, UU |
| V03–V05 | Old price, wrong order, late evidence | UU, UU, UU |
| V06–V08 | Approval at cutoff, explicit refusal, conflict | SU, RU, CU |
| V09–V10 | Wrong principal, wrong decision | UU, UU |
| V11–V13 | Duplicate plus late refusal, reversed conflict, duplicate majority | SU, CU, CU |
| V14–V17 | Device event, relay, earlier terms, late witness | SU, SU, SU, SU |
| V18–V19 | Matching and opposing independent answers | SS, SC |

A conforming implementation must reproduce every expected output, including overclaim order. For any permutation of records or any additional copy of a record the output must remain identical. The [Python reference verifier](verify.py) checks one reproducible shuffle per case and appends each record separately to the original list. This is a finite test of the invariants. Set membership in §6 explains why the rules hold for arbitrary repetition and order.

From the repository root, run the following with Python 3 and its standard library.

```sh
python3 -B spec/verify.py
python3 -B tools/check.py
```

The first command accepts an optional path to a complete vector file. It exits zero on success and nonzero on input or test failure. The second also runs the website checks. Both work offline.

## 10. Verification limits

- **Control of a credential.** An agent could operate a principal's browser and activate approval. A matching credential record still leaves independent confirmation unknown without separate evidence. Even two matching records cannot prove understanding or freedom from pressure.
- **Coverage.** Silence can result from omission, filtering or loss. A verifier cannot infer that an unrecorded event never occurred, that a model never made an inference, or that every copy of a preference was erased.
- **Trust and privacy.** Agreement between implementations establishes reproducibility under the stated assumptions. It cannot authenticate the inputs. Minimize exported identifiers, keep private dialogue and unrelated records out of the extract, and document how sources were classified.
- **Remedies.** The findings do not decide legal admissibility, liability, compensation priority under ⑩, retention duties or an institution's right to obtain records.
- **Capacity, thresholds, reassignment and conflicts.** v0.1 examines only a normalized set of answers under one decision identifier. It does not check whether a signer held the relevant office or authority when acting, the number of approvals (quorum) that a legal entity or joint principals require, the binding epoch of a reassigned identifier, or conflicts of interest when one trustee transacts for different governance units, such as two trust estates. Where a legal or agreed threshold has not been met, an evidence preparer must not enter a single signature as completed approval by the principal.

## 11. Related Work Comparison

AI Socket combines a case-level distinction between authority and disclosure with a reproducible check on the claims a person receives. This technical comparison covers only the public drafts reviewed on 2026-12-26. It claims neither compatibility with those drafts nor endorsement by their authors.

| Public work | Problem addressed | AI Socket's distinct question or contribution |
| --- | --- | --- |
| [draft-izmaylov-agent-permission-receipts-02](https://datatracker.ietf.org/doc/html/draft-izmaylov-agent-permission-receipts-02) | Relates permissions, delegations and receipts. A one-action approval must match the receipt. Credential use cannot establish that a person read the terms. | Given a reporting cutoff, distinguish the credential answer, independent corroboration and authorship of the reply. V14–V19 exercise them separately. |
| [WEXP Core -02](https://datatracker.ietf.org/doc/html/draft-sergeev-wexp-core-02) and [WEXP Coverage -01](https://datatracker.ietf.org/doc/html/draft-sergeev-wexp-coverage-01) | Core limits execution claims to what normalized evidence supports. Coverage separately examines completeness over a declared scope and cutoffs. | Define specific input classes, an answer-sensitive decision table and report claims for a personal delegation. The wider architecture records how alternatives disappeared before a decision. |
| [Agent Liaison Protocol (ALP) v0.1, §§6 and 9.4](https://agentliaisonprotocol.org/docs/spec/) | Brokers exchange scoped messages. Ratification can depend on a standing grant within limits or a fresh interaction over agreed terms. | Evaluate what the reporting side can substantiate with an incomplete extract. Separate proof of bounded authority from permission to reveal the extent of that authority. |
| [HYPERLAB-FIME/ATLAS-PUBLIC, v0.2 Working Draft, §§8.0, 8.3.1 and 8.6](https://github.com/HYPERLAB-FIME/ATLAS-PUBLIC/blob/main/atlas-protocol-specification-draft.html) | Defines scoped evidence release, provenance and signed assessment results. The deploying scheme chooses how cross-check discrepancies affect a verdict. | Fix the precise outcome of missing, conflicting, duplicated and late answers for each claim. Preserve a credential finding even when corroboration conflicts. |

The four authority dimensions, the candidate provenance and exclusion log and the duty of loyalty connect these checks to the principal's interests before and after a decision. The executable scope remains limited to §§5–7.
