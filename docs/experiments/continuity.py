"""Offline cross-agent continuity study. Only generated, normalized fixtures.

Copyright (c) 2026 Ian Chou (ianTPE). AI Socket Original Research. Licensed under CC BY-NC-ND 4.0.
No account access, external services, payments or reservations.
Run with --cases to stream the shared test cases to continuity.mjs.
"""

import argparse
from collections import Counter
from copy import deepcopy
from itertools import permutations, product
import json


# Receipt sources and the partial history of one non-branching operation.
# Each source role is attributed externally for this specific operation.
WORKFLOWS = {
    "refund": [("accepted", "service"), ("approved", "service"),
               ("released", "processor"), ("credited", "bank")],
    "booking": [("accepted", "service"), ("booked", "service"), ("used", "venue")],
}


def same_scope(ref, op):
    return all(ref[k] == op[k] for k in ("principal", "epoch", "service", "intent"))


def matches(ref, op):
    return same_scope(ref, op) and ref == op


def attempt_key(item):
    """Local counters can coincide across agents. Bare counters identify no sender."""
    if not isinstance(item, dict):
        return None
    actor, number = item.get("actor"), item.get("attempt")
    if (isinstance(actor, str) and actor.strip() and type(number) is int
            and 0 < number < 2**53):
        return actor, number
    return None


def result(at, step, reason, progress="unknown", retry_id=None):
    return {"as_of": at, "progress": progress, "step": step, "reason": reason, "retry_id": retry_id}


def issued_replacements(gate, op):
    """Walk the service's issue history from its proposed token back to the first.

    Return every token issued for this operation, or None without a single chain.
    """
    token = gate.get("replacement_id")
    history = {}
    for item in gate.get("replacements") or []:
        ref = item["operation"]
        if not same_scope(ref, op):
            continue
        if ref != op:
            return None
        key = item["id"]
        # A token equal to the original request ID could not tell the two apart.
        if (not isinstance(key, str) or not key.strip() or key == op["intent"]
                or history.setdefault(key, item) != item):
            return None
    if not history:
        return None
    issued = set(history)
    while token is not None:
        item = history.pop(token, None)
        if item is None:
            return None
        token = item["replaces"]
        if token is not None and item.get("disabled_unused") is not True:
            return None
    return None if history else issued


def retry(case, sends, lookups):
    """Require a service observation after the latest known send, even for a protected retry."""
    now, op, gate = case["at"], case["operation"], case["gate"]
    if not sends:
        return result(now, "lookup", "unknown")
    if not lookups:
        return result(now, "lookup", "sent_only")
    last = max(t for t, _ in sends.values())
    if max(lookups) <= last:
        return result(now, "lookup", "refresh")
    if case["authority"]["submit"] is not True:
        return result(now, "hold", "no_submit_authority")
    if not gate or not matches(gate["operation"], op) or gate["issuer"] != op["service"]:
        return result(now, "hold", "no_matching_gate")
    if not (gate["start"] <= now < gate["accept_until"] <= gate["retain_until"]):
        return result(now, "hold", "window")
    if any(gate.get(k) is not True for k in
           ("across_agents", "atomic", "downstream", "reject_late", "intent_once")):
        return result(now, "hold", "incomplete_guard")
    if gate["mode"] == "same_intent" and gate["covers_history"] is True:
        return result(now, "retry_same", "protected", retry_id=op["intent"])
    if gate["mode"] == "replacement":
        # The service must also cover unobserved sends. An explicit list only checks known ones.
        covered = {attempt_key(item) for item in gate.get("fenced_attempts") or []}
        fence_at = gate.get("fence_at")
        key = gate.get("replacement_id")
        if (gate["prior_fenced_unused"] is True and fence_at is not None and last < fence_at <= now
                and None not in covered and sends.keys() <= covered
                and gate.get("single_use") is True):
            issued = issued_replacements(gate, op)
            carried = {reference for _, reference in sends.values()}
            # A send under an unlisted reference shows that the issue history is incomplete.
            if issued and carried <= issued | {op["intent"]}:
                if key in carried:
                    # Blocking that send may have disabled the token it carried.
                    return result(now, "hold", "replacement_sent")
                return result(now, "retry_same", "fenced", retry_id=key)
    return result(now, "hold", "unresolved_prior")


def follow_up(plan, op, now):
    """Only assess commitments to one supplied checkpoint. No timer or notification runs."""
    uncertain = {"coverage": "uncertain"}
    if not plan or not matches(plan["operation"], op) or plan["check_at"] > plan["deadline"]:
        return uncertain
    accepted, released, received = {}, {}, set()
    for row in plan["records"]:
        ref = row["operation"]
        if (not same_scope(ref, op) or row["plan_id"] != plan["id"] or row["known_at"] > now
                or ref != op or row["source"] != row["agent"]):
            continue
        when = row["occurred_at"]
        if when is None or when > row["known_at"]:
            return uncertain
        if row["state"] == "received":
            received.add((row["commitment"], row["agent"]))
            continue
        if row["state"] not in ("accepted", "released"):
            return uncertain
        table = accepted if row["state"] == "accepted" else released
        entry = (row["agent"], when)
        if table.setdefault(row["commitment"], entry) != entry:
            return uncertain
    for key, (agent, end) in released.items():
        if key not in accepted or accepted[key][0] != agent or accepted[key][1] >= end:
            return uncertain
    leads = {agent for key, (agent, _) in accepted.items() if key not in released}
    coverage = "unconfirmed" if not leads else "single" if len(leads) == 1 else "overlap"
    clock = ("deadline_reached" if now >= plan["deadline"] else
             "check_due" if now >= plan["check_at"] else "pending")
    answer = {"coverage": coverage, "lead": next(iter(leads)) if len(leads) == 1 else None,
              "check_at": plan["check_at"], "deadline": plan["deadline"], "clock": clock}
    if not leads:
        evidence = ["all_released"] if released else []
        if received - {(key, agent) for key, (agent, _) in accepted.items()}:
            evidence.append("receipt_only")
        answer["evidence"] = evidence or ["no_record"]
    return answer


def positive(value):
    return type(value) is int and 0 < value < 2**53


def payment_id(row):
    """Text with at least one character other than a space, tab or line break. Otherwise no ID."""
    value = row.get("payment")
    return value if isinstance(value, str) and value.strip(" \t\r\n") else None


