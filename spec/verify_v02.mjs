// AI Socket Governance and Succession v0.2 — independent Node.js evaluator.
// Copyright (c) 2026 Ian Chou (ianTPE). AI Socket Original Research. Licensed under CC BY-NC-ND 4.0.
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

export class InputError extends Error {}

function requireInput(ok, message = 'Invalid input') {
  if (!ok) throw new InputError(message);
}

const own = (object, key) => Object.prototype.hasOwnProperty.call(object, key);
const isObject = x => x !== null && typeof x === 'object' && !Array.isArray(x);
const integer = x => typeof x === 'bigint' || Number.isSafeInteger(x);

// §§3–4. Decode names before comparing them. Keep integers exact and retain
// the distinction between integer and non-integer tokens even inside a suite.
function parse(text) {
  requireInput(typeof text === 'string', 'Expected JSON text');
  const stringToken = /"(?:[^"\\\u0000-\u001f]|\\(?:["\\/bfnrt]|u[0-9a-fA-F]{4}))*"/y;
  const scalarToken = /true|false|null|-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[Ee][+-]?\d+)?/y;
  let pos = 0;

  function space() {
    while (pos < text.length && ' \t\r\n'.includes(text[pos])) pos++;
  }

  function token(pattern) {
    pattern.lastIndex = pos;
    const match = pattern.exec(text);
    requireInput(match, 'Invalid JSON token at ' + pos);
    pos = pattern.lastIndex;
    return match[0];
  }

  function take(char) {
    space();
    if (text[pos] !== char) return false;
    pos++;
    return true;
  }

  function value() {
    space();
    if (text[pos] === '"') return JSON.parse(token(stringToken));
    if (take('{')) {
      const fields = new Map();
      if (!take('}')) {
        do {
          space();
          const name = JSON.parse(token(stringToken));
          requireInput(!fields.has(name), 'Repeated JSON key ' + name);
          requireInput(take(':'), 'Missing colon at ' + pos);
          fields.set(name, value());
        } while (take(','));
        requireInput(take('}'), 'Unclosed object at ' + pos);
      }
      return Object.fromEntries(fields);
    }
    if (take('[')) {
      const items = [];
      if (!take(']')) {
        do items.push(value()); while (take(','));
        requireInput(take(']'), 'Unclosed array at ' + pos);
      }
      return items;
    }
    const raw = token(scalarToken);
    if (raw === 'null' || raw === 'true' || raw === 'false') return JSON.parse(raw);
    // No field accepts a fraction or exponent. A sentinel lets us load a
    // malformed.input independently of other cases in the same JSON file.
    if (/[.Ee]/.test(raw)) return NaN;
    const n = Number(raw);
    return Number.isSafeInteger(n) ? (n === 0 ? 0 : n) : BigInt(raw);
  }

  const result = value();
  space();
  requireInput(pos === text.length, 'Trailing JSON data at ' + pos);
  return result;
}

// Structural equality (§4.9). Preserve array order. Quoting strings keeps
// composite keys unambiguous even when identifiers contain punctuation.
function canonical(value) {
  if (integer(value)) return String(value);
  if (Array.isArray(value)) return '[' + value.map(canonical).join(',') + ']';
  if (isObject(value)) {
    const pairs = Object.keys(value).sort().map(k => JSON.stringify(k) + ':' + canonical(value[k]));
    return '{' + pairs.join(',') + '}';
  }
  requireInput(value === null || ['boolean', 'string'].includes(typeof value));
  return JSON.stringify(value);
}

function compare(a, b) {
  if (typeof a !== 'string') return a < b ? -1 : a > b ? 1 : 0;
  // UTF-16 lexicographic order differs from code point order above U+FFFF.
  for (let i = 0; i < a.length && i < b.length;) {
    const x = a.codePointAt(i), y = b.codePointAt(i);
    if (x !== y) return x - y;
    i += x > 0xffff ? 2 : 1;
  }
  return a.length - b.length;
}

const sorted = values => [...new Set(values)].sort(compare);
const samePrincipal = (x, y) => x.principal === y.principal && compare(x.epoch, y.epoch) === 0;
const sameUnit = (x, y) => samePrincipal(x, y) && x.capacity === y.capacity && x.estate === y.estate;
const byUnit = (x, y) => compare(x.principal, y.principal) || compare(x.epoch, y.epoch)
  || compare(x.capacity, y.capacity) || compare(x.estate, y.estate);

