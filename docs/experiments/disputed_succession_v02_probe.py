"""Offline probes for v0.2 §7.1, nonblank identifiers and conflicting mandates.

Copyright (c) 2027 Ian Chou (ianTPE). AI Socket Original Research. Licensed under CC BY-NC-ND 4.0.

Run with python3 -B docs/experiments/disputed_succession_v02_probe.py.
The two verifier instances live in memory. No imports from the project, cache
files, network calls, or writes to the verifier and its vectors are needed.
"""

import json
import shutil
import subprocess
from copy import deepcopy
from pathlib import Path
from types import ModuleType


SPEC = Path(__file__).resolve().parents[2] / "spec"
VERIFIER = SPEC / "verify_v02.py"
NODE_VERIFIER = SPEC / "verify_v02.mjs"


def check(label, actual, expected):
    if actual != expected:
        raise AssertionError(f"{label}: expected {expected!r}, got {actual!r}")


def verifier(source, include_private=True):
    guard = ('if frozen(target) in state.contested and action in '
             '("commit", "change_rules", "read_general", "read_private", "use_data"):')
    check("unique §7.1 step 3 guard", source.count(guard), 1)
    if not include_private:
        # Reconstruct pre-fix §7.1 step 3 without read_private for counterfactual comparison.
        source = source.replace(guard, guard.replace('"read_private", ', ''))
    module = ModuleType("probe_v02")
    module.__file__ = str(VERIFIER)
    exec(compile(source, module.__file__, "exec"), module.__dict__)
    return module


def replay(base, candidate):
    inputs, disputed_reads, changed = {}, [], []
    reads = 0
    for name in ("test-vectors-v0.2.json", "test-vectors-v0.2-extended.json"):
        cases = base.parse_json((SPEC / name).read_text(encoding="utf-8"))["cases"]
        before = len(changed)
        for case in cases:
            key, value = case["id"], case["input"]
            check(key + " duplicate", key in inputs, False)
            inputs[key] = value
            live = candidate.evaluate(value)
            check(key, candidate.frozen(live), candidate.frozen(case["expected"]))
            if base.frozen(base.evaluate(value)) != base.frozen(live):
                changed.append(key)
            if value["query"].get("action") == "read_private":
                reads += 1
                query, context = base.load(value)
                if base.frozen(query["unit"]) in base.State(context, query["at"]).contested:
                    disputed_reads.append((key, live["reason"]))
        print(f"{name}: {len(cases)} cases, {len(changed) - before} changed")
    print(f"§4.1: {len(changed)}/{len(inputs)} changed, {reads} private reads, "
          f"{len(disputed_reads)} disputed: {disputed_reads}")
    check("positive cases", len(inputs), 1206)
    check("changed IDs", changed, ["T6-private-former", "T6-private-living"])
    return inputs


def diary_and_controls(base, candidate, inputs):
    def compare(label, value, old, new=None):
        pair = []
        for model in (base, candidate):
            result = model.evaluate(value)
            pair.append((result["outcome"], result["reason"], result["basis"]))
        check(label, pair, [old, old if new is None else new])
        print(f"  {label}: {pair[0]} -> {pair[1]}")

    permitted = ("permitted", "authority", [])
    suspended = ("suspended", "disputed_succession", ["K", "K2"])
    # Keep the query time fixed at 45. Only the heir has opening O-1.
    heir = inputs["D-death-heir-t45"]
    wen = deepcopy(heir)
    wen["query"]["actor"] = "Wen"
    single = deepcopy(wen)
    single["context"]["events"] = [e for e in single["context"]["events"] if e["event_id"] == "K"]
    compare("old credential, K only", single, ("refused", "authority_ended", ["K"]))
    compare("old credential, K + K2", wen, permitted, suspended)

    # Two competing guardianship claims against a living self-holder.
    live = deepcopy(wen)
    ctx = live["context"]
    ctx["authority"] = [row for row in ctx["authority"] if row["relation"] == "self"]
    ctx.pop("openings")
    ctx.pop("acknowledgments")
    claims = ctx.pop("events")
    compare("living self, no claim", live, permitted)
    for event in claims:
        event["event_type"] = "guardianship"
        event["establishes"] = [{"unit": live["query"]["unit"], "relation": "representative",
                                 "holder": "applicant-" + event["event_id"], "powers": ["commit"]}]
    ctx["events"] = claims
    compare("living self, competing claims", live, permitted, suspended)
    compare("court opening", heir, ("permitted", "opening", ["O-1"]))
    compare("no authority", inputs["D-death-rival-heir-t45"], ("refused", "no_authority", []))

    for template, action, event_id in ((wen, "daily_essential", "K"),
                                       (inputs["T6-essential"], "present_receipt", "E1")):
        value = deepcopy(template)
        value["query"].update(action=action, object=None)
        compare(action + ", disputed", value, permitted)
        value["context"]["events"] = [e for e in value["context"]["events"] if e["event_id"] == event_id]
        compare(action + ", single", value, ("refused", "authority_ended", [event_id]))