def balance(due, op, rows):
    """Add up amounts by payment. Never guess which payment a receipt belongs to."""
    uncertain = {"status": "uncertain"}
    if not matches(due["operation"], op) or not positive(due["amount"]):
        return uncertain
    approvals, payments = {}, {}
    for role, row in rows:
        amount, when = row.get("amount"), row["occurred_at"]
        if not positive(amount) or row.get("unit") != due["unit"]:
            return uncertain
        if role == "approved":
            if approvals.setdefault(when, amount) != amount:
                return uncertain
            continue
        key = payment_id(row)
        if key is None:
            return uncertain
        receipts = payments.setdefault(key, {}).setdefault(role, {})
        # One payment ID covers one attempt. A second release needs an ID of its own.
        if receipts.setdefault(row["source"], (amount, when)) != (amount, when):
            return uncertain
    arrived = in_transit = 0
    listed = []
    for key, roles in sorted(payments.items()):
        amounts = {role: {a for a, _ in receipts.values()} for role, receipts in roles.items()}
        if any(len(values) > 1 for values in amounts.values()):
            return uncertain
        sent, got, back = (min(amounts.get(role, {None})) for role in ("released", "arrived", "returned"))
        if got is not None and sent is not None and got > sent:
            return uncertain
        first = {role: min(t for _, t in receipts.values()) for role, receipts in roles.items()}
        # Credited before its first release. This could be a second attempt under the same ID.
        if sent is not None and got is not None and first["released"] > first["arrived"]:
            return uncertain
        if back is not None:
            before = [t for role in ("released", "arrived") for _, t in roles.get(role, {}).values()]
            if before and first["returned"] <= max(before):
                return uncertain
            # Only a known release shows whether credited or uncredited money came back.
            if sent is None or back > sent or sent not in (got, back):
                return uncertain
            arrived += sent - back
        elif got is not None:
            arrived += got
        else:
            in_transit += sent
        listed.append({"payment": key, "released": sent, "arrived": got, "returned": back})
    total, goal = arrived + in_transit, due["amount"]
    approved = approvals[max(approvals)] if approvals else None
    if total > goal:
        status = "excess"
    elif total == goal:
        status = "in_transit" if in_transit else "settled"
    elif listed and approved is not None and arrived >= approved and not in_transit:
        status = "partial_approval"
    else:
        status = "short"
    return {"status": status, "unit": due["unit"], "due": goal, "approved": approved,
            "arrived": arrived, "in_transit": in_transit, "payments": listed}


def suggested_step(case):
    """Summarize authorized evidence separately from what the successor may do."""
    op, now, auth = case["operation"], case["at"], case["authority"]
    if not (auth["actor"] == case["agent"] and matches(auth["operation"], op)
            and auth["start"] <= now < auth["until"] and auth["query"] is True):
        return result(now, "hold", "no_query_authority", None)
    if case.get("binding") != "confirmed":
        return result(now, "hold", "unresolved_intent", None)
    decision = assess_events(case)
    if decision["progress"] is not None and auth.get("follow_up") is True:
        decision["follow_up"] = follow_up(case.get("plan"), op, now)
    return decision


def assess_events(case):
    op, now, due = case["operation"], case["at"], case.get("due")
    workflow = WORKFLOWS[op["kind"]]
    (penultimate, payer), (final, payee) = workflow[-2:]
    # With an amount due, the last two stages and any return are tracked by payment.
    roles = {} if due is None else {"approved": "approved", penultimate: "released",
                                    final: "arrived", "returned": "returned"}
    ledger = []
    times, sends, flags, claims = {}, {}, set(), set()
    sources = dict(workflow, absent="service", declined="service",
                   handoff_refused="service", sent="sender", not_found="service",
                   cancel_requested="service", cancelled="service")
    for row in case["events"]:
        ref = row["operation"]
        if not same_scope(ref, op) or row["known_at"] > now:
            continue
        if ref != op:
            return result(now, "hold", "intent_collision", None)
        state, source = row["state"], row["source"]
        if source not in sources.values():
            continue
        venue = source == "venue" and state in ("held", "booked")
        returned = due is not None and state == "returned"
        if not venue and not returned and state not in sources:
            flags.add("unsupported")
            continue
        if state == "handoff_refused" and row.get("actor") not in (None, case["agent"]):
            continue
        t = row["occurred_at"]
        if t is None or t > row["known_at"]:
            flags.add("time_uncertain")
            continue
        if state in ("cancel_requested", "cancelled"):
            # A sender can report a stop request without proving service acceptance.
            flags.add(state if source == "service" else "cancel_reported")
            continue
        if state == "declined" and source != "service":
            # A bank can return a payment that the processor already released.
            flags.add("refusal_reported")
            continue
        if source not in (payer, payee) if returned else not venue and source != sources[state]:
            flags.add("source_mismatch")
            claims.add((state, source, payment_id(row) if state in roles else None))
            continue
        if state == "handoff_refused":
            flags.add("handoff_refused" if row.get("actor") else "handoff_unclear")
            continue
        if venue:
            # External verification, scoped to this venue and this booking.
            mandate = case.get("venue_mandate")
            if not (state == "booked" and mandate and matches(mandate["operation"], op)
                    and mandate["issuer"] == op["service"] and mandate["actor"] == source
                    and mandate["stage"] == "booked" and mandate["start"] <= t < mandate["until"]):
                flags.add("venue_check")
                continue
        if state in roles:
            ledger.append((roles[state], row))
        if state == "sent":
            key = attempt_key(row)
            entry = (t, row.get("reference"))
            if key is None or sends.setdefault(key, entry) != entry:
                flags.add("unresolved_prior")
        if not returned:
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

    if due is None:
        inverted = any(max(times[earlier]) > min(times[later])
                       for i, earlier in enumerate(positives) for later in positives[i + 1:])
    else:
        # Several payments can overlap. Compare first occurrences, then each payment's own receipts.
        inverted = (any(min(times[earlier]) > min(times[later])
                        for i, earlier in enumerate(positives) for later in positives[i + 1:]
                        if (earlier, later) != (penultimate, final))
                    or any(a == "released" and b == "arrived" and payment_id(x) == payment_id(y)
                           and x["occurred_at"] > y["occurred_at"]
                           for a, x in ledger for b, y in ledger if payment_id(x)))
    amounts = None
    if due is not None:
        # A receipt we could not place in time or meaning might change any total.
        if flags & {"time_uncertain", "unsupported", "refusal_reported"}:
            amounts = {"status": "uncertain"}
        elif ledger:
            amounts = balance(due, op, ledger)
    decision = recommend(case, sends, times, flags, progress, final, amounts)
    if amounts:
        decision["balance"] = amounts
    if inverted:
        decision["sequence_warning"] = True
    # Report what a party said about someone else's step until its owner confirms it.
    confirmed = {(state, None) for state in times}
    for role, row in ledger:
        confirmed |= {(row["state"], None), (row["state"], payment_id(row))}
    unconfirmed = [dict({"state": state, "source": source}, **({} if payment is None else {"payment": payment}))
                   for state, source, payment in sorted(claims, key=lambda c: (c[0], c[1], c[2] or ""))
                   if (state, payment) not in confirmed]
    if unconfirmed:
        decision["unconfirmed"] = unconfirmed
    return decision