// §5. Validators throw on the first violation. All context records, including
// unused records, pass through the same validators before query evaluation.
const string = x => requireInput(typeof x === 'string', 'Expected a string');
const text = x => requireInput(typeof x === 'string' && /[^\p{White_Space}\u001c-\u001f]/u.test(x), 'Blank or invalid text');
const time = x => requireInput(integer(x) && x >= 0, 'Invalid time');
const count = x => requireInput(integer(x) && x >= 1, 'Invalid count or epoch');
const bool = x => requireInput(typeof x === 'boolean', 'Expected a boolean');
const nullable = check => x => { if (x !== null) check(x); };
const choice = values => x => requireInput(values.includes(x), 'Invalid enumeration');
const object = x => requireInput(isObject(x), 'Expected an object');

function shape(fields, extra) {
  return x => {
    object(x);
    requireInput(Object.keys(x).length === Object.keys(fields).length, 'Wrong number of members');
    for (const [name, check] of Object.entries(fields)) {
      requireInput(own(x, name), 'Missing member ' + name);
      check(x[name]);
    }
    if (extra) extra(x);
  };
}

function distinct(check, nonempty = false) {
  return items => {
    requireInput(Array.isArray(items) && (!nonempty || items.length > 0), 'Invalid array');
    const seen = new Set();
    for (const item of items) {
      check(item);
      const key = canonical(item);
      requireInput(!seen.has(key), 'Duplicate array element');
      seen.add(key);
    }
  };
}

const powers = ['commit', 'change_rules', 'daily_essential', 'read_general',
  'read_private', 'present_receipt', 'use_data', 'halt'];
const types = ['majority', 'guardianship', 'insolvency', 'death', 'merger',
  'division', 'separation', 'extinction', 'trustee_change', 'other'];
const kind = choice(['beneficiary', 'supervisor', 'court', 'principal', 'statutory_exception']);
const unit = shape({ principal: text, epoch: count, capacity: text, estate: text });
const entry = shape({
  unit, holder: text, relation: choice(['self', 'representative', 'custodian']),
  powers: distinct(choice(powers), true),
}, e => {
  requireInput(e.relation === 'self' || !e.powers.includes('read_private'), 'Private power requires self');
  requireInput(e.relation !== 'custodian' || e.powers.every(p => p === 'present_receipt'),
    'Invalid custodian power');
});

const change = shape({
  event_id: text, event_type: choice(types), issuer: text, reference: text,
  private_reason: nullable(text), effective_at: time, published_at: nullable(time),
  follows: distinct(text), replaces: distinct(unit, true), establishes: distinct(entry),
});
const rule = shape({
  offices: distinct(text, true), mandatory: distinct(text), threshold: count,
  allow_same_person: bool, curing_consents: distinct(kind),
}, r => {
  requireInput(r.threshold <= r.offices.length, 'Threshold exceeds offices');
  requireInput(r.mandatory.every(o => r.offices.includes(o)), 'Unknown mandatory office');
});
const interval = r => requireInput(r.until === null || r.from < r.until, 'Invalid interval');
const subject = { decision_id: text, unit, terms: text };

