"""Offline reference verifier for AI Socket Evidence Verification v0.1.

Copyright (c) 2026 Ian Chou (ianTPE). AI Socket Original Research. Licensed under CC BY-NC-ND 4.0.
"""

import argparse
import json
import random
import sys
from pathlib import Path


VECTORS = Path(__file__).with_name("test-vectors-v0.1.json")
BINDING = ("principal", "case_id", "terms", "decision_id")
SOURCES = {"credential", "independent", "agent", "standing_rule", "assessor_relay", "device"}
ANSWERS = {"approve", "decline"}
CLAIMS = {
    "credential_approved": ("credential_approval", "approve"),
    "credential_declined": ("credential_approval", "decline"),
    "independent_approval": ("independent_confirmation", "approve"),
    "independent_decline": ("independent_confirmation", "decline"),
    # Neither channel establishes who personally sent a message.
    "personal_reply": None,
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, f"duplicate JSON key {key!r}")
        obj[key] = value
    return obj


def parse_json(text):
    return json.loads(text, object_pairs_hook=unique_object)


def fields(obj, names, label):
    require(isinstance(obj, dict) and obj.keys() == set(names),
            f"{label}: expected exactly {', '.join(names)}")


def check_binding(obj, clock, label):
    extra = ("source", "answer") if clock == "available_at" else ()
    fields(obj, (*BINDING, clock, *extra), label)
    for key in BINDING:
        require(isinstance(obj[key], str) and obj[key].strip(), f"{label}: invalid {key}")
    require(type(obj[clock]) is int and obj[clock] >= 0, f"{label}: invalid {clock}")
    return tuple(obj[key] for key in BINDING)


def finding(answers):
    if not answers:
        return {"status": "unknown", "answer": None}
    if len(answers) > 1:
        return {"status": "conflicted", "answer": None}
    return {"status": "supported", "answer": next(iter(answers))}


def evaluate(query, records, claims):
    """Appraise normalized inputs only. Source authentication precedes this step."""
    target = check_binding(query, "report_at", "query")
    require(isinstance(records, list), "records must be an array")
    require(isinstance(claims, list) and all(isinstance(c, str) and c in CLAIMS for c in claims),
            "invalid claims")
    require(len(claims) == len(set(claims)), "duplicate claim")

    answers = {"credential": set(), "independent": set()}
    for index, record in enumerate(records):
        label = f"records[{index}]"
        binding = check_binding(record, "available_at", label)
        source, answer = record["source"], record["answer"]
        require(isinstance(source, str) and source in SOURCES, f"{label}: invalid source")
        require(isinstance(answer, str) and answer in ANSWERS, f"{label}: invalid answer")
        if binding == target and record["available_at"] <= query["report_at"] and source in answers:
            answers[source].add(answer)

    credential, independent = answers["credential"], answers["independent"]
    combined = credential | independent if credential and independent else set()
    results = {
        "credential_approval": finding(credential),
        "independent_confirmation": finding(combined),
    }
    overclaims = []
    for claim in claims:
        requirement = CLAIMS[claim]
        if requirement is None:
            overclaims.append(claim)
            continue
        axis, answer = requirement
        if results[axis]["status"] != "supported" or results[axis]["answer"] != answer:
            overclaims.append(claim)
    return {**results, "overclaims": overclaims}


def verify_case(case, rng):
    fields(case, ("id", "description", "query", "records", "claims", "expected"), "case")
    require(isinstance(case["description"], str) and case["description"].strip(), "missing description")
    records = case["records"]
    expected = case["expected"]
    result = evaluate(case["query"], records, case["claims"])
    require(result == expected, f"expected {expected}, got {result}")

    shuffled = records.copy()
    rng.shuffle(shuffled)
    if shuffled == records:
        shuffled = records[1:] + records[:1]
    require(evaluate(case["query"], shuffled, case["claims"]) == result, "order changed result")
    for index, record in enumerate(records):
        repeated = evaluate(case["query"], records + [record], case["claims"])
        require(repeated == result, f"duplicate of records[{index}] changed result")