def recommend(case, sends, times, flags, progress, last_stage, amounts):
    # A restriction on action cannot erase authorized observations.
    now = case["at"]
    stops = [flag for flag in ("handoff_refused", "handoff_unclear", "time_uncertain",
                               "cancelled", "cancel_requested", "cancel_reported",
                               "refusal_reported", "unsupported")
             if flag in flags]
    if stops:
        answer = result(now, "hold", stops[0], progress)
        if len(stops) > 1:
            answer["stop_reasons"] = stops
        return answer
    if progress == "conflict":
        return result(now, "hold", "conflict", progress)
    if "venue_check" in flags and progress not in ("booked", "used"):
        return result(now, "hold", "venue_check", progress)
    if amounts and amounts["status"] == "uncertain":
        return result(now, "hold", "amount_uncertain", progress)
    if amounts and amounts["payments"]:
        status = amounts["status"]
        step = {"settled": "closed", "in_transit": "track", "short": "track"}.get(status, "hold")
        return result(now, step, status, progress)
    if progress != "unknown":
        closed = progress in ("declined", last_stage)
        return result(now, "closed" if closed else "track", progress, progress)
    for flag in ("source_mismatch", "unresolved_prior"):
        if flag in flags:
            return result(now, "hold", flag)
    return retry(case, sends, times.get("absent"))


def fixture(kind):
    op = {"principal": "club", "epoch": 3, "service": "workshop" if kind == "refund" else "hall",
          "intent": "E", "kind": kind, "target": "order-9" if kind == "refund" else "slot-9",
          "terms": "TWD-100" if kind == "refund" else "one-room"}
    return {
        "operation": op, "agent": "successor", "at": 20, "binding": "confirmed",
        "authority": {"actor": "successor", "operation": op, "start": 15, "until": 30,
                      "query": True, "submit": True},
        "gate": {"issuer": op["service"], "operation": op, "start": 10, "accept_until": 30,
                 "retain_until": 35, "mode": "same_intent", "covers_history": True,
                 "prior_fenced_unused": False, "across_agents": True, "atomic": True,
                 "downstream": True, "reject_late": True, "intent_once": True},
    }


