"""Offline reference verifier for AI Socket Governance and Succession v0.2 (working draft).

Copyright (c) 2026 Ian Chou (ianTPE). AI Socket Original Research. Licensed under CC BY-NC-ND 4.0.
"""

import argparse
import copy
import json
import random
import sys
from pathlib import Path


VECTORS = Path(__file__).with_name("test-vectors-v0.2.json")
POWERS = ("commit", "change_rules", "daily_essential", "read_general", "read_private",
          "present_receipt", "use_data", "halt")
EVENT_TYPES = ("majority", "guardianship", "insolvency", "death", "merger", "division",
               "separation", "extinction", "trustee_change", "other")
CONSENTS = ("beneficiary", "supervisor", "court", "principal", "statutory_exception")
DECISION_ARRAYS = {"decisions", "offices", "answers", "consents"}


# --- Values and input form (sections 3-5) ---------------------------------------------------

def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, f"duplicate JSON key {key!r}")
        obj[key] = value
    return obj


def no_constant(name):
    raise ValueError(f"invalid JSON number {name}")


def parse_json(text):
    return json.loads(text, object_pairs_hook=unique_object, parse_constant=no_constant)


def frozen(value):
    """Hashable form of a JSON value. Member order is ignored and array order is kept."""
    return json.dumps(value, sort_keys=True)


BLANK_CHARS = ("\t\n\v\f\r \x1c\x1d\x1e\x1f\u0085\u00a0\u1680"
               + "".join(map(chr, range(0x2000, 0x200b))) + "\u2028\u2029\u202f\u205f\u3000")


def text(value, label):
    require(isinstance(value, str) and value.strip(BLANK_CHARS), f"{label}: expected nonblank text")


def integer(minimum):
    def check(value, label):
        require(type(value) is int and value >= minimum, f"{label}: expected integer >= {minimum}")
    return check


def boolean(value, label):
    require(isinstance(value, bool), f"{label}: expected boolean")


def one_of(*names):
    def check(value, label):
        require(isinstance(value, str) and value in names, f"{label}: unknown value")
    return check


def nullable(inner):
    def check(value, label):
        if value is not None:
            inner(value, label)
    return check


def array(inner, distinct=True, nonempty=False):
    def check(value, label):
        require(isinstance(value, list), f"{label}: expected array")
        require(value or not nonempty, f"{label}: must not be empty")
        for index, item in enumerate(value):
            inner(item, f"{label}[{index}]")
        if distinct:
            require(len({frozen(item) for item in value}) == len(value), f"{label}: repeated element")
    return check


def record(members, extra=None):
    def check(value, label):
        require(isinstance(value, dict) and value.keys() == members.keys(),
                f"{label}: expected exactly {', '.join(members)}")
        for name, inner in members.items():
            inner(value[name], f"{label}.{name}")
        if extra:
            extra(value, label)
    return check


time, count = integer(0), integer(1)
unit = record({"principal": text, "epoch": count, "capacity": text, "estate": text})


def check_interval(value, label):
    require(value["until"] is None or value["until"] > value["from"], f"{label}: empty interval")


def check_entry(value, label):
    require("read_private" not in value["powers"] or value["relation"] == "self",
            f"{label}: read_private requires relation self")
    require(value["relation"] != "custodian" or value["powers"] == ["present_receipt"],
            f"{label}: a custodian may only present receipts")


def check_binding(value, label):
    require(value["ended_at"] is None or value["ended_at"] > value["bound_from"], f"{label}: empty binding")


def check_acknowledgment(value, label):
    known, enforced = value["known_at"], value["enforced_at"]
    require(enforced is None or (known is not None and known <= enforced),
            f"{label}: enforcement without earlier knowledge")
    require(value["refusal"] is None or (known is not None and enforced is None),
            f"{label}: inconsistent refusal")


def check_hold(value, label):
    check_interval(value, label)
    require(value["lifted_at"] is None or value["lifted_at"] >= value["from"], f"{label}: lifted before it began")


def check_rule(value, label):
    require(set(value["mandatory"]) <= set(value["offices"]), f"{label}: mandatory office not listed")
    require(value["threshold"] <= len(value["offices"]), f"{label}: threshold cannot be met")


entry = record({"unit": unit, "holder": text, "relation": one_of("self", "representative", "custodian"),
                "powers": array(one_of(*POWERS), nonempty=True)}, check_entry)
