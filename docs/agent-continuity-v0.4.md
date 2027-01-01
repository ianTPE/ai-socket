# Your AI agent changed. Should the new one send the request again?

[繁體中文](agent-continuity-v0.4.zh-TW.md) · **Author** Ian Chou (ianTPE) · 2026-12-28 · Cross-agent task continuity and follow-up · Working research note (uses 2056 as an initial 30-year horizon, rounded to 2060 on the main site)

Copyright (c) 2026 Ian Chou (ianTPE). AI Socket Original Research. Licensed under CC BY-NC-ND 4.0.

## 1. The missing workshop refund

In [Case 06](../questions.html#handoff), you cancel a photography workshop. The firm handling your refund closes. The course platform refuses to deal with your new agent. A useful update would be “The platform wants a manual review. The refund decision is still unknown.” If the agent records a rejected refund instead, it might stop pursuing the claim.

Change one condition. The platform accepts inquiries from your new agent, and you authorize it to act. At nine o’clock these two histories look identical.

| Time | First history | Second history |
| --- | --- | --- |
| 08:59 | The old agent sends request E. No reply arrives. | Same |
| 09:00 | The platform finds no record of E. | Same |
| 09:01 | The original request is lost. | The request arrives late. The platform accepts it. Its reply is in transit. |
| 09:02 | The new agent has only the 09:00 result. | Same |

**A lookup that found nothing at nine cannot justify a retry on its own.** The new agent needs to know how the service handling the refund will treat the two requests if both arrive. If that is unclear, take the known deadlines and missing replies to the principal or a human reviewer.

Try the same question with the [book club calendar](portability-2056.md). The third week really is free. The previous agent had already sent a room request. The calendar event ID identifies an event. Can anyone match it to the venue’s booking record? If the venue has reserved a room, the new agent should follow up on that booking to avoid reserving a second room.

**Who agreed to check again on Friday?** Agent A passes the refund file to B. B agrees to follow up, then ends its assignment when you switch to C. C acknowledges receipt of the file and has permission to look up the refund. You have evidence of delivery. You still need C’s acceptance before you can say that C agreed to check on Friday.

This study checks records against supplied permissions, times and service commitments. It does not set deadlines, assign legal duties or decide liability. The programs send no requests or reminders.

## 2. What needs to travel with the task?

In this study only the agent changes. The principal, the identity binding epoch and the service performing the operation stay the same. Thirty years from now, a successor should still be able to identify **the same outstanding obligation** without retaining thirty years of conversations.

| Question | Minimum information to exchange | [Existing sockets](../framework.html#sockets) |
| --- | --- | --- |
| Who is represented? Who can answer? | Principal, binding epoch, service, current agent and the party able to attest to each step | ①② |
| Which request? How many attempts? | An ID agreed before the first send, the operation, target and terms. Each send carries the agent ID, local attempt number, the request or replacement ID it used, source, occurrence time and time of knowledge | ⑥⑫⑭ |
| What can the successor do now? | Separate permission to query and submit, scope, validity and revocation. Disclose only what the task requires | ③⑤⑧ |
| How far did it get? | Outstanding obligations, receipts by stage, observation cutoff, how the resource handles duplicates and late requests, and a human contact | ⑥⑫⑭ with human access via ⑨ |
| How much arrived? | The amount due, the amount approved, and the ID, amount and receipts for each payment | ⑥⑫ |
| Who agreed to follow up? | One checkpoint, its scheduled check and deadline, and the agents’ own acceptance and release records | ③⑥⑫⑭ |

The lab identifies **one requested effect** by `(principal, epoch, service, intent)`. E remains E across agents. An external check must bind the service references to that instruction before evaluation (`binding: "confirmed"`). If that check is missing or inconclusive, return `hold / unresolved_intent` without consulting events. If the same key points to different operations, targets or terms, stop and reconcile them. Reuse an existing business reference where it meets these conditions.

| What the principal asked for | How to identify the work |
| --- | --- |
| “Keep working on that room.” The successor gets another reference. | Keep E if the link is established. A new number alone cannot establish a second instruction. |
| “Book one more room at the same price.” | Keep E and identify the additional instruction as F, even if E is still open. |
| The successor has two references for the same date and amount and no record linking them to instructions. | Pause. Neither equal terms nor closure of E establishes whether F is independent. |

[v0.3](../spec/ai-socket-data-custody-and-portability-v0.3.md) can check access to the receipt. Authority to submit needs its own check. If the principal, binding epoch or governance qualifications change, establish succession under the [proposals for ⑰⑱](../spec/ai-socket-governance-and-succession-v0.2.md) first. A change of epoch by itself cannot justify resubmitting an old request as new. A change of the performing service is also outside this experiment.

## 3. From receipts to a next step

Suppose a bank confirms a credit at minute 18. At minute 20, the platform refuses to deal with the new agent. If the agent still has permission to read both records, it can report “The bank confirmed the credit for this refund. The platform refused the handoff, so I’ve paused work.” Both receipts matter.

| Output | Value in this example | Meaning |
| --- | --- | --- |
| `as_of` | `20` | Only information known by this cutoff counts |
| `progress` | `credited` | The furthest stage supported by an appropriate source. Missing intermediate steps remain unknown |
| `step` and `reason` | `hold` and `handoff_refused` | What the successor should do next and why |
| `retry_id` | `null` | An original request or replacement identifier appears only for a suggested retry. Possession grants no authority |
| `follow_up` | Omitted | Only available with separate access to checkpoint records |
| `sequence_warning` | Omitted | Present and true when observed stages run backwards in event time |
| `stop_reasons` | Omitted | Lists concurrent stop signals when more than one applies |
| `unconfirmed` | Omitted | Lists what one party said about a step that another party must confirm |
| `balance` | Omitted | With an amount due, gives the totals and receipts by payment |

First check the current agent, the full operation and permission to query. If permission is unconfirmed, return `hold / no_query_authority` with `progress` set to `null` before reading events. If the same request ID points to different operations, targets or terms, keep the evidence separate and return `hold / intent_collision`. An authorized query with no usable progress evidence yields `unknown`. A refusal naming another agent does not apply. If the addressee is unclear, pause for review.

**Check the scope before reading the contents.** Compare the four routing fields for each record. Skip other scopes before reading timestamps, terms, status or source. For follow-up records, also check the plan ID. Within scope, check the time of knowledge against the cutoff and match the full operation before reading the payload. These checks govern field access inside the evaluator. A provider still needs to restrict what it retrieves or transmits.

### Who accepted the next check?

The optional `follow_up` result concerns **one agreed checkpoint**. It has no effect on query or submission authority. The evaluator reads the plan only after the query and binding checks succeed, the operation is unambiguous and `authority.follow_up` is true. It omits the result otherwise. This flag represents a separate, externally verified permission for this view.

The supplied plan identifies the operation and a specific schedule (`id`, `check_at`, `deadline`). A schedule change needs a new ID. Each record names the operation, `plan_id`, a `commitment` ID, the agent, the verified source, the state and both event times. Only the named agent’s own records for this plan, known by the cutoff, count. A `received` acknowledgment leaves coverage unchanged. An `accepted` record begins a commitment. A strictly later `released` record from the same agent ends that commitment.

| Evidence at the cutoff | `coverage` | What the principal can conclude |
| --- | --- | --- |
| A and B both ended their commitments. C only received the file. | `unconfirmed` | No current lead is established by these records. |
| C also accepted. | `single` | The result names C as `lead`. Acceptance alone cannot prove performance. |
| B and C accepted. B’s release is still in transit. | `overlap` | More than one agent appears current. Check before relying on a single lead. |
| A release has no matching acceptance, the records conflict or the schedule is inconsistent. | `uncertain` | Reconcile the records. No lead or times are reported. |

When coverage is `unconfirmed`, the `evidence` list explains the gap.

| Evidence in this view | Value | A useful next question |
| --- | --- | --- |
| No eligible record | `no_record` | Where is the handoff receipt? |
| Receipt without acceptance by the same agent for that commitment | `receipt_only` | Did the recipient agree to follow up? |
| Every observed acceptance has a matching release | `all_released` | Who took over after the last release? |

For A and B ending their assignments and C only acknowledging delivery, report both `all_released` and `receipt_only`, in that order. A late acceptance can change this view. A single lead today cannot establish who had accepted by an earlier deadline. To reconstruct what was known then, use the earlier cutoff and the permissions and records applicable to that view.

For a coherent plan the result includes both times, a lead set to `null` unless coverage is single, and a `clock` reading. At `check_at` it changes from `pending` to `check_due`. At or after `deadline`, `deadline_reached` takes precedence. This compares clocks only. It cannot establish that someone missed a check. A stop on automatic retries does not cancel an agreed follow-up.

If coverage is unclear, flag that gap to the authorized reader. A custodian allowed only to store a sealed file cannot inspect it for deadlines. A separate reminder can run on the principal’s device or use separately authorized timing and contact data without exposing the file. No notification authority follows from this result. See [v0.3 §4](../spec/ai-socket-data-custody-and-portability-v0.3.md#4-access-to-one-object).

### Which event happened first?

The lab uses synthetic data and assumes external checks on attribution and authority. Times share a common clock. Each event has an occurrence time (`occurred_at`) and the time the verifier learned of it (`known_at`). The input `at` sets the observation cutoff. Leave later discoveries for a subsequent check. Pause if an event time is unknown or later than the reported time of knowledge. Arrival order has no bearing on the decision.

| Service events | Evidence available by the cutoff | Recommendation |
| --- | --- | --- |
| Intake at 16, final refusal at 19 | Refusal arrives first. The intake receipt arrives at 20. | At cutoff 20, intake still preceded refusal. Return `closed / declined` |
| Final refusal at 16, intake at 19 | Both receipts available | `hold / conflict`. A reopening cannot be inferred |
| Simultaneous intake and refusal, or refusal followed by intake and another refusal | No single final decision after intake explains the sequence | `hold / conflict`. A later receipt cannot erase the contradiction |

The model covers a single path. A definitive refusal can stand alone. Every known intake must precede the single final refusal. A refusal alongside approval, a booking confirmation or later progress gives `conflict`, as do final refusals at distinct event times. Repeated delivery of the same receipt counts once.

| Operation | Progress evidence accepted in this experiment, in stage order |
| --- | --- |
| Workshop refund | Platform intake → platform approval → payment processor releases funds → receiving bank credits account |
| Room booking | Booking service intake → service confirms booking → venue confirms use |

A venue placing a temporary hold (`held`) calls for a platform check. If the venue explicitly confirms a booking (`booked`), independently check the platform’s delegation (`venue_mandate`) for that venue, booking, stage and event time. If this evidence is missing and no valid booking confirmation or use receipt is available, return `hold / venue_check`.

In the absence of further restrictions, a definitive refusal, bank credit or confirmed use gives `closed`, ending automatic retries. Other progress gives `track`. An empty lookup cannot erase progress. When a later stage occurred strictly before an earlier stage, retain the supported progress and add `sequence_warning`. A credit at 16 and release at 19 warrants review even though retries stop. When amounts are tracked, the total is then `uncertain`, since the later release might be a second payment. A release at 16 learned at 20 after a credit at 19 raises no warning.

### What if the bank sends the money back?

At 17 the payment processor reports releasing the refund. At 18 the bank reports declining it. The successor can say “The processor released your refund. The bank turned it away, so I’ve paused. The platform needs to tell us how it will pay you.” Return `hold / refusal_reported` and keep `released` as progress. A venue that turns you away despite a confirmed booking gets the same treatment.

Only the service can decline the whole request. A refusal (`declined`) from any other recognized participant pauses the work and leaves the receipts in view. This also applies when the bank confirms a credit before or after its refusal. Without a payment ID the refusal cannot be matched to a later payment, so a person needs to reconcile them.

Now suppose the platform says the refund has arrived and the bank has said nothing. Report “The platform says your refund arrived. Your bank hasn’t confirmed it.” Keep the statement in `unconfirmed` as `{"state": "credited", "source": "service"}`. Progress stays at the furthest step confirmed by its proper source. Drop the entry once that source confirms the same step. Entries are sorted by state, then source. When amounts are tracked, an entry also names its payment.

### Did the full refund arrive?

You are due TWD 100. The processor sends payment P1 and the bank returns it. The platform pays again with P2, and the bank credits P2. The successor can say “The first payment came back. The second arrived. You have the full TWD 100.” That sentence needs an ID and an amount for each payment.

Supply `due` with the operation, amount and unit agreed for E. The evaluator takes this figure as given and does not decide what anyone owes. Each approval, release, credit or return (`returned`) then carries an `amount` and a `unit`. All except approvals also carry a `payment` ID. Amounts are integers from 1 through 2⁵³ − 1 in one agreed unit. For a room booking, count the rooms confirmed, used and withdrawn.

The `balance` covers receipts known by the cutoff. `arrived` subtracts returns. `in_transit` counts releases with neither a credit nor a return. `payments` lists the evidence for each payment.

| Receipts known for TWD 100 | `status` | `step` | What the successor can say |
| --- | --- | --- | --- |
| P1 came back. P2 credited 100. | `settled` | `closed` | The full amount arrived. |
| P1 came back. P2 released 100. | `in_transit` | `track` | The first payment came back. The second is on its way. There’s no need to apply again. |
| P1 credited 60. P2 released 40. | `in_transit` | `track` | 60 arrived. 40 is on its way. |
| The platform approved 100. P1 credited 60. | `short` | `track` | 60 arrived. I’ll ask about the other 40. |
| The platform approved 60. P1 credited 60. | `partial_approval` | `hold` | You received all that was approved. Do you accept 60? |
| P1 released 100 and credited 60. Then 40 came back. | `uncertain` | `hold` | I can’t tell whether you kept 60 or 20. I’ll check what came back. |
| P1 and P2 each released 100. Neither came back. | `excess` | `hold` | Two payments of 100 are on their way. Check P1 first. |
| A receipt has no payment ID, or the receipts conflict. | `uncertain` | `hold` | The records need checking. No totals are reported. |

The `reason` matches the status, except that `uncertain` gives `amount_uncertain`. Refusals, cancellations and other stop signals still take priority. Ask about any shortfall under E. Sending E again would request the whole amount.

**Must we record which payment replaced which?** We expected to need that link. The totals work without it. Suppose the platform says P2 replaces P1 and nobody confirms that P1 came back. Both payments can still arrive. What settles the question is a return receipt for P1, read against the amount released. If the processor confirms that it stopped P1 for good, record that as a full return. The approved amount cannot be left out. A credit of 60 looks the same whether the platform approved 60 or 100, and the next step differs. If more arrives than was approved, but less than was due, the status is also `partial_approval`. Ask before pursuing the rest.

**What came back?** A return of 40 could be money that never reached the account, or money taken back after it did. The amount released tells them apart in two cases. If the whole release came back, nothing was kept. If the whole release was credited, subtract the return. In every other case the total is `uncertain`. A bank statement that shows a credit and a return still needs the release from the processor.

The bank and the processor can each report a return. Two reports about the same payment count once. If less arrives than was released, perhaps after a fee, the difference is part of the shortfall. When approvals change, use the latest approved total by event time.

A payment ID covers one attempt. The result is `uncertain` if an ID is used for a second release, more arrives than was released, a credit comes before the first release, a return is not strictly later than the release and credit, or the units differ. A payment ID must be text with something besides spaces, tabs and line breaks. Lists sort IDs by Unicode code point. The same applies if `due` names another operation. An unknown event time, an unfamiliar status or a refusal without a payment ID has the same effect on the totals. With amounts, `sequence_warning` compares when each stage first occurred, and the release and credit of each payment. Without `due`, `returned` remains `unsupported`.

One bank transfer can cover both E and F. Record the share for each request. From E alone, nobody can tell whether the same money was also counted toward F. The study does not convert currencies or judge fees.

### What if the old agent tried to cancel?

At 12 the old agent sends E. At 17 it reports sending a cancellation request. At 19 the platform finds no E. Even with permission to submit, pause before retrying E. The platform might never have received the cancellation. A cancellation for F has no bearing on E.

| Evidence about E | Reason for pausing | What can be reported |
| --- | --- | --- |
| The sender or another recognized participant reports a cancellation request or cancellation | `cancel_reported` | A participant reported it. Confirm with the service. |
| The service acknowledges the request | `cancel_requested` | The service received the cancellation request. |
| The service confirms cancellation | `cancelled` | The service reported cancellation. A refund still needs its own evidence. |

When several stop signals apply, retain `reason` for the first one and list all distinct signals in `stop_reasons` in this priority order — `handoff_refused`, `handoff_unclear`, `time_uncertain`, `cancelled`, `cancel_requested`, `cancel_reported`, `refusal_reported`, `unsupported`. For example, refusing a successor and confirming cancellation can both be visible.

An unfamiliar status from a recognized source pauses processing as `unsupported`. A known stage reported by a participant unable to confirm it cannot advance progress. Without other progress evidence, pause with `source_mismatch` before suggesting a retry. The statement still appears in `unconfirmed`. Preserve progress already supported by the proper source. A reopened request still needs its own model.

### When can the successor suggest a retry?

Suppose the agent sends at 12, the service finds no record at 15 and the agent sends again at 17. The result from 15 needs a refresh even if it arrived at 20. Suggest `lookup` without evidence of a send or an explicit empty search by the service in the agreed scope (`absent`). That search must be strictly later than the latest known send. A generic “not found”, an access error or a failed lookup does not qualify.

If a fresh search at 19 still finds nothing, check current authority to submit and the performing service’s commitment for this exact operation. Both paths require cross-agent coverage, an atomic check and effect at the resource, downstream coverage and rejection of late arrivals. The service must limit the **entire instruction** to one effect across all references and replacements (`intent_once`). The time window is `start ≤ at < accept_until ≤ retain_until`.

- **Reuse the request** (`protected`). The service covers all attempts from the first send, including requests in transit (`covers_history`). The operation can take effect at most once. Retry under the original request ID E.
- **Authorize one replacement** (`fenced`). The service confirms that no prior attempt took effect or can take effect later (`prior_fenced_unused`). The blocking time `fence_at` must follow the latest known send and fall at or before the cutoff. The list `fenced_attempts` must cover every known send. A shared `replacement_id` binds all agents to one replacement for this request, enforceable once at the service (`single_use`). If the service blocked only the first attempt and the second is still in transit, suggest `hold / unresolved_prior`.

Within E, identify a send by `(actor, attempt)`. The actor is a nonblank agent ID. The local counter is an integer from 1 through 2⁵³ − 1. Both the send and its entry in `fenced_attempts` carry this pair. If A and B each send their first request, blocking `(A, 1)` leaves `(B, 1)` unresolved. A bare number cannot identify either sender. Missing identifiers or the same pair with different occurrence times or references block a retry with `hold / unresolved_prior`. Learning of the same send twice is harmless. The service still enforces the one-effect limit across all agents for E.

For a replacement, `replacements` supplies the service’s issue history for this operation. Each entry names its operation. Skip entries for other instructions without reading their IDs. A replacement ID cannot equal the original request ID. The first ID has `replaces: null`. Each successor names its predecessor and attests that it disabled the unused predecessor in the same operation (`disabled_unused`). Only the end of a single unbroken chain can be proposed as `replacement_id`. Two roots, a fork, missing links, cycles, contradictory entries or a stale token give `hold / unresolved_prior`. Exact duplicates are harmless.

**Has this replacement ID been sent before?** Each send records its `reference`, either E or the replacement ID it carried. Suppose attempt 2 carried R and the service then blocked that attempt. The service might have done so by disabling R. Sending R again could then achieve nothing while a deadline passes. Return `hold / replacement_sent` and ask the service for a new ID that replaces R.

On the `fenced` path every known send must carry E or an ID from the supplied history. A missing or unlisted reference means the history is incomplete, so return `hold / unresolved_prior`. The `protected` path skips this check because the service covers every reference used for E.

Only when all applicable conditions hold does the program suggest `retry_same`. Two agents with different partial histories cannot detect the omission from those histories alone. Enforcement across agents and tokens rests with the resource. The program cannot verify that the provider honors its commitments. Before applying an effect, the resource must recheck authority, revocation, terms, time limits and whether the operation has already taken effect.

## 4. How can we falsify plausible rules?

[Python](experiments/continuity.py) and [JavaScript](experiments/continuity.mjs) implement the decision rules separately. They share 483 synthetic scenarios with explicit expected answers (244 refunds and 239 bookings). Of the previous 453, 449 are unchanged. A review by other AI agents showed that the other four were too confident. They closed or pursued a claim when a return had no known release, or when a credit came before its release. The 30 additions cover those gaps, payments above the approved amount and unusable payment IDs.

Each test runs again with the event, commitment, issuance and blocked-attempt lists reversed and duplicated. Access guards fail on reads of restricted fields in unrelated records, records from other plans, replacement IDs for other instructions or records beyond the cutoff. Further tests deny access to whole lists when authority or binding is missing. Python runs eight small models. An effect is an increment in memory.

| Variation | Observation |
| --- | --- |
| The old agent sends E. The new one retries E and sends a separate F for the same amount. Permute the three sends. | Across all six orders, separating by agent or attempt applied E twice. Grouping by course and amount suppressed a valid request. A scoped request ID applied each once in all six. |
| Each of two workers reads once before attempting a write. | Reusing the earlier read duplicated the effect in four of six orders. Checking atomically at the write duplicated it in zero. |
| The new attempt succeeds at 21. Intake closes at 30. Records expire at 35. The original arrives at 36. | Relying on the stored ID alone applied the operation twice. Rejecting late arrivals at the resource applied it once. |
| Attempt 1 is blocked, 2 is in flight and the successor sends 3. Permute the arrivals. | Blocking only 1 and treating 2 and 3 independently duplicated the effect in all six orders. Blocking both prior attempts or enforcing a shared one-use replacement for 2 and 3 produced one effect in each order. |
| Two tokens refer to E. A third refers to an independent F. Compare two ways to count effects. | A limit per token duplicated E in all six orders. A limit per instruction duplicated E in zero. Both applied F exactly once. |
| A blocked send carried R. The service blocked it by disabling R or by dropping that one delivery. The successor sends R again or a new R2. | R took effect only if the service had dropped that one delivery. R2 took effect once either way. |
| TWD 100 is due. List all 60 histories with one or two payments of set amounts, each in transit, credited or returned. | Treating any credit as completion was wrong in 25. Treating releases of 100 as completion was wrong in 50. Requesting 100 again after any return risked overpayment in 24. Totals by payment matched all 60. |
| One payment is released, credited and returned in steps of TWD 20, and earlier receipts may be missing. List all 125 combinations of receipts. | The rule from the previous round gave a total in 40 combinations where another total also fits. The revised rule gives a total in 55, each the only one that fits, and holds the other 70. |

Run these commands from the repository root. For the second command Python generates the shared inputs and expectations, and Node.js evaluates them. Both programs assume normalized fixtures with externally verified sources and permissions. They do not validate arbitrary provider payloads. The results cannot establish interoperability between providers or real-world incident rates.

~~~sh
python3 -B docs/experiments/continuity.py
python3 -B docs/experiments/continuity.py --cases | node docs/experiments/continuity.mjs
~~~

## 5. Questions for current services

This review used public documentation only. No accounts were accessed, refunds requested or rooms booked. The sources describe different operations.

- [A2A 1.0 §3.3.1–2](https://a2a-protocol.org/v1.0.0/specification/) makes duplicate message detection using `messageId` optional. `TaskNotFoundError` can also mean the task is inaccessible or has been purged. Ask how the service locates the underlying order.
- [Stripe API v1](https://docs.stripe.com/api/idempotent_requests) keys can be removed once they are at least 24 hours old. Reuse after removal is treated as a new request. Check the duration and scope of protection at handoff.
- [Stripe’s retry guidance](https://docs.stripe.com/error-low-level) warns that a new key can start a second operation. If the outcome is still unknown when the retry window ends, it advises reconciling before any further attempt. Ask how a service ties a replacement ID to the original request.
- [Stripe refunds](https://docs.stripe.com/refunds) can be returned by the customer’s bank, which can take up to 30 days. For payment methods that need the customer’s bank details, `succeeded` means the money is expected to arrive, and a return moves the refund back to `requires_action`. Treat `succeeded` as a release and look to the bank for the credit. Where a trace reference is available, it can help the bank find this refund. An equal amount cannot identify it.
- A [Stripe refund object](https://docs.stripe.com/api/refunds/object) already has an ID, an amount, a currency and a status, and one charge can have several refunds. A refund that comes back can return to `requires_action` under the same ID, so that ID can span more than one payout attempt. Ask how the provider tells the attempts apart.

In a test environment, keep the original order and change only the agent. Record lookup results, delayed deliveries, retries across accounts and responses after expiry separately. Mark execution untested when only documentation is available. Reuse existing references and receipts wherever they distinguish these histories. Test continuity under ⑥⑫⑭ first. Consider another socket if both domains expose a shared responsibility that the existing interfaces cannot express.