def cases(kind):
    base = fixture(kind)
    op = base["operation"]

    def event(state, source="service", at=18, attempt=1, **changes):
        row = dict(state=state, source=source, occurred_at=at, known_at=at,
                   attempt=attempt, operation={**op, **changes})
        if state == "sent":
            row.update(actor="predecessor", reference="E")
        return row

    sent = event("sent", "sender", 12)
    absent = event("absent", at=19)
    accepted = event("accepted", at=16)
    declined = event("declined", at=16)
    mid, mid_source = WORKFLOWS[kind][1]
    final, final_source = WORKFLOWS[kind][-1]
    complete = event(final, final_source, 19)
    wrong = {**op, "target": "other"}

    def sample(label, step, evidence, events=(sent, absent), auth=None, gate=None,
               no_gate=False, progress="unknown", mandate=None, unconfirmed=()):
        data = dict(base, events=list(events), authority={**base["authority"], **(auth or {})},
                    gate=None if no_gate else {**base["gate"], **(gate or {})})
        if mandate:
            data["venue_mandate"] = mandate
        if step in ("track", "closed") or evidence == "conflict":
            progress = evidence
        if evidence in ("no_query_authority", "intent_collision"):
            progress = None
        key = {"protected": "E", "fenced": "R"}.get(evidence)
        expected = {"as_of": 20, "progress": progress, "step": step,
                    "reason": evidence, "retry_id": key}
        if unconfirmed:
            expected["unconfirmed"] = [dict(state=s, source=p) for s, p in unconfirmed]
        return {"id": kind + "/" + label, "input": data, "expected": expected}

    def issue(token, replaces=None, disabled=None, ref=op):
        row = {"id": token, "replaces": replaces, "operation": ref}
        if disabled is not None:
            row["disabled_unused"] = disabled
        return row

    yield sample("no_records", "lookup", "unknown", [])
    yield sample("sender_only", "lookup", "sent_only", [sent])
    yield sample("other_attempt_accepted", "track", "accepted",
                 [sent, event("sent", "sender", 17, 2), accepted, absent])
    yield sample("progress", "track", mid, [event(mid, mid_source)])
    yield sample("last_receipt", "closed", final, [complete, absent])
    yield sample("wrong_last_issuer", "track", mid, [event(mid, mid_source), event(final)],
                 unconfirmed=[(final, "service")])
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
    first_id = {"actor": "predecessor", "attempt": 1}
    second_id = {"actor": "predecessor", "attempt": 2}
    fenced = dict(replacement, prior_fenced_unused=True, fence_at=15,
                  fenced_attempts=[first_id], replacement_id="R", single_use=True,
                  replacements=[issue("R")])
    yield sample("old_fenced_unused", "retry_same", "fenced", gate=fenced)
    yield sample("id_only", "hold", "unresolved_prior", gate={"mode": "id_only"})
    if kind == "refund":
        yield sample("money_sent", "track", "released", [accepted, event("released", "processor")])
        yield sample("service_says_credited", "track", "approved",
                     [event("approved"), event("credited", "service")],
                     unconfirmed=[("credited", "service")])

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
    both = dict(fenced, fenced_attempts=[first_id, second_id], fence_at=18)
    yield sample("refenced", "retry_same", "fenced", refreshed, gate=both)
    for label, field, value in [("missing_first", "fenced_attempts", [second_id]),
                                ("simultaneous_fence", "fence_at", 17),
                                ("future_fence", "fence_at", 21),
                                ("empty_replacement_id", "replacement_id", ""),
                                ("reusable", "single_use", False)]:
        yield sample(label, "hold", "unresolved_prior", refreshed,
                     gate={**both, field: value})
    yield sample("boolean_only", "hold", "unresolved_prior",
                 gate=dict(replacement, prior_fenced_unused=True))

    # Each agent starts at 1. One fence entry cannot stand in for both sends.
    peer_id = {"actor": "peer", "attempt": 1}
    peer = dict(sent, **peer_id, occurred_at=14, known_at=14)
    parallel = [sent, peer, absent]
    covered = dict(fenced, fenced_attempts=[first_id, peer_id])
    yield sample("same_number_partial", "hold", "unresolved_prior", parallel, gate=fenced)
    yield sample("same_number_covered", "retry_same", "fenced", parallel, gate=covered)
    yield sample("same_number_untagged", "hold", "unresolved_prior", parallel,
                 gate=dict(fenced, fenced_attempts=[1]))
    yield sample("same_time_two_actors", "hold", "unresolved_prior",
                 [sent, dict(sent, **peer_id), absent], gate=fenced)
    yield sample("same_actor_reuses_number", "hold", "unresolved_prior",
                 [sent, dict(peer, actor="predecessor"), absent], gate=fenced)
    yield sample("redelivered_send", "retry_same", "fenced",
                 [sent, dict(sent, known_at=18), absent], gate=fenced)
    yield sample("missing_sender", "hold", "unresolved_prior",
                 [dict(sent, actor=None), absent], gate=fenced)
    yield sample("number_is_boolean", "hold", "unresolved_prior",
                 [dict(sent, attempt=True), absent], gate=fenced)
    yield sample("missing_issues", "hold", "unresolved_prior", gate=dict(fenced, replacements=None))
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

    # An absent lookup cannot override a stop signal or a status outside the model.
    for state in ("cancel_requested", "cancelled", "partial_refund" if kind == "refund" else "reopened",
                  "new_service_status"):
        reason = state if state in ("cancel_requested", "cancelled") else "unsupported"
        yield sample(state, "hold", reason, [sent, absent, event(state, at=20)])
    confirmed = sample("cancel_confirmed", "hold", "cancelled",
                       [accepted, event("cancel_requested"), event("cancelled", at=20)], progress="accepted")
    confirmed["expected"]["stop_reasons"] = ["cancelled", "cancel_requested"]
    yield confirmed
    reported = event("cancel_requested", "sender", 17)
    yield sample("sender_cancel", "hold", "cancel_reported", [sent, reported, absent])
    yield sample("sender_cancel_fenced", "hold", "cancel_reported", [sent, reported, absent], gate=fenced)
    yield sample("third_party_cancel", "hold", "cancel_reported",
                 [sent, event("cancelled", final_source, 17), absent])
    yield sample("sender_cancel_after_progress", "hold", "cancel_reported",
                 [complete, reported], progress=final)
    yield sample("other_sender_cancel", "retry_same", "protected",
                 [sent, event("cancel_requested", "sender", 17, intent="F"), absent])
    yield sample("late_sender_cancel", "retry_same", "protected",
                 [sent, dict(reported, known_at=21), absent])
    yield sample("unconfirmed_completion", "hold", "source_mismatch",
                 [sent, event(final, "service"), absent], unconfirmed=[(final, "service")])
    stopped = sample("refused_and_cancelled", "hold", "handoff_refused",
                     [sent, absent, refusal, event("cancelled", at=20)])
    stopped["expected"]["stop_reasons"] = ["handoff_refused", "cancelled"]
    yield stopped
    yield sample("other_cancelled", "retry_same", "protected",
                 [sent, absent, event("cancelled", intent="F")])
    yield sample("late_cancel", "retry_same", "protected",
                 [sent, absent, dict(event("cancelled"), known_at=21)])
    # A later party can turn the effect away after an earlier stage succeeded.
    penultimate, party = WORKFLOWS[kind][-2]
    moved = event(penultimate, party, 17)
    turned_away = event("declined", final_source, 18)
    yield sample("last_party_refuses", "hold", "refusal_reported",
                 [accepted, moved, turned_away], progress=penultimate)
    yield sample("refused_after_last_receipt", "hold", "refusal_reported",
                 [moved, complete, dict(turned_away, occurred_at=20, known_at=20)], progress=final)
    yield sample("refused_before_last_receipt", "hold", "refusal_reported",
                 [moved, turned_away, complete], progress=final)
    yield sample("sender_reports_refusal", "hold", "refusal_reported",
                 [sent, event("declined", "sender", 17), absent])
    yield sample("refusal_for_other_order", "track", penultimate,
                 [moved, event("declined", final_source, 18, intent="F")])
    yield sample("refusal_known_later", "track", penultimate, [moved, dict(turned_away, known_at=21)])
    yield sample("refusal_from_stranger", "track", penultimate,
                 [moved, event("declined", "venue" if kind == "refund" else "bank", 18)])
    both_stops = sample("refused_and_cancel_requested", "hold", "cancel_requested",
                        [moved, turned_away, event("cancel_requested", at=19)], progress=penultimate)
    both_stops["expected"]["stop_reasons"] = ["cancel_requested", "refusal_reported"]
    yield both_stops

    # Repeating another party's result is a claim, even when the rest of the record is sound.
    yield sample("claim_beside_progress", "track", mid,
                 [event(mid, mid_source, 17), event(final, "service"), event("accepted", "sender", 13)],
                 unconfirmed=[("accepted", "sender"), (final, "service")])
    yield sample("claim_later_confirmed", "closed", final, [event(final, "service"), complete])
    yield sample("claim_beside_stop", "hold", "cancel_requested",
                 [event(final, "service"), event("cancel_requested", at=19)],
                 unconfirmed=[(final, "service")])
    yield sample("claim_not_counted", "track", mid,
                 [event(mid, mid_source, 17), event(final, "service", intent="F"),
                  dict(event(final, "service"), known_at=21)])
    yield sample("unknown_after_last", "hold", "unsupported",
                 [complete, event("reversal", final_source, 20)], progress=final)
    yield sample("out_of_order_delivery", "closed", final,
                 [complete, dict(event(penultimate, party, 16), known_at=20)])
    yield sample("tied_stages", "closed", final, [complete, event(penultimate, party, 19)])
    for label, events in [
            ("inverted", [complete, event(penultimate, party, 20)]),
            ("earlier_anomaly", [complete, event(penultimate, party, 16), event("accepted", at=17)])]:
        test = sample(label, "closed", final, events)
        test["expected"]["sequence_warning"] = True
        yield test

    # One intent can have several wire IDs. Each independent instruction has its own intent.
    for label, binding in [("unknown_link", "unresolved"), ("no_link", None)]:
        test = sample(label, "hold", "unresolved_intent", progress=None)
        if binding is None:
            del test["input"]["binding"]
        else:
            test["input"]["binding"] = binding
        yield test
    other = dict(op, intent="F")
    second_order = sample("independent_second_order", "retry_same", "protected",
                          [accepted, dict(sent, operation=other), dict(absent, operation=other)],
                          auth={"operation": other}, gate={"operation": other})
    second_order["input"]["operation"] = other
    second_order["expected"]["retry_id"] = "F"
    yield second_order
    yield sample("per_number_only", "hold", "incomplete_guard", gate={"intent_once": False})
    yield sample("per_replacement_only", "hold", "incomplete_guard", gate=dict(fenced, intent_once=False))
    old, new = issue("R0"), issue("R", "R0", True)
    yield sample("reissued", "retry_same", "fenced", gate=dict(fenced, replacements=[old, new]))
    for label, tokens in [
            ("two_live", [old, issue("R")]),
            ("fork", [old, new, dict(new, id="other")]),
            ("missing_parent", [new]),
            ("not_disabled", [old, dict(new, disabled_unused=False)]),
            ("stale_replacement", [old, new, dict(new, id="R2", replaces="R")]),
            ("cycle", [new, dict(new, id="R0", replaces="R")]),
            ("contradictory_issue", [old, new, dict(new, replaces=None)]),
            ("no_history", []),
            ("reserved_token", [issue("E"), issue("R", "E", True)]),
            ("token_for_other_order", [issue("R", ref=other)]),
            ("token_for_other_terms", [issue("R", ref=dict(op, terms="other"))])]:
        yield sample(label, "hold", "unresolved_prior", gate=dict(fenced, replacements=tokens))
    yield sample("other_order_listed", "retry_same", "fenced",
                 gate=dict(fenced, replacements=[issue("R"), issue("R3", ref=other)]))

    # The second send already carried a replacement. Blocking it may have disabled that token.
    def carrying(reference):
        return [sent, dict(second, reference=reference), absent]

    renewed = dict(both, replacements=[old, new])
    yield sample("token_already_sent", "hold", "replacement_sent", carrying("R"), gate=both)
    yield sample("sent_token_renewed", "retry_same", "fenced", carrying("R0"), gate=renewed)
    yield sample("renewed_token_sent", "hold", "replacement_sent", carrying("R"), gate=renewed)
    yield sample("sent_token_unlisted", "hold", "unresolved_prior", carrying("R9"), gate=renewed)
    yield sample("sent_token_missing", "hold", "unresolved_prior", carrying(None), gate=both)
    yield sample("sent_token_not_blocked", "hold", "unresolved_prior", carrying("R0"),
                 gate=dict(renewed, fenced_attempts=[first_id]))
    yield sample("sent_token_shared_guard", "retry_same", "protected", carrying("R"))
    yield sample("one_send_two_references", "hold", "unresolved_prior",
                 [sent, dict(sent, reference="R0"), absent], gate=renewed)
    yield sample("token_send_learned_later", "retry_same", "fenced",
                 [sent, dict(second, reference="R", known_at=21), absent], gate=both)

    # Amounts. TWD 100, or two rooms. Part and rest add up to the whole.
    whole, part, unit = (100, 60, "TWD") if kind == "refund" else (2, 1, "room")
    rest = whole - part
    due = {"operation": op, "amount": whole, "unit": unit}

    def money(state, payment, amount, at, source=None, **changes):
        source = source or {penultimate: party, "approved": "service"}.get(state, final_source)
        return dict(event(state, source, at), payment=payment, amount=amount, unit=unit, **changes)

    def out(payment, amount, at, **changes):
        return money(penultimate, payment, amount, at, **changes)

    def got(payment, amount, at, **changes):
        return money(final, payment, amount, at, **changes)

    def back(payment, amount, at, **changes):
        return money("returned", payment, amount, at, **changes)

    def amounts(label, events, status, arrived=0, in_transit=0, payments=(), approved=None,
                progress=final, reason=None, step=None, terms=due, unconfirmed=(), listed=True):
        step = step or {"settled": "closed", "in_transit": "track", "short": "track"}.get(status, "hold")
        reason = reason or ("amount_uncertain" if status == "uncertain" else status)
        test = sample("amount_" + label, step, reason, events, unconfirmed=unconfirmed)
        test["input"]["due"] = terms
        test["expected"]["progress"] = progress
        if status == "uncertain":
            test["expected"]["balance"] = {"status": status}
        elif listed:
            test["expected"]["balance"] = {
                "status": status, "unit": unit, "due": whole, "approved": approved, "arrived": arrived,
                "in_transit": in_transit,
                "payments": [dict(zip(("payment", "released", "arrived", "returned"), p)) for p in payments]}
        return test

    yield amounts("whole", [out("P1", whole, 16), got("P1", whole, 18)], "settled", whole,
                  payments=[("P1", whole, whole, None)])
    yield amounts("part_only", [out("P1", part, 16), got("P1", part, 18)], "short", part,
                  payments=[("P1", part, part, None)])
    yield amounts("two_parts", [out("P1", part, 14), got("P1", part, 15), out("P2", rest, 16), got("P2", rest, 18)],
                  "settled", whole, payments=[("P1", part, part, None), ("P2", rest, rest, None)])
    yield amounts("rest_in_transit", [out("P1", part, 14), got("P1", part, 15), out("P2", rest, 18)],
                  "in_transit", part, rest, [("P1", part, part, None), ("P2", rest, None, None)])
    returned = [out("P1", whole, 14), back("P1", whole, 15)]
    gone = ("P1", whole, None, whole)
    yield amounts("returned", returned, "short", payments=[gone], progress=penultimate)
    yield amounts("repaid", returned + [out("P2", whole, 16), got("P2", whole, 18)], "settled", whole,
                  payments=[gone, ("P2", whole, whole, None)])
    yield amounts("repayment_in_transit", returned + [out("P2", whole, 16)], "in_transit", 0, whole,
                  [gone, ("P2", whole, None, None)], progress=penultimate)
    yield amounts("repaid_in_parts", returned + [out("P2", part, 16), got("P2", part, 17),
                                                 out("P3", rest, 17), got("P3", rest, 18)], "settled", whole,
                  payments=[gone, ("P2", part, part, None), ("P3", rest, rest, None)])
    yield amounts("second_without_return", [out("P1", whole, 14), out("P2", whole, 16)], "excess", 0, 2 * whole,
                  [("P1", whole, None, None), ("P2", whole, None, None)], progress=penultimate)
    yield amounts("return_known_later", [returned[0], dict(returned[1], known_at=21), out("P2", whole, 16)],
                  "excess", 0, 2 * whole, [("P1", whole, None, None), ("P2", whole, None, None)],
                  progress=penultimate)
    yield amounts("both_arrived", [got("P1", whole, 16), got("P2", whole, 18)], "excess", 2 * whole,
                  payments=[("P1", None, whole, None), ("P2", None, whole, None)])
    yield amounts("taken_back", [out("P1", whole, 14), got("P1", whole, 16), back("P1", whole, 18)], "short",
                  payments=[("P1", whole, whole, whole)])
    yield amounts("partly_taken_back", [out("P1", whole, 14), got("P1", whole, 16), back("P1", rest, 18)],
                  "short", part, payments=[("P1", whole, whole, rest)])
    yield amounts("less_arrived", [out("P1", whole, 14), got("P1", part, 16)], "short", part,
                  payments=[("P1", whole, part, None)])
    yield amounts("arrival_alone", [got("P1", whole, 18)], "settled", whole, payments=[("P1", None, whole, None)])
    yield amounts("all_returned_after_part", [out("P1", whole, 14), got("P1", part, 16), back("P1", whole, 18)],
                  "short", payments=[("P1", whole, part, whole)])
    yield amounts("payer_confirms_return", [out("P1", whole, 14), back("P1", whole, 17, source=party)], "short",
                  payments=[gone], progress=penultimate)
    yield amounts("both_confirm_return", returned + [back("P1", whole, 17, source=party)], "short",
                  payments=[gone], progress=penultimate)
    for label, events, stage in [
            ("more_arrived", [out("P1", part, 14), got("P1", whole, 16)], final),
            ("no_payment_id", [out("P1", whole, 14), got(None, whole, 16)], final),
            ("other_unit", [dict(got("P1", whole, 16), unit="other")], final),
            ("no_amount", [got("P1", None, 16)], final),
            ("zero_amount", [got("P1", 0, 16)], final),
            ("boolean_amount", [got("P1", True, 16)], final),
            ("id_reused", returned + [out("P1", whole, 16), got("P1", whole, 18)], final),
            ("released_twice", [out("P1", whole, 14), out("P1", whole, 16)], penultimate),
            ("return_alone", [sent, back("P1", whole, 17), absent], "unknown"),
            ("part_return_beside_full", [got("P1", whole, 14), back("P2", rest, 16)], final),
            ("repaid_after_unseen_release", [back("P1", whole, 15), out("P2", whole, 16), got("P2", whole, 18)], final),
            ("part_kept_or_returned", [out("P1", whole, 14), got("P1", part, 16), back("P1", rest, 17)], final),
            ("part_returned_then_rest_sent", [out("P1", whole, 14), got("P1", part, 15), back("P1", rest, 16),
                                              out("P2", rest, 17), got("P2", rest, 18)], final),
            ("taken_back_release_unseen", [got("P1", whole, 16), back("P1", whole, 18)], final),
            ("returned_over_release", [out("P1", part, 14), back("P1", whole, 16)], penultimate),
            ("returned_over_credit", [out("P1", part, 14), got("P1", part, 15), back("P1", whole, 16)], final),
            ("number_as_id", [got(7, whole, 16)], final),
            ("blank_id", [got(" ", whole, 16)], final),
            ("two_versions", [got("P1", whole, 16), got("P1", part, 16)], final),
            ("returned_first", [back("P1", whole, 15), got("P1", whole, 16)], final),
            ("returned_same_time", [out("P1", whole, 15), back("P1", whole, 15)], penultimate),
            ("part_returned_unseen", [out("P1", whole, 14), back("P1", rest, 16)], penultimate),
            ("returned_more", [got("P1", part, 14), back("P1", whole, 16)], final),
            ("return_disputed", returned + [back("P1", part, 17, source=party)], penultimate)]:
        yield amounts(label, events, "uncertain", progress=stage)
    for label, terms in [("due_for_other_terms", dict(due, operation=dict(op, terms="other"))),
                         ("due_for_other_order", dict(due, operation=other)),
                         ("due_zero", dict(due, amount=0))]:
        yield amounts(label, [got("P1", whole, 18)], "uncertain", terms=terms)
    yield amounts("refusal_not_linked", [out("P1", whole, 16), turned_away], "uncertain",
                  reason="refusal_reported", progress=penultimate)
    yield amounts("unknown_status", [got("P1", whole, 16), event("reversal", final_source, 18)], "uncertain",
                  reason="unsupported")
    yield amounts("unknown_time", [got("P1", whole, 16), dict(back("P1", whole, 18), occurred_at=None)],
                  "uncertain", reason="time_uncertain")
    yield amounts("with_cancel", [out("P1", part, 14), got("P1", part, 15), event("cancel_requested")], "short",
                  part, payments=[("P1", part, part, None)], step="hold", reason="cancel_requested")
    yield amounts("with_decline", [got("P1", part, 15), event("declined")], "short", part,
                  payments=[("P1", None, part, None)], step="hold", reason="conflict", progress="conflict")
    claimed = amounts("claim_for_second", [out("P1", part, 14), got("P1", part, 15), out("P2", rest, 16),
                                           got("P2", rest, 18, source="service")],
                      "in_transit", part, rest, [("P1", part, part, None), ("P2", rest, None, None)])
    claimed["expected"]["unconfirmed"] = [{"state": final, "source": "service", "payment": "P2"}]
    yield claimed
    told = amounts("return_reported_by_sender", [out("P1", whole, 14), back("P1", whole, 16, source="sender")],
                   "in_transit", 0, whole, [("P1", whole, None, None)], progress=penultimate)
    told["expected"]["unconfirmed"] = [{"state": "returned", "source": "sender", "payment": "P1"}]
    yield told
    yield amounts("unnumbered_claim_confirmed", returned + [back(None, whole, 16, source="sender")], "short",
                  payments=[gone], progress=penultimate)
    # Unusable IDs count as missing. U+FF5E sorts before U+1F600, although UTF-16 puts it later.
    wide, astral = "\uff5e", "\U0001f600"
    vague = amounts("claims_without_usable_id", [got("", whole, 15, source="service"),
                                                 got(7, whole, 16, source="service"),
                                                 got(None, whole, 17, source="service")],
                    "none", step="hold", reason="source_mismatch", progress="unknown", listed=False)
    vague["expected"]["unconfirmed"] = [{"state": final, "source": "service"}]
    yield vague
    ordered = amounts("claims_in_code_point_order", [got(astral, part, 15, source="service"),
                                                     got(wide, rest, 16, source="service")],
                      "none", step="hold", reason="source_mismatch", progress="unknown", listed=False)
    ordered["expected"]["unconfirmed"] = [{"state": final, "source": "service", "payment": p} for p in (wide, astral)]
    yield ordered
    yield amounts("payments_in_code_point_order", [got(astral, part, 15), got(wide, rest, 16)], "settled", whole,
                  payments=[(wide, None, rest, None), (astral, None, part, None)])
    yield amounts("unpaired_surrogates_in_order", [got("\ud801", part, 15), got("\ud800", rest, 16)], "settled", whole,
                  payments=[("\ud800", None, rest, None), ("\ud801", None, part, None)])
    yield amounts("claim_confirmed", [got("P1", whole, 16, source="service"), got("P1", whole, 18)], "settled",
                  whole, payments=[("P1", None, whole, None)])
    yield amounts("other_order", [got("P1", part, 16), dict(got("P2", rest, 17), operation=other)], "short", part,
                  payments=[("P1", None, part, None)])
    yield amounts("overlapping", [got("P1", part, 14), out("P2", rest, 16), got("P2", rest, 18)], "settled", whole,
                  payments=[("P1", None, part, None), ("P2", rest, rest, None)])
    reverse = amounts("arrival_before_release", [out("P1", whole, 18), got("P1", whole, 16)], "uncertain")
    reverse["expected"]["sequence_warning"] = True
    yield reverse
    yield amounts("no_payment_yet", [accepted], "accepted", step="track", progress="accepted", listed=False)
    resend = amounts("retry_unchanged", [sent, absent], "protected", step="retry_same", progress="unknown", listed=False)
    yield resend
    yield sample("returned_without_due", "hold", "unsupported",
                 [complete, dict(back("P1", whole, 20))], progress=final)
    if kind == "refund":
        def approve(amount, at):
            return money("approved", None, amount, at)

        paid = [out("P1", part, 16), got("P1", part, 18)]
        one = [("P1", part, part, None)]
        yield amounts("approved_in_part", [approve(part, 14)] + paid, "partial_approval", part, payments=one,
                      approved=part)
        yield amounts("approved_in_full", [approve(whole, 14)] + paid, "short", part, payments=one, approved=whole)
        yield amounts("approval_raised", [approve(part, 14)] + paid + [approve(whole, 19)], "short", part,
                      payments=one, approved=whole)
        yield amounts("approval_lowered", [approve(whole, 14)] + paid + [approve(part, 19)], "partial_approval",
                      part, payments=one, approved=part)
        yield amounts("paid_over_approval", [approve(part, 14), out("P1", 80, 16), got("P1", 80, 18)],
                      "partial_approval", 80, payments=[("P1", 80, 80, None)], approved=part)
        yield amounts("paid_whole_over_approval", [approve(part, 14), out("P1", whole, 16), got("P1", whole, 18)],
                      "settled", whole, payments=[("P1", whole, whole, None)], approved=part)
        yield amounts("part_approved_in_transit", [approve(part, 14), out("P1", part, 16)], "short", 0, part,
                      [("P1", part, None, None)], part, progress="released")
        yield amounts("approvals_disagree", [approve(part, 14), approve(whole, 14)] + paid, "uncertain")
        yield amounts("approval_only", [approve(part, 14)], "short", approved=part, progress="approved",
                      step="track", reason="approved")
        late = amounts("released_before_approval", paid + [approve(part, 17)], "partial_approval", part,
                       payments=one, approved=part)
        late["expected"]["sequence_warning"] = True
        yield late
    else:
        seat = dict(issuer=op["service"], operation=op, actor="venue", stage="booked", start=10, until=19)
        twice = amounts("two_confirmations", [out("P1", whole, 14), out("P1", whole, 16, source="venue")],
                        "in_transit", 0, whole, [("P1", whole, None, None)], progress="booked")
        twice["input"]["venue_mandate"] = seat
        yield twice

    # No amount of file delivery or query authority implies acceptance of a checkpoint.
    def commitment(agent, state, at):
        return {"commitment": "lead-" + agent, "operation": op, "plan_id": "P",
                "agent": agent, "source": agent, "state": state, "occurred_at": at, "known_at": at}

    a = commitment("A", "accepted", 10)
    end_a = commitment("A", "released", 12)
    b = commitment("B", "accepted", 12)
    end_b = commitment("B", "released", 17)
    delivered = commitment("C", "received", 17)
    c = commitment("C", "accepted", 18)
    handoff = [a, end_a, b, end_b, delivered]

    def checkpoint(label, records, coverage, lead=None, check=21, deadline=24, clock="pending",
                   events=(accepted,), decision=("track", "accepted"), evidence=("no_record",)):
        test = sample("plan_" + label, *decision, events, auth={"follow_up": True})
        test["input"]["plan"] = {"id": "P", "operation": op, "records": records,
                                 "check_at": check, "deadline": deadline}
        answer = {"coverage": coverage}
        if coverage != "uncertain":
            answer.update(lead=lead, check_at=check, deadline=deadline, clock=clock)
        if coverage == "unconfirmed":
            answer["evidence"] = list(evidence)
        test["expected"]["follow_up"] = answer
        return test

    yield checkpoint("empty", [], "unconfirmed")
    gap = ("all_released", "receipt_only")
    yield checkpoint("received_only", handoff, "unconfirmed", evidence=gap)
    yield checkpoint("file_only", [delivered], "unconfirmed", evidence=("receipt_only",))
    yield checkpoint("all_released", [a, end_a, b, end_b], "unconfirmed", evidence=("all_released",))
    yield checkpoint("receipt_then_released", [delivered, c, commitment("C", "released", 19)],
                     "unconfirmed", evidence=("all_released",))
    yield checkpoint("future_receipt", [dict(delivered, known_at=21)], "unconfirmed")
    yield checkpoint("bad_receipt_time", [dict(delivered, known_at=16)], "uncertain")
    yield checkpoint("abc", handoff + [c], "single", "C")
    yield checkpoint("overlap", [a, end_a, b, delivered, c], "overlap")
    yield checkpoint("late_release", [b, dict(end_b, known_at=21), c], "overlap")
    yield checkpoint("late_acceptance", handoff + [dict(c, known_at=21)], "unconfirmed", evidence=gap)
    yield checkpoint("wrong_source", [dict(c, source="B")], "unconfirmed")
    yield checkpoint("wrong_plan", [dict(c, plan_id="other")], "unconfirmed")
    yield checkpoint("wrong_order", [dict(c, operation=other)], "unconfirmed")
    yield checkpoint("wrong_terms", [dict(c, operation=dict(op, terms="other"))], "unconfirmed")
    yield checkpoint("orphan_release", [end_b], "uncertain")
    yield checkpoint("bad_release_time", [b, dict(end_b, occurred_at=12)], "uncertain")
    yield checkpoint("conflicting_actor", [c, dict(b, commitment=c["commitment"])], "uncertain")
    yield checkpoint("unknown_time", [dict(c, occurred_at=None)], "uncertain")
    yield checkpoint("invalid_clock", [c], "uncertain", check=25)
    yield checkpoint("due", [c], "single", "C", check=20, clock="check_due")
    yield checkpoint("deadline", handoff, "unconfirmed", check=18, deadline=20,
                     clock="deadline_reached", evidence=gap)
    yield checkpoint("after_deadline", [c], "single", "C", check=18, deadline=19, clock="deadline_reached")
    yield checkpoint("no_events", [c], "single", "C", events=[], decision=("lookup", "unknown"))
    yield checkpoint("tracking_after_close", [c], "single", "C", events=[complete], decision=("closed", final))
    for field, step, reason in [("query", "hold", "no_query_authority"),
                                ("follow_up", "track", "accepted")]:
        test = sample("plan_no_" + field, step, reason, [accepted], auth={"follow_up": field != "follow_up",
                                                                        "query": field != "query"})
        test["input"]["plan"] = {"id": "P", "operation": op, "records": [c], "check_at": 21, "deadline": 24}
        yield test


