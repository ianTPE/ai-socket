"""Offline cross-agent continuity study. Only generated, normalized fixtures.

No account access, external services, payments or reservations.
Run with --cases to stream the shared test cases to continuity.mjs.
"""

import argparse
from collections import Counter
from itertools import permutations
import json


# Receipt sources and the partial history of one non-branching operation.
# Each source role is attributed externally for this specific operation.
WORKFLOWS = {
    "refund": [("accepted", "service"), ("approved", "service"),
               ("released", "processor"), ("credited", "bank")],
    "booking": [("accepted", "service"), ("booked", "service"), ("used", "venue")],
}


def result(at, step, reason, progress="unknown", retry_id=None):
    return {"as_of": at, "progress": progress, "step": step, "reason": reason, "retry_id": retry_id}


def retry(case, sends, lookups):
    """Require a service observation after the latest known send, even for a protected retry."""
    now, op, gate = case["at"], case["operation"], case["gate"]
    if not sends:
        return result(now, "lookup", "unknown")
    if not lookups:
        return result(now, "lookup", "sent_only")
    last = max(t for _, t in sends)
    if max(lookups) <= last:
        return result(now, "lookup", "refresh")
    if case["authority"]["submit"] is not True:
        return result(now, "hold", "no_submit_authority")
    if not gate or gate["issuer"] != op["service"] or gate["operation"] != op:
        return result(now, "hold", "no_matching_gate")
    if not (gate["start"] <= now < gate["accept_until"] <= gate["retain_until"]):
        return result(now, "hold", "window")
    if any(gate[k] is not True for k in ("across_agents", "atomic", "downstream", "reject_late")):
        return result(now, "hold", "incomplete_guard")
    if gate["mode"] == "same_intent" and gate["covers_history"] is True:
        return result(now, "retry_same", "protected", retry_id=op["intent"])
    if gate["mode"] == "replacement":
        # The service must also cover unobserved sends. An explicit list only checks known ones.
        covered = set(gate.get("fenced_attempts") or [])
        fence_at = gate.get("fence_at")
        key = gate.get("replacement_id")
        if (gate["prior_fenced_unused"] is True and fence_at is not None and last < fence_at <= now
                and all(n in covered for n, _ in sends)
                and gate.get("single_use") is True and isinstance(key, str) and key.strip()):
            return result(now, "retry_same", "fenced", retry_id=key)
    return result(now, "hold", "unresolved_prior")


