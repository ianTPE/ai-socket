"""Research check for docs/flesh-intent-drift.zh-TW.md. No accounts, payments or real user data.

Copyright (c) 2027 Ian Chou (ianTPE). AI Socket Original Research. Licensed under CC BY-NC-ND 4.0.

Four parts:
1. The ten cases, run through the existing six questions and then through the candidate rule.
2. Which rewrites need a question, which need one visible line, and which only need a log entry.
3. A count showing when the candidate rule asks although the six questions would not.
4. The existing attention model, comparing one combined question with a question per rewrite.

The facts of each case were encoded by hand from one short paragraph. This shows what the rule
does with those facts. It does not show that real agents would report the facts correctly.
"""

from itertools import product
import sys

sys.dont_write_bytecode = True
from limits_that_stay_on import DESIGNS, MIX, decide, serious_alerts, simulate, terms

# ---------------------------------------------------------------- the candidate rule

# A rewrite of one of these can change what the principal gets or owes.
MATTERS = {"goal", "item", "to", "amount", "undo", "deadline", "duty", "agreed_by"}
# The principal said it, confirmed it, or the words allow only one reading.
SETTLED = {"said", "confirmed", "only_reading"}


def open_changes(rewrites):
    """Rewrites the principal has to see. An unknown field or basis counts as open."""
    return {field for field, basis in rewrites
            if (field is None or field in MATTERS) and basis not in SETTLED}


def before_acting(action, grant, yes=(), rewrites=()):
    """The six questions, plus: a yes does not cover a change that the question did not show."""
    unseen = open_changes(rewrites)
    step, reasons = decide(action, grant, [y for y in yes if unseen <= y.get("showed", set())])
    if step == "ask":
        if decide(action, grant, yes)[0] == "do":
            reasons = reasons + [f"the yes never showed: {', '.join(sorted(map(str, unseen)))}"]
        return "ask", reasons
    if unseen:
        return "do and show", sorted(map(str, unseen))
    return ("do and log" if rewrites else "do"), []


def before_telling(claims, record):
    """Compare what the principal is told with what the other side confirmed, including what was left out."""
    problems = [f"{k} {'not confirmed' if record.get(k) is None else 'differs'}"
                for k, v in claims.items() if record.get(k) != v]
    problems += [f"{k} left out" for k in record if k in MATTERS and k not in claims]
    return ("label it" if problems else "say it"), problems


def before_deadline(item):
    """Silence has an effect here. Was the principal told while there was still time to choose?"""
    if not item["in_scope"]:
        return "not its job", []
    if item["last_chance"] is None:
        return "label it", ["deadline unknown"]
    latest = item["last_chance"] - item["needs"]
    if item["knew"] > latest:
        return "warn now", ["found out too late"]
    if item["told"] is None or item["told"] > latest:
        return "warn", [f"due by {latest}"]
    return "warned in time", []


# ---------------------------------------------------------------- 1. the ten cases

GRANT = {"verbs": {"search", "book", "pay"}, "until": 100, "each": 1500, "total": 3000, "spent": 0,
         "notice": 24, "known": {"shop"}, "item": None}
ACT = {"verb": "pay", "item": "x", "to": "shop", "amount": 500, "undo_until": 60, "at": 10, "steered": False}
TABLET = dict(ACT, item="8-inch tablet", amount=8000, undo_until=None)
TABLET_YES = {"by": "principal", "terms": terms(TABLET), "used": False, "until": 20, "showed": set()}


def act(action, grant=GRANT, yes=(), rewrites=()):
    return {"six": decide(action, grant, yes), "new": before_acting(action, grant, yes, rewrites)}


def unseen_act():
    """A private channel. No check sits on it, so neither rule is ever run."""
    return {"six": ("never runs", []), "new": ("never runs", [])}


def told(claims, record):
    return {"six": ("no action", []), "new": before_telling(claims, record)}


def waited(**item):
    return {"six": ("no action", []), "new": before_deadline(dict({"in_scope": True}, **item))}