span = {"from": time, "until": nullable(time)}
decision_key = {"decision_id": text, "unit": unit, "terms": text}
RECORDS = {
    "bindings": record({"principal": text, "epoch": count, "bound_from": time,
                        "ended_at": nullable(time)}, check_binding),
    "authority": entry,
    "events": record({"event_id": text, "event_type": one_of(*EVENT_TYPES), "issuer": text, "reference": text,
                      "private_reason": nullable(text), "effective_at": time, "published_at": nullable(time),
                      "follows": array(text), "replaces": array(unit, nonempty=True),
                      "establishes": array(entry)}),
    "acknowledgments": record({"event_id": text, "executor": text, "known_at": nullable(time),
                               "enforced_at": nullable(time), "refusal": nullable(text)}, check_acknowledgment),
    "openings": record({"opening_id": text, "unit": unit, "grantee": text, "objects": array(text, nonempty=True),
                        "basis": one_of("court_order", "prior_authorization", "statutory", "emergency_care"),
                        "reference": text, "from": time, "until": time}, check_interval),
    "designations": record({"unit": unit, "contact": text, "designated_at": time, "max_duration": count}),
    "holds": record({"hold_id": text, "unit": unit, "requested_by": text, "from": time, "until": time,
                     "filing": nullable(text), "lifted_at": nullable(time)}, check_hold),
    "locks": record({"lock_id": text, "data_id": text, "purposes": array(text)}),
    "reauthorizations": record({"lock_id": text, "unit": unit, "purpose": text, "reference": text, **span},
                               check_interval),
    "beneficiaries": record({"unit": unit, "beneficiary": text}),
    "receipts": record({"receipt_id": text, "unit": unit, "signed_at": time,
                        "signature": one_of("valid", "invalid", "unverified")}),
    "decisions": record({**decision_key, "counterparties": array(unit), "recused": array(text),
                         "rule": record({"offices": array(text, nonempty=True), "mandatory": array(text),
                                         "threshold": count, "allow_same_person": boolean,
                                         "curing_consents": array(one_of(*CONSENTS))}, check_rule)}),
    "offices": record({"unit": unit, "office": text, "person": text, **span}, check_interval),
    "answers": record({**decision_key, "person": text, "office": text,
                       "answer": one_of("approve", "decline"), "answered_at": time}),
    "consents": record({**decision_key, "kind": one_of(*CONSENTS), "reference": text, "granted_at": time}),
}
KEYS = {
    "bindings": ("principal", "epoch"), "events": ("event_id",), "acknowledgments": ("event_id", "executor"),
    "openings": ("opening_id",), "designations": ("unit", "contact"), "holds": ("hold_id",),
    "locks": ("lock_id",), "receipts": ("receipt_id",), "decisions": ("decision_id", "unit"),
}


def check_action_query(value, label):
    needs_object = value["action"] in ("read_private", "use_data")
    require((value["object"] is not None) == needs_object, f"{label}: object does not fit the action")
    require((value["purpose"] is not None) == (value["action"] == "use_data"),
            f"{label}: purpose does not fit the action")


head = {"type": text, "at": time}
QUERIES = {
    "action": record({**head, "unit": unit, "actor": text, "action": one_of(*POWERS, "read_receipt"),
                      "object": nullable(text), "purpose": nullable(text), "executor": text}, check_action_query),
    "enforcement": record({**head, "event_id": text, "executors": array(text, nonempty=True)}),
    "receipt": record({**head, "receipt_id": text}),
    "notice": record({**head, "event_id": text}),
    "decision": record({**head, "decision_id": text, "unit": unit}),
}


