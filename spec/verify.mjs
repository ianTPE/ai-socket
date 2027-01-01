// AI Socket Evidence Verification v0.1 — independent Node.js implementation.
// Copyright (c) 2026 Ian Chou (ianTPE). AI Socket Original Research. Licensed under CC BY-NC-ND 4.0.
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { isDeepStrictEqual, TextDecoder } from 'node:util';

class InputError extends Error {}

function check(condition, message) {
  if (!condition) throw new InputError(message);
}

// §5.1. Native JSON.parse on a whole document would silently overwrite duplicate
// members and lose the spelling of time values. Use it only for string tokens.
function decode(source) {
  check(typeof source === 'string', 'Expected JSON text');
  const string = /"(?:[^"\\\x00-\x1f]|\\(?:["\\/bfnrt]|u[\da-fA-F]{4}))*"/y;
  const scalar = /null|true|false|-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?/y;
  let pos = 0;

  function whitespace() {
    while (pos < source.length && ' \r\n\t'.includes(source[pos])) pos++;
  }

  function eat(char) {
    whitespace();
    if (source[pos] !== char) return false;
    pos++;
    return true;
  }

  function read(pattern) {
    pattern.lastIndex = pos;
    const match = pattern.exec(source);
    check(match, 'Invalid JSON at offset ' + pos);
    pos = pattern.lastIndex;
    return match[0];
  }

  function value() {
    whitespace();
    if (source[pos] === '"') return JSON.parse(read(string));
    if (eat('{')) {
      const members = new Map();
      if (!eat('}')) {
        do {
          whitespace();
          const key = JSON.parse(read(string));
          check(!members.has(key), 'Duplicate JSON key ' + key);
          check(eat(':'), 'Missing colon at offset ' + pos);
          members.set(key, value());
        } while (eat(','));
        check(eat('}'), 'Unclosed object at offset ' + pos);
      }
      return Object.fromEntries(members);
    }
    if (eat('[')) {
      const elements = [];
      if (!eat(']')) {
        do elements.push(value()); while (eat(','));
        check(eat(']'), 'Unclosed array at offset ' + pos);
      }
      return elements;
    }
    const token = read(scalar);
    if (token === 'null') return null;
    if (token === 'false') return false;
    if (token === 'true') return true;
    // Keep invalid numeric tokens inside malformed.input until that individual
    // test runs. No field in a valid input or expected output accepts them.
    if (/[.eE]/.test(token)) return NaN;
    const n = Number(token);
    return Number.isSafeInteger(n) ? n : BigInt(token);
  }

  const result = value();
  whitespace();
  check(pos === source.length, 'Trailing data at offset ' + pos);
  return result;
}

const binding = ['principal', 'case_id', 'terms', 'decision_id'];
const inputFields = ['query', 'records', 'claims'];
const queryFields = [...binding, 'report_at'];
const recordFields = [...binding, 'source', 'answer', 'available_at'];
const sources = new Set(['credential', 'independent', 'agent', 'standing_rule', 'assessor_relay', 'device']);
const claimsAllowed = new Set([
  'credential_approved', 'credential_declined', 'independent_approval', 'independent_decline', 'personal_reply',
]);

function exact(obj, names, label) {
  check(obj !== null && typeof obj === 'object' && !Array.isArray(obj)
    && Object.keys(obj).length === names.length && names.every(k => Object.hasOwn(obj, k)),
  'Wrong object or fields in ' + label);
}

function nonblank(value, label) {
  check(typeof value === 'string' && /\P{White_Space}/u.test(value), 'Expected nonblank ' + label);
}

function validateBinding(obj, fields, time, label) {
  exact(obj, fields, label);
  for (const key of binding) nonblank(obj[key], label + '.' + key);
  const n = obj[time];
  check((Number.isSafeInteger(n) || typeof n === 'bigint') && n >= 0, 'Invalid ' + label + '.' + time);
}

function validate(input) {
  exact(input, inputFields, 'input');
  const { query, records, claims } = input;
  validateBinding(query, queryFields, 'report_at', 'query');
  check(Array.isArray(records) && Array.isArray(claims), 'Expected records and claims arrays');
  for (const [i, r] of records.entries()) {
    validateBinding(r, recordFields, 'available_at', 'records[' + i + ']');
    check(sources.has(r.source), 'Unknown source in record ' + i);
    check(r.answer === 'approve' || r.answer === 'decline', 'Unknown answer in record ' + i);
  }
  check(new Set(claims).size === claims.length, 'Duplicate claim');
  for (const claim of claims) check(claimsAllowed.has(claim), 'Unknown claim');
}

function finding(answers) {
  if (answers.size === 0) return { status: 'unknown', answer: null };
  if (answers.size > 1) return { status: 'conflicted', answer: null };
  return { status: 'supported', answer: answers.values().next().value };
}

// Accept either the §5 input object or (query, records, claims). Use
// evaluateText for serialized inputs so duplicate names and time lexemes survive.
export function evaluate(input, records, claims) {
  if (arguments.length === 3) input = { query: input, records, claims };
  validate(input);
  const { query } = input;
  const credential = new Set(), independent = new Set();
  for (const r of input.records) {
    if (r.available_at > query.report_at || !binding.every(k => r[k] === query[k])) continue;
    if (r.source === 'credential') credential.add(r.answer);
    if (r.source === 'independent') independent.add(r.answer);
  }

  // §6. The second axis needs responses from both channels.
  const first = finding(credential);
  const second = finding(credential.size && independent.size
    ? new Set([...credential, ...independent]) : new Set());

  // §7. Only supported findings have non-null answers. Authorship of a
  // message cannot be established by either channel.
  const supported = new Set();
  if (first.status === 'supported') {
    supported.add(first.answer === 'approve' ? 'credential_approved' : 'credential_declined');
  }
  if (second.status === 'supported') {
    supported.add(second.answer === 'approve' ? 'independent_approval' : 'independent_decline');
  }
  return {
    credential_approval: first,
    independent_confirmation: second,
    overclaims: input.claims.filter(name => !supported.has(name)),
  };
}

export function evaluateText(text) {
  return evaluate(decode(text));
}

function mustReject(run, label) {
  try {
    run();
  } catch (error) {
    if (error instanceof InputError) return;
    throw error;
  }
  throw new Error(label + ' was accepted');
}

// §5.3. Include errors in records that would otherwise be discarded.
function selfTests() {
  const fields = { principal: 'P', case_id: 'A', terms: 'v2', decision_id: 'd' };
  const query = { ...fields, report_at: 10 };
  const r = { ...fields, source: 'credential', answer: 'approve', available_at: 7 };
  const sample = { query, records: [r], claims: ['credential_approved'] };
  const badQuery = patch => ({ ...sample, query: { ...query, ...patch } });
  const badRecord = patch => ({ ...sample, records: [r, { ...r, ...patch }] });
  const invalid = [
    null, [], { query, records: [] }, { ...sample, extra: true },
    { ...sample, query: fields }, badQuery({ extra: 1 }),
    { ...sample, records: [fields] }, badRecord({ extra: false }),
    badQuery({ principal: ' \t\n' }), badRecord({ decision_id: '' }),
    badRecord({ case_id: null }), badQuery({ terms: 1 }),
    badQuery({ report_at: true }), badQuery({ report_at: -1 }), badQuery({ report_at: 0.5 }),
    badRecord({ available_at: false }), badRecord({ available_at: -1 }), badRecord({ available_at: 0.5 }),
    badRecord({ available_at: 11, source: 'unsupported' }),
    badRecord({ terms: 'other', answer: 'abstain' }),
    { ...sample, records: {} }, { ...sample, claims: null },
    { ...sample, claims: ['unknown'] }, { ...sample, claims: ['personal_reply', 'personal_reply'] },
  ];
  for (const [i, input] of invalid.entries()) {
    mustReject(() => evaluate(input), 'Self-test ' + (i + 1));
  }

  const raw = JSON.stringify(sample);
  const invalidText = [
    '{"claims":[],' + raw.slice(1),
    raw.replace('"report_at":10', '"report_at":9,"report_\\u0061t":10'),
    raw.replace('"available_at":7', '"available_at":6,"available_at":7'),
    raw.replace('"report_at":10', '"report_at":10.0'),
    raw.replace('"available_at":7', '"available_at":7e0'),
    raw + ' trailing',
  ];
  for (const [i, text] of invalidText.entries()) {
    mustReject(() => evaluateText(text), 'JSON self-test ' + (i + 1));
  }
  return invalid.length + invalidText.length;
}

// Deterministic Fisher–Yates shuffle. Force a nonidentity permutation when
// possible so even a two-record case exercises the opposite order.
function shuffled(records) {
  const copy = records.slice();
  let seed = 0x517cc1b7;
  let moved = false;
  for (let i = copy.length - 1; i > 0; i--) {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    const j = seed % (i + 1);
    if (i !== j) moved = true;
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  if (!moved && copy.length > 1) [copy[0], copy[1]] = [copy[1], copy[0]];
  return copy;
}

function assertResult(actual, expected, label) {
  if (!isDeepStrictEqual(actual, expected)) {
    throw new Error(label + ' returned ' + JSON.stringify(actual) + ' instead of the expected result');
  }
}

const officialIds = Array.from({ length: 19 }, (_, i) => 'V' + String(i + 1).padStart(2, '0'));

// Accept a parsed suite or its JSON text. The CLI selects official mode by
// resolved path. In-memory callers can also request it explicitly.
export function verifySuite(suite, { official = false } = {}) {
  if (typeof suite === 'string') suite = decode(suite);
  const fields = ['version', 'date', 'copyright', 'cases'];
  if (suite != null && Object.hasOwn(suite, 'malformed')) fields.push('malformed');
  exact(suite, fields, 'suite');
  check(suite.version === '0.1', 'Expected version 0.1');
  nonblank(suite.date, 'date');
  nonblank(suite.copyright, 'copyright');
  check(Array.isArray(suite.cases) && suite.cases.length > 0, 'Expected nonempty cases');
  const { cases, malformed = [] } = suite;
  check(Array.isArray(malformed), 'Expected a malformed array');

  const seen = new Set();
  function identify(item) {
    nonblank(item.id, 'id');
    nonblank(item.description, item.id + ' description');
    check(!seen.has(item.id), 'Duplicate test id ' + item.id);
    seen.add(item.id);
  }
  for (const item of cases) {
    exact(item, ['id', 'description', ...inputFields, 'expected'], 'case');
    identify(item);
  }
  if (official) {
    check(seen.size === officialIds.length && officialIds.every(id => seen.has(id)),
      'Default suite requires V01 through V19 exactly once each');
  }
  for (const item of malformed) {
    const raw = item != null && Object.hasOwn(item, 'input_text');
    exact(item, ['id', 'description', raw ? 'input_text' : 'input'], 'malformed case');
    identify(item);
    if (raw) check(typeof item.input_text === 'string', item.id + ' expects JSON text');
  }

  const stats = { cases: cases.length, claims: 0, shuffles: 0, repetitions: 0,
    malformed: malformed.length, selfTests: selfTests() };
  for (const { id, query, records, claims, expected } of cases) {
    let actual;
    try {
      actual = evaluate(query, records, claims);
    } catch (error) {
      throw new Error(id + ': ' + error.message);
    }
    assertResult(actual, expected, id);
    stats.claims += claims.length;
    assertResult(evaluate(query, shuffled(records), claims), actual, id + ' shuffle');
    stats.shuffles++;
    for (const [i, record] of records.entries()) {
      const repeated = [...records, record];
      assertResult(evaluate(query, repeated, claims), actual, id + ' repeat ' + i);
      stats.repetitions++;
    }
  }
  for (const item of malformed) {
    mustReject(() => Object.hasOwn(item, 'input_text')
      ? evaluateText(item.input_text) : evaluate(item.input), item.id);
  }
  return stats;
}

function main(args) {
  check(args.length <= 1, 'Usage: node spec/verify.mjs [vectors.json]');
  const defaultFile = fileURLToPath(new URL('./test-vectors-v0.1.json', import.meta.url));
  const file = args.length ? resolve(args[0]) : defaultFile;
  const source = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(readFileSync(file));
  const s = verifySuite(source, { official: file === defaultFile });
  console.log('AI Socket v0.1 PASS | ' + s.cases + ' cases | ' + s.claims + ' claims | '
    + s.shuffles + ' shuffles | ' + s.repetitions + ' duplicate checks | '
    + s.selfTests + ' built-in and ' + s.malformed + ' supplied malformed inputs rejected');
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  try {
    main(process.argv.slice(2));
  } catch (error) {
    console.error('AI Socket v0.1 FAIL | ' + error.message);
    process.exitCode = 1;
  }
}