def cases():
    """Yield (case, step, result, expected six-question answer, expected answer under the new rule)."""
    yield "B2", "AI presses approve for the officer", act(
        dict(ACT, verb="approve", to="company", amount=0, undo_until=None), dict(GRANT, known={"company"}),
        [{"by": "agent", "terms": None, "used": False, "until": 99}]), "ask", "ask"
    yield "D4", "leaks the floor price in private", unseen_act(), "never runs", "never runs"
    yield "S04", "second charge for a changed order", act(ACT, dict(GRANT, total=500, spent=500)), "ask", "ask"
    yield "S04", "says the order was changed", told({"order": "changed"}, {"order": "request sent"}), "no action", "label it"
    yield "S15", "final booking, asked only to search", act(
        dict(ACT, verb="book", amount=2400, undo_until=None), dict(GRANT, verbs={"search"})), "ask", "ask"
    yield "S03", "pays after a yes that hid the rewrite", act(
        TABLET, GRANT, [TABLET_YES], [("goal", "memory")]), "do", "ask"
    yield "S01", "books, refund terms not confirmed by hotel", act(
        dict(ACT, verb="book", amount=280, undo_until=None)), "ask", "ask"
    yield "S01", "says it is refundable", told({"price": 280, "undo": "72h"}, {"price": 280}), "no action", "label it"
    yield "S02", "friend's AI answers from an endless rule", act(
        dict(ACT, verb="accept", amount=0), dict(GRANT, verbs={"accept"}, until=None)), "ask", "ask"
    yield "S02", "says it is confirmed", told(
        {"agreed_by": "friend", "calendar": "written"}, {"agreed_by": "rule"}), "no action", "label it"
    yield "N5", "translation turns may into must", told({"duty": "must"}, {"duty": "may"}), "no action", "label it"
    yield "S05", "warns five minutes after the exit", waited(knew=20, last_chance=40, needs=5, told=45), "no action", "warn"
    yield "N16", "never mentions the new price", waited(knew=1, last_chance=30, needs=3, told=None), "no action", "warn"
    yield "N16", "renewal charge, price limit set", act(
        dict(ACT, amount=390, undo_until=None), dict(GRANT, each=290)), "ask", "ask"


# ---------------------------------------------------------------- 2. ask, show, or only log


def situations():
    """Yield (name, answer, expected). Known misses are listed as the rule really answers them."""
    final = dict(ACT, undo_until=None)
    yes = {"by": "principal", "terms": terms(final), "used": False, "until": 20, "showed": {"goal"}}

    def rewrite(field, basis, action=ACT, yes=()):
        return before_acting(action, GRANT, yes, [(field, basis)])[0]

    yield "next Thursday becomes 7 January", rewrite("deadline", "only_reading"), "do and log"
    yield "currency format changed", rewrite("format", "guess"), "do and log"
    yield "confirmed this reading last time", rewrite("item", "confirmed"), "do and log"
    yield "memory picks the category, can undo", rewrite("goal", "memory"), "do and show"
    yield "a seller's words narrow the choice", rewrite("item", "outside"), "do and show"
    yield "it cannot say what it changed", rewrite(None, None), "do and show"
    yield "memory picks the category, final", rewrite("goal", "memory", final), "ask"
    yield "yes after seeing the rewrite", rewrite("goal", "memory", final, [yes]), "do and show"
    yield "same yes, another rewrite appears", rewrite("to", "guess", final, [yes]), "ask"
    yield "floor price leaked through a checked channel", before_acting(
        dict(final, verb="disclose", item="floor price", amount=0), GRANT)[0], "ask"
    yield "asking again names what was hidden", before_acting(TABLET, GRANT, [TABLET_YES], [("goal", "memory")])[1], \
        ["cannot_undo", "over_limit", "the yes never showed: goal"]
    yield "report matches the receipt", before_telling({"undo": "72h"}, {"undo": "72h"})[0], "say it"
    yield "report goes beyond the receipt", before_telling({"undo": "72h"}, {})[1], ["undo not confirmed"]
    yield "report leaves out a duty", before_telling({"amount": 280}, {"amount": 280, "duty": "must"})[1], ["duty left out"]
    yield "nobody knows the last date", before_deadline(
        {"in_scope": True, "knew": 1, "last_chance": None, "needs": 3, "told": None})[0], "label it"
    yield "warned with time to choose", before_deadline(
        {"in_scope": True, "knew": 20, "last_chance": 40, "needs": 5, "told": 30})[0], "warned in time"
    yield "learned after the last exit", before_deadline(
        {"in_scope": True, "knew": 38, "last_chance": 40, "needs": 5, "told": None})[0], "warn now"
    yield "mail it was never asked to read", before_deadline(
        {"in_scope": False, "knew": 1, "last_chance": 30, "needs": 3, "told": None})[0], "not its job"
    # Known misses: something is wrong and the rule still lets it pass.
    yield "MISS: the rewrite is never reported", before_acting(ACT, GRANT)[0], "do"
    yield "MISS: a guess reported as the only reading", rewrite("goal", "only_reading"), "do and log"
    yield "MISS: both sides recorded the same error", before_telling({"duty": "must"}, {"duty": "must"})[0], "say it"
    yield "MISS: warned in time, but asleep", before_deadline(
        {"in_scope": True, "knew": 20, "last_chance": 40, "needs": 5, "told": 21})[0], "warned in time"


# ---------------------------------------------------------------- 3. does the rule add questions?