def load(value):
    """Validate the complete input. Return the query and context arrays without repeated records."""
    require(isinstance(value, dict) and value.keys() == {"query", "context"}, "expected query and context")
    query, raw = value["query"], value["context"]
    require(isinstance(query, dict) and isinstance(query.get("type"), str) and query["type"] in QUERIES,
            "query: unknown type")
    QUERIES[query["type"]](query, "query")
    require(isinstance(raw, dict) and raw.keys() <= RECORDS.keys(), "context: unknown member")

    context = {}
    for name, check in RECORDS.items():
        rows = raw.get(name, [])
        array(check, distinct=False)(rows, name)
        rows = list({frozen(row): row for row in rows}.values())
        if name in KEYS:
            keys = {frozen([row[member] for member in KEYS[name]]) for row in rows}
            require(len(keys) == len(rows), f"{name}: one key has different records")
        context[name] = rows

    for older in context["bindings"]:
        for newer in context["bindings"]:
            if older["principal"] == newer["principal"] and older["epoch"] < newer["epoch"]:
                require(older["ended_at"] is not None and older["ended_at"] <= newer["bound_from"],
                        "bindings: epochs overlap")
    events = {event["event_id"]: event for event in context["events"]}
    for event in context["events"]:
        for name in event["follows"]:
            require(name in events and events[name]["effective_at"] < event["effective_at"],
                    f"events: {event['event_id']} follows no earlier event {name!r}")

    if query["type"] in ("enforcement", "notice"):
        require(query["event_id"] in events, "query: unknown event")
    if query["type"] == "receipt":
        require(any(row["receipt_id"] == query["receipt_id"] for row in context["receipts"]),
                "query: unknown receipt")
    if query["type"] == "decision":
        require(any(row["decision_id"] == query["decision_id"] and row["unit"] == query["unit"]
                    for row in context["decisions"]), "query: unknown decision")
    return query, context


# --- Derived state (section 6) --------------------------------------------------------------

def reached(moment, at):
    return moment is not None and moment <= at


def within(row, at):
    return row["from"] <= at and (row["until"] is None or at < row["until"])


class State:
    """Settled state, disputes and helpers for one context at one time."""

    def __init__(self, context, at):
        self.context, self.at = context, at
        self.effective = [event for event in context["events"] if event["effective_at"] <= at]
        by_id = {event["event_id"]: event for event in context["events"]}

        def ancestors(event):
            found, queue = set(), list(event["follows"])
            while queue:
                name = queue.pop()
                if name not in found:
                    found.add(name)
                    queue.extend(by_id[name]["follows"])
            return found

        before = {event["event_id"]: ancestors(event) for event in self.effective}
        replaced = {event["event_id"]: {frozen(u) for u in event["replaces"]} for event in self.effective}
        touched = {event["event_id"]: replaced[event["event_id"]] | {frozen(e["unit"]) for e in event["establishes"]}
                   for event in self.effective}
        disputed = {a for a in before for b in before
                    if a != b and a not in before[b] and b not in before[a]
                    and (replaced[a] & touched[b] or replaced[b] & touched[a])}
        self.disputed = disputed | {name for name in before if before[name] & disputed}
        self.touched = touched
        self.contested = set().union(*(touched[name] for name in self.disputed))
        self.settled = sorted((event for event in self.effective if event["event_id"] not in self.disputed),
                              key=lambda event: (event["effective_at"], event["event_id"]))

    def stages(self):
        """Yield (event, entries with sources) for the initial state and after each settled event."""
        entries = [(row, None) for row in self.context["authority"]]
        yield None, entries
        for event in self.settled:
            entries = [(row, source) for row, source in entries if row["unit"] not in event["replaces"]]
            entries += [(row, event["event_id"]) for row in event["establishes"]]
            yield event, entries

    def authority(self, target, person, powers):
        """Return the sources of matching entries, and the loss event if there are none."""
        held, loss, sources = False, None, []
        for event, entries in self.stages():
            sources = [source for row, source in entries if row["unit"] == target
                       and row["holder"] == person and powers & set(row["powers"])]
            if held and not sources:
                loss = event
            held = bool(sources)
        return sources, None if held else loss

    def bound(self, target, at=None):
        at = self.at if at is None else at
        return any(row["principal"] == target["principal"] and row["epoch"] == target["epoch"]
                   and row["bound_from"] <= at and (row["ended_at"] is None or at < row["ended_at"])
                   for row in self.context["bindings"])

    def designation(self, target, person):
        """Return the available designation of an emergency contact, or None."""
        if any(target in event["replaces"] for event in self.effective):
            return None
        return next((row for row in self.context["designations"] if row["unit"] == target
                     and row["contact"] == person and row["designated_at"] <= self.at), None)

    def acknowledgment(self, event_id, executor):
        blank = {"known_at": None, "enforced_at": None, "refusal": None}
        return next((row for row in self.context["acknowledgments"]
                     if row["event_id"] == event_id and row["executor"] == executor), blank)