def schedules():
    """Small counterexamples. All effects are increments in memory."""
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

    # A replacement races an earlier token. A separate instruction F must still go through.
    for scope, expected in [("token", 6), ("intent", 0)]:
        duplicates = 0
        for order in permutations([("E", "R1"), ("E", "R2"), ("F", "R3")]):
            applied = {}
            for intent, token in order:
                applied.setdefault(token if scope == "token" else intent, intent)
            if list(applied.values()).count("F") != 1:
                raise AssertionError("independent instruction")
            duplicates += list(applied.values()).count("E") > 1
        if duplicates != expected:
            raise AssertionError("replacement scope")
        print(f"once per {scope}: {duplicates}/6 schedules duplicated E")

    # Token R was sent once and that send was blocked. How the service blocked it matters.
    for token, expected in [("R", {"disable token": 0, "drop delivery": 1}),
                            ("R2", {"disable token": 1, "drop delivery": 1})]:
        effects = {}
        for method in expected:
            live = {"R2"} if method == "disable token" else {"R", "R2"}
            effects[method] = int(token in live)
        if effects != expected:
            raise AssertionError("token already sent")
        print(f"resend under {token}: {effects['disable token']} effect(s) if blocking disabled R, "
              f"{effects['drop delivery']} if only that delivery was dropped")

    # TWD 100 is due. List every history of one or two payments and compare simple rules.
    fates = ("in_transit", "arrived", "returned")
    first = list(product((60, 100), fates))
    histories = [[p] for p in first] + [[p, q] for p in first for q in product((40, 60, 100), fates)]
    op = fixture("refund")["operation"]
    wrong = Counter()
    for history in histories:
        kept = sum(amount for amount, fate in history if fate == "arrived")
        pending = sum(amount for amount, fate in history if fate == "in_transit")
        finished = kept == 100 and pending == 0
        came_back = any(fate == "returned" for _, fate in history)
        wrong["any credit means finished"] += (kept > 0) != finished
        wrong["released 100 means finished"] += (sum(a for a, _ in history) >= 100) != finished
        # Asking for the full amount again whenever a payment comes back.
        wrong["request 100 again after a return"] += came_back and kept + pending > 0
        rows = []
        for n, (amount, fate) in enumerate(history):
            row = {"payment": f"P{n}", "amount": amount, "unit": "TWD", "source": "processor", "occurred_at": 1}
            rows.append(("released", row))
            if fate != "in_transit":
                rows.append((fate, dict(row, source="bank", occurred_at=2)))
        answer = balance({"operation": op, "amount": 100, "unit": "TWD"}, op, rows)
        wrong["totals by payment"] += ((answer["status"] == "settled") != finished
                                       or (answer["arrived"], answer["in_transit"]) != (kept, pending))
    expected = {"any credit means finished": 25, "released 100 means finished": 50,
                "request 100 again after a return": 24, "totals by payment": 0}
    if len(histories) != 60 or dict(wrong) != expected:
        raise AssertionError((len(histories), dict(wrong)))
    for rule, count in wrong.items():
        print(f"{rule}: wrong in {count}/60 payment histories")

    # One payment. Money can come back before or after it is credited, and earlier receipts can be missing.
    # Collect every (kept, in transit) that fits the receipts. Totals are safe only when one result fits.
    steps = range(20, 101, 20)
    fits = {}
    for sent in range(20, 201, 20):
        for got in [0, *range(20, sent + 1, 20)]:
            for clawed, bounced in product(range(0, got + 1, 20), range(0, sent - got + 1, 20)):
                back = clawed + bounced
                truth = (got - clawed, 0 if got else sent - bounced)
                # A credit implies a release. A return implies a release, and a clawback implies a credit.
                for seen_sent, seen_got in product((sent, None) if got or back else (sent,),
                                                   (got or None, None) if clawed else (got or None,)):
                    seen = (seen_sent, seen_got, back or None)
                    if any(seen) and all(a is None or a in steps for a in seen):
                        fits.setdefault(seen, set()).add(truth)
    guessed, held, too_strict = 0, 0, 0
    for seen, truths in fits.items():
        rows = [(role, {"payment": "P", "amount": amount, "unit": "TWD", "source": source, "occurred_at": at})
                for at, (role, source, amount) in enumerate(zip(("released", "arrived", "returned"),
                                                                ("processor", "bank", "bank"), seen)) if amount]
        answer = balance({"operation": op, "amount": 100, "unit": "TWD"}, op, rows)
        if answer["status"] == "uncertain":
            held += 1
            too_strict += len(truths) == 1
        else:
            guessed += truths != {(answer["arrived"], answer["in_transit"])}
    if (guessed, too_strict) != (0, 0):
        raise AssertionError((len(fits), held, guessed, too_strict))
    print(f"receipts for one payment: {len(fits)} combinations, {len(fits) - held} fix the total, {held} are held")


