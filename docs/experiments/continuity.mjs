// Second implementation of the decision rules for normalized lab inputs only.
// python3 -B docs/experiments/continuity.py --cases | node docs/experiments/continuity.mjs
import assert from "node:assert/strict"
import { readFileSync } from "node:fs"
import { isDeepStrictEqual as same } from "node:util"

const roles = {
  sent: "sender", accepted: "service", absent: "service", declined: "service",
  handoff_refused: "service", not_found: "service", cancelled: "service", cancel_requested: "service",
  approved: "service", released: "processor", credited: "bank",
  booked: "service", used: "venue"
}
const progress = {
  refund: ["credited", "released", "approved", "accepted"],
  booking: ["used", "booked", "accepted"]
}
const report = (input, step, reason, progress = "unknown", retry_id = null) =>
  ({ as_of: input.at, step, reason, progress, retry_id })

const inScope = (ref, op) => ref.principal === op.principal && ref.epoch === op.epoch &&
  ref.service === op.service && ref.intent === op.intent
const matches = (ref, op) => inScope(ref, op) && same(ref, op)

// A fixed pair avoids confusing two agents' local counters.
function attemptKey(item) {
  if (typeof item?.actor !== "string" || !item.actor.trim() ||
      !Number.isSafeInteger(item.attempt) || item.attempt < 1) return null
  return JSON.stringify([item.actor, item.attempt])
}

// Each issue must extend a single chain. A fork or an unrelated cycle fails the check.
// Returns the tokens from first to last, or null.
function issueChain(issues, op) {
  const issued = new Map(), next = new Map()
  for (const item of issues ?? []) {
    if (!inScope(item.operation, op)) continue
    if (!same(item.operation, op)) return null
    const { id, replaces } = item
    if (typeof id !== "string" || !id.trim() || id === op.intent) return null
    if (issued.has(id)) {
      if (!same(issued.get(id), item)) return null
      continue
    }
    if (next.has(replaces) || (replaces !== null && item.disabled_unused !== true)) return null
    issued.set(id, item)
    next.set(replaces, id)
  }
  const chain = []
  for (let id = next.get(null); id !== undefined && chain.length < issued.size; id = next.get(id)) chain.push(id)
  return chain.length > 0 && chain.length === issued.size ? chain : null
}

function retry(input, records) {
  const { operation: op, authority, at } = input
  const hold = reason => report(input, "hold", reason)
  const sends = records.filter(r => r.state === "sent")
  const attempts = new Map()
  for (const send of sends) {
    const key = attemptKey(send)
    const known = attempts.get(key) ?? send
    if (key === null || known.occurred_at !== send.occurred_at || known.reference !== send.reference)
      return hold("unresolved_prior")
    attempts.set(key, send)
  }
  const empty = records.filter(r => r.state === "absent")
  if (!sends.length) return report(input, "lookup", "unknown")
  if (!empty.length) return report(input, "lookup", "sent_only")
  const last = Math.max(...sends.map(s => s.occurred_at))
  if (!empty.some(r => r.occurred_at > last)) return report(input, "lookup", "refresh")
  if (authority.submit !== true) return hold("no_submit_authority")
  const { gate } = input
  if (!gate || !matches(gate.operation, op) || gate.issuer !== op.service) return hold("no_matching_gate")
  if (!(at >= gate.start && at < gate.accept_until && gate.retain_until >= gate.accept_until))
    return hold("window")
  if (![gate.downstream, gate.across_agents, gate.reject_late, gate.atomic, gate.intent_once].every(v => v === true))
    return hold("incomplete_guard")

  if (gate.mode === "replacement" && gate.prior_fenced_unused === true &&
      gate.fence_at > last && gate.fence_at <= at && gate.single_use === true) {
    const covered = new Set((gate.fenced_attempts ?? []).map(attemptKey))
    const chain = issueChain(gate.replacements, op)
    const latest = chain?.at(-1)
    if (latest === undefined || latest !== gate.replacement_id || covered.has(null) ||
        [...attempts.keys()].some(key => !covered.has(key)) ||
        sends.some(r => r.reference !== op.intent && !chain.includes(r.reference)))
      return hold("unresolved_prior")
    // A blocked send may have taken its token out of service.
    if (sends.some(r => r.reference === latest)) return hold("replacement_sent")
    return report(input, "retry_same", "fenced", "unknown", latest)
  }
  if (gate.mode === "same_intent" && gate.covers_history === true)
    return report(input, "retry_same", "protected", "unknown", op.intent)
  return hold("unresolved_prior")
}