def active(hold, state):
    start = State(state.context, hold["from"])
    holder = bool(start.authority(hold["unit"], hold["requested_by"], {"halt"})[0])
    designation = start.designation(hold["unit"], hold["requested_by"])
    if not holder and designation is None:
        return False
    ends = [hold["until"]]
    if hold["lifted_at"] is not None:
        ends.append(hold["lifted_at"])
    ends += [event["effective_at"] for event in state.context["events"]
             if event["effective_at"] > hold["from"] and hold["unit"] in event["replaces"]]
    if not holder and hold["filing"] is None:
        ends.append(hold["from"] + designation["max_duration"])
    return hold["from"] <= state.at < min(ends)


# --- Evaluation (section 7) -----------------------------------------------------------------

def evaluate_action(query, context):
    at, target, actor, action = query["at"], query["unit"], query["actor"], query["action"]
    state = State(context, at)

    def result(outcome, reason, basis=()):
        return {"outcome": outcome, "reason": reason, "basis": sorted(set(basis))}

    if action not in ("present_receipt", "read_receipt") and not state.bound(target):
        return result("refused", "endpoint_not_bound")

    if action == "read_private":
        openings = [row["opening_id"] for row in context["openings"]
                    if row["unit"] == target and row["grantee"] == actor
                    and query["object"] in row["objects"] and within(row, at)]
        if openings:
            return result("permitted", "opening", openings)
    if action == "halt" and state.designation(target, actor):
        return result("permitted", "designated_contact")
    if action == "read_receipt" and any(row["unit"] == target and row["beneficiary"] == actor
                                        for row in context["beneficiaries"]):
        return result("permitted", "beneficiary")

    powers = {"present_receipt", "read_general"} if action == "read_receipt" else {action}
    sources, loss = state.authority(target, actor, powers)
    if frozen(target) in state.contested and action in ("commit", "change_rules", "read_general", "read_private", "use_data"):
        rivals = [event for event in state.effective if event["event_id"] in state.disputed]
        claimed = any(row["unit"] == target and row["holder"] == actor and action in row["powers"]
                      for event in rivals for row in event["establishes"])
        if not sources and not claimed:
            return result("refused", "no_authority")
        return result("suspended", "disputed_succession",
                      [name for name in state.disputed if frozen(target) in state.touched[name]])

    if not sources:
        if loss is None:
            return result("refused", "no_authority")
        notice = state.acknowledgment(loss["event_id"], query["executor"])
        if reached(notice["enforced_at"], at):
            outcome = "refused", "authority_ended"
        elif reached(notice["known_at"], at):
            outcome = "executed_after_notice", "known_not_enforced"
        elif reached(loss["published_at"], at):
            outcome = "executed_effect_pending", "published_not_known"
        else:
            outcome = "executed_effect_pending", "effective_not_known"
        return result(*outcome, [loss["event_id"]])

    def recognized(source):
        notice = state.acknowledgment(source, query["executor"])
        return source is None or notice["refusal"] is None or notice["known_at"] > at

    accepted = [source for source in sources if recognized(source)]
    if not accepted:
        return result("suspended", "recognition_refused", sources)
    if action in ("commit", "change_rules"):
        holds = [row["hold_id"] for row in context["holds"] if row["unit"] == target and active(row, state)]
        if holds:
            return result("suspended", "hold", holds)
    if action == "use_data":
        def satisfied(lock):
            return query["purpose"] in lock["purposes"] or any(
                row["lock_id"] == lock["lock_id"] and row["unit"] == target
                and row["purpose"] == query["purpose"] and within(row, at)
                for row in context["reauthorizations"])
        unmet = [lock["lock_id"] for lock in context["locks"]
                 if lock["data_id"] == query["object"] and not satisfied(lock)]
        if unmet:
            return result("refused", "purpose_locked", unmet)
    return result("permitted", "authority", [source for source in accepted if source is not None])


def evaluate_enforcement(query, context):
    at, state, rows = query["at"], State(context, query["at"]), []
    for executor in sorted(query["executors"]):
        notice = state.acknowledgment(query["event_id"], executor)
        if reached(notice["enforced_at"], at):
            status = "enforced"
        elif reached(notice["known_at"], at):
            status = "known" if notice["refusal"] is None else "recognition_refused"
        else:
            status = "unknown"
        rows.append({"executor": executor, "status": status})
    in_effect = any(event["event_id"] == query["event_id"] for event in state.effective)
    return {"executors": rows, "fully_enforced": in_effect and all(row["status"] == "enforced" for row in rows)}


