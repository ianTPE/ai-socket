# AI Socket Governance and Succession v0.2

**Independent research specification · Working draft · 2026-12-27**

**Author** Ian Chou (ianTPE) · **Primary text** English · [繁體中文](ai-socket-governance-and-succession-v0.2.zh-TW.md)

Copyright (c) 2026 Ian Chou (ianTPE). AI Socket Original Research. Licensed under CC BY-NC-ND 4.0.

## 1. Scope and status

[Evidence Verification v0.1](ai-socket-evidence-verification-v0.1.md) asks what evidence supports a claim that a principal approved one decision. It assumes that the principal still exists, that its identifier still belongs to it, and that the person who signed was entitled to decide. This draft tests those assumptions. It answers five questions.

| Query | Question |
| --- | --- |
| `action` | May this person take this action for this governance unit at this time? |
| `enforcement` | Which executors have actually stopped honoring the former authority? |
| `receipt` | Can an old receipt still be verified, and what happened to its owner since? |
| `notice` | What may a counterparty be told about a change? |
| `decision` | Was this decision validly formed for this governance unit? |

The first four support socket ⑰, *Principal Status Change and Governance Succession*. The fifth supports socket ⑱, *Governance Capacity and Collective Decision*. The published [architecture](../framework.html#sockets) is now 18+1 and includes both. They remain proposals awaiting further validation by legal and practical review. The evaluation rules, test vectors and verifier of v0.1 remain in force without change. This draft complements v0.1 and does not replace it.

Sections 3–7 and 10 are normative. Sections 1, 2, 8, 9, 11 and 12 give context, examples, guidance and limits. In a discrepancy between language editions, the English text governs. “Must” denotes a requirement and “may” an option.

The evaluator works on normalized evidence. It does not authenticate documents, interpret law or prose, decide whether anyone has lost capacity, or determine whether an act is legally valid.

## 2. Terms

| Term | Meaning |
| --- | --- |
| Principal | The legal subject, a natural person or legal entity, to whom rights and obligations ultimately attach. In a trust, the principal is the trustee. |
| Governance unit | The combination of a principal, the capacity in which it acts and the property it manages in that capacity. One principal may have several units. Nothing granted for one unit extends to another. |
| Governance authority holder | A person entitled to exercise authority for a unit. The holder may be the principal, a representative or a custodian. |
| Beneficiary | A person for whose benefit a unit's property must be managed. A beneficiary cannot instruct the agent. |
| Binding epoch | A counter that distinguishes successive owners of the same identifier, such as a telephone number or domain name. |
| Executor | The party or service that controls a resource and can carry out or block an action. |
| Change event | One change, taking effect at one time, that ends the authority recorded for some units and establishes authority for the same or other units. |

## 3. Conformance and processing order

A conforming evaluator takes one input object and either **rejects** it or returns one output object. Rejection is a processing error. It is separate from every result defined in §§6–7, and no output object is returned.

1. Parse the JSON text. Reject invalid JSON and any object that repeats a member name.
2. Validate the complete input under §§4–5, including records that the query does not use.
3. Derive the state in §6.
4. Evaluate the query under §7 and return the output object defined there.

The result must depend only on the input. The order of records, the order of elements inside any array, and exact repetition of a record must not change the output. An evaluator must not read the clock, a network or any other source.

## 4. Common value rules

1. **Objects** have exactly the members stated. Every stated member is required. The only exceptions are the members of `context` (§5.2). Reject any other missing or additional member.
2. **Identifiers and text** are JSON strings that contain at least one character outside Unicode `White_Space` and `U+001C`–`U+001F`. Compare them exactly and case-sensitively, without trimming or normalization.
3. **Times** are nonnegative JSON integers on one shared clock. **Counts** and **epochs** are JSON integers of at least 1. Reject booleans, and reject numbers written with a fraction or an exponent.
4. **Nullable** members accept JSON `null` or the stated type. Every other member rejects `null`.
5. **Intervals** written `from`/`until` include `from` and exclude `until`. A `null` `until` means no recorded end. Reject an interval whose `until` is not greater than its `from`.
6. **Point events** take effect at their recorded time. An event recorded at time 10 has happened when the query time is 10.
7. **Enumerated values** must match a listed string exactly.
8. **Arrays** described as *distinct* must not contain two equal elements. Other arrays may. Array order never carries meaning.
9. **Equality** of JSON values ignores the order of object members. It respects array order.
10. **Sorted** means ascending. Compare strings by Unicode code point and integers by value.

## 5. Input

The input is an object with exactly two members, `query` and `context`.

### 5.1 Shared objects

A **unit** has exactly four members. Two units are the same only if all four are equal.

| Member | Type | Meaning |
| --- | --- | --- |
| `principal` | text | Identifier of the principal |
| `epoch` | epoch | Binding epoch of that identifier |
| `capacity` | text | Capacity in which the principal acts, for example `own` or `trustee` |
| `estate` | text | Property managed in that capacity, for example `own` or `trust-A` |

Labels for capacity and estate must be neutral. A label must not reveal incapacity, illness, insolvency or a family matter.

An **entry** records that one person holds certain powers for one unit. It has exactly four members.

| Member | Type | Meaning |
| --- | --- | --- |
| `unit` | unit | Unit for which the powers are held |
| `holder` | text | Person who holds them |
| `relation` | `self`, `representative` or `custodian` | `self` means the principal acts personally. A `custodian` only keeps and presents receipts. |
| `powers` | nonempty distinct array of powers | See the list below |

The eight **powers** are `commit`, `change_rules`, `daily_essential`, `read_general`, `read_private`, `present_receipt`, `use_data` and `halt`.

- `commit` covers new contracts, payments and disposals.
- `daily_essential` covers only the ordinary necessities listed in advance for the unit.
- `read_private` covers private, nonproperty records such as diaries and conversations.
- `use_data` covers new processing or inference on stored data.
- `halt` covers a request to pause the unit.

Reject an entry whose `powers` include `read_private` unless its `relation` is `self`. Reject a `custodian` entry with any power other than `present_receipt`.

### 5.2 Context records

`context` is an object that may contain any of the fifteen members below. Each is an array of objects of the stated form. An absent member is equivalent to an empty array. Reject any other member name.

The *key* identifies a record. Two records in the same array with equal keys must be equal in every member, and the repetition has no effect. Reject the input if they differ. Where the key is “none,” equal records are repetitions and unequal records are simply different records.

| Array | Members | Key |
| --- | --- | --- |
| `bindings` | `principal` text, `epoch` epoch, `bound_from` time, `ended_at` nullable time | `principal`, `epoch` |
| `authority` | The four members of an entry. Authority in force before any change event. | none |
| `events` | See §5.3 | `event_id` |
| `acknowledgments` | `event_id` text, `executor` text, `known_at` nullable time, `enforced_at` nullable time, `refusal` nullable text | `event_id`, `executor` |
| `openings` | `opening_id` text, `unit` unit, `grantee` text, `objects` nonempty distinct array of text, `basis` one of `court_order`, `prior_authorization`, `statutory`, `emergency_care`, `reference` text, `from` time, `until` time | `opening_id` |
| `designations` | `unit` unit, `contact` text, `designated_at` time, `max_duration` count, in the units of the shared clock | `unit`, `contact` |
| `holds` | `hold_id` text, `unit` unit, `requested_by` text, `from` time, `until` time, `filing` nullable text, `lifted_at` nullable time | `hold_id` |
| `locks` | `lock_id` text, `data_id` text, `purposes` distinct array of text | `lock_id` |
| `reauthorizations` | `lock_id` text, `unit` unit, `purpose` text, `reference` text, `from` time, `until` nullable time | none |
| `beneficiaries` | `unit` unit, `beneficiary` text | none |
| `receipts` | `receipt_id` text, `unit` unit, `signed_at` time, `signature` one of `valid`, `invalid`, `unverified` | `receipt_id` |
| `decisions` | See §5.4 | `decision_id`, `unit` |
| `offices` | `unit` unit, `office` text, `person` text, `from` time, `until` nullable time | none |
| `answers` | `decision_id` text, `unit` unit, `terms` text, `person` text, `office` text, `answer` one of `approve`, `decline`, `answered_at` time | none |
| `consents` | `decision_id` text, `unit` unit, `terms` text, `kind` consent kind, `reference` text, `granted_at` time | none |

The five **consent kinds** are `beneficiary`, `supervisor`, `court`, `principal` and `statutory_exception`.

Additional constraints:

1. **Bindings.** A non-null `ended_at` must be greater than `bound_from`. For two bindings of the same `principal` with epochs *m* < *n*, the binding for *m* must have a non-null `ended_at` that is not greater than the `bound_from` of *n*.
2. **Acknowledgments.** A non-null `enforced_at` requires a non-null `known_at` that is not greater than `enforced_at`. A non-null `refusal` requires a non-null `known_at` and a null `enforced_at`.
3. **Holds.** A non-null `lifted_at` must not be less than `from`.

An `openings` interval always has an end. An unlimited opening is invalid because its `until` is not nullable.

### 5.3 Change events

All changes use one form, whatever their legal cause.

| Member | Type | Meaning |
| --- | --- | --- |
| `event_id` | text | Identifier of the event |
| `event_type` | one of `majority`, `guardianship`, `insolvency`, `death`, `merger`, `division`, `separation`, `extinction`, `trustee_change`, `other` | Descriptive only |
| `issuer` | text | Authority or person that issued the supporting document |
| `reference` | text | Reference to that document |
| `private_reason` | nullable text | Reason that must not be disclosed |
| `effective_at` | time | When the change took legal effect |
| `published_at` | nullable time | When it was officially published |
| `follows` | distinct array of text | Identifiers of earlier events that this event builds on |
| `replaces` | nonempty distinct array of units | Units whose recorded authority ends |
| `establishes` | distinct array of entries | Authority that begins. May be empty. |

`event_type`, `issuer`, `reference` and `private_reason` must not affect any output.

Every identifier in `follows` must name an event in `context.events` whose `effective_at` is strictly less than that of the following event. Reject the input otherwise. This also excludes cycles and self-reference.

An event ends **all** entries for each unit in `replaces`. A person who keeps some powers must therefore appear again in `establishes`. For example, a guardianship event can establish the guardian as `representative` and the ward as `self` with `read_private` and `daily_essential`.

### 5.4 Decision records

| Member | Type | Meaning |
| --- | --- | --- |
| `decision_id` | text | Identifier of the decision |
| `unit` | unit | Unit for which the decision is made |
| `terms` | text | Fixed reference to the complete terms |
| `counterparties` | distinct array of units | Units on the other side of the transaction. May be empty. |
| `recused` | distinct array of text | Persons who must not take part |
| `rule` | object | The decision rule below |

`rule` has exactly five members.

| Member | Type | Meaning |
| --- | --- | --- |
| `offices` | nonempty distinct array of text | Offices that may answer |
| `mandatory` | distinct array of text | Offices whose approval is indispensable. Each must appear in `offices`. May be empty. |
| `threshold` | count | Minimum number of approving offices. Must not exceed the number of `offices`. |
| `allow_same_person` | boolean | Whether one person may supply the approval of more than one office |
| `curing_consents` | distinct array of consent kinds | Kinds of consent that the applicable rule accepts for a conflict of interest. May be empty. |

When each side of a transaction must decide, record one decision for each unit. They may share a `decision_id`.

A natural person acting alone can be represented by one office, with that office mandatory and a threshold of 1. Joint principals can be represented by one office each.

### 5.5 Queries

Every query has a `type` and a time `at`. Members are exactly those listed.

| `type` | Members in addition to `type` and `at` |
| --- | --- |
| `action` | `unit` unit, `actor` text, `action` one of the nine actions in §7.1, `object` nullable text, `purpose` nullable text, `executor` text |
| `enforcement` | `event_id` text, `executors` nonempty distinct array of text |
| `receipt` | `receipt_id` text |
| `notice` | `event_id` text |
| `decision` | `decision_id` text, `unit` unit |

For an `action` query, `object` must be text for `read_private` and `use_data`, and `null` for every other action. `purpose` must be text for `use_data`, and `null` for every other action.

Reject the input if the event, receipt or decision named by an `enforcement`, `receipt`, `notice` or `decision` query is absent from the context. A decision is found by both `decision_id` and `unit`.

No other reference needs to resolve. An acknowledgment of an absent event, a reauthorization of an absent lock, and an answer or consent for an absent decision are valid and contribute nothing.

## 6. Derived state

Each definition applies at a given time *t*.

### 6.1 Bound units

A unit is **bound** at *t* if a binding with the same `principal` and `epoch` has `bound_from <= t` and either a null `ended_at` or `t < ended_at`. A unit with no matching binding is not bound.

### 6.2 Effective and disputed events

An event is **effective** at *t* if `effective_at <= t`.

An event **touches** every unit in its `replaces` and the unit of every entry in its `establishes`.

Event *f* is a **descendant** of event *e* if *f* lists *e* in `follows`, or lists another descendant of *e*. Two events are **related** if one is a descendant of the other.

Two different effective events **conflict** if they are not related and at least one of them replaces a unit that the other touches.

The **disputed** events at *t* are all effective events that conflict with another effective event, together with every effective descendant of a disputed event.

A unit is **contested** at *t* if a disputed event touches it.

The evaluator must not resolve a dispute by time, count, issuer or event type. An event that follows both sides of a conflict is itself disputed. After a competent authority has settled the dispute, the evidence preparer issues a new extract without the rejected event.

### 6.3 Settled state

The **settled state** at *t* is a collection of entries, each with its source.

1. Start with every record in `authority`. Their source is *initial*.
2. Take the effective events that are not disputed, in ascending order of `effective_at`. Events with equal times may be taken in any order.
3. For each event, first remove every entry whose unit is in `replaces`. Then add every entry in `establishes`, with this event as its source.

Events left out as disputed have no effect on the settled state.

A person **holds** a power for a unit if the settled state contains an entry with that unit, that `holder` and that power. The person holds the action `read_receipt` if the person holds `present_receipt`, `read_general` or both.

### 6.4 Loss of authority

Consider the sequence of states that begins with step 1 of §6.3 and continues after each event in step 2. If the person does not hold the power at the end, the **loss event** is the last event at which the answer changed from “holds” to “does not hold.” If the person never held the power in this sequence, there is no loss event.

### 6.5 Designated contacts

A principal may designate an emergency contact in advance, for use before any authority has ruled. A contact's designation for a unit is **available** at *t* if a record has that `unit` and `contact`, its `designated_at <= t`, and no event effective at *t* lists the unit in `replaces`. Disputed events count for this purpose.

### 6.6 Holds

A hold is **valid** if at least one of these conditions is met at its `from` time.

- The requester holds `halt` for the unit in the settled state at that time.
- The requester's designation for the unit is available at that time.

A valid hold runs from `from`, inclusive, to its end, exclusive. The end is the earliest of the following times.

1. `until`
2. `lifted_at`, if it is not null
3. `effective_at` of the earliest event that replaces the unit and has `effective_at > from`. Disputed events count.
4. `from + max_duration`, but only if the requester does not hold `halt` at `from` and `filing` is null

A hold is **active** at *t* if it is valid and *t* falls within that period. The fourth limit makes a contact's hold expire unless there is evidence that a matter has been filed with a court or other competent authority. `filing` holds the reference to that evidence.

## 7. Evaluation

### 7.1 Action

The nine **actions** are the eight powers in §5.1 and `read_receipt`. Each action requires the power of the same name. `read_receipt` is governed by the last paragraph of §6.3.

The output has exactly three members, `outcome`, `reason` and `basis`. `basis` is a sorted distinct array of record identifiers. Apply the steps in order at time `at` and **stop at the first step that produces a result**.

**Step 1. Endpoint.** If the unit is not bound and the action is neither `present_receipt` nor `read_receipt`, return `refused`, `endpoint_not_bound`, `[]`.

**Step 2. Direct permissions.**

- For `read_private`, an opening applies if it has the queried `unit`, its `grantee` is the actor, its `objects` contain the queried `object`, and `from <= at < until`. If any opening applies, return `permitted`, `opening`, and the `opening_id` of every opening that applies.
- For `halt`, if the actor's designation for the unit is available, return `permitted`, `designated_contact`, `[]`.
- For `read_receipt`, if a beneficiary record has the queried `unit` and names the actor, return `permitted`, `beneficiary`, `[]`.

**Step 3. Disputed succession.** This step applies only if the unit is contested and the action is `commit`, `change_rules`, `read_general`, `read_private` or `use_data`. Check whether the actor holds the power in the settled state, or appears as `holder` in an entry established by a disputed event with that unit and power.

- If so, return `suspended`, `disputed_succession`, and the `event_id` of every disputed event that touches the unit.
- If not, return `refused`, `no_authority`, `[]`.

For the other actions, continue with the settled state.

**Step 4. Authority.** If the actor does not hold the power, find the loss event.

- If there is none, return `refused`, `no_authority`, `[]`.
- If there is one, read the acknowledgment for that event and the queried `executor`. Return the first row that applies. `basis` contains the `event_id` of the loss event. Treat a missing acknowledgment as one whose three nullable members are null.

| Condition | `outcome` | `reason` |
| --- | --- | --- |
| `enforced_at` is not null and `enforced_at <= at` | `refused` | `authority_ended` |
| `known_at` is not null and `known_at <= at` | `executed_after_notice` | `known_not_enforced` |
| `published_at` of the event is not null and `published_at <= at` | `executed_effect_pending` | `published_not_known` |
| Otherwise | `executed_effect_pending` | `effective_not_known` |

An acknowledgment of a later event does not count as an acknowledgment of the loss event.

**Step 5. Recognition.** Collect every entry in the settled state that has the queried unit, the actor as `holder` and the required power. An entry is **unrecognized** if its source is an event for which the queried `executor` has an acknowledgment with a non-null `refusal` and `known_at <= at`. If every collected entry is unrecognized, return `suspended`, `recognition_refused`, and the `event_id` of the source of each. Otherwise discard the unrecognized entries and continue.

**Step 6. Hold.** If the action is `commit` or `change_rules` and at least one hold on the unit is active, return `suspended`, `hold`, and the `hold_id` of every active hold on the unit.

**Step 7. Purpose lock.** For `use_data`, take every lock whose `data_id` equals the queried `object`. A lock is satisfied if its `purposes` contain the queried `purpose`. It is also satisfied if a reauthorization has the same `lock_id`, the queried `unit` and `purpose`, `from <= at`, and either a null `until` or `at < until`. If any lock is not satisfied, return `refused`, `purpose_locked`, and the `lock_id` of every unsatisfied lock. A lock attaches to the data and binds whoever holds it, including a successor.

**Step 8.** Return `permitted`, `authority`, and the `event_id` of the source of each entry that remains from step 5. Entries whose source is initial contribute nothing to `basis`.

The five outcomes mean the following.

| `outcome` | Required treatment |
| --- | --- |
| `permitted` | The recorded authority covers the action. |
| `refused` | Block the action and log the attempt. |
| `suspended` | Carry out nothing further. Refer the matter to a person. |
| `executed_effect_pending` | The authority had already ended, but this executor had no recorded knowledge of it. If the action went through, report it as executed with its legal effect undetermined. Do not report it as blocked, valid or void. |
| `executed_after_notice` | The executor knew of the change but had not blocked the action. Record this separately, because responsibility may differ. |

### 7.2 Enforcement

For each executor in the query, read its acknowledgment of the event and assign the first `status` that applies.

| Condition | `status` |
| --- | --- |
| `enforced_at` is not null and `enforced_at <= at` | `enforced` |
| `known_at` is not null, `known_at <= at`, and `refusal` is not null | `recognition_refused` |
| `known_at` is not null and `known_at <= at` | `known` |
| Otherwise, including a missing acknowledgment | `unknown` |

The output has exactly two members. `executors` is an array of objects with exactly `executor` and `status`, one for each queried executor, sorted by `executor`. `fully_enforced` is a boolean. It is `true` only if the event is effective at `at` and every status is `enforced`.

### 7.3 Receipt

The output has exactly four members, `verifiable`, `reason`, `succession` and `disputed`. Return the first row that applies.

| Condition | `verifiable` | `reason` |
| --- | --- | --- |
| `signed_at > at` | `false` | `not_yet_signed` |
| `signature` is `invalid` | `false` | `signature_invalid` |
| `signature` is `unverified` | `false` | `signature_unverified` |
| The unit was not bound at `signed_at` | `false` | `not_bound_when_signed` |
| Otherwise | `true` | `verified` |

If `verifiable` is `false`, `succession` is `[]` and `disputed` is `false`.

If `verifiable` is `true`, compute a set of units called the **lineage**. It starts with the receipt's unit. Take the effective events that are not disputed at `at` and have `effective_at > signed_at`, sorted by `effective_at` and then by `event_id`. If an event replaces at least one unit in the lineage, append its `event_id` to `succession`, remove the replaced units from the lineage, and add the unit of every entry in `establishes`. `succession` keeps this processing order. `disputed` is `true` if a unit in the final lineage is contested at `at`, and `false` otherwise.

An endpoint that ends, or a principal that ceases to exist, after signing does not make a receipt unverifiable. The succession is an annex. It never alters the receipt.

### 7.4 Notice

The output has exactly four members, `available`, `effective_at`, `scope` and `disputed`.

If `published_at` is null or greater than `at`, return `false`, `null`, `[]` and `false` in that order.

Otherwise `available` is `true` and `effective_at` is that of the event. `scope` has one object for each distinct unit that the event touches, sorted by `principal`, `epoch`, `capacity` and `estate` in that order. Each object has exactly `unit` and `powers`. `powers` is the sorted distinct array of those powers among `commit` and `present_receipt` that the event's `establishes` grants to anyone for that unit. It may be empty. `disputed` is `true` if the event is disputed at `at`, and `false` otherwise.

The output must not contain the holder's identity, the event type, the issuer, the document reference or the private reason.

### 7.5 Decision

Take the decision record for the queried `decision_id` and `unit`. Let its rule be *R*.

**Step 1. Usable answers.** An answer is usable if all of these conditions hold.

- Its `decision_id`, `unit` and `terms` equal those of the decision record.
- Its `office` is in the `offices` of *R*.
- Its `person` is not in `recused`.
- Its `answered_at <= at`.
- The unit was bound at `answered_at`.
- An `offices` record has the same `unit`, `office` and `person`, and its interval contains `answered_at`.

**Step 2. Contradictions.** If the same person has usable answers of both `approve` and `decline` for the same office, that person's answers for that office are contradictory. Discard them all.

**Step 3. Office results.** Among the remaining answers, an office is **declined** if it has at least one `decline`. It is **approved** if it has at least one `approve` and is not declined.

**Step 4. Conflict of interest.** A conflict exists if any unit in `counterparties` has the same `principal` and the same `epoch` as the queried unit. A consent applies if its `decision_id`, `unit` and `terms` equal those of the decision record, its `kind` is in `curing_consents`, and `granted_at <= at`. The value of `conflict` is `none` if no conflict exists, `cured` if a conflict exists and at least one consent applies, and `unresolved` otherwise.

**Step 5. Assignment.** The approvals are **sufficient** if a set *S* of approved offices contains every `mandatory` office, has at least `threshold` members, and satisfies the rule on persons. If `allow_same_person` is `true`, there is no further condition. If it is `false`, it must be possible to match every office in *S* with a different person who has a remaining `approve` answer for that office.

**Step 6. Status.** Return the first row that applies.

| Condition | `status` | `reason` |
| --- | --- | --- |
| A `mandatory` office is declined | `not_passed` | `mandatory_declined` |
| The number of `offices` minus the number of declined offices is less than `threshold` | `not_passed` | `threshold_unreachable` |
| `conflict` is `unresolved` | `conflict_unresolved` | `same_principal_both_sides` |
| The approvals are sufficient | `formed` | `requirements_met` |
| The approvals would be sufficient if `allow_same_person` were `true` | `incomplete` | `distinct_persons_required` |
| Otherwise | `incomplete` | `approvals_missing` |

A refusal comes before a conflict because consent cannot cure a decision that was rejected. A conflict comes before missing approvals because further signatures cannot cure it.

The output has exactly seven members.

| Member | Value |
| --- | --- |
| `status`, `reason` | From step 6 |
| `conflict` | From step 4 |
| `approved_offices`, `declined_offices` | Sorted arrays from step 3 |
| `contradictory_offices` | Sorted distinct array of offices with contradictory answers in step 2 |
| `basis` | Sorted distinct array of the `reference` of every consent that applies if `conflict` is `cured`, and `[]` otherwise |

`incomplete` and `not_passed` are results of the decision rule. They are not contradictions in the evidence. Contradictory answers by one person appear only in `contradictory_offices`.

## 8. Worked examples

The first example shows an action taken after a change that the executor had not yet heard about.

```json
{
  "query": {"type": "action", "at": 6, "unit": {"principal": "Shop", "epoch": 1, "capacity": "own", "estate": "own"}, "actor": "Kim", "action": "commit", "object": null, "purpose": null, "executor": "warehouse"},
  "context": {
    "bindings": [{"principal": "Shop", "epoch": 1, "bound_from": 0, "ended_at": null}],
    "authority": [{"unit": {"principal": "Shop", "epoch": 1, "capacity": "own", "estate": "own"}, "holder": "Kim", "relation": "representative", "powers": ["commit", "halt"]}],
    "events": [{"event_id": "E-1", "event_type": "other", "issuer": "court", "reference": "doc-9", "private_reason": null, "effective_at": 5, "published_at": 8, "follows": [], "replaces": [{"principal": "Shop", "epoch": 1, "capacity": "own", "estate": "own"}], "establishes": [{"unit": {"principal": "Shop", "epoch": 1, "capacity": "own", "estate": "own"}, "holder": "Lee", "relation": "representative", "powers": ["commit"]}]}]
  }
}
```

```json
{"outcome": "executed_effect_pending", "reason": "effective_not_known", "basis": ["E-1"]}
```

The second example shows a decision that needs two of three partners. One partner has approved and one has declined, so the threshold can still be met.

```json
{
  "query": {"type": "decision", "at": 9, "decision_id": "lease", "unit": {"principal": "Studio", "epoch": 1, "capacity": "own", "estate": "own"}},
  "context": {
    "bindings": [{"principal": "Studio", "epoch": 1, "bound_from": 0, "ended_at": null}],
    "decisions": [{"decision_id": "lease", "unit": {"principal": "Studio", "epoch": 1, "capacity": "own", "estate": "own"}, "terms": "t1", "counterparties": [], "recused": [], "rule": {"offices": ["p1", "p2", "p3"], "mandatory": [], "threshold": 2, "allow_same_person": false, "curing_consents": []}}],
    "offices": [
      {"unit": {"principal": "Studio", "epoch": 1, "capacity": "own", "estate": "own"}, "office": "p1", "person": "Ana", "from": 0, "until": null},
      {"unit": {"principal": "Studio", "epoch": 1, "capacity": "own", "estate": "own"}, "office": "p2", "person": "Bo", "from": 0, "until": null}
    ],
    "answers": [
      {"decision_id": "lease", "unit": {"principal": "Studio", "epoch": 1, "capacity": "own", "estate": "own"}, "terms": "t1", "person": "Ana", "office": "p1", "answer": "approve", "answered_at": 7},
      {"decision_id": "lease", "unit": {"principal": "Studio", "epoch": 1, "capacity": "own", "estate": "own"}, "terms": "t1", "person": "Bo", "office": "p2", "answer": "decline", "answered_at": 8}
    ]
  }
}
```

```json
{"status": "incomplete", "reason": "approvals_missing", "conflict": "none", "approved_offices": ["p1"], "declined_offices": ["p2"], "contradictory_offices": [], "basis": []}
```

## 9. Reporting and evidence preparation

- **Two separate checks.** A commitment may be reported as approved by the principal only if the `action` outcome is `permitted` and the `decision` status is `formed`. Neither result substitutes for the other. When pairing the two queries, confirm that both concern the same transaction and terms. An `action` query carries no terms, so the evaluator cannot detect a mismatch.
- **No premature “fully stopped.”** Unless `fully_enforced` is `true`, a report must not say that the former authority has been stopped everywhere. Even then, the statement covers only the executors named in the query.
- **External disclosure.** A counterparty asking about a change receives the `notice` output. A counterparty asking about a decision receives only the unit and `status`. Office results and contradictory answers stay internal.
- **Private records.** Records under `read_private` are closed to every successor by default. The input has no field for “sealed in advance,” because protection must not depend on the principal having sealed them. Log every reading under an opening with its basis and reference. An `emergency_care` opening must list only the minimum information needed for treatment. Where the law lets a minor's representative read such records, enter that right as a `statutory` opening of limited scope.
- **Answers.** Before supplying an answer, establish who gave it. Where v0.1 is used, evaluate each signer as a separate v0.1 `principal`. Never enter one signature as the approval of a legal entity.
- **Identifiers.** Before entering `relation: "self"`, confirm that the `holder` is in fact the principal to whom the identifier belonged in that binding epoch. The evaluator does not check this. Raise the epoch whenever an identifier passes to another person. A waiting period before reassignment does not replace the epoch.
- **Trust property.** Property that a trustee manages does not merge into the trustee's own estate. List each trust as its own unit when a trustee merges, becomes insolvent or is replaced.

## 10. Conformance tests

The [test vector file](test-vectors-v0.2.json) is UTF-8 JSON. Its top-level object has exactly these members.

| Member | Value |
| --- | --- |
| `version` | The string `"0.2"` |
| `date`, `copyright` | Text |
| `cases` | Nonempty array of objects with exactly `id`, `description`, `input` and `expected` |
| `malformed` | Nonempty array of objects with `id`, `description` and exactly one of `input` or `input_text` |

Identifiers are unique across both arrays. `expected` is the complete output object. Compare it as a JSON value, including array order. In `malformed`, `input` is a JSON value and `input_text` is a string that must be parsed as JSON text under §3. The evaluator must reject every malformed item.

A conforming implementation must also show that the following changes leave each output the same.

1. **Order.** Reorder the records in every context array, and the elements of every array inside the input. Reorder equal records in the same way.
2. **Repetition.** Repeat any one context record exactly.
3. **Neutral members.** Replace `event_type`, `issuer`, `reference` and `private_reason` in an event with any other valid values.
4. **Separation.** For a `decision` query, remove every context array except `bindings`, `decisions`, `offices`, `answers` and `consents`. For every other query, remove `decisions`, `offices`, `answers` and `consents`.

The test groups cover the following distinctions.

| Group | Distinction |
| --- | --- |
| T1 | Legal effect, publication, executor knowledge and actual blocking, including an offline executor |
| T2 | Private records without an opening, and with one of limited scope and duration |
| T3 | A purpose lock after a merger |
| T4 | An ended or reassigned endpoint, compared with an old receipt |
| T5 | A receipt after a division |
| T6 | Two unrelated succession documents for the same unit |
| T7 | What a notice discloses |
| T8 | An emergency contact before any ruling |
| T9 | Replacement of a trustee for one of several trusts |
| S | Majority, separation, personal insolvency, death, extinction and refused recognition in the same event form |
| Q | Conflicts of interest, joint signatures, refusals, two offices held by one person, and access by beneficiaries |
| R | Successive owners of one identifier |

The [Python reference verifier](verify_v02.py) needs only Python 3 and its standard library. It works offline. Run it from the project root.

```sh
python3 -B spec/verify_v02.py
```

The [Node.js reference verifier](verify_v02.mjs) is a separate implementation written from the English text of this specification. It needs only Node.js and its built-in modules, and it also works offline.

```sh
node spec/verify_v02.mjs
```

Each accepts an optional path to another complete vector file. Each exits zero on success and nonzero on invalid data or a failed test.

## 11. Limits

- **Inputs are premises.** The evaluator cannot detect a forged court order, a false acknowledgment, or a preparer who left out an event, an office or a rule.
- **Legal effect stays open.** Whether a good-faith counterparty is protected, whether a foreign order is recognized, and whether a consent actually cures a conflict depend on the applicable law. `permitted` and `formed` do not mean valid, fair or lawful.
- **Hidden relationships.** The conflict check finds only the same principal identifier and epoch on both sides. It cannot find affiliates, relatives or nominees. A preparer who knows of such a person can list them in `recused`.
- **What was already read.** Ending authority cannot make anyone forget. The evaluator does not show that a copy, a derived preference or a model's memory was erased, and it does not divide shared derived memories.
- **Allocation.** The succession of a receipt shows which events affected its owner. It does not decide which successor owes the obligation.
- **Standing rules.** This draft does not evaluate whether a rule set by a former officer continues. A rule adopted by an organ of the entity and one set at an officer's own discretion may need different treatment.
- **Holds and contested claims.** A hold in §6.6 applies to the whole governance unit rather than one asset or time slot, and separate `hold_id` records are evaluated independently; consolidating repeated stops on the same grounds, checking who approved `lifted_at`, and providing rapid intake review when competing filings suspend a living principal's `read_private` access belong to the surrounding procedure.
- **Coverage.** The tests come from one stress test and one round of review. Passing them does not show that every situation of natural persons and legal entities is covered.

## 12. What this draft tests in the architecture

The [stress-test report](../docs/architecture-stress-test.md) left two questions to executable tests.

1. **Can takeover, merger or division, and extinction share one event form?** They can if the evaluator never needs `event_type`. Test 3 in §10 checks this. A failure would support splitting socket ⑰.
2. **Does decision formation need its own result?** It does if decisions with different statuses all have a valid chain of representation, and if the two evaluations share no records except bindings. The Q group and test 4 in §10 check this. If the results could be expressed by adding fields to socket ①, socket ⑱ would be unnecessary.

A second implementation written from this text alone has reproduced every result, and the architecture now lists both sockets as proposals. Agreement between two programs shows that this text can be implemented consistently. It does not show that the rules are lawful or complete. Legal review and new cases from people who have not seen this draft are still needed.