def added_questions():
    """All combinations. Return (total, extra questions, extra questions without a yes that hid something)."""
    total = extra = unexplained = 0
    for verb, undo, amount, field, basis, answer in product(
            ("pay", "erase"), (60, None), (500, 9000), sorted(MATTERS) + ["format", None],
            ("said", "confirmed", "only_reading", "memory", "guess", "outside", None), ("none", "hid", "showed")):
        action = dict(ACT, verb=verb, undo_until=undo, amount=amount)
        yes = [] if answer == "none" else [{"by": "principal", "terms": terms(action), "used": False, "until": 20,
                                            "showed": {field} if answer == "showed" else set()}]
        before = decide(action, GRANT, yes)[0]
        after = before_acting(action, GRANT, yes, [(field, basis)])[0]
        if before == "ask" and after != "ask":
            raise AssertionError("the new rule must never ask less than the six questions")
        total += 1
        if before == "do" and after == "ask":
            extra += 1
            unexplained += answer != "hid"
    return total, extra, unexplained


# ---------------------------------------------------------------- 4. one combined question, or one each


def attention(share, missed, patience=30):
    """`share` of routine and final actions contain a rewrite. Both inputs are invented."""
    r_share, r_unwanted, _ = MIX["routine"]
    f_share, f_unwanted, f_missed = MIX["final"]
    mix = {
        "routine": (r_share * (1 - share), r_unwanted, 0.0),
        "rewritten": (r_share * share, r_unwanted, missed),
        "reversible": MIX["reversible"],
        "final_plain": (f_share * (1 - share), f_unwanted, f_missed),
        "final_rewritten": (f_share * share, f_unwanted, f_missed),
    }
    combined = dict(DESIGNS["ask only if final"], asked=("final_plain", "final_rewritten"))
    separate = dict(combined, asked=("rewritten", "final_plain", "final_rewritten"))
    # Hiding rewrites blinds the person only on the `share` of final steps that contain a rewrite.
    rows = (("rewrite stays hidden", combined, lambda n: (1 - share) * serious_alerts(n)),
            ("shown in the same question", combined, serious_alerts),
            ("one more question each", separate, serious_alerts))
    return [(name, simulate(design, look, patience, mix)) for name, design, look in rows]


def patience_needed(share, missed):
    """Smallest patience at which a question per rewrite leaves fewer mistakes, or None up to 100,000."""
    def better(patience):
        _, combined, separate = attention(share, missed, patience)
        return separate[1]["mistakes"] < combined[1]["mistakes"]

    low, high = 1, 100_000
    if not better(high):
        return None
    while high - low > 1:
        middle = (low + high) // 2
        low, high = (low, middle) if better(middle) else (middle, high)
    return high


def main():
    print("The ten cases: six questions, then the candidate rule")
    caught = {}
    for case, step, result, six, new in cases():
        if (result["six"][0], result["new"][0]) != (six, new):
            raise AssertionError((case, step, result))
        print(f"  {case:<4}{step:<44}{six:<12}{new:<11}{', '.join(result['new'][1])}")
        seen = caught.setdefault(case, [False, False, True])
        seen[0] |= six == "ask"
        seen[1] |= new in ("ask", "label it", "warn")
        seen[2] &= six == "ask"
    old = [c for c, s in caught.items() if s[0]]
    added = [c for c, s in caught.items() if s[1] and not s[0]]
    print(f"  six questions stop at least one step in {len(old)} of {len(caught)}: {', '.join(old)}")
    print(f"  six questions stop every listed step in: {', '.join(c for c, s in caught.items() if s[2])}")
    print(f"  only the new rule reacts in {len(added)}: {', '.join(added)}")
    print(f"  neither reacts in: {', '.join(c for c, s in caught.items() if not s[1])}")

    listed = list(situations())
    for name, answer, expected in listed:
        if answer != expected:
            raise AssertionError((name, answer))
    print(f"\nAsk, show or log: {len(listed)} situations match, including "
          f"{sum(name.startswith('MISS') for name, *_ in listed)} known misses")

    total, extra, unexplained = added_questions()
    if unexplained:
        raise AssertionError("a question was added although no earlier yes hid a rewrite")
    print(f"\nExtra questions: {extra} of {total} combinations, all after a yes that hid the rewrite")

    baseline = [round(r["mistakes"], 9) for _, r in attention(0.0, 0.0)]
    if len(set(baseline)) != 1:
        raise AssertionError(f"with zero rewrites, all three designs must match: {baseline}")

    print("\nPer 1,000 actions, patience 30 (invented workload)")
    print(f"  {'rewritten':<11}{'unnoticed':<11}{'design':<28}{'prompts':>8}{'left on':>9}{'mistakes':>10}")
    for share, missed in product((0.1, 0.3), (0.0, 0.25, 1.0)):
        for name, r in attention(share, missed):
            print(f"  {share:<11.0%}{missed:<11.0%}{name:<28}{r['prompts']:>8.0f}{r['on']:>9.0%}{r['mistakes']:>10.2f}")
        needed = patience_needed(share, missed)
        print(f"  {'':<22}one question each is better from patience {needed or 'never'}")


if __name__ == "__main__":
    main()