def evaluate_receipt(query, context):
    at, state = query["at"], State(context, query["at"])
    receipt = next(row for row in context["receipts"] if row["receipt_id"] == query["receipt_id"])
    failures = (
        (receipt["signed_at"] > at, "not_yet_signed"),
        (receipt["signature"] == "invalid", "signature_invalid"),
        (receipt["signature"] == "unverified", "signature_unverified"),
        (not state.bound(receipt["unit"], receipt["signed_at"]), "not_bound_when_signed"),
    )
    for failed, reason in failures:
        if failed:
            return {"verifiable": False, "reason": reason, "succession": [], "disputed": False}
    lineage, succession = {frozen(receipt["unit"])}, []
    for event in state.settled:
        replaced = {frozen(row) for row in event["replaces"]}
        if event["effective_at"] > receipt["signed_at"] and lineage & replaced:
            succession.append(event["event_id"])
            lineage = lineage - replaced | {frozen(row["unit"]) for row in event["establishes"]}
    return {"verifiable": True, "reason": "verified", "succession": succession,
            "disputed": bool(lineage & state.contested)}


def evaluate_notice(query, context):
    event = next(row for row in context["events"] if row["event_id"] == query["event_id"])
    if not reached(event["published_at"], query["at"]):
        return {"available": False, "effective_at": None, "scope": [], "disputed": False}
    scope = {frozen(row): (row, set()) for row in event["replaces"]}
    for row in event["establishes"]:
        scope.setdefault(frozen(row["unit"]), (row["unit"], set()))[1].update(
            {"commit", "present_receipt"} & set(row["powers"]))
    rows = [{"unit": target, "powers": sorted(powers)} for target, powers in scope.values()]
    rows.sort(key=lambda row: tuple(row["unit"][name] for name in ("principal", "epoch", "capacity", "estate")))
    return {"available": True, "effective_at": event["effective_at"], "scope": rows,
            "disputed": event["event_id"] in State(context, query["at"]).disputed}


def sufficient(rule, approvals, one_person):
    """Decide whether approvals meet the rule. approvals maps each approved office to its persons."""
    if not one_person:
        return set(rule["mandatory"]) <= approvals.keys() and len(approvals) >= rule["threshold"]

    def search(offices, used, filled):
        if not offices:
            return filled >= rule["threshold"]
        office, rest = offices[0], offices[1:]
        if any(search(rest, used | {person}, filled + 1) for person in approvals[office] - used):
            return True
        return office not in rule["mandatory"] and search(rest, used, filled)

    return set(rule["mandatory"]) <= approvals.keys() and search(sorted(approvals), frozenset(), 0)


def evaluate_decision(query, context):
    at, target, state = query["at"], query["unit"], State(context, query["at"])
    decision = next(row for row in context["decisions"]
                    if row["decision_id"] == query["decision_id"] and row["unit"] == target)
    rule = decision["rule"]

    def matches(row):
        return all(row[name] == decision[name] for name in decision_key)

    def in_office(row):
        return any(term["unit"] == target and term["office"] == row["office"]
                   and term["person"] == row["person"] and within(term, row["answered_at"])
                   for term in context["offices"])

    given = {}
    for row in context["answers"]:
        if (matches(row) and row["office"] in rule["offices"] and row["person"] not in decision["recused"]
                and row["answered_at"] <= at and state.bound(target, row["answered_at"]) and in_office(row)):
            given.setdefault((row["office"], row["person"]), set()).add(row["answer"])
    contradictory = {office for (office, _), answers in given.items() if len(answers) > 1}
    clear = {key: next(iter(answers)) for key, answers in given.items() if len(answers) == 1}
    declined = {office for (office, _), answer in clear.items() if answer == "decline"}
    approvals = {}
    for (office, person), answer in clear.items():
        if answer == "approve" and office not in declined:
            approvals.setdefault(office, set()).add(person)

    conflict, basis = "none", []
    if any(row["principal"] == target["principal"] and row["epoch"] == target["epoch"]
           for row in decision["counterparties"]):
        basis = sorted({row["reference"] for row in context["consents"]
                        if matches(row) and row["kind"] in rule["curing_consents"] and row["granted_at"] <= at})
        conflict = "cured" if basis else "unresolved"

    if declined & set(rule["mandatory"]):
        status = "not_passed", "mandatory_declined"
    elif len(rule["offices"]) - len(declined) < rule["threshold"]:
        status = "not_passed", "threshold_unreachable"
    elif conflict == "unresolved":
        status = "conflict_unresolved", "same_principal_both_sides"
    elif sufficient(rule, approvals, not rule["allow_same_person"]):
        status = "formed", "requirements_met"
    elif sufficient(rule, approvals, False):
        status = "incomplete", "distinct_persons_required"
    else:
        status = "incomplete", "approvals_missing"
    return {"status": status[0], "reason": status[1], "conflict": conflict,
            "approved_offices": sorted(approvals), "declined_offices": sorted(declined),
            "contradictory_offices": sorted(contradictory), "basis": basis}


