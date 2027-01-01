"""Research fixtures for docs/portability-2056.md. No real transfers or user data.

Copyright (c) 2026 Ian Chou (ianTPE). AI Socket Original Research. Licensed under CC BY-NC-ND 4.0.

The v0.3 decisions come from the existing reference implementation. The
receipt comparison and the calendar probe are separate experiments.
"""

import argparse
from dataclasses import dataclass, fields, replace
from datetime import datetime, timedelta
from hashlib import sha256
import json
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[2]
evaluate = runpy.run_path(str(ROOT / "spec/verify_v03.py"))["evaluate"]

# Synthetic iCalendar recurrence properties, not a complete calendar file.
ARCHIVE = (b"DTSTART:20560504T090000Z\r\n"
           b"RRULE:FREQ=WEEKLY;COUNT=6\r\n"
           b"EXDATE:20560518T090000Z\r\n")
# The lab knows the original contents for two deposits independently of B.
V11 = ARCHIVE.split(b"EXDATE:")[0]
REFERENCE = {11: V11, 12: ARCHIVE}
# The agreed acceptance test for this time window, independent of either reader.
EXPECTED = ("05-04", "05-11", "05-25", "06-01", "06-08")


def check(ok, label):
    if not ok:
        raise AssertionError(label)


@dataclass(frozen=True)
class Attempt:
    principal: str = "P"
    binding_epoch: int = 3
    request: str = "move-2056"
    attempt: int = 2
    source: str = "A"
    destination: str = "B"
    obj: str = "P.series"
    version: int = 12
    payload: str = sha256(ARCHIVE).hexdigest()


MOVE = Attempt()


def receipt_status(reports, cutoff=20):
    """A report says whether this attempt had arrived by the observation time."""
    history = {}
    for issuer, key, at, received in reports:
        if at > cutoff or issuer != MOVE.destination or key.attempt < 1:
            continue
        if replace(key, attempt=MOVE.attempt) != MOVE:
            continue
        history.setdefault(key.attempt, set()).add((at, received))

    def classify(events):
        first_yes = min((t for t, r in events if r), default=None)
        last_no = max((t for t, r in events if not r), default=None)
        if first_yes is None:
            return "reported_missing" if last_no is not None else "unknown"
        if last_no is not None and last_no >= first_yes:
            return "conflicting"
        return "reported_received"

    by_attempt = {n: classify(history[n]) for n in sorted(history)}
    by_attempt.setdefault(MOVE.attempt, "unknown")
    # A clean positive report for one attempt cannot clear another's conflict.
    received = tuple(n for n, state in by_attempt.items() if state == "reported_received")
    return by_attempt, received


def read_dates(data, mode, use_dateutil):
    # Called only on verified synthetic copies. Model errors happen after restore.
    lines = data.decode("ascii").splitlines()
    if mode == "drop_exception":
        lines = [line for line in lines if not line.startswith("EXDATE:")]
    if use_dateutil:
        from dateutil.rrule import rrulestr
        days = [dt.date() for dt in rrulestr("\n".join(lines))]
    else:
        # Small weekly UTC fixture only.
        props = dict(line.split(":", 1) for line in lines)
        rule = dict(item.split("=") for item in props["RRULE"].split(";"))
        check(rule["FREQ"] == "WEEKLY", "weekly only")
        start = datetime.strptime(props["DTSTART"], "%Y%m%dT%H%M%SZ")
        times = [start + timedelta(weeks=n) for n in range(int(rule["COUNT"]))]
        days = [dt.date() for dt in times if dt.strftime("%Y%m%dT%H%M%SZ") != props.get("EXDATE")]
    if mode == "may_only":
        days = [day for day in days if day.month == 5]
    return tuple(day.strftime("%m-%d") for day in days)


def restore_copy(copies):
    # One candidate per version in B's synthetic store. No report can supply bytes.
    tests = []
    for version, data in copies.items():
        valid = version in REFERENCE and data == REFERENCE[version]
        tests.append({"holder": MOVE.destination, "object": MOVE.obj,
                      "version": version, "restored": valid})
    return {"query": {"type": "recovery", "holder": MOVE.destination, "object": MOVE.obj},
            "context": {"confirmed_version": MOVE.version, "copies": tests}}