def replay(data):
    variant = deepcopy(data)
    lists = [variant["events"]]
    if "plan" in variant:
        lists.append(variant["plan"]["records"])
    for key in ("replacements", "fenced_attempts"):
        if isinstance((variant["gate"] or {}).get(key), list):
            lists.append(variant["gate"][key])
    for records in lists:
        records[:] = records[::-1] + records
    return variant


class RestrictedInput(dict):
    """Fail if a decision even consults inaccessible evidence."""

    def __init__(self, data, hidden=()):
        super().__init__(data)
        self.hidden = set(hidden)

    def __getitem__(self, key):
        if key in self.hidden:
            raise AssertionError("unexpected access to " + key)
        return super().__getitem__(key)

    def get(self, key, default=None):
        if key in self.hidden:
            raise AssertionError("unexpected access to " + key)
        return super().get(key, default)


def guarded_rows(data, plan_id=None):
    """Only routing fields are readable for other scopes; later rows hide their payload."""
    op = data["operation"]
    payload = {"source", "state", "actor", "agent", "occurred_at", "attempt", "reference", "payment", "amount",
               "unit", "commitment"}
    for key in ("principal", "epoch", "service", "intent"):
        other = {**op, key: op[key] + 1 if key == "epoch" else op[key] + "-other"}
        header = RestrictedInput(other, {"kind", "target", "terms"})
        yield RestrictedInput({"operation": header}, payload | {"known_at", "plan_id"})
    if plan_id is not None:
        yield RestrictedInput({"operation": op, "plan_id": plan_id + "-other"}, payload | {"known_at"})
    yield RestrictedInput({"operation": op, "plan_id": plan_id, "known_at": data["at"] + 1}, payload)


