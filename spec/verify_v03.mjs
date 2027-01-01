// AI Socket Data Custody and Portability v0.3
// Copyright (c) 2026 Ian Chou (ianTPE). AI Socket Original Research. Licensed under CC BY-NC-ND 4.0.
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { isDeepStrictEqual } from 'node:util';

export class InputError extends Error {}
function check(ok, reason = 'Invalid input') {
  if (!ok) throw new InputError(reason);
}

// Let JSON.parse enforce the grammar. Check the original tokens as well,
// before a duplicate name or number spelling can be lost to evaluation.
function parse(text) {
  check(typeof text === 'string');
  const data = JSON.parse(text);
  const keys = [];
  const tokens = /"(?:\\.|[^"\\])*"\s*:?|[{}]|-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?/g;
  for (const [token] of text.matchAll(tokens)) {
    if (token === '{') keys.push(new Set());
    else if (token === '}') keys.pop();
    else if (token.endsWith(':')) {
      const name = JSON.parse(token.slice(0, -1));
      const seen = keys[keys.length - 1];
      check(!seen.has(name), 'Duplicate JSON key');
      seen.add(name);
    } else if (!token.startsWith('"')) check(!/[eE.]/.test(token), 'Expected integer token');
  }
  return data;
}

function object(x) {
  check(x !== null && typeof x === 'object' && !Array.isArray(x), 'Expected object');
}
function shape(x, names) {
  object(x);
  const fields = names.split(' ');
  check(Object.keys(x).length === fields.length && fields.every(k => Object.hasOwn(x, k)), 'Wrong fields');
}
function ids(...values) {
  check(values.every(x => typeof x === 'string' && x.length && !/[^!-~]/.test(x)), 'Invalid ID');
}
function time(n) {
  check(Number.isSafeInteger(n) && n >= 0, 'Invalid time');
}
function version(n) {
  time(n);
  check(n > 0, 'Invalid revision or version');
}
function operation(x) {
  ids(x.actor, x.object, x.purpose);
  check(['store', 'read', 'use', 'present'].includes(x.action), 'Unknown action');
  if (x.action === 'present') ids(x.recipient);
  else check(x.recipient === null, 'Unexpected recipient');
}

function access(q, c) {
  shape(q, 'type at actor object action purpose recipient');
  time(q.at);
  operation(q);
  shape(c, 'current_revision grants');
  const revision = c.current_revision;
  if (revision !== null) version(revision);
  check(Array.isArray(c.grants));
  const seen = new Map(), basis = [];
  for (const g of c.grants) {
    shape(g, 'id revision actor object action purpose recipient from until revoked_at');
    ids(g.id);
    version(g.revision);
    operation(g);
    time(g.from);
    time(g.until);
    check(g.until > g.from, 'Empty interval');
    if (g.revoked_at !== null) time(g.revoked_at);
    if (seen.has(g.id)) {
      // All validated fields are scalars. Integer times -0 and 0 compare equal.
      const original = seen.get(g.id);
      check(Object.keys(g).every(key => g[key] === original[key]), 'Conflicting grant ID');
      continue;
    }
    seen.set(g.id, g);
    if (g.revision !== revision || q.at < g.from || q.at >= g.until) continue;
    if (g.revoked_at !== null && q.at >= g.revoked_at) continue;
    if (q.actor === g.actor && q.action === g.action && q.object === g.object
        && q.purpose === g.purpose && q.recipient === g.recipient) basis.push(g.id);
  }
  const outcome = revision === null ? 'suspended' : basis.length ? 'permitted' : 'refused';
  return { outcome, basis: basis.sort() };
}

function recovery(q, c) {
  shape(q, 'type object holder');
  ids(q.object, q.holder);
  shape(c, 'confirmed_version copies');
  const target = c.confirmed_version;
  if (target !== null) version(target);
  check(Array.isArray(c.copies));
  let best = null;
  for (const copy of c.copies) {
    shape(copy, 'object holder version restored');
    ids(copy.object, copy.holder);
    version(copy.version);
    check(typeof copy.restored === 'boolean');
    if (copy.object === q.object && copy.holder === q.holder && copy.restored) {
      best = Math.max(best ?? 0, copy.version);
    }
  }
  let outcome = 'unproven';
  if (best !== null) {
    if (target === null || best > target) outcome = 'unconfirmed';
    else outcome = best === target ? 'matched' : 'behind';
  }
  return { outcome, version: best };
}

function review(q, c) {
  shape(q, 'type agent custodian');
  ids(q.agent, q.custodian);
  shape(c, 'controllers');
  check(Array.isArray(c.controllers));
  const agents = new Set(), keepers = new Set();
  for (const row of c.controllers) {
    shape(row, 'provider controller');
    ids(row.provider, row.controller);
    if (row.provider === q.agent) agents.add(row.controller);
    if (row.provider === q.custodian) keepers.add(row.controller);
  }
  if (q.agent === q.custodian || keepers.has(q.agent) || agents.has(q.custodian)
      || [...agents].some(id => keepers.has(id))) return {outcome: 'shared_control'};
  return {outcome: agents.size && keepers.size ? 'no_match' : 'undisclosed'};
}

export function evaluate(input) {
  shape(input, 'query context');
  const {query, context} = input;
  object(query);
  switch (query.type) {
    case 'access': return access(query, context);
    case 'recovery': return recovery(query, context);
    case 'review': return review(query, context);
    default: throw new InputError('Unknown query');
  }
}
export function evaluateText(text) {
  return evaluate(parse(text));
}

export function verifySuite(suite) {
  check(suite.version === '0.3' && suite.cases.length && suite.malformed.length, 'Wrong or empty suite');
  const all = [...suite.cases, ...suite.malformed];
  check(new Set(all.map(test => test.id)).size === all.length, 'Duplicate test ID');
  for (const {id, input, expected} of suite.cases) {
    check(isDeepStrictEqual(evaluate(input), expected), id);
    const context = {...input.context};
    for (const [key, rows] of Object.entries(context)) {
      if (Array.isArray(rows)) context[key] = [...rows].reverse().concat(rows);
    }
    check(isDeepStrictEqual(evaluate({...input, context}), expected), id + ' repetitions');
  }
  for (const test of suite.malformed) {
    try {
      if (Object.hasOwn(test, 'input_text')) evaluateText(test.input_text);
      else evaluate(test.input);
    } catch (error) {
      if (error instanceof InputError || error instanceof SyntaxError) continue;
      throw error;
    }
    throw new Error(test.id + ' accepted');
  }
  return {cases: suite.cases.length, malformed: suite.malformed.length};
}

if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
  const path = process.argv[2] ?? new URL('./test-vectors-v0.3.json', import.meta.url);
  const suite = parse(new TextDecoder('utf-8', {fatal: true}).decode(readFileSync(path)));
  const {cases, malformed} = verifySuite(suite);
  console.log('AI Socket v0.3 Node.js PASS |', cases, 'cases + reversed repetitions |', malformed, 'malformed inputs rejected');
}