def suggested_step(case):
    """Summarize authorized evidence separately from what the successor may do."""
    op, now, auth = case["operation"], case["at"], case["authority"]
    if not (auth["actor"] == case["agent"] and auth["operation"] == op
            and auth["start"] <= now < auth["until"] and auth["query"] is True):
        return result(now, "hold", "no_query_authority", None)

    workflow = WORKFLOWS[op["kind"]]
    times, sends, flags = {}, set(), set()
    for row in case["events"]:
        ref, state, source = row["operation"], row["state"], row["source"]
        if row["known_at"] > now:
            continue
        if any(ref[k] != op[k] for k in ("principal", "epoch", "service", "intent")):
            continue
        venue = ref["kind"] == "booking" and source == "venue" and state in ("held", "booked")
        sources = dict(WORKFLOWS[ref["kind"]], absent="service", declined="service",
                       handoff_refused="service", sent="sender")
        # A recognized party can report an event outside this linear workflow.
        unsupported = state == "unsupported" and source in sources.values()
        if not venue and not unsupported and sources.get(state) != source:
            continue
        if state == "handoff_refused" and row.get("actor") not in (None, case["agent"]):
            continue
        if ref != op:
            return result(now, "hold", "intent_collision", None)
        if unsupported:
            flags.add("unsupported")
            continue
        t = row["occurred_at"]
        if t is None or t > row["known_at"]:
            flags.add("time_uncertain")
            continue
        if state == "handoff_refused":
            flags.add("handoff_refused" if row.get("actor") else "handoff_unclear")
            continue
        if venue:
            # External verification, scoped to this venue and this booking.
            mandate = case.get("venue_mandate")
            if not (state == "booked" and mandate and mandate["operation"] == op
                    and mandate["issuer"] == op["service"] and mandate["actor"] == source
                    and mandate["stage"] == "booked" and mandate["start"] <= t < mandate["until"]):
                flags.add("venue_check")
                continue
        if state == "sent":
            sends.add((row["attempt"], t))
        times.setdefault(state, set()).add(t)

    positives = [s for s, _ in workflow if s in times]
    progress = positives[-1] if positives else "unknown"
    refusals = times.get("declined", set())
    if refusals:
        # Reopening is outside the model. A later refusal cannot erase an earlier conflict.
        if (len(refusals) > 1 or progress not in ("unknown", "accepted")
                or ("accepted" in times and max(times["accepted"]) >= min(refusals))):
            progress = "conflict"
        else:
            progress = "declined"

    # A restriction on action cannot erase authorized observations.
    for flag in ("handoff_refused", "handoff_unclear", "time_uncertain", "unsupported"):
        if flag in flags:
            return result(now, "hold", flag, progress)
    if progress == "conflict":
        return result(now, "hold", "conflict", progress)
    if "venue_check" in flags and progress not in ("booked", "used"):
        return result(now, "hold", "venue_check", progress)
    if progress != "unknown":
        closed = progress in ("declined", workflow[-1][0])
        return result(now, "closed" if closed else "track", progress, progress)
    return retry(case, sends, times.get("absent"))


def fixture(kind):
    op = {"principal": "club", "epoch": 3, "service": "workshop" if kind == "refund" else "hall",
          "intent": "E", "kind": kind, "target": "order-9" if kind == "refund" else "slot-9",
          "terms": "TWD-100" if kind == "refund" else "one-room"}
    return {
        "operation": op, "agent": "successor", "at": 20,
        "authority": {"actor": "successor", "operation": op, "start": 15, "until": 30,
                      "query": True, "submit": True},
        "gate": {"issuer": op["service"], "operation": op, "start": 10, "accept_until": 30,
                 "retain_until": 35, "mode": "same_intent", "covers_history": True,
                 "prior_fenced_unused": False, "across_agents": True, "atomic": True,
                 "downstream": True, "reject_late": True},
    }