def access_query(revision):
    op = {"actor": "agent", "object": "P.series.free", "purpose": "schedule",
          "action": "use", "recipient": None}
    access = {"query": {"type": "access", "at": 20, **op},
              "context": {"current_revision": revision, "grants": [
                  {"id": "g", "revision": 4, "from": 10, "until": 30,
                   "revoked_at": None, **op}]}}
    return access


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dateutil", action="store_true", help="also check with python-dateutil")
    parser.add_argument("--queries", action="store_true", help="emit v0.3 query/answer pairs as JSON")
    args = parser.parse_args()
    # v0.3 inputs and expected outputs use the same comparator in either mode.
    samples = []
    for revision, outcome in [(4, "permitted"), (5, "refused"), (None, "suspended")]:
        access = access_query(revision)
        samples.append((access, {"outcome": outcome, "basis": ["g"] if revision == 4 else []}))
    samples.append((restore_copy({12: ARCHIVE}), {"outcome": "matched", "version": 12}))
    suite = json.loads((ROOT / "spec/test-vectors-v0.3.json").read_text(encoding="utf-8"))
    baseline = {test["id"]: test for test in suite["cases"]}
    for case in ("C01", "C02", "C03", "M02", "M06", "M07"):
        samples.append((baseline[case]["input"], baseline[case]["expected"]))
    for query, expected in samples:
        check(evaluate(query) == expected, query)
    if args.queries:
        print(json.dumps(samples))
        return

    yes = ("B", MOVE, 20, True)
    no = ("B", MOVE, 20, False)
    retry = ("B", replace(MOVE, attempt=1), 19, True)
    wrong = ("B", replace(MOVE, payload=sha256(V11).hexdigest()), 20, True)
    rows = [
        # Label, recipient evidence, synthetic reader, current revision, expected results
        ("A", [yes], "full", 4, "reported_received", "pass", "permitted"),
        ("B", [yes], "drop_exception", 4, "reported_received", "fail", "permitted"),
        ("C", [yes], "may_only", 4, "reported_received", "fail", "permitted"),
        ("D", [retry], "full", 4, "unknown", "pass", "permitted"),
        ("E", [yes, no], "full", 4, "conflicting", "pass", "permitted"),
        ("F", [yes], "full", 5, "reported_received", "pass", "refused"),
        ("G", [yes], "full", None, "reported_received", "pass", "suspended"),
        ("H", [yes], None, 4, "reported_received", "untested", "permitted"),
        ("I", [no], "full", 4, "reported_missing", "pass", "permitted"),
        ("J", [yes], "full", 4, "reported_received", "fail", "permitted"),
        ("K", [yes], "full", 4, "reported_received", "untested", "permitted"),
        ("L", [("B", MOVE, 18, False), yes], "full", 4, "reported_received", "pass", "permitted"),
        ("M", [yes], "full", 4, "reported_received", "untested", "permitted"),
        ("N", [wrong], "full", 4, "unknown", "pass", "permitted"),
    ]
    stores = {"J": {11: V11}, "K": {12: V11}, "M": {}}
    print("case  recovery  v   received  attempt 2          probe     access     observed dates (UTC)")
    for label, reports, mode, revision, receipt, probe, permission in rows:
        history, received = receipt_status(reports)
        check((history, received) == receipt_status(reports[::-1] + reports), label)
        check(history[MOVE.attempt] == receipt, label)
        expected_hits = {"D": (1,), "E": (), "I": (), "N": ()}.get(label, (2,))
        check(received == expected_hits, label)
        copies = stores.get(label, {12: ARCHIVE})
        restore = evaluate(restore_copy(copies))
        expected = {"J": ("behind", 11), "K": ("unproven", None), "M": ("unproven", None)}
        version = restore["version"]
        check((restore["outcome"], version) == expected.get(label, ("matched", 12)), label)
        access = evaluate(access_query(revision))
        check(access["outcome"] == permission, label)
        # Test the selected restored object, even when it is an older copy.
        data = copies.get(version)
        dates = read_dates(data, mode, False) if data is not None and mode else None
        if args.dateutil and dates is not None:
            check(dates == read_dates(data, mode, True), label + " independent expansion")
        observed = "untested" if dates is None else "pass" if dates == EXPECTED else "fail"
        check(observed == probe, label)
        if label in ("B", "J"):
            check(dates == EXPECTED[:2] + ("05-18",) + EXPECTED[2:], label)
        if label == "C":
            check(dates == EXPECTED[:3], label)
        print(f"{label:5} {restore['outcome']:9} {str(version or '-'):3} {str(received):9} "
              f"{receipt:18} {observed:9} {permission:10} {', '.join(dates or ())}")
    check(receipt_status([yes], cutoff=19)[0][2] == "unknown", "future report")
    check(receipt_status([("B", MOVE, 18, True), no])[0][2] == "conflicting", "regression")
    check(receipt_status([yes, retry])[1] == (1, 2), "two receipts")
    check(receipt_status([yes, no, retry]) == ({1: "reported_received", 2: "conflicting"}, (1,)),
          "one receipt does not clear another conflict")
    check(evaluate(restore_copy({11: V11, 12: V11})) == {"outcome": "behind", "version": 11},
          "use the highest valid copy")
    # Counterfactuals for the proposed receipt. Change only one coordinate.
    for f in fields(MOVE):
        value = getattr(MOVE, f.name)
        changed = value + 1 if isinstance(value, int) else value + "-other"
        other = replace(MOVE, **{f.name: changed})
        check(receipt_status([("B", other, 20, True)])[0][2] == "unknown", f.name)
    check(receipt_status([("A", MOVE, 20, True)])[0][2] == "unknown", "sender only")
    check(receipt_status([])[0][2] == "unknown", "no evidence")
    print(f"PASS | {len(samples)} v0.3 checks | {len(rows)} scenarios | "
          f"{len(fields(MOVE))} identity changes + sender-only + no evidence")
    if args.dateutil:
        print("Independent recurrence expansion with python-dateutil passed.")


if __name__ == "__main__":
    main()
