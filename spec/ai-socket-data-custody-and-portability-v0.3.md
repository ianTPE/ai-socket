# AI Socket Data Custody and Portability v0.3

**Independent research specification · Working draft · 2026-12-28**

**Author** Ian Chou (ianTPE) · **Primary text** English · [繁體中文](ai-socket-data-custody-and-portability-v0.3.zh-TW.md)

Copyright (c) 2026 Ian Chou (ianTPE). AI Socket Original Research. Licensed under CC BY-NC-ND 4.0.

## 1. What can a custodian do?

You want to move your family calendar without replacing your agent. The new custodian restores version 11. Your copy of the old custodian’s acknowledgment says version 12. You also withdrew permission to read appointment details yesterday. Which records could establish that the move succeeded? What may the agent still see?

This draft covers part of [socket ⑭](../framework.html#portability). It adds three independent checks. An `access` query checks authority for one operation. A `recovery` query compares the best demonstrated restore at a given holder with a confirmed version. A `review` query checks disclosures for common control. The evaluator never stores data, grants permission or carries out a move.

[Evidence Verification v0.1](ai-socket-evidence-verification-v0.1.md) and [Governance and Succession v0.2](ai-socket-governance-and-succession-v0.2.md) keep their existing rules. In v0.2, `present_receipt` also qualifies for `read_receipt`. Neither action selects a receipt. A v0.2 finding alone must never create a v0.3 grant. A separate grant must specify the exact operation and object.

Sections 2–6 and 8 define conformance. The English text governs if the editions differ.

## 2. Evidence and identifiers

Each evaluation uses one snapshot for one governance unit at one cutoff. Before submitting it, the preparer must verify the binding of the principal, the authority of decision makers, any required shared consent, and the provenance and time of the records. Use stable, opaque identifiers scoped to the correct principal and binding epoch. A change of provider alone preserves these identifiers.

An object names one record or one precisely defined view. The free/busy view, appointment details, a full receipt and a selection of refund fields must have distinct identifiers. A grant for one view never includes another. Do not include personal content in the query. Scope identifiers must be resolved before evaluation.

For access, obtain the current authority revision independently of the copy being restored. Use a new revision after a withdrawal or a change in who can decide, including incapacity or death that changes authority. Carry forward only grants confirmed for the new revision. When current authority, consent or the completeness of the relevant grant record is unsettled, supply `null` for `current_revision`. A data version cannot determine an authority revision.

## 3. Input rules

The input is a JSON object with exactly `query` and `context`. Each is an object. The query has `type` equal to `access`, `recovery` or `review` and the other fields defined below. All listed fields are required. Reject extra fields, repeated JSON keys, invalid types and invalid values. Validate every row, including unrelated rows, before returning any finding. Rejection produces no finding.

An identifier is a nonempty string of ASCII characters U+0021 through U+007E. Compare exactly, including case, with no wildcard or prefix expansion. Times are integers from 0 through 9007199254740991 on a shared clock. Revisions and versions are integers from 1 through that same maximum. Reject fractional and exponent notation and booleans in numeric fields.

Only fields explicitly allowing `null` may contain it. Arrays may be empty. Row order and exact repetitions have no effect. Outputs contain exactly the fields specified for their query.

## 4. Access to one object

The query adds `at` (time) and five operation fields. These are `actor`, `object` and `purpose` (identifiers), `action` (one of the four values below), and `recipient` (an identifier for `present`, otherwise `null`).

| Action | Scope of one grant |
| --- | --- |
| `store` | Keep the selected object, including a sealed package. |
| `read` | Inspect the contents of that object. |
| `use` | Process the specified view for the named purpose, such as scheduling. |
| `present` | Deliver the specified object to the named recipient. |

No action implies another. A service can forward a prepared package without inspecting it. If it must read the contents to prepare the package, check `read` separately. Saving a result requires its own `store` grant. A transfer requires authority to present to the destination and authority for the destination to store the selected object.

The context contains `current_revision` (revision or `null`) and `grants` (array). Each grant contains the five operation fields, `id` (identifier), `revision`, `from` and `until` (times with `from` earlier than `until`), and `revoked_at` (time or `null`). Reject different grants sharing an ID. A withdrawal may precede the start of a grant.

If `current_revision` is `null`, return `outcome` of `suspended` and an empty `basis` array. Pause this operation for review. Otherwise select grants with the current revision and all five fields equal to the query in the same row. Require `from <= at < until` and either `revoked_at` null or `at < revoked_at`.

Return `basis` as the distinct matching grant IDs in ascending ASCII order. Set `outcome` to `permitted` if that array is nonempty, otherwise `refused`. Only `permitted` supports this operation under the supplied premises. Other checks, including purpose restrictions under ⑤ and any necessary collective decision under ⑱, still apply.

## 5. Recovery at a specific holder

The query adds `object` and `holder` (identifiers). The holder may be the principal. The context contains `confirmed_version` (version or `null`) and `copies` (array). Each copy contains `object`, `holder`, `version` and `restored` (boolean).

Use a single increasing version sequence per object. The confirmed version is the last independently documented acknowledgment at the cutoff. Only record `restored` as true after a successful restore and integrity check against the corresponding version. An acknowledgment alone is insufficient. Use results from the same recovery exercise.

Return `version` as the greatest successfully restored version matching both identifiers, or `null` if none. Set `outcome` using the first applicable row.

| Condition | Outcome |
| --- | --- |
| No demonstrated restore | `unproven` |
| No confirmed version, or the recovered version is higher | `unconfirmed` |
| Recovered version is lower | `behind` |
| Versions agree | `matched` |

A match concerns one exercise. It gives no authority to replay old grants or proof of future availability.

## 6. Common control

The query adds `agent` and `custodian`, identifiers of the two providers. The context contains `controllers`, an array of rows with `provider` and `controller` identifiers in one namespace. Supply known controlling parties, including known ultimate controllers. The evaluator does not discover indirect relationships.

Return only `outcome`. Return `shared_control` if the providers are identical, one is listed as controlling the other, or their listed controllers overlap. Otherwise return `undisclosed` if either provider has no listed controller. In all other cases return `no_match`.

None of these findings establishes impartiality. Two companies can omit the same relationship from their disclosures. Independent investigation and remedies remain necessary.

## 7. Worked example

A custodian may present the selected refund terms to a mediator. Can it read those terms itself? The following request uses a separate operation on the same object.

```json
{
  "query": {
    "type": "access", "at": 20, "actor": "vault",
    "object": "P.hotel.R1.refund", "action": "read",
    "purpose": "dispute", "recipient": null
  },
  "context": {
    "current_revision": 4,
    "grants": [{
      "id": "p", "revision": 4, "actor": "vault",
      "object": "P.hotel.R1.refund", "action": "present",
      "purpose": "dispute", "recipient": "mediator",
      "from": 10, "until": 30, "revoked_at": null
    }]
  }
}
```

The result is `{"outcome":"refused","basis":[]}`. Change just the query operation to `present` with recipient `mediator`. The result becomes `{"outcome":"permitted","basis":["p"]}`.

## 8. Conformance tests

Run `python3 -B spec/verify_v03.py` and `node spec/verify_v03.mjs` from the repository root. The [vector suite](test-vectors-v0.3.json) contains 53 valid inputs and 30 malformed inputs. Each evaluator must return the specified answer for every valid input, including after reversing and repeating evidence rows, and reject every malformed input.

| Group | What changes |
| --- | --- |
| C | The custodian closes and the remaining copy may be stale or missing. |
| P | The holder attempts to read, use or present data outside a grant. |
| M | Only the custodian changes, or an old grant reappears after restoration. |
| S | Shared authority changes between incapacity and death. |
| I | Providers disclose a common controller or omit a hidden affiliation. |
| L | The principal keeps data locally and may lose the only device. |

## 9. What remains unknown

For the calendar in section 1, a successful restore of 11 against a confirmation of 12 yields `behind`. If the only authority record comes from that old copy, access is `suspended`. When an independent current revision excludes the old grant, that grant no longer permits access even after version 12 is recovered.

The evaluator assumes the input records are reliable. It cannot prove that a custodian never read a file in secret, an agent forgot a detail, a provider erased all copies or the records disclose every conflict. Backup duties, deadlines, independent review and responsibility for losses must be established outside these checks.