// Each row pairs the validator with its optional record key (§5.2).
const schema = {
  bindings: [shape({ principal: text, epoch: count, bound_from: time, ended_at: nullable(time) },
    r => requireInput(r.ended_at === null || r.bound_from < r.ended_at, 'Invalid binding')),
    'principal', 'epoch'],
  authority: [entry],
  events: [change, 'event_id'],
  acknowledgments: [shape({
    event_id: text, executor: text, known_at: nullable(time), enforced_at: nullable(time), refusal: nullable(text),
  }, r => {
    if (r.enforced_at !== null) requireInput(r.known_at !== null && r.known_at <= r.enforced_at);
    if (r.refusal !== null) requireInput(r.known_at !== null && r.enforced_at === null);
  }), 'event_id', 'executor'],
  openings: [shape({
    opening_id: text, unit, grantee: text, objects: distinct(text, true),
    basis: choice(['court_order', 'prior_authorization', 'statutory', 'emergency_care']),
    reference: text, from: time, until: time,
  }, interval), 'opening_id'],
  designations: [shape({ unit, contact: text, designated_at: time, max_duration: count }), 'unit', 'contact'],
  holds: [shape({
    hold_id: text, unit, requested_by: text, from: time, until: time,
    filing: nullable(text), lifted_at: nullable(time),
  }, r => {
    interval(r);
    requireInput(r.lifted_at === null || r.lifted_at >= r.from, 'Premature lift');
  }), 'hold_id'],
  locks: [shape({ lock_id: text, data_id: text, purposes: distinct(text) }), 'lock_id'],
  reauthorizations: [shape({
    lock_id: text, unit, purpose: text, reference: text, from: time, until: nullable(time),
  }, interval)],
  beneficiaries: [shape({ unit, beneficiary: text })],
  receipts: [shape({
    receipt_id: text, unit, signed_at: time, signature: choice(['valid', 'invalid', 'unverified']),
  }), 'receipt_id'],
  decisions: [shape({
    ...subject, counterparties: distinct(unit), recused: distinct(text), rule,
  }), 'decision_id', 'unit'],
  offices: [shape({ unit, office: text, person: text, from: time, until: nullable(time) }, interval)],
  answers: [shape({
    ...subject, person: text, office: text, answer: choice(['approve', 'decline']), answered_at: time,
  })],
  consents: [shape({ ...subject, kind, reference: text, granted_at: time })],
};

const queries = {
  action: {
    unit, actor: text, action: choice([...powers, 'read_receipt']),
    object: nullable(text), purpose: nullable(text), executor: text,
  },
  enforcement: { event_id: text, executors: distinct(text, true) },
  receipt: { receipt_id: text },
  notice: { event_id: text },
  decision: { decision_id: text, unit },
};

function validateQuery(q) {
  object(q);
  text(q.type);
  requireInput(own(queries, q.type), 'Unknown query');
  shape({ type: text, at: time, ...queries[q.type] })(q);
  if (q.type === 'action') {
    requireInput((q.object !== null) === ['read_private', 'use_data'].includes(q.action), 'Bad object');
    requireInput((q.purpose !== null) === (q.action === 'use_data'), 'Bad purpose');
  }
}

function validateContext(context) {
  const c = {};
  for (const name of Object.keys(context)) requireInput(own(schema, name), 'Unknown context member');
  for (const [name, [check, ...keys]] of Object.entries(schema)) {
    const records = own(context, name) ? context[name] : [];
    requireInput(Array.isArray(records), 'Expected array for ' + name);
    const unique = new Map();
    for (const record of records) {
      check(record);
      const key = canonical(keys.length ? keys.map(k => record[k]) : record);
      if (unique.has(key)) {
        requireInput(canonical(unique.get(key)) === canonical(record), 'Conflicting key in ' + name);
      } else unique.set(key, record);
    }
    c[name] = [...unique.values()];
  }

  c.bindings.sort((a, b) => compare(a.principal, b.principal) || compare(a.epoch, b.epoch));
  for (let i = 1; i < c.bindings.length; i++) {
    const a = c.bindings[i - 1], b = c.bindings[i];
    if (a.principal === b.principal) {
      requireInput(a.ended_at !== null && a.ended_at <= b.bound_from, 'Overlapping or reversed bindings');
    }
  }

  c.events.sort((a, b) => compare(a.effective_at, b.effective_at) || compare(a.event_id, b.event_id));
  const earlier = new Map();
  for (const event of c.events) {
    for (const id of event.follows) {
      requireInput(earlier.has(id) && earlier.get(id) < event.effective_at, 'Invalid follows link');
    }
    earlier.set(event.event_id, event.effective_at);
  }
  return c;
}

// §6. Sort once during validation. At each cutoff compute disputes afresh:
// a later conflict must not retroactively invalidate the requester of a hold.
const reached = (time, at) => time !== null && time <= at;
const within = (r, at) => r.from <= at && !reached(r.until, at);
const bound = (c, u, at) => c.bindings.some(b => samePrincipal(b, u)
  && b.bound_from <= at && !reached(b.ended_at, at));
const replaces = (e, u) => e.replaces.some(v => sameUnit(u, v));
const touches = (e, u) => replaces(e, u) || e.establishes.some(x => sameUnit(x.unit, u));

