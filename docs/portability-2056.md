# Will your calendar still work after a change of custodian in 2056?

[繁體中文](portability-2056.zh-TW.md) · **Author** Ian Chou (ianTPE) · 2026-12-28 · Working research note (uses 2056 as an initial 30-year horizon, rounded to 2060 on the main site) · [Reproduce the experiment][lab]

Copyright (c) 2026 Ian Chou (ianTPE). AI Socket Original Research. Licensed under CC BY-NC-ND 4.0.

## 1. What did the completion notice establish?

Imagine that in 2056 you schedule six meetings for a neighborhood book club. The venue closes for repairs on the third date, so you cancel that meeting. You change custodians and keep your AI agent. The new custodian shows you a successful restore. Your agent says the club still occupies the room that week.

Should you ask for another backup or ask the calendar software provider to check how it handles cancellations? Even if the slot is free, may the agent book it on your behalf?

**A candidate rule for a completion notice is to name the object and the scope of the claim.** Receiving a file, restoring a version, interpreting a feature correctly and having permission to use data each require different evidence. Even with all four, booking the room requires separate authority.

This note continues the [30-year adoption study](../framework.html#adoption) and [architecture stress tests](architecture-stress-test.md). The year 2056 is a thought experiment. Over three decades, providers may disappear and today’s formats, products and accounts may fall out of use. The time horizon imposes no retention period on personal data. The hypotheses below leave [v0.3](../spec/ai-socket-data-custody-and-portability-v0.3.md) unchanged.

## 2. Questions prompted by current implementations

This desk review covers public documentation consulted on 2026-12-28. No accounts were tested. Features, plans, availability and documents can change. The rows describe different operations and cannot support a product ranking.

| Observation | Scope of the documented result | Follow-up question |
| --- | --- | --- |
| [ChatGPT exports between personal accounts][openai] | An uploaded conversation file can serve as a reference in a new chat. The individual threads are not reconstructed. | Can the user resume a particular original thread at the destination? |
| [Claude memory import][anthropic] | A user can bring in preferences and context. The documentation describes an experimental feature that may omit some memories. | Which items did the destination incorporate? Which await confirmation? |
| [Gemini Apps imports][gemini] | Memory import and chat history import have separate workflows. Imported chats can be continued. | Did the user request preferences, threads or both? |
| [Google Data Portability API v1][archive] | A completed archive job supplies download URLs. The response also describes the export window. | Did the next custodian receive the data for the requested interval? |
| [A2A 1.0 §4.1][agent] and [experimental Tasks in MCP 2025-11-25][task] | A2A reports completion for a particular task. This edition of MCP distinguishes task creation from result retrieval. | Which step was in scope? Who can confirm a separate downstream step? |

Existing task IDs and result retrieval mechanisms are useful starting points. The research questions concern how to match a receipt across services to its originating request and how to identify which uses survive import.

## 3. What could change over thirty years?

This hypothetical history follows one club. The dates give the changes an order. Continuous operation over thirty years has not been tested.

| Setting | Change under test | Question that must survive |
| --- | --- | --- |
| 2026, a new book club | The organizer keeps the data locally and uses an outside agent. | Does permission to check availability extend to saving event details? |
| 2036, a new agent | Data and custodian stay in place. | Who lost read access? Who can follow up on the pending room request? |
| 2046, a new custodian | A local copy exists. The first transfer times out and is retried. | Does the copy at the destination establish receipt on the second attempt? |
| 2056, a new reader | The bytes stay the same. Recurrence handling changes. | Is the cancelled meeting still blocking the room? |
| Any year, a provider closes | The former provider cannot issue a final receipt. | Can a user restore an independent copy while leaving historical delivery unknown? |

This connects proposed cases 16, 17, 18, 19 and 22. The numbers are provisional. The site currently lists fifteen cases. Changes of account holder or shared authority also require checks of the binding epoch, governance unit and effective consent. Old records cannot automatically become current instructions.

## 4. Reproducible counterexamples

The [experiment][lab] uses synthetic data. In the baseline, B can restore version 12. The last independently confirmed deposit names version 12 throughout. The object under test is the original archive. Application interpretation happens after restoration. An isolated test harness exercises the reader independently of the agent’s grant.

The fixture uses [iCalendar EXDATE][ical] for a single cancellation. There are six weekly slots from 4 May 2056 at 09:00 UTC. Excluding 18 May leaves 4, 11 and 25 May and 1 and 8 June. These three recurrence properties are a small fixture. The harness checks only the dates in this window. It does not implement a general calendar importer.

Rows A through I hold the restored bytes constant. The v0.3 `recovery` result is `matched` in those nine rows. The last column concerns only the agent’s use of the separate free/busy view for scheduling. The recipient statement and the purpose-specific test are research observations outside v0.3.

| Row | Change from A | B’s report for this attempt | Purpose-specific test | v0.3 access |
| --- | --- | --- | --- | --- |
| A | Baseline | Received | Five dates, pass | `permitted` |
| B | Reader ignores the exclusion | Received | Six, includes 18 May | `permitted` |
| C | Reader imports May only | Received | Three, June missing | `permitted` |
| D | Receipt belongs to the prior attempt | Unknown | Pass | `permitted` |
| E | Contradictory reports at the same cutoff | Conflicting | Pass | `permitted` |
| F | New authority revision omits the old grant | Received | Pass | `refused` |
| G | Current authority is unverified | Received | Pass | `suspended` |
| H | No use test ran | Received | Untested | `permitted` |
| I | B reports this attempt missing and has another copy of the same version | Reported missing | Pass | `permitted` |

### Five additions after review

The original experiment checked only attempt two and passed a constant version 12 to the reader. The revision reports both the attempts with positive receipts for this request and the specific attempt under examination. Each candidate copy is compared byte for byte with an independent reference for its version. The reader consumes the highest successfully restored copy selected by v0.3. With no usable copy, it skips the test. D now shows receipt of attempt one alongside unknown receipt of attempt two. Even two positive receipts would not establish two executions.

| Row | B’s report or copy | Attempt two | Recovery | Purpose-specific test |
| --- | --- | --- | --- | --- |
| J | B reports receiving version 12 but can restore only version 11, before cancellation | Received | `behind` | Six dates, fail |
| K | Version 11 mislabeled as 12 fails comparison with the reference | Received | `unproven` | Untested |
| L | B reports no arrival yet at time 18 and receipt at time 20 | Received | `matched` | Pass |
| M | Receipt available, no copy to test | Received | `unproven` | Untested |
| N | Receipt has a different content digest. Another copy of version 12 is available. | Unknown | `matched` | Pass |

Both B and J show an extra meeting. Inspect the reader in B and look for a newer copy in J. Reports on a shared clock describe whether delivery had occurred by the observation time. A negative followed by a positive is consistent. A denial after a positive or opposite reports at one instant conflict. Ignore reports beyond the cutoff. Here the digest only matches synthetic content and proves neither source identity nor privacy.

**Three inferences the examples rule out**

- A, B and C have identical archives and permissions. Version comparison alone misses two distinct calendar errors. Counting May meetings alone also fails to distinguish A from C. Both faults are deliberate simulations. Neither is attributed to a commercial product.
- A, D and I yield the same five dates. Successful restoration cannot identify which attempt delivered a copy. Service may continue from another copy when the former provider is unreachable.
- A, F and G pass the same use test. Using data today still requires its own decision. Pause if current authority is unsettled. Refuse when the independently established revision excludes the only grant.

Separating restoration from interpretation depends on the object promised. If the parties defined successful restoration to include correct recurrence handling, rows B and C could no longer supply `restored: true`. A field trial should check whether providers can agree on that distinction before the transfer.

## 5. Candidate interoperability checks

| Question | Minimum evidence to examine | Existing scope and open work |
| --- | --- | --- |
| What did I request? | Principal or governance unit, binding epoch, selected objects, version or cutoff, recipient, agreed purpose and acceptance conditions | ①②③⑤⑭. State the time window the use test covers. |
| Who received this attempt? | Request and attempt IDs, source, destination, object, version, content digest, attributed dispatch and receipt statements, observation cutoff | ⑥⑫⑭. Compare recipient statements by observation time for each attempt. Preserve conflicting reports and leave gaps unknown. |
| What can be restored? | Independent deposit acknowledgment, designated holder and results of an integrity-checked restoration | ⑭ and v0.3 §5. `unproven` leaves permanent loss unresolved. |
| Does the intended use still work? | Agreed test and version, data version, observation window, executor, time and observed result | Candidate for ⑫⑭. Start with pass, fail and untested. Make no general compatibility claim from a limited test. |
| Who may use it now? | Authority established outside the backup, actor, action, object, purpose, recipient and time | ③⑤⑧⑭ and v0.3 §4. Check permission to present, store and use separately for the outgoing party, recipient and agent. |
| What remains open? | Pending commitments, former provider’s account of when access stopped, counterparty confirmation | ⑧⑫⑭. Attribute unilateral statements. Distinguish cessation of access, deletion and absence of undisclosed reads. |

First test two additions to existing sockets. Match a recipient statement to a specific transfer attempt. Let applications report the outcome of a test for an agreed use. Neither proposal needs a global personal identifier. Limit disclosure to relevant fields. Tests may run locally with only a scoped result leaving the device. Receipt, restoration and access can be checked in parallel. A defunct provider should not have to come online for another copy to be useful.

Proposed case 22 asks how far the handoff went after a request number was issued. Seek separate evidence of acceptance, preparation, dispatch, receipt and restoration from the two parties. Silence establishes only the absence of an observed reply by a cutoff. Missing fee records establish neither free service nor a debt. v0.3 does not implement that workflow. Three related limits matter.

- **Custody alone (15).** Storage permission confers no read permission. Missing access logs cannot exclude unrecorded reads.
- **Two brands (20).** A `no_match` finding under v0.3 §6 applies only to the supplied disclosures. [I04 and I05][vectors] have identical inputs, allowing for an undisclosed relationship.
- **Shared family data (21).** Required consent must be checked externally. The verifier can suspend access while authority remains unsettled. It cannot determine who speaks for the family.

## 6. A worksheet for product observations

Use entirely fictional material. Import records in one run, then test authority separately. Send no real invitations or orders.

| Observation | What to record |
| --- | --- |
| When and where? | Date, product, model or interface version, plan, region and device. Distinguish documentation from direct observation. |
| What did the user request? | Separate reference material, editable reconstruction, adoption of preferences and resumption of work. |
| What changes in one run? | Vary a cancellation exception, one grant or one recipient, one at a time. |
| What does each party claim? | Original request, provider response, destination observations and user-exportable evidence. Note missing records. |
| What could the user do? | Compare results against expectations written in advance. Separate untested, unsupported and insufficient evidence. |
| What would justify a revision? | If identical exchangeable evidence supports two situations that require different next steps, identify the missing distinction and repeat the test in another domain. |

Copy this record for each observation. Retain the original instructions and observed results with any personal data removed. If an operation is unavailable, document the scope.

~~~text
Date, product, version, plan and environment
Source (documentation or direct test) and link
Fictional setting and user goal
Original prompt, control and only variable changed
Expected result, observation window and cutoff set in advance
Source response and record ID
Destination response and record ID
Function observed and separately checked current authority
What remains unknown, who could answer and with what evidence
~~~

**Follow-up experiment** in the [cross-agent task continuity draft](agent-continuity-v0.4.md). An agent files a claim and closes before receiving a reply. Its successor has the previous receipt. Should it check that claim or file another? Try reusing a stable request ID and status lookup if the workshop platform supplies them. Drop redundant fields if two independent implementations distinguish the cases with existing messages. Consider a new socket only when an unassigned responsibility persists across domains.

## 7. Reproduction and limits

Run from the repository root. The first command uses only the Python standard library. The second checks ten v0.3 expectations independently with the existing Node.js implementation.

```sh
python3 -B docs/experiments/portability_2056.py
python3 -B docs/experiments/portability_2056.py --queries | node --input-type=module -e '
import {readFileSync} from "node:fs"
import {deepStrictEqual} from "node:assert/strict"
import {evaluate} from "./spec/verify_v03.mjs"
const pairs = JSON.parse(readFileSync(0, "utf8"))
deepStrictEqual(pairs.length, 10)
for (const [query, answer] of pairs) deepStrictEqual(evaluate(query), answer)
console.log("10/10 v0.3")
'
```

The two implementations agreed on ten v0.3 inputs, four synthetic and [six existing cases][vectors]. The experiment also runs fourteen combined scenarios. Recipient matching is checked with nine single-field substitutions, a sender-only claim and an empty record. These deliberately chosen examples cannot estimate failure rates.

With [python-dateutil][dateutil] installed, optionally run `python3 -B docs/experiments/portability_2056.py --dateutil`. Version 2.9.0.post0 was used to cross-check recurrence expansion. Both paths share the fault injection, so only the date expansion has an independent check. The experiment does not test live transfers, signatures, provider honesty, time zone changes or three decades of retention. Passing any finite probe leaves other future uses open.

[agent]: https://a2a-protocol.org/v1.0.0/specification/
[task]: https://modelcontextprotocol.io/specification/2025-11-25/basic/utilities/tasks
[archive]: https://developers.google.com/data-portability/reference/rest/v1/archiveJobs/getPortabilityArchiveState
[openai]: https://help.openai.com/en/articles/9106926-transfer-exported-conversations-between-chatgpt-accounts
[anthropic]: https://support.claude.com/en/articles/12123587-import-and-export-your-memory-from-claude
[gemini]: https://support.google.com/gemini/answer/16868299?hl=en
[ical]: https://www.rfc-editor.org/rfc/rfc5545.html#section-3.8.5.1
[dateutil]: https://dateutil.readthedocs.io/en/stable/rrule.html
[lab]: experiments/portability_2056.py
[vectors]: ../spec/test-vectors-v0.3.json
