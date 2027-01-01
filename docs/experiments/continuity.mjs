// Second implementation of the decision rules for normalized lab inputs only.
// Copyright (c) 2026 Ian Chou (ianTPE). AI Socket Original Research. Licensed under CC BY-NC-ND 4.0.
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

const amountOk = n => Number.isSafeInteger(n) && n > 0
// An ID is text with something besides spaces, tabs and line breaks.
const paymentId = ({ payment }) =>
  typeof payment === "string" && /[^ \t\r\n]/.test(payment) ? payment : undefined
// The default string order compares UTF-16 units. Buffers would merge unpaired surrogates.
const byCodePoint = (a, b) => {
  const x = [...a], y = [...b], i = x.findIndex((c, n) => c !== y[n])
  return i < 0 ? x.length - y.length : x[i].codePointAt(0) - (y[i]?.codePointAt(0) ?? -1)
}
const parties = { refund: ["processor", "bank"], booking: ["service", "venue"] }

// Fold receipts into one entry per payment. An unlinked or contradictory receipt voids the totals.
function balance({ due, operation }, receipts, lastStage) {
  const uncertain = { status: "uncertain" }
  if (!matches(due.operation, operation) || !amountOk(due.amount)) return uncertain
  if (receipts.some(r => !amountOk(r.amount) || r.unit !== due.unit)) return uncertain
  const approvals = new Map(), payments = new Map()
  for (const receipt of receipts) {
    const { state, source, amount, occurred_at } = receipt, payment = paymentId(receipt)
    if (state === "approved") {
      if ((approvals.get(occurred_at) ?? amount) !== amount) return uncertain
      approvals.set(occurred_at, amount)
      continue
    }
    if (payment === undefined) return uncertain
    if (!payments.has(payment)) payments.set(payment, { released: null, arrived: null, returned: null, seen: [] })
    const entry = payments.get(payment)
    const column = state === "returned" ? "returned" : state === lastStage ? "arrived" : "released"
    if (entry[column] !== null && entry[column] !== amount) return uncertain
    if (entry.seen.some(x => x.column === column && x.source === source && x.occurred_at !== occurred_at))
      return uncertain
    entry[column] = amount
    entry.seen.push({ column, source, occurred_at })
  }
  let arrived = 0, in_transit = 0
  const listed = []
  for (const [payment, { released, arrived: credit, returned, seen }] of payments) {
    const since = column => Math.min(...seen.filter(x => x.column === column).map(x => x.occurred_at))
    // More credited than released, or credited before any release, needs a second look.
    if (released !== null && credit !== null && (credit > released || since("arrived") < since("released")))
      return uncertain
    // What stays with the payee. After a return this is known in two cases only.
    let kept = credit ?? 0
    if (returned !== null) {
      const cameBack = since("returned")
      if (seen.some(x => x.column !== "returned" && x.occurred_at >= cameBack)) return uncertain
      if (released !== null && returned === released) kept = 0
      else if (credit !== null && credit === released && returned < credit) kept = credit - returned
      else return uncertain
    }
    if (credit === null && returned === null) in_transit += released
    arrived += kept
    listed.push({ payment, released, arrived: credit, returned })
  }
  listed.sort((a, b) => byCodePoint(a.payment, b.payment))
  const approved = approvals.size ? approvals.get(Math.max(...approvals.keys())) : null
  const gap = due.amount - arrived - in_transit
  let status = "short"
  if (gap < 0) status = "excess"
  else if (gap === 0) status = in_transit > 0 ? "in_transit" : "settled"
  else if (listed.length && in_transit === 0 && approved !== null && arrived >= approved) status = "partial_approval"
  return { status, unit: due.unit, due: due.amount, approved, arrived, in_transit, payments: listed }
}

