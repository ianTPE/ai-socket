# Your AI agent changed. Should the new one send the request again?

[繁體中文](agent-continuity-v0.4.zh-TW.md) · 2026-12-28 · Cross-agent task continuity · Research candidate for v0.4 · Baseline `1596549`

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

## 2. What needs to travel with the task?

In this study only the agent changes. The principal, the identity binding epoch and the service performing the operation stay the same. Thirty years from now, a successor should still be able to identify **the same outstanding obligation** without retaining thirty years of conversations.

| Question | Minimum information to exchange | [Existing sockets](../framework.html#sockets) |
| --- | --- | --- |
| Who is represented? Who can answer? | Principal, binding epoch, service, current agent and the party able to attest to each step | ①② |
| Which request? How many attempts? | An ID agreed before the first send, the operation, target and terms. Separate attempt IDs, sources, occurrence times and times of knowledge | ⑥⑫⑭ |
| What can the successor do now? | Separate permission to query and submit, scope, validity and revocation. Disclose only what the task requires | ③⑤⑧ |
| How far did it get? | Outstanding obligations, receipts by stage, observation cutoff, how the resource handles duplicates and late requests, and a human contact | ⑥⑫⑭ with human access via ⑨ |

The lab identifies a request by `(principal, epoch, service, intent)`. E remains E across agents. If the same key points to different operations, targets or terms, stop and reconcile them. Two refunds E and F for TWD 100 each could both be intentional. Matching amounts or contents cannot resolve that question. Reuse an existing business reference when it works, scoped to the principal and service.

[v0.3](../spec/ai-socket-data-custody-and-portability-v0.3.md) can check access to the receipt. Authority to submit needs its own check. If the principal, binding epoch or governance qualifications change, establish succession under the [proposals for ⑰⑱](../spec/ai-socket-governance-and-succession-v0.2.md) first. A change of epoch by itself cannot justify resubmitting an old request as new. A change of the performing service is also outside this experiment.

## 3. From receipts to a next step

Suppose a bank confirms a credit at minute 18. At minute 20, the platform refuses to deal with the new agent. If the agent still has permission to read both records, it can report “The bank confirmed the credit for this refund. The platform refused the handoff, so I’ve paused work.” Both receipts matter.

| Output | Value in this example | Meaning |
| --- | --- | --- |
| `as_of` | `20` | Only information known by this cutoff counts |
| `progress` | `credited` | The furthest stage supported by an appropriate source. Missing intermediate steps remain unknown |
| `step` and `reason` | `hold` and `handoff_refused` | What the successor should do next and why |
| `retry_id` | `null` | An original request or replacement identifier appears only for a suggested retry. Possession grants no authority |

First check the current agent, the full operation and permission to query. If permission is unconfirmed, return `hold / no_query_authority` with `null` progress before reading events. If the same request ID points to different operations, targets or terms, keep the evidence separate and return `hold / intent_collision`. An authorized query with no usable progress evidence yields `unknown`. A refusal naming another agent does not apply. If the addressee is unclear, pause for review.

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

In the absence of further restrictions, a definitive refusal, bank credit or confirmed use gives `closed`, ending automatic retries. Other progress gives `track`. An empty lookup cannot erase progress. Partial refunds, reversals, cancellations and reopened cases require additional relationships. When an external adapter flags such an event as `unsupported`, preserve observed progress and pause. Draw no conclusion about the current balance or final entitlement.

### When can the successor suggest a retry?

Suppose the agent sends at 12, the service finds no record at 15 and the agent sends again at 17. The result from 15 needs a refresh even if it arrived at 20. Suggest `lookup` without evidence of a send or an explicit empty search by the service in the agreed scope (`absent`). That search must be strictly later than the latest known send. A generic “not found”, an access error or a failed lookup does not qualify.

If a fresh search at 19 still finds nothing, check current authority to submit and the performing service’s commitment for this exact operation. Both paths require cross-agent coverage, an atomic check and effect at the resource, downstream coverage and rejection of late arrivals. The time window is `start ≤ at < accept_until ≤ retain_until`.

- **Reuse the request** (`protected`). The service covers all attempts from the first send, including requests in transit (`covers_history`). The operation can take effect at most once. Retry under the original request ID E.
- **Authorize one replacement** (`fenced`). The service confirms that no prior attempt took effect or can take effect later (`prior_fenced_unused`). The blocking time `fence_at` must follow the latest known send and fall at or before the cutoff. The list `fenced_attempts` must cover every known send. A shared `replacement_id` binds all agents to one replacement for this request, enforceable once at the service (`single_use`). If the service blocked only the first attempt and the second is still in transit, suggest `hold / unresolved_prior`.

Only when all applicable conditions hold does the program suggest `retry_same`. It sends nothing. A list of known sends cannot rule out missing attempts. The program cannot verify that the provider honors its commitments. Before applying an effect, the resource must recheck authority, revocation, terms, time limits and whether the replacement has already been used.

## 4. How can we falsify plausible rules?

[Python](experiments/continuity.py) and [JavaScript](experiments/continuity.mjs) implement the decision rules separately. They share 154 synthetic scenarios with explicit expected answers (75 refunds and 79 bookings). The original 92 retain their step and reason, with 62 cases added after review. Both programs passed the original order and a reversed copy followed by the original events. For unauthorized queries, both also returned the same answer with event access disabled. Python also runs four small models. An effect is an increment in memory.

| Variation | Observation |
| --- | --- |
| The old agent sends E. The new one retries E and sends a separate F for the same amount. Permute the three sends. | Across all six orders, separating by agent or attempt applied E twice. Grouping by course and amount suppressed a valid request. A scoped request ID applied each once in all six. |
| Each of two workers reads once before attempting a write. | Reusing the earlier read duplicated the effect in four of six orders. Checking atomically at the write duplicated it in zero. |
| The new attempt succeeds at 21. Intake closes at 30. Records expire at 35. The original arrives at 36. | Relying on the stored ID alone applied the operation twice. Rejecting late arrivals at the resource applied it once. |
| Attempt 1 is blocked, 2 is in flight and the successor sends 3. Permute the arrivals. | Blocking only 1 and treating 2 and 3 independently duplicated the effect in all six orders. Blocking both prior attempts or enforcing a shared one-use replacement for 2 and 3 produced one effect in each order. |

Run these commands from the repository root. For the second command Python generates the shared inputs and expectations, and Node.js evaluates them. The implementations share assumptions. These tests establish neither interoperability between providers nor real-world incident rates.

~~~sh
python3 -B docs/experiments/continuity.py
python3 -B docs/experiments/continuity.py --cases | node docs/experiments/continuity.mjs
~~~

## 5. Questions for current services

This review used public documentation only. No accounts were accessed, refunds requested or rooms booked. The two sources describe different operations.

- [A2A 1.0 §3.3.1–2](https://a2a-protocol.org/v1.0.0/specification/) makes duplicate message detection using `messageId` optional. `TaskNotFoundError` can also mean the task is inaccessible or has been purged. Ask how the service locates the underlying order.
- [Stripe API v1](https://docs.stripe.com/api/idempotent_requests) keys can be removed once they are at least 24 hours old. Reuse after removal is treated as a new request. Check the duration and scope of protection at handoff.

In a test environment, keep the original order and change only the agent. Record lookup results, delayed deliveries, retries across accounts and responses after expiry separately. Mark execution untested when only documentation is available. Reuse existing references and receipts wherever they distinguish these histories. Test continuity under ⑥⑫⑭ first. Consider another socket if both domains expose a shared responsibility that the existing interfaces cannot express.