def cases(kind):
    base = fixture(kind)
    op = base["operation"]

    def event(state, source="service", at=18, attempt=1, **changes):
        return dict(state=state, source=source, occurred_at=at, known_at=at,
                    attempt=attempt, operation={**op, **changes})

    sent = event("sent", "sender", 12)
    absent = event("absent", at=19)
    accepted = event("accepted", at=16)
    declined = event("declined", at=16)
    mid, mid_source = WORKFLOWS[kind][1]
    final, final_source = WORKFLOWS[kind][-1]
    complete = event(final, final_source, 19)
    wrong = {**op, "target": "other"}

    def sample(label, step, evidence, events=(sent, absent), auth=None, gate=None,
               no_gate=False, progress="unknown", mandate=None):
        data = dict(base, events=list(events), authority={**base["authority"], **(auth or {})},
                    gate=None if no_gate else {**base["gate"], **(gate or {})})
        if mandate:
            data["venue_mandate"] = mandate
        if step in ("track", "closed") or evidence == "conflict":
            progress = evidence
        if evidence in ("no_query_authority", "intent_collision"):
            progress = None
        key = {"protected": "E", "fenced": "R"}.get(evidence)
        return {"id": kind + "/" + label, "input": data,
                "expected": {"as_of": 20, "progress": progress, "step": step,
                             "reason": evidence, "retry_id": key}}

    yield sample("no_records", "lookup", "unknown", [])
    yield sample("sender_only", "lookup", "sent_only", [sent])
    yield sample("other_attempt_accepted", "track", "accepted",
                 [sent, event("sent", "sender", 17, 2), accepted, absent])
    yield sample("progress", "track", mid, [event(mid, mid_source)])
    yield sample("last_receipt", "closed", final, [complete, absent])
    yield sample("wrong_last_issuer", "track", mid, [event(mid, mid_source), event(final)])
    refusal = dict(event("handoff_refused", at=20), actor="successor")
    yield sample("rejected_successor", "hold", "handoff_refused", [sent, absent, refusal])
    yield sample("rejected_other_agent", "lookup", "sent_only",
                 [sent, dict(refusal, actor="predecessor")])
    yield sample("refused_by_service", "closed", "declined", [sent, declined])
    yield sample("declined_after_intake", "closed", "declined",
                 [accepted, event("declined", at=19, attempt=2)])
    yield sample("wrong_kind", "hold", "intent_collision",
                 [absent, event("booked", kind="booking") if kind == "refund"
                  else event("approved", kind="refund")])
    yield sample("ambiguous_not_found", "lookup", "sent_only", [sent, event("not_found")])
    yield sample("conflicting", "hold", "conflict", [complete, declined])
    yield sample("future", "lookup", "sent_only", [sent, event("accepted", at=21)])
    yield sample("same_amount_distinct", "lookup", "sent_only", [sent, event("accepted", intent="F")])
    yield sample("changed_target", "hold", "intent_collision", [event("accepted", target="other")])
    yield sample("changed_terms", "hold", "intent_collision", [absent, event("sent", "sender", terms="other")])
    for field, value in [("epoch", 2), ("service", "other"), ("principal", "other")]:
        yield sample("unrelated_" + field, "lookup", "unknown", [event("accepted", **{field: value})])
    for field, value in [("actor", "predecessor"), ("operation", wrong), ("start", 21),
                         ("until", 20), ("query", None)]:
        yield sample("invalid_" + field, "hold", "no_query_authority", [complete], auth={field: value})
    yield sample("revoked", "hold", "no_query_authority", auth={"query": False})
    yield sample("read_only", "hold", "no_submit_authority", auth={"submit": False})
    yield sample("submit_unverified", "hold", "no_submit_authority", auth={"submit": None})
    yield sample("read_only_pending", "track", "accepted", [accepted], auth={"submit": False})
    yield sample("safe_replay", "retry_same", "protected")
    yield sample("no_guarantee", "hold", "no_matching_gate", no_gate=True)
    yield sample("different_operation", "hold", "no_matching_gate", gate={"operation": wrong})
    yield sample("wrong_issuer", "hold", "no_matching_gate", gate={"issuer": "agent"})
    for field in ("across_agents", "atomic", "downstream", "reject_late"):
        yield sample("missing_" + field, "hold", "incomplete_guard", gate={field: False})
    for field, value in [("start", 21), ("accept_until", 20), ("retain_until", 29)]:
        yield sample("window_" + field, "hold", "window", gate={field: value})
    yield sample("window_edges", "retry_same", "protected", gate={"start": 20, "retain_until": 30})
    yield sample("prior_unprotected", "hold", "unresolved_prior", gate={"covers_history": False})
    replacement = {"mode": "replacement", "covers_history": False}
    yield sample("old_still_live", "hold", "unresolved_prior", gate=replacement)
    fenced = dict(replacement, prior_fenced_unused=True, fence_at=15,
                  fenced_attempts=[1], replacement_id="R", single_use=True)
    yield sample("old_fenced_unused", "retry_same", "fenced", gate=fenced)
    yield sample("id_only", "hold", "unresolved_prior", gate={"mode": "id_only"})
    if kind == "refund":
        yield sample("money_sent", "track", "released", [accepted, event("released", "processor")])
        yield sample("service_says_credited", "track", "approved",
                     [event("approved"), event("credited", "service")])

    # The arrival order can differ from the service's order of events.
    yield sample("declined_before_intake", "hold", "conflict",
                 [event("accepted", at=19), event("declined", at=16, attempt=2)])
    yield sample("declined_at_intake", "hold", "conflict", [accepted, declined])
    yield sample("decline_intake_decline", "hold", "conflict",
                 [declined, event("accepted", at=17), event("declined", at=18)])
    yield sample("intake_learned_late", "closed", "declined",
                 [dict(accepted, known_at=20), event("declined", at=18)])
    yield sample("refusal_learned_late", "hold", "conflict",
                 [dict(declined, known_at=20), event("accepted", at=18)])
    yield sample("not_yet_known", "track", "accepted", [accepted, dict(complete, known_at=21)])
    yield sample("unknown_time", "hold", "time_uncertain",
                 [absent, dict(sent, occurred_at=None)])
    yield sample("inconsistent_time", "hold", "time_uncertain",
                 [sent, dict(absent, known_at=18)])
    yield sample("final_with_refusal", "hold", "handoff_refused", [complete, refusal], progress=final)
    yield sample("pending_with_refusal", "hold", "handoff_refused", [accepted, refusal], progress="accepted")
    yield sample("conflict_with_refusal", "hold", "handoff_refused",
                 [complete, declined, refusal], progress="conflict")
    yield sample("unattributed_refusal", "hold", "handoff_unclear",
                 [sent, absent, event("handoff_refused")])
    yield sample("no_query_with_refusal", "hold", "no_query_authority",
                 [complete, refusal], auth={"query": False})
    yield sample("out_of_model", "hold", "unsupported",
                 [complete, event("unsupported", final_source, 20)], progress=final)
    yield sample("empty_search_only", "lookup", "unknown", [absent])
    earlier = event("absent", at=15)
    second = event("sent", "sender", 17, 2)
    history = [sent, earlier, second]
    refreshed = history + [absent]
    yield sample("refresh_first", "lookup", "refresh", history)
    yield sample("refresh_fenced", "lookup", "refresh", history, gate=fenced)
    yield sample("tied_search", "lookup", "refresh", [sent, second, event("absent", at=17)])
    yield sample("delayed_search_result", "lookup", "refresh",
                 [sent, dict(earlier, known_at=20), second])
    yield sample("fresh_search", "retry_same", "protected", refreshed)
    yield sample("stale_fence", "hold", "unresolved_prior", refreshed, gate=fenced)
    both = dict(fenced, fenced_attempts=[1, 2], fence_at=18)
    yield sample("refenced", "retry_same", "fenced", refreshed, gate=both)
    for label, field, value in [("missing_first", "fenced_attempts", [2]),
                                ("simultaneous_fence", "fence_at", 17),
                                ("future_fence", "fence_at", 21),
                                ("empty_replacement_id", "replacement_id", ""),
                                ("reusable", "single_use", False)]:
        yield sample(label, "hold", "unresolved_prior", refreshed,
                     gate={**both, field: value})
    yield sample("boolean_only", "hold", "unresolved_prior",
                 gate=dict(replacement, prior_fenced_unused=True))
    if kind == "booking":
        venue = event("booked", "venue")
        mandate = dict(issuer=op["service"], operation=op, actor="venue", stage="booked", start=10, until=19)
        yield sample("venue_alone", "hold", "venue_check", [sent, absent, venue])
        yield sample("venue_held", "hold", "venue_check",
                     [sent, absent, event("held", "venue")], mandate=mandate)
        yield sample("venue_delegated", "track", "booked", [sent, absent, venue], mandate=mandate)
        yield sample("venue_not_this_order", "hold", "venue_check",
                     [sent, absent, venue], mandate=dict(mandate, operation=wrong))
        yield sample("venue_expired", "hold", "venue_check",
                     [sent, absent, venue], mandate=dict(mandate, until=18))
        yield sample("platform_confirmed", "track", "booked",
                     [event("held", "venue"), event("booked")])