// Stages are in reverse workflow order. Only a strict inversion is diagnostic.
function inverted(records, stages) {
  let earliestLater = Infinity
  for (const stage of stages) {
    const times = records.filter(r => r.state === stage).map(r => r.occurred_at)
    if (times.some(t => t > earliestLater)) return true
    earliestLater = Math.min(earliestLater, ...times)
  }
  return false
}

// First occurrences for the stages. Release and arrival are compared within a payment.
function outOfOrder(records, stages) {
  const first = stages.map(stage =>
    Math.min(...records.filter(r => r.state === stage).map(r => r.occurred_at)))
  for (let later = 0; later < stages.length; later++)
    for (let earlier = Math.max(later + 1, 2); earlier < stages.length; earlier++)
      if (Number.isFinite(first[earlier]) && first[earlier] > first[later]) return true
  const [last, before] = stages
  return records.some(r => r.state === before && paymentId(r) && records.some(x =>
    x.state === last && paymentId(x) === paymentId(r) && x.occurred_at < r.occurred_at))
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
  const { due } = input
  const priced = due == null ? [] : [progress[op.kind][0], progress[op.kind][1], "approved", "returned"]
  for (const row of input.events) {
    if (!inScope(row.operation, op) || row.known_at > at) continue
    if (!same(row.operation, op)) return report(input, "hold", "intent_collision", null)
    const { state, source } = row
    if (!sources.has(source)) continue
    const venue = source === "venue" && ["booked", "held"].includes(state)
    if (state === "handoff_refused" && row.actor != null && row.actor !== agent) continue
    const returned = state === "returned" && priced.includes(state)
    if (!venue && !returned && !allowed.includes(state)) warnings.add("unsupported")
    else if (row.occurred_at == null || row.occurred_at > row.known_at) warnings.add("time_uncertain")
    else if (state === "cancel_requested" || state === "cancelled")
      warnings.add(source === "service" ? state : "cancel_reported")
    else if (state === "declined" && source !== "service") warnings.add("refusal_reported")
    else if (returned ? !parties[op.kind].includes(source) : !venue && roles[state] !== source) {
      warnings.add("source_mismatch")
      const claim = { state, source }
      if (priced.includes(state) && paymentId(row)) claim.payment = row.payment
      claims.push(claim)
    }
    else if (state === "handoff_refused") warnings.add(row.actor ? "handoff_refused" : "handoff_unclear")
    else if (venue && !venueCanConfirm(input, row)) warnings.add("venue_check")
    else records.push(row)
  }

  const stages = progress[op.kind]
  const best = summarize(records, stages)
  let amounts
  if (due != null) {
    const receipts = records.filter(r => priced.includes(r.state))
    if (["time_uncertain", "unsupported", "refusal_reported"].some(w => warnings.has(w)))
      amounts = { status: "uncertain" }
    else if (receipts.length) amounts = balance(input, receipts, stages[0])
  }
  const answer = recommend(input, records, warnings, best, stages[0], amounts)
  if (amounts) answer.balance = amounts
  if (due != null) {
    if (outOfOrder(records, stages)) answer.sequence_warning = true
  } else if (inverted(records, stages)) answer.sequence_warning = true
  // One party's word about another party's step, unless the responsible party has confirmed it.
  const open = claims.filter(({ state, payment }) => !records.some(r =>
    r.state === state && (payment === undefined || r.payment === payment)))
  const text = ({ state, source, payment = "" }) => [state, source, payment].join(" ")
  const unconfirmed = [...new Map(open.map(claim => [text(claim), claim])).values()]
    .sort((a, b) => byCodePoint(text(a), text(b)))
  if (unconfirmed.length) answer.unconfirmed = unconfirmed
  return answer
}

function recommend(input, records, warnings, best, lastStage, amounts) {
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
  if (amounts?.status === "uncertain") return report(input, "hold", "amount_uncertain", best)
  if (amounts?.payments.length) {
    const { status } = amounts
    const step = status === "settled" ? "closed" : ["short", "in_transit"].includes(status) ? "track" : "hold"
    return report(input, step, status, best)
  }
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