# Explicit character sets for comparison. Both Python and Node.js verifiers are checked.
WHITE_SPACE = ("\t\n\v\f\r \u0085\u00a0\u1680" + "".join(map(chr, range(0x2000, 0x200b)))
               + "\u2028\u2029\u202f\u205f\u3000")
EXTRA = "\x1c\x1d\x1e\x1f"
JS_TRIM = WHITE_SPACE.replace("\u0085", "") + "\ufeff"


def node_accepts(template, identifiers):
    check("node binary present", bool(shutil.which("node")), True)
    script = (
        "import { evaluate } from './spec/verify_v02.mjs';"
        "const [tpl, ids] = JSON.parse(process.argv[1]);"
        "const out = ids.map(id => {"
        "  const v = JSON.parse(JSON.stringify(tpl));"
        "  v.query.executor = id;"
        "  try { evaluate(v); return true; } catch { return false; }"
        "});"
        "console.log(JSON.stringify(out));"
    )
    proc = subprocess.run(
        ["node", "--input-type=module", "-e", script, json.dumps([template, identifiers])],
        cwd=SPEC.parent, capture_output=True, text=True, check=True,
    )
    return json.loads(proc.stdout)


def whitespace(base, template):
    value = deepcopy(template)

    def accepted(identifier):
        value["query"]["executor"] = identifier
        try:
            # Escape C0 in JSON so rejection tests the text rule, not JSON syntax.
            base.evaluate(base.parse_json(json.dumps(value)))
        except ValueError as error:
            check("rejection reason", str(error), "query.executor: expected nonblank text")
            return False
        return True

    probes = list(EXTRA) + [EXTRA, " \t\n"] + [c + "A" for c in EXTRA]
    node_map = dict(zip(probes, node_accepts(template, probes)))
    print("§4.2: nonblank? Python verifier / Node.js verifier (fixed) / JS trim / White_Space / White_Space + four")
    for char in EXTRA:
        label = f"U+{ord(char):04X}"
        row = (accepted(char), node_map[char], bool(char.strip(JS_TRIM)),
               bool(char.strip(WHITE_SPACE)), bool(char.strip(WHITE_SPACE + EXTRA)))
        print(f"  {label}: {row}")
        check(label, row, (False, False, True, True, False))
        check(label + " with letter", (accepted(char + "A"), node_map[char + "A"]), (True, True))
    check("four together", (accepted(EXTRA), node_map[EXTRA]), (False, False))
    check("ordinary whitespace", (accepted(" \t\n"), node_map[" \t\n"]), (False, False))
    print("  Both Python and Node.js now reject 4/4; ordinary whitespace rejected by both; each with A accepted by both")