def guarded_issues(data):
    """Tokens issued for other operations expose only their routing fields."""
    for row in list(guarded_rows(data))[:4]:
        yield RestrictedInput({"operation": row["operation"]}, {"id", "replaces", "disabled_unused"})


def restricted_input(test):
    data, expected = test["input"], test["expected"]
    restricted = RestrictedInput(data)
    if expected["reason"] in ("no_query_authority", "unresolved_intent"):
        restricted.hidden.update(("events", "gate"))
    else:
        restricted["events"] = [*guarded_rows(data), *data["events"]]
        if isinstance((data["gate"] or {}).get("replacements"), list):
            issues = [*guarded_issues(data), *data["gate"]["replacements"]]
            restricted["gate"] = dict(data["gate"], replacements=issues)
    if "follow_up" not in expected:
        restricted.hidden.add("plan")
    elif data.get("plan"):
        plan = data["plan"]
        records = [*guarded_rows(data, plan["id"]), *plan["records"]]
        restricted["plan"] = dict(plan, records=records)
    return restricted


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", action="store_true", help="export synthetic inputs and expected answers")
    args = parser.parse_args()
    tests = [item for kind in WORKFLOWS for item in cases(kind)]
    if len(set(t["id"] for t in tests)) != len(tests):
        raise AssertionError("duplicate ID")
    for test in tests:
        data = test["input"]
        for variant in (data, replay(data), restricted_input(test)):
            actual = suggested_step(variant)
            if actual != test["expected"]:
                raise AssertionError((test["id"], actual, test["expected"]))
    if args.cases:
        print(json.dumps(tests))
        return
    print(f"Python PASS | {len(tests)} scenarios | replay and access guards checked")
    schedules()


if __name__ == "__main__":
    main()