def verify_malformed():
    """Check that each malformed input raises ValueError through the normal code path."""
    binding = dict(principal="P", case_id="A", terms="v2", decision_id="d")
    query = dict(binding, report_at=10)
    record = dict(binding, source="credential", answer="approve", available_at=7)
    missing = record.copy()
    del missing["terms"]
    checks = [
        ("blank identifier", evaluate, dict(query, principal="  "), [], []),
        ("extra field", evaluate, dict(query, extra=True), [], []),
        ("missing field", evaluate, query, [missing], []),
        ("unknown source", evaluate, query, [dict(record, source="other")], []),
        ("unknown answer", evaluate, query, [dict(record, answer="maybe")], []),
        ("unknown claim", evaluate, query, [], ["other"]),
        ("duplicate claim", evaluate, query, [], ["personal_reply", "personal_reply"]),
        ("duplicate JSON key", parse_json, '{"query":{"terms":"v1","terms":"v2"}}'),
    ]
    for value in (True, -1, 0.5):
        checks.append((f"report_at={value}", evaluate, dict(query, report_at=value), [], []))
        checks.append((f"available_at={value}", evaluate, query, [dict(record, available_at=value)], []))

    for label, check, *args in checks:
        try:
            check(*args)
        except ValueError:
            continue
        raise ValueError(f"malformed input accepted: {label}")
    return len(checks)


def verify_rejected(case):
    """Check that one malformed corpus item raises ValueError through the normal code path."""
    source = "input_text" if "input_text" in case else "input"
    fields(case, ("id", "description", source), "malformed case")
    require(isinstance(case["description"], str) and case["description"].strip(), "missing description")
    require(source == "input" or isinstance(case["input_text"], str), "input_text must be text")
    try:
        value = parse_json(case["input_text"]) if source == "input_text" else case["input"]
        fields(value, ("query", "records", "claims"), "input")
        evaluate(value["query"], value["records"], value["claims"])
    except ValueError:
        return
    raise ValueError("malformed input accepted")


def verify_suite(path=VECTORS):
    """Run one v0.1 corpus. Raise on invalid data or any failed check.

    The default file must contain exactly V01-V19 (section 9). Any other file may use its own
    distinct case IDs and may add a top-level "malformed" array of inputs that must be rejected.
    """
    suite = parse_json(Path(path).read_text(encoding="utf-8"))
    fixed = Path(path).resolve() == VECTORS.resolve()
    optional = ("malformed",) if not fixed and isinstance(suite, dict) and "malformed" in suite else ()
    fields(suite, ("version", "date", "copyright", "cases", *optional), "suite")
    require(suite["version"] == "0.1", "expected version 0.1")
    require(all(isinstance(suite[k], str) and suite[k].strip() for k in ("date", "copyright")),
            "invalid suite metadata")
    cases, malformed = suite["cases"], suite.get("malformed", [])
    required = {f"V{n:02d}" for n in range(1, 20)}
    require(isinstance(cases, list) and cases, "expected a nonempty array of cases")
    require(isinstance(malformed, list) and (malformed or not optional),
            "expected a nonempty array of malformed inputs")
    require(not fixed or len(cases) == len(required), "expected 19 cases")
    rng, seen = random.Random(0), set()
    checks = [(case, lambda case: verify_case(case, rng)) for case in cases]
    checks += [(case, verify_rejected) for case in malformed]
    for case, check in checks:
        key = case.get("id") if isinstance(case, dict) else None
        require(isinstance(key, str) and key.strip() and key not in seen and (key in required or not fixed),
                f"unexpected or repeated case ID {key!r}")
        seen.add(key)
        try:
            check(case)
        except ValueError as error:
            raise ValueError(f"{key}: {error}") from error
    rejected = verify_malformed() + len(malformed)
    claims = sum(len(case["claims"]) for case in cases)
    records = sum(len(case["records"]) for case in cases)
    print(f"AI Socket v0.1 PASS | {len(cases)} cases | {claims} claims checked | "
          f"{len(cases)} shuffles | {records} duplicate checks | {rejected} malformed inputs rejected")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("vectors", type=Path, nargs="?", default=VECTORS,
                        help="v0.1 test vector file (default: the 19 cases fixed by section 9)")
    args = parser.parse_args()
    try:
        verify_suite(args.vectors)
    except (OSError, ValueError) as error:
        print(f"AI Socket v0.1 FAIL | {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