def conflicting_binds(base):
    """One unit controls one exclusive room. Each representative may book it.

    Slot and guest are external facts bound to the terms. No priority rule.
    The preauthorized desk issues a short hold only in the candidate policy.
    """
    unit = {"principal": "room", "epoch": 1, "capacity": "own", "estate": "own"}
    context = {"bindings": [{"principal": "room", "epoch": 1, "bound_from": 0, "ended_at": None}],
               "authority": [], "decisions": [], "offices": [], "answers": []}
    for person, powers in (("A", ["commit"]), ("B", ["commit", "halt"]), ("desk", ["halt"])):
        context["authority"].append({"unit": unit, "holder": person, "relation": "representative",
                                     "powers": powers})

    def action(actor, name, holds=(), at=10):
        query = {"type": "action", "unit": unit, "at": at, "actor": actor, "action": name,
                 "object": None, "purpose": None, "executor": "desk"}
        return base.evaluate({"query": query, "context": dict(context, holds=list(holds))})

    def hold(actor):
        return {"hold_id": "H", "unit": unit, "requested_by": actor, "from": 10,
                "until": 12, "filing": None, "lifted_at": None}

    allowed = {"outcome": "permitted", "reason": "authority", "basis": []}
    stopped = {"outcome": "suspended", "reason": "hold", "basis": ["H"]}
    check("B may stop", action("B", "halt"), allowed)
    check("halt query alone", action("A", "commit"), allowed)
    check("explicit stop", action("A", "commit", [hold("B")]), stopped)
    check("commit grants no halt", action("B", "commit", [hold("A")]), allowed)
    check("outsider", action("A", "commit", [hold("outsider")]), allowed)
    check("until excluded", action("A", "commit", [hold("B")], at=12), allowed)
    lifted = dict(hold("B"), lifted_at=11)
    check("early lift", action("A", "commit", [lifted], at=11), allowed)
    print("A2: commit + halt separately permitted; B's hold suspends; outsider/expired/lifted hold ignored")
    # Same requester and unit, no new grounds. An exact replay is harmless,
    # but a new record can extend the effective stop past the first deadline.
    check("identical replay", action("A", "commit", [hold("B")] * 2, at=12), allowed)
    repeat = {**hold("B"), "hold_id": "H2", "from": 11, "until": 13}
    at_expiry = action("A", "commit", [hold("B"), repeat], at=12)
    check("second hold", at_expiry, dict(stopped, basis=["H2"]))
    print(f"  at 12: identical replay expired; overlapping reissue: {at_expiry}")

    for label, second_order, expected in (
        ("same slot, different guests", (1, "Y"), stopped),
        ("different slots", (2, "Y"), allowed),
        ("same request", (1, "X"), allowed),
    ):
        for key in ("decisions", "offices", "answers"):
            context[key] = []
        orders = {"A": (1, "X"), "B": second_order}
        for person, (slot, guest) in orders.items():
            decision = {"unit": unit, "decision_id": person, "terms": f"slot-{slot}-guest-{guest}"}
            office = {"person": person, "office": person}
            rule = {"offices": [person], "mandatory": [person], "threshold": 1,
                    "allow_same_person": False, "curing_consents": []}
            context["decisions"].append(dict(decision, rule=rule, counterparties=[], recused=[]))
            context["offices"].append({"unit": unit, **office, "from": 0, "until": None})
            context["answers"].append({**decision, **office, "answer": "approve", "answered_at": 9})
        for person in orders:
            query = {"type": "decision", "unit": unit, "decision_id": person, "at": 10}
            check(label, base.evaluate({"query": query, "context": context})["status"], "formed")
            check(label, action(person, "commit"), allowed)
        # External comparison after both independent checks. A hold is an
        # explicit record; the verifier cannot infer one from two decisions.
        first_slot, first_guest = orders["A"]
        second_slot, second_guest = orders["B"]
        holds = []
        if first_slot == second_slot and first_guest != second_guest:
            check("desk may stop", action("desk", "halt"), allowed)
            holds.append(hold("desk"))
        results = [action(person, "commit", holds) for person in orders]
        check(label, results, [expected, expected])
        print(f"  {label}: 2 formed + 2 permitted -> 2 {results[0]['outcome']}/{results[0]['reason']}")
        if second_slot != first_slot:
            check("unit hold also blocks another slot", action("B", "commit", [hold("desk")]), stopped)


def main():
    source = VERIFIER.read_text(encoding="utf-8")
    base, candidate = verifier(source, include_private=False), verifier(source, include_private=True)
    inputs = replay(base, candidate)
    diary_and_controls(base, candidate, inputs)
    whitespace(base, inputs["D-death-heir-t45"])
    conflicting_binds(base)
    print("PASS")


if __name__ == "__main__":
    main()