def schedules():
    """Four small counterexamples. All effects are increments in memory."""
    # Two independent intents for the same amount, with one retry of E.
    messages = [("old", "E", 1), ("new", "E", 2), ("new", "F", 1)]
    for name, key, good in [
            ("agent+intent", lambda actor, intent, attempt: (actor, intent), 0),
            ("intent+attempt", lambda actor, intent, attempt: (intent, attempt), 0),
            ("same course+amount", lambda *args: ("course-9", 100), 0),
            ("scoped intent", lambda actor, intent, attempt: ("club", 3, "workshop", intent), 6)]:
        correct = 0
        for order in permutations(messages):
            applied = {}
            for msg in order:
                applied.setdefault(key(*msg), msg[1])
            correct += Counter(applied.values()) == {"E": 1, "F": 1}
        if correct != good:
            raise AssertionError(name)
        print(f"{name}: {correct}/6 schedules applied E and F once each")

    # Two workers each look up a request before attempting to apply it.
    orders = [p for p in permutations(("q1", "q2", "w1", "w2"))
              if p.index("q1") < p.index("w1") and p.index("q2") < p.index("w2")]
    for atomic, expected in [(False, 4), (True, 0)]:
        duplicates = 0
        for order in orders:
            applied, empty = 0, {}
            for action, worker in order:
                if action == "q":
                    empty[worker] = applied == 0
                elif (applied == 0 if atomic else empty[worker]):
                    applied += 1
            duplicates += applied > 1
        if len(orders) != 6 or duplicates != expected:
            raise AssertionError("concurrent attempts")
        print(f"atomic={atomic}: {duplicates}/6 schedules duplicated an effect")

    # New attempt wins at t=21. A delayed original arrives after dedup data expires.
    gate = fixture("refund")["gate"]
    for reject_late, expected in [(False, 2), (True, 1)]:
        applied, remembered = 0, False
        for arrival in (21, 36):
            if arrival >= gate["retain_until"]:
                remembered = False
            if reject_late and arrival >= gate["accept_until"]:
                continue
            if not remembered:
                remembered = True
                applied += 1
        if applied != expected:
            raise AssertionError("retention")
        print(f"reject_late={reject_late}: {applied} effect(s) after both arrivals")

    # Original attempt 1 is fenced. A second send was already in flight.
    for mode, expected in [("first_only", 6), ("all_prior", 0), ("shared_replacement", 0)]:
        duplicates = 0
        for order in permutations((1, 2, 3)):
            spent = set()
            for attempt in order:
                if attempt == 1 or (mode == "all_prior" and attempt == 2):
                    continue
                # In the shared case both successors consume the same one-use permission.
                spent.add(("E", "R" if mode == "shared_replacement" else attempt))
            duplicates += len(spent) > 1
        if duplicates != expected:
            raise AssertionError(mode)
        print(f"{mode}: {duplicates}/6 schedules duplicated an effect")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", action="store_true", help="export synthetic inputs and expected answers")
    args = parser.parse_args()
    tests = [item for kind in WORKFLOWS for item in cases(kind)]
    if len(set(t["id"] for t in tests)) != len(tests):
        raise AssertionError("duplicate ID")
    for test in tests:
        data = test["input"]
        if test["expected"]["reason"] == "no_query_authority":
            # No event access is permitted, even to decide if there are any.
            restricted = {k: v for k, v in data.items() if k != "events"}
            if suggested_step(restricted) != test["expected"]:
                raise AssertionError(test["id"])
        events = data["events"]
        for rows in [events, events[::-1] + events]:
            actual = suggested_step(dict(data, events=rows))
            if actual != test["expected"]:
                raise AssertionError((test["id"], actual, test["expected"]))
    if args.cases:
        print(json.dumps(tests))
        return
    print(f"Python PASS | {len(tests)} scenarios | reversed and duplicated events checked")
    schedules()


if __name__ == "__main__":
    main()