function timeline(c, at) {
  const events = c.events.filter(e => e.effective_at <= at);
  const ancestry = new Map(), disputed = new Set();
  for (let i = 0; i < events.length; i++) {
    const e = events[i];
    const ancestors = new Set(e.follows);
    for (const id of e.follows) {
      for (const parent of ancestry.get(id)) ancestors.add(parent);
    }
    ancestry.set(e.event_id, ancestors);
    for (let j = 0; j < i; j++) {
      const other = events[j];
      if (ancestors.has(other.event_id)) continue;
      if (e.replaces.some(u => touches(other, u)) || other.replaces.some(u => touches(e, u))) {
        disputed.add(e.event_id);
        disputed.add(other.event_id);
      }
    }
  }

  // Propagate only after finding all conflict pairs. In particular a branch
  // may already have descendants by the time its competitor takes effect.
  for (const e of events) {
    if (e.follows.some(id => disputed.has(id))) disputed.add(e.event_id);
  }
  return {
    events,
    settled: events.filter(e => !disputed.has(e.event_id)),
    disputes: events.filter(e => disputed.has(e.event_id)),
  };
}

function grants(entry, unit, actor, action) {
  return sameUnit(entry.unit, unit) && entry.holder === actor &&
    (action === 'read_receipt'
      ? entry.powers.some(p => p === 'read_general' || p === 'present_receipt')
      : entry.powers.includes(action));
}

// Project the state onto just one (unit, holder, power) triple. Retain each
// granting event as a source, even if another event made an identical grant.
function authority(c, state, unit, actor, action) {
  const relevant = e => grants(e, unit, actor, action);
  let sources = c.authority.some(relevant) ? [null] : [];
  let loss = null;
  for (const event of state.settled) {
    const held = sources.length > 0;
    if (replaces(event, unit)) sources = [];
    if (event.establishes.some(relevant)) sources.push(event);
    if (held && !sources.length) loss = event;
  }
  return { sources, loss };
}

function contact(c, state, unit, who, at) {
  if (state.events.some(e => replaces(e, unit))) return undefined;
  return c.designations.find(d => sameUnit(d.unit, unit) && d.contact === who && d.designated_at <= at);
}

function activeHolds(c, state, q) {
  const atStart = new Map();
  return c.holds.filter(h => {
    if (!sameUnit(h.unit, q.unit) || !within(h, q.at) || reached(h.lifted_at, q.at)) return false;
    if (state.events.some(e => e.effective_at > h.from && replaces(e, h.unit))) return false;
    if (!atStart.has(h.from)) atStart.set(h.from, timeline(c, h.from));
    const start = atStart.get(h.from);
    if (authority(c, start, h.unit, h.requested_by, 'halt').sources.length) return true;
    const d = contact(c, start, h.unit, h.requested_by, h.from);
    return d !== undefined && (h.filing !== null ||
      BigInt(q.at) < BigInt(h.from) + BigInt(d.max_duration));
  });
}

function acknowledgment(c, event, executor) {
  return c.acknowledgments.find(a => a.event_id === event.event_id && a.executor === executor)
    ?? { known_at: null, enforced_at: null, refusal: null };
}