function venueCanConfirm({ venue_mandate: m, operation }, row) {
  return row.state === "booked" && m && matches(m.operation, operation) &&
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

function followUp(plan, operation, at) {
  const uncertain = { coverage: "uncertain" }
  if (!plan || !matches(plan.operation, operation) || plan.deadline < plan.check_at) return uncertain
  const commitments = new Map(), receipts = []
  for (const record of plan.records) {
    if (!inScope(record.operation, operation) || record.plan_id !== plan.id ||
        record.known_at > at || !same(operation, record.operation) || record.source !== record.agent) continue
    const { occurred_at, state, agent, commitment } = record
    if (occurred_at == null || occurred_at > record.known_at) return uncertain
    if (state === "received") {
      receipts.push({ agent, commitment })
      continue
    }
    if (!["accepted", "released"].includes(state)) return uncertain
    if (!commitments.has(commitment)) commitments.set(commitment, { agent })
    const pair = commitments.get(commitment)
    if (pair.agent !== agent || (state in pair && pair[state] !== occurred_at)) return uncertain
    pair[state] = occurred_at
  }
  const actors = new Set()
  for (const { agent, accepted, released } of commitments.values()) {
    if (accepted == null || (released != null && released <= accepted)) return uncertain
    if (released == null) actors.add(agent)
  }
  const coverage = actors.size === 0 ? "unconfirmed" : actors.size === 1 ? "single" : "overlap"
  const { check_at, deadline } = plan
  const clock = at >= deadline ? "deadline_reached" : at >= check_at ? "check_due" : "pending"
  const answer = { coverage, lead: actors.size === 1 ? [...actors][0] : null, check_at, deadline, clock }
  if (coverage === "unconfirmed") {
    const evidence = commitments.size ? ["all_released"] : []
    if (receipts.some(r => commitments.get(r.commitment)?.agent !== r.agent)) evidence.push("receipt_only")
    answer.evidence = evidence.length ? evidence : ["no_record"]
  }
  return answer
}

function evaluate(input) {
  const { operation: op, authority: auth, at, agent } = input
  if (!(auth.query === true && auth.actor === agent && matches(auth.operation, op)
      && at >= auth.start && at < auth.until)) return report(input, "hold", "no_query_authority", null)
  if (input.binding !== "confirmed") return report(input, "hold", "unresolved_intent", null)
  const answer = assessEvents(input)
  if (answer.progress !== null && auth.follow_up === true)
    answer.follow_up = followUp(input.plan, op, at)
  return answer
}

function assessEvents(input) {
  const { operation: op, at, agent } = input
  const records = [], warnings = new Set(), claims = []
  const allowed = ["sent", "declined", "absent", "handoff_refused", "not_found",
                   "cancel_requested", "cancelled", ...progress[op.kind]]
  const sources = new Set(allowed.map(state => roles[state]))
  for (const row of input.events) {
    if (!inScope(row.operation, op) || row.known_at > at) continue
    if (!same(row.operation, op)) return report(input, "hold", "intent_collision", null)
    const { state, source } = row
    if (!sources.has(source)) continue
    const venue = source === "venue" && ["booked", "held"].includes(state)
    if (state === "handoff_refused" && row.actor != null && row.actor !== agent) continue
    if (!venue && !allowed.includes(state)) warnings.add("unsupported")
    else if (row.occurred_at == null || row.occurred_at > row.known_at) warnings.add("time_uncertain")
    else if (state === "cancel_requested" || state === "cancelled")
      warnings.add(source === "service" ? state : "cancel_reported")
    else if (state === "declined" && source !== "service") warnings.add("refusal_reported")
    else if (!venue && roles[state] !== source) {
      warnings.add("source_mismatch")
      claims.push({ state, source })
    }
    else if (state === "handoff_refused") warnings.add(row.actor ? "handoff_refused" : "handoff_unclear")
    else if (venue && !venueCanConfirm(input, row)) warnings.add("venue_check")
    else records.push(row)
  }

  const stages = progress[op.kind]
  const best = summarize(records, stages)
  const answer = recommend(input, records, warnings, best, stages[0])
  // Stages are in reverse workflow order. Only a strict inversion is diagnostic.
  let earliestLater = Infinity
  for (const stage of stages) {
    let earliest = earliestLater
    for (const row of records) {
      if (row.state !== stage) continue
      if (row.occurred_at > earliestLater) answer.sequence_warning = true
      earliest = Math.min(earliest, row.occurred_at)
    }
    earliestLater = earliest
  }
  // One party's word about another party's step, unless the responsible party has confirmed it.
  const open = claims.filter(({ state }) => !records.some(r => r.state === state))
  const text = ({ state, source }) => state + " " + source
  const unconfirmed = [...new Map(open.map(claim => [text(claim), claim])).values()]
    .sort((a, b) => text(a) < text(b) ? -1 : 1)
  if (unconfirmed.length) answer.unconfirmed = unconfirmed
  return answer
}

function recommend(input, records, warnings, best, lastStage) {
  const stops = ["handoff_refused", "handoff_unclear", "time_uncertain", "cancelled",
                 "cancel_requested", "cancel_reported", "refusal_reported", "unsupported"].filter(r => warnings.has(r))
  if (stops.length) {
    const answer = report(input, "hold", stops[0], best)
    if (stops.length > 1) answer.stop_reasons = stops
    return answer
  }
  if (best === "conflict") return report(input, "hold", best, best)
  if (warnings.has("venue_check") && !["booked", "used"].includes(best))
    return report(input, "hold", "venue_check", best)
  if (best === "unknown") {
    if (warnings.has("source_mismatch")) return report(input, "hold", "source_mismatch")
    return retry(input, records)
  }
  const closed = best === lastStage || best === "declined"
  return report(input, closed ? "closed" : "track", best, best)
}

function guardedRows(input, planId) {
  const op = input.operation
  function header(fields) {
    return new Proxy(fields, {
      get(target, key) {
        if (!Object.hasOwn(target, key)) throw new Error("out-of-scope read of " + String(key))
        return target[key]
      }
    })
  }
  const rows = ["principal", "epoch", "service", "intent"].map(key => {
    const { principal, epoch, service, intent } = op
    const ref = { principal, epoch, service, intent, [key]: key === "epoch" ? epoch + 1 : op[key] + "-other" }
    return header({ operation: header(ref) })
  })
  if (planId !== undefined) rows.push(header({ operation: op, plan_id: planId + "-other" }))
  rows.push(header({ operation: op, plan_id: planId, known_at: input.at + 1 }))
  return rows
}

const cases = JSON.parse(readFileSync(0, "utf8"))
assert(Array.isArray(cases) && cases.length > 0, "expected a nonempty list of test cases")
assert.equal(new Set(cases.map(test => test.id)).size, cases.length, "duplicate test ID")
for (const { id, input, expected } of cases) {
  assert.deepEqual(evaluate(input), expected, id)
  const restricted = Object.create(input)
  const hidden = "follow_up" in expected ? [] : ["plan"]
  if (["no_query_authority", "unresolved_intent"].includes(expected.reason)) hidden.push("events", "gate")
  for (const key of hidden) {
    Object.defineProperty(restricted, key, { get() { throw new Error(id + " accessed " + key) } })
  }
  if (!hidden.includes("events")) {
    restricted.events = [...guardedRows(input), ...input.events]
    // Tokens issued for the four neighboring operations must stay unread.
    if (Array.isArray(input.gate?.replacements)) {
      const replacements = [...guardedRows(input).slice(0, 4), ...input.gate.replacements]
      restricted.gate = { ...input.gate, replacements }
    }
  }
  if (!hidden.includes("plan") && input.plan) {
    const records = [...guardedRows(input, input.plan.id), ...input.plan.records]
    restricted.plan = { ...input.plan, records }
  }
  assert.deepEqual(evaluate(restricted), expected, id + " (restricted)")
  const duplicate = list => [...list].reverse().concat(list)
  const replay = { ...input, events: duplicate(input.events) }
  if (input.plan) replay.plan = { ...input.plan, records: duplicate(input.plan.records) }
  for (const key of ["replacements", "fenced_attempts"]) {
    if (Array.isArray(input.gate?.[key])) replay.gate = { ...replay.gate, [key]: duplicate(input.gate[key]) }
  }
  assert.deepEqual(evaluate(replay), expected, id + " (reversed and duplicated)")
}
console.log("Node.js PASS | " + cases.length + " scenarios | replay and access guards checked")