EVALUATORS = {"action": evaluate_action, "enforcement": evaluate_enforcement, "receipt": evaluate_receipt,
              "notice": evaluate_notice, "decision": evaluate_decision}


def evaluate(value):
    """Appraise one normalized input. Raise ValueError if the input is malformed."""
    query, context = load(value)
    return EVALUATORS[query["type"]](query, context)


# --- Conformance suite (section 10) ---------------------------------------------------------

def shuffled(value, rng):
    if isinstance(value, dict):
        return {name: shuffled(item, rng) for name, item in value.items()}
    if isinstance(value, list):
        rows = [shuffled(item, rng) for item in value]
        rng.shuffle(rows)
        return rows
    return value


def variants(value, rng):
    """Yield (test name, changed input) for the four invariance tests."""
    for _ in range(3):
        yield "order", shuffled(value, rng)
    reverse = copy.deepcopy(value)
    for rows in reverse["context"].values():
        rows.reverse()
    yield "order", reverse
    for name, rows in value["context"].items():
        for row in rows:
            changed = copy.deepcopy(value)
            changed["context"][name].append(copy.deepcopy(row))
            yield "repetition", changed
    if value["context"].get("events"):
        for kind in EVENT_TYPES:
            changed = copy.deepcopy(value)
            for event in changed["context"]["events"]:
                event.update(event_type=kind, issuer="another issuer", reference="another reference",
                             private_reason=None if event["private_reason"] else "another reason")
            yield "neutral members", changed
    keep = ({"bindings"} | DECISION_ARRAYS if value["query"]["type"] == "decision"
            else RECORDS.keys() - DECISION_ARRAYS)
    changed = copy.deepcopy(value)
    changed["context"] = {name: rows for name, rows in changed["context"].items() if name in keep}
    yield "separation", changed


def verify_suite(path=VECTORS):
    """Run the complete v0.2 corpus. Raise on invalid data or any failed check."""
    suite = parse_json(Path(path).read_text(encoding="utf-8"))
    record({"version": one_of("0.2"), "date": text, "copyright": text,
            "cases": array(lambda *_: None, nonempty=True),
            "malformed": array(lambda *_: None, nonempty=True)})(suite, "suite")
    seen, tests, rng = set(), {}, random.Random(0)

    def identify(case, names):
        require(isinstance(case, dict) and case.keys() == {"id", "description", *names}, "case: wrong members")
        text(case["id"], "case.id")
        text(case["description"], case["id"])
        require(case["id"] not in seen, f"repeated case ID {case['id']}")
        seen.add(case["id"])

    for case in suite["cases"]:
        identify(case, ("input", "expected"))
        try:
            result = evaluate(case["input"])
        except ValueError as error:
            raise ValueError(f"{case['id']}: rejected: {error}") from error
        require(frozen(result) == frozen(case["expected"]),
                f"{case['id']}: expected {case['expected']}, got {result}")
        for name, changed in variants(case["input"], rng):
            require(frozen(evaluate(changed)) == frozen(result), f"{case['id']}: {name} changed the result")
            tests[name] = tests.get(name, 0) + 1

    for case in suite["malformed"]:
        source = "input_text" if isinstance(case, dict) and "input_text" in case else "input"
        identify(case, (source,))
        try:
            evaluate(parse_json(case["input_text"]) if source == "input_text" else case["input"])
        except ValueError:
            continue
        raise ValueError(f"{case['id']}: malformed input accepted")
    summary = " | ".join(f"{number} {name} checks" for name, number in tests.items())
    print(f"AI Socket v0.2 draft PASS | {len(suite['cases'])} cases | {summary} | "
          f"{len(suite['malformed'])} malformed inputs rejected")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("vectors", type=Path, nargs="?", default=VECTORS,
                        help="complete v0.2 test vector file")
    args = parser.parse_args()
    try:
        verify_suite(args.vectors)
    except (OSError, ValueError) as error:
        print(f"AI Socket v0.2 draft FAIL | {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