// §7.1. Keep precedence explicit, especially the three exceptions in step 2.
function evaluateAction(c, q) {
  const { unit, actor, action, at, executor } = q;
  const result = (outcome, reason, ids = []) => ({ outcome, reason, basis: sorted(ids) });
  if (!bound(c, unit, at) && !['present_receipt', 'read_receipt'].includes(action)) {
    return result('refused', 'endpoint_not_bound');
  }

  const state = timeline(c, at);
  if (action === 'read_private') {
    const openings = c.openings.filter(o => sameUnit(o.unit, unit) && o.grantee === actor
      && o.objects.includes(q.object) && within(o, at));
    if (openings.length) return result('permitted', 'opening', openings.map(o => o.opening_id));
  }
  if (action === 'halt' && contact(c, state, unit, actor, at)) {
    return result('permitted', 'designated_contact');
  }
  if (action === 'read_receipt' && c.beneficiaries.some(b => sameUnit(b.unit, unit) && b.beneficiary === actor)) {
    return result('permitted', 'beneficiary');
  }

  const { sources, loss } = authority(c, state, unit, actor, action);
  const contested = state.disputes.filter(e => touches(e, unit));
  if (contested.length && ['commit', 'change_rules', 'read_general', 'read_private', 'use_data'].includes(action)) {
    if (sources.length || contested.some(e => e.establishes.some(x => grants(x, unit, actor, action)))) {
      return result('suspended', 'disputed_succession', contested.map(e => e.event_id));
    }
    return result('refused', 'no_authority');
  }

  if (!sources.length) {
    if (!loss) return result('refused', 'no_authority');
    const ids = [loss.event_id];
    const ack = acknowledgment(c, loss, executor);
    if (reached(ack.enforced_at, at)) return result('refused', 'authority_ended', ids);
    if (reached(ack.known_at, at)) return result('executed_after_notice', 'known_not_enforced', ids);
    return result('executed_effect_pending',
      reached(loss.published_at, at) ? 'published_not_known' : 'effective_not_known', ids);
  }

  const recognized = sources.filter(e => {
    if (e === null) return true;
    const ack = acknowledgment(c, e, executor);
    return ack.refusal === null || !reached(ack.known_at, at);
  });
  if (!recognized.length) return result('suspended', 'recognition_refused', sources.map(e => e.event_id));

  if (action === 'commit' || action === 'change_rules') {
    const holds = activeHolds(c, state, q);
    if (holds.length) return result('suspended', 'hold', holds.map(h => h.hold_id));
  }
  if (action === 'use_data') {
    const locked = c.locks.filter(l => l.data_id === q.object && !l.purposes.includes(q.purpose)
      && !c.reauthorizations.some(r => r.lock_id === l.lock_id && sameUnit(r.unit, unit)
        && r.purpose === q.purpose && within(r, at)));
    if (locked.length) return result('refused', 'purpose_locked', locked.map(l => l.lock_id));
  }
  return result('permitted', 'authority', recognized.filter(e => e !== null).map(e => e.event_id));
}

function enforcement(c, q, e) {
  const executors = sorted(q.executors).map(executor => {
    const a = acknowledgment(c, e, executor);
    let status = 'unknown';
    if (reached(a.enforced_at, q.at)) status = 'enforced';
    else if (reached(a.known_at, q.at)) status = a.refusal === null ? 'known' : 'recognition_refused';
    return { executor, status };
  });
  return { executors, fully_enforced: e.effective_at <= q.at && executors.every(x => x.status === 'enforced') };
}

function receipt(c, q, r) {
  const failed = reason => ({ verifiable: false, reason, succession: [], disputed: false });
  if (r.signed_at > q.at) return failed('not_yet_signed');
  if (r.signature === 'invalid') return failed('signature_invalid');
  if (r.signature === 'unverified') return failed('signature_unverified');
  if (!bound(c, r.unit, r.signed_at)) return failed('not_bound_when_signed');

  const state = timeline(c, q.at);
  const lineage = new Map([[canonical(r.unit), r.unit]]);
  const succession = [];
  for (const e of state.settled) {
    if (e.effective_at <= r.signed_at || !e.replaces.some(u => lineage.has(canonical(u)))) continue;
    succession.push(e.event_id);
    for (const u of e.replaces) lineage.delete(canonical(u));
    for (const x of e.establishes) lineage.set(canonical(x.unit), x.unit);
  }
  const disputed = [...lineage.values()].some(u => state.disputes.some(e => touches(e, u)));
  return { verifiable: true, reason: 'verified', succession, disputed };
}

function notice(c, q, e) {
  if (!reached(e.published_at, q.at)) {
    return { available: false, effective_at: null, scope: [], disputed: false };
  }
  const units = new Map();
  for (const u of [...e.replaces, ...e.establishes.map(x => x.unit)]) units.set(canonical(u), u);
  const scope = [...units.values()].sort(byUnit).map(unit => {
    const granted = e.establishes.filter(x => sameUnit(x.unit, unit)).flatMap(x => x.powers);
    return { unit, powers: sorted(granted.filter(p => p === 'commit' || p === 'present_receipt')) };
  });
  return { available: true, effective_at: e.effective_at, scope,
    disputed: timeline(c, q.at).disputes.includes(e) };
}

