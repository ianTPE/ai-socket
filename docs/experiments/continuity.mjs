// Second implementation of the decision rules for normalized lab inputs only.
// python3 -B docs/experiments/continuity.py --cases | node docs/experiments/continuity.mjs
import assert from "node:assert/strict"
import { readFileSync } from "node:fs"
import { isDeepStrictEqual as same } from "node:util"

const roles = {
  sent: "sender", accepted: "service", absent: "service", declined: "service",
  handoff_refused: "service",
  approved: "service", released: "processor", credited: "bank",
  booked: "service", used: "venue"
}
const progress = {
  refund: ["credited", "released", "approved", "accepted"],
  booking: ["used", "booked", "accepted"]
}
const report = (input, step, reason, progress = "unknown", retry_id = null) =>
  ({ as_of: input.at, step, reason, progress, retry_id })

function retry(input, records) {
  const { operation: op, authority, gate, at } = input
  const sends = records.filter(r => r.state === "sent")
  const empty = records.filter(r => r.state === "absent")
  if (!sends.length) return report(input, "lookup", "unknown")
  if (!empty.length) return report(input, "lookup", "sent_only")
  const last = Math.max(...sends.map(s => s.occurred_at))
  if (!empty.some(r => r.occurred_at > last)) return report(input, "lookup", "refresh")
  const hold = reason => report(input, "hold", reason)
  if (authority.submit !== true) return hold("no_submit_authority")
  if (gate?.issuer !== op.service || !same(gate.operation, op)) return hold("no_matching_gate")
  if (!(at >= gate.start && at < gate.accept_until && gate.retain_until >= gate.accept_until))
    return hold("window")
  if (![gate.downstream, gate.across_agents, gate.reject_late, gate.atomic].every(v => v === true))
    return hold("incomplete_guard")

  if (gate.mode === "replacement" && gate.prior_fenced_unused === true &&
      gate.fence_at > last && gate.fence_at <= at && gate.single_use === true &&
      typeof gate.replacement_id === "string" && gate.replacement_id.trim() &&
      sends.every(r => gate.fenced_attempts?.includes(r.attempt)))
    return report(input, "retry_same", "fenced", "unknown", gate.replacement_id)
  if (gate.mode === "same_intent" && gate.covers_history === true)
    return report(input, "retry_same", "protected", "unknown", op.intent)
  return hold("unresolved_prior")
}

function venueCanConfirm({ venue_mandate: m, operation }, row) {
  return row.state === "booked" && m && same(m.operation, operation) &&
    m.issuer === operation.service && m.actor === row.source && m.stage === row.state &&
    row.occurred_at >= m.start && row.occurred_at < m.until
}

function summarize(records, stages) {
  const best = stages.find(stage => records.some(r => r.state === stage))
  const refusals = new Set(records.filter(r => r.state === "declined").map(r => r.occurred_at))
  if (!refusals.size) return best ?? "unknown"
  if (refusals.size !== 1 || (best && best !== "accepted")) return "conflict"
  const [decision] = refusals
  return records.some(r => r.state === "accepted" && r.occurred_at >= decision)
    ? "conflict" : "declined"
}

function evaluate(input) {
  const { operation: op, authority: auth, at, agent } = input
  if (!(auth.query === true && auth.actor === agent && same(op, auth.operation)
      && at >= auth.start && at < auth.until)) return report(input, "hold", "no_query_authority", null)

  const records = [], warnings = new Set()
  for (const row of input.events) {
    const { operation: ref, source, actor, state, known_at, occurred_at } = row
    if (known_at > at || ref.service !== op.service || ref.principal !== op.principal ||
        ref.intent !== op.intent || ref.epoch !== op.epoch) continue
    const allowed = ["sent", "declined", "absent", "handoff_refused", ...progress[ref.kind]]
    const unsupported = state === "unsupported" && allowed.some(s => roles[s] === source)
    const venue = ref.kind === "booking" && source === "venue" && ["booked", "held"].includes(state)
    if (!venue && !unsupported && (!allowed.includes(state) || roles[state] !== source)) continue
    if (state === "handoff_refused" && actor != null && actor !== agent) continue
    if (!same(row.operation, op)) return report(input, "hold", "intent_collision", null)
    if (unsupported) warnings.add("unsupported")
    else if (occurred_at == null || occurred_at > known_at) warnings.add("time_uncertain")
    else if (state === "handoff_refused") warnings.add(actor ? "handoff_refused" : "handoff_unclear")
    else if (venue && !venueCanConfirm(input, row)) warnings.add("venue_check")
    else records.push(row)
  }

  const stages = progress[op.kind]
  const best = summarize(records, stages)
  for (const reason of ["handoff_refused", "handoff_unclear", "time_uncertain", "unsupported"]) {
    if (warnings.has(reason)) return report(input, "hold", reason, best)
  }
  if (best === "conflict") return report(input, "hold", best, best)
  if (warnings.has("venue_check") && !["booked", "used"].includes(best))
    return report(input, "hold", "venue_check", best)
  if (best === "unknown") return retry(input, records)
  const closed = best === stages[0] || best === "declined"
  return report(input, closed ? "closed" : "track", best, best)
}

const cases = JSON.parse(readFileSync(0, "utf8"))
assert(Array.isArray(cases) && cases.length > 0, "expected a nonempty list of test cases")
assert.equal(new Set(cases.map(test => test.id)).size, cases.length, "duplicate test ID")
for (const { id, input, expected } of cases) {
  assert.deepEqual(evaluate(input), expected, id)
  if (expected.reason === "no_query_authority") {
    const restricted = Object.create(input, {
      events: { get() { throw new Error("unauthorized event read") } }
    })
    assert.deepEqual(evaluate(restricted), expected, id + " (events unavailable)")
  }
  const events = [...input.events].reverse().concat(input.events)
  assert.deepEqual(evaluate({ ...input, events }), expected, id + " (reversed and duplicated)")
}
console.log("Node.js PASS | " + cases.length + " scenarios | reversed and duplicated events checked")