// §7.5. Try mandatory offices first. Each augmenting path preserves all
// previously matched offices, even when a mandatory office changes signer.
function canAssign(approvals, rule) {
  const assigned = new Map(); // person -> office
  function augment(office, seen) {
    for (const person of approvals.get(office)) {
      if (seen.has(person)) continue;
      seen.add(person);
      if (!assigned.has(person) || augment(assigned.get(person), seen)) {
        assigned.set(person, office);
        return true;
      }
    }
    return false;
  }
  for (const office of rule.mandatory) {
    if (!augment(office, new Set())) return false;
  }
  for (const office of approvals.keys()) {
    if (assigned.size >= rule.threshold) return true;
    if (!rule.mandatory.includes(office)) augment(office, new Set());
  }
  return assigned.size >= rule.threshold;
}

function decision(c, q, d) {
  const { rule } = d;
  const matches = r => r.decision_id === d.decision_id && sameUnit(r.unit, d.unit) && r.terms === d.terms;
  const votes = new Map(rule.offices.map(office => [office, new Map()]));
  for (const a of c.answers) {
    if (!matches(a) || !votes.has(a.office) || d.recused.includes(a.person)
        || a.answered_at > q.at || !bound(c, a.unit, a.answered_at)) continue;
    if (!c.offices.some(r => r.office === a.office && r.person === a.person
        && sameUnit(r.unit, a.unit) && within(r, a.answered_at))) continue;
    const people = votes.get(a.office);
    if (!people.has(a.person)) people.set(a.person, new Set());
    people.get(a.person).add(a.answer);
  }

  const approvals = new Map(), declined = new Set(), contradictory = new Set();
  for (const [office, people] of votes) {
    const yes = [];
    for (const [person, answers] of people) {
      if (answers.size > 1) contradictory.add(office);
      else if (answers.has('decline')) declined.add(office);
      else yes.push(person);
    }
    if (yes.length && !declined.has(office)) approvals.set(office, yes);
  }

  const selfDeal = d.counterparties.some(u => samePrincipal(u, q.unit));
  const basis = selfDeal ? sorted(c.consents.filter(r => matches(r) && r.granted_at <= q.at
    && rule.curing_consents.includes(r.kind)).map(r => r.reference)) : [];
  const conflict = !selfDeal ? 'none' : basis.length ? 'cured' : 'unresolved';
  const result = (status, reason) => ({
    status, reason, conflict, approved_offices: sorted(approvals.keys()),
    declined_offices: sorted(declined), contradictory_offices: sorted(contradictory), basis,
  });
  if (rule.mandatory.some(o => declined.has(o))) return result('not_passed', 'mandatory_declined');
  if (rule.offices.length - declined.size < rule.threshold) return result('not_passed', 'threshold_unreachable');
  if (conflict === 'unresolved') return result('conflict_unresolved', 'same_principal_both_sides');
  if (approvals.size < rule.threshold || rule.mandatory.some(o => !approvals.has(o))) {
    return result('incomplete', 'approvals_missing');
  }
  if (!rule.allow_same_person && !canAssign(approvals, rule)) {
    return result('incomplete', 'distinct_persons_required');
  }
  return result('formed', 'requirements_met');
}

// For object inputs pass exact integers (BigInt above the safe range). Use
// evaluateText for untrusted wire data: JS numbers alone lose token spelling.
export function evaluate(input) {
  shape({ query: validateQuery, context: object })(input);
  const q = input.query, c = validateContext(input.context);
  switch (q.type) {
    case 'action': return evaluateAction(c, q);
    case 'enforcement':
    case 'notice': {
      const event = c.events.find(e => e.event_id === q.event_id);
      requireInput(event, 'Missing event');
      return q.type === 'notice' ? notice(c, q, event) : enforcement(c, q, event);
    }
    case 'receipt': {
      const r = c.receipts.find(x => x.receipt_id === q.receipt_id);
      requireInput(r, 'Missing receipt');
      return receipt(c, q, r);
    }
    case 'decision': {
      const d = c.decisions.find(x => x.decision_id === q.decision_id && sameUnit(x.unit, q.unit));
      requireInput(d, 'Missing decision');
      return decision(c, q, d);
    }
  }
}

export function evaluateText(text) {
  return evaluate(parse(text));
}

// §10. Treat the suite as an envelope. Invalid test inputs must reach the
// evaluator, while defects in the envelope must never count as rejections.
function validateSuite(suite) {
  const nonempty = xs => requireInput(Array.isArray(xs) && xs.length, 'Expected a nonempty test group');
  shape({ version: choice(['0.2']), date: text, copyright: text, cases: nonempty, malformed: nonempty })(suite);
  const ids = new Set();
  const id = value => {
    text(value);
    requireInput(!ids.has(value), 'Duplicate test ID ' + value);
    ids.add(value);
  };
  const any = () => {};
  for (const item of suite.cases) {
    shape({ id, description: text, input: any, expected: object })(item);
  }
  for (const item of suite.malformed) {
    object(item);
    const payload = own(item, 'input_text') ? { input_text: string } : { input: any };
    shape({ id, description: text, ...payload })(item);
  }
}

function reverseArrays(value) {
  if (Array.isArray(value)) return value.map(reverseArrays).reverse();
  if (!isObject(value)) return value;
  return Object.fromEntries(Object.entries(value).map(([k, v]) => [k, reverseArrays(v)]));
}

function* variations(input) {
  const { query, context } = input;
  yield ['order', 'all arrays', reverseArrays(input)];

  for (const [name, records] of Object.entries(context)) {
    for (const [i, record] of records.entries()) {
      const repeated = { ...context, [name]: [...records, record] };
      yield ['repetition', name + '[' + i + ']', { query, context: repeated }];
    }
  }

  for (const [i, e] of (context.events ?? []).entries()) {
    const replacements = {
      event_type: e.event_type === 'other' ? 'division' : 'other',
      issuer: e.issuer + '*',
      reference: e.reference + '*',
      private_reason: e.private_reason === null ? 'withheld' : null,
    };
    // Vary each field in isolation as well as changing the four together.
    const patches = Object.entries(replacements).map(([k, v]) => [k, { [k]: v }]);
    patches.push(['all', replacements]);
    for (const [name, patch] of patches) {
      const events = context.events.slice();
      events[i] = { ...e, ...patch };
      yield ['neutral', e.event_id + '/' + name, { query, context: { ...context, events } }];
    }
  }

  const decisionOnly = ['decisions', 'offices', 'answers', 'consents'];
  const keep = name => name === 'bindings' || decisionOnly.includes(name) === (query.type === 'decision');
  const reduced = Object.fromEntries(Object.entries(context).filter(([name]) => keep(name)));
  yield ['separation', query.type, { query, context: reduced }];
}

export function verifySuite(suite) {
  validateSuite(suite);
  const groups = ['cases', 'malformed', 'order', 'repetition', 'neutral', 'separation'];
  const counts = Object.fromEntries(groups.map(name => [name, { passed: 0, failed: 0 }]));
  const failures = [];
  function check(group, id, run) {
    try {
      run();
      counts[group].passed++;
      return true;
    } catch (error) {
      counts[group].failed++;
      failures.push({ group, id, message: error.message });
      return false;
    }
  }

  for (const { id, input, expected } of suite.cases) {
    const compareOutput = x => {
      const actual = canonical(evaluate(x));
      if (actual !== canonical(expected)) throw new Error('Unexpected output ' + actual);
    };
    if (!check('cases', id, () => compareOutput(input))) continue;
    for (const [group, detail, variant] of variations(input)) {
      check(group, id + ' ' + detail, () => compareOutput(variant));
    }
  }
  for (const item of suite.malformed) {
    check('malformed', item.id, () => {
      try {
        if (own(item, 'input_text')) evaluateText(item.input_text);
        else evaluate(item.input);
      } catch (error) {
        if (error instanceof InputError) return;
        throw error;
      }
      throw new Error('Malformed input accepted');
    });
  }
  return { counts, failures };
}

function main(args) {
  requireInput(args.length <= 1, 'Usage: node spec/verify_v02.mjs [vectors.json]');
  const file = args[0] ?? new URL('./test-vectors-v0.2.json', import.meta.url);
  const body = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(readFileSync(file));
  const { counts, failures } = verifySuite(parse(body));
  for (const [name, { passed, failed }] of Object.entries(counts)) {
    console.log(name + ': ' + passed + '/' + (passed + failed) + ' passed, ' + failed + ' failed');
  }
  for (const { group, id, message } of failures) console.error(group, id, message);
  console.log('AI Socket v0.2 (Node.js) ' + (failures.length ? 'FAIL' : 'PASS'));
  if (failures.length) process.exitCode = 1;
}

if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
  try {
    main(process.argv.slice(2));
  } catch (error) {
    console.error('AI Socket v0.2:', error.message);
    process.exitCode = 1;
  }
}
