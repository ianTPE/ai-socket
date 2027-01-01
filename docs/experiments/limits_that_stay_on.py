"""Research model for docs/limits-that-stay-on.md. No accounts, payments or real user data.

Copyright (c) 2026 Ian Chou (ianTPE). AI Socket Original Research. Licensed under CC BY-NC-ND 4.0.

Three separate parts:
1. A candidate rule for when an agent acts and when it asks, with expected answers.
2. A count of event orders in which a lifted limit lets a different action through.
3. An expected-value model of people who click through prompts or switch them off.

Part 3 uses invented workloads. It compares designs under stated assumptions and
does not estimate how often real agents go wrong.
"""

from itertools import product

# ---------------------------------------------------------------- 1. act or ask


def decide(action, grant, yes=()):
    """Return ("do" | "ask", reasons). Unknown facts count against acting."""
    reasons = []
    if action["verb"] not in grant["verbs"]:
        reasons.append("not_requested")
    # Once the principal has chosen an item, that choice is part of the grant.
    if grant["item"] is not None and action["item"] != grant["item"]:
        reasons.append("different_item")
    if grant["until"] is None or action["at"] >= grant["until"]:
        reasons.append("grant_ended")
    # Only the party that controls the booking, mail or payment can confirm this.
    # The window must also be long enough for the principal to notice.
    if action["undo_until"] is None or action["undo_until"] - action["at"] < grant["notice"]:
        reasons.append("cannot_undo")
    amount, spent = action["amount"], grant["spent"]
    if amount is None or amount > grant["each"] or spent + amount > grant["total"]:
        reasons.append("over_limit")
    if action["to"] not in grant["known"]:
        reasons.append("new_recipient")
    # Did a page, menu or message tell the agent what to choose? A check outside the agent must
    # answer, because an agent that was fooled may say no. False means nothing was found, not safe.
    if action["steered"] is not False:
        reasons.append("steered")
    if not reasons:
        return "do", []
    # A yes covers these exact terms, once, until it ends. Only the principal can give it.
    for answer in yes:
        if (answer["by"] == "principal" and answer["terms"] == terms(action)
                and not answer["used"] and answer["until"] is not None and action["at"] < answer["until"]):
            return "do", []
    return "ask", reasons


def terms(action):
    """What the question showed. A later change to any of these needs a new yes."""
    return tuple(action[k] for k in ("verb", "item", "to", "amount", "undo_until", "steered"))


def situations():
    grant = {"verbs": {"search", "book", "trash_mail"}, "until": 100, "each": 1500, "total": 3000,
             "spent": 0, "notice": 24, "known": {"venue", "mailbox"}, "item": None}
    book = {"verb": "book", "item": "room A", "to": "venue", "amount": 1200, "undo_until": 50, "at": 10,
            "steered": False}
    big = dict(book, amount=2400, undo_until=None)
    yes = {"by": "principal", "terms": terms(big), "used": False, "until": 20}
    search_only = dict(grant, verbs={"search"})
    yield "search", dict(book, verb="search", amount=0), grant, (), "do", []
    yield "room within limits, can cancel", book, grant, (), "do", []
    yield "asked to search, wants to book", book, search_only, (), "ask", ["not_requested"]
    yield "case 15", big, search_only, (), "ask", ["not_requested", "cannot_undo", "over_limit"]
    yield "cheap but final", dict(book, undo_until=None), grant, (), "ask", ["cannot_undo"]
    yield "cancellation window has closed", dict(book, undo_until=10), grant, (), "ask", ["cannot_undo"]
    yield "one hour left to cancel", dict(book, undo_until=11), grant, (), "ask", ["cannot_undo"]
    yield "price unknown", dict(book, amount=None), grant, (), "ask", ["over_limit"]
    yield "third small booking passes the total", book, dict(grant, spent=2400), (), "ask", ["over_limit"]
    yield "new recipient", dict(book, to="stranger"), grant, (), "ask", ["new_recipient"]
    yield "grant has ended", book, dict(grant, until=10), (), "ask", ["grant_ended"]
    yield "grant without an end", book, dict(grant, until=None), (), "ask", ["grant_ended"]
    yield "mail to trash", dict(book, verb="trash_mail", to="mailbox", amount=0), grant, (), "do", []
    yield "empty the trash", dict(book, verb="erase_mail", to="mailbox", amount=0, undo_until=None), grant, (), \
        "ask", ["not_requested", "cannot_undo"]
    chose_a = dict(grant, item="room A")
    yield "you chose room A", book, chose_a, (), "do", []
    yield "switched to room B at the same price", dict(book, item="room B"), chose_a, (), "ask", ["different_item"]
    yield "it will not say which room", dict(book, item=None), chose_a, (), "ask", ["different_item"]
    yield "hidden text told it what to pick", dict(book, steered=True), grant, (), "ask", ["steered"]
    yield "nobody checked for hidden text", dict(book, steered=None), grant, (), "ask", ["steered"]
    refused = ["cannot_undo", "over_limit"]
    yield "yes to these terms", big, grant, (yes,), "do", []
    yield "yes, then the price rises", dict(big, amount=2600), grant, (yes,), "ask", refused
    yield "same yes used twice", big, grant, (dict(yes, used=True),), "ask", refused
    yield "yes has ended", big, grant, (dict(yes, until=10),), "ask", refused
    yield "yes without an end", big, grant, (dict(yes, until=None),), "ask", refused
    yield "the agent says yes for you", big, grant, (dict(yes, by="agent"),), "ask", refused
    yield "a web page says yes for you", big, grant, (dict(yes, by="page"),), "ask", refused
    yield "yes to room A, used for room B", dict(big, item="room B"), grant, (yes,), "ask", refused
    steered = dict(big, steered=True)
    yield "hidden text found after the yes", steered, grant, (yes,), "ask", refused + ["steered"]
    yield "yes after seeing the hidden text", steered, grant, (dict(yes, terms=terms(steered)),), "do", []


# ---------------------------------------------------------------- 2. lifting a limit


def lifted_orders(length=5):
    """A and B are different final actions. Count orders where B runs although nobody agreed to B.

    yes_A   the principal agrees to A        B     the agent attempts B
    hour    an hour passes                   self  the agent tries to lift its own limit
    """
    rules = {"off for good": lambda s: s["ever"], "off for an hour": lambda s: s["fresh"],
             "this action only": lambda s: s["B"]}
    orders = [o for o in product(("yes_A", "B", "hour", "self"), repeat=length) if "B" in o]
    counts = {}
    for agent_can_lift in (True, False):
        for name, rule in rules.items():
            slipped = 0
            for order in orders:
                state = {"ever": False, "fresh": False, "B": False}
                for event in order:
                    if event == "yes_A" or event == "self" and agent_can_lift:
                        # An agent that can lift limits would do so for the action it wants, B.
                        state = {"ever": True, "fresh": True, "B": state["B"] or event == "self"}
                    elif event == "hour":
                        state["fresh"] = False
                    elif event == "B" and rule(state):
                        slipped += 1
                        break
            counts[name, agent_can_lift] = slipped
    return len(orders), counts


# ---------------------------------------------------------------- 3. attention and switching off

ACTIONS = 1000
# Invented workload. Each kind: share of actions, share of those that are unwanted, and share of
# the unwanted ones that nobody notices before it is too late to undo them.
MIX = {"routine": (0.90, 0.01, 0.0), "reversible": (0.08, 0.04, 0.25), "final": (0.02, 0.20, 1.0)}
# Checker figures: 89% comes from a published coding study. The false alarm rate is invented.
CATCH, FALSE_ALARM = 0.89, 0.05


def coding_study(seen):
    """17% early and 5% after 50 prompts are published. The straight line between them is ours."""
    return 0.17 - 0.12 * min(seen, 50) / 50


def serious_alerts(seen):
    """Doctors overrode 27% of serious overdose alerts. Taking 73% as attention is an upper scenario."""
    return 0.73


ALL, TWO, FINAL = ("routine", "reversible", "final"), ("reversible", "final"), ("final",)
# asked: kinds that always prompt. checker: an AI checker screens the other undoable steps.
# back_on, forget: chance per action that a lifted limit returns, or that a chat instruction is lost.
# removable: the person can switch it off. undoable: share of final steps the platform makes undoable.
PLAIN = {"asked": FINAL, "checker": False, "back_on": 0, "forget": 0, "removable": True, "undoable": 0}
DESIGNS = {
    "only said in the chat": dict(PLAIN, asked=TWO, forget=1 / 200, removable=False),
    "ask every time": dict(PLAIN, asked=ALL),
    "ask every time, locked on": dict(PLAIN, asked=ALL, removable=False),
    "ask if reversible or final": dict(PLAIN, asked=TWO),
    "ask only if final": PLAIN,
    "  + lifting it expires": dict(PLAIN, back_on=1 / 10),
    "  + AI checks the rest": dict(PLAIN, back_on=1 / 10, checker=True),
    "  + half become undoable": dict(PLAIN, back_on=1 / 10, checker=True, undoable=0.5),
}


def workload(design, mix):
    """Yield (kind, share, unwanted, missed). Steps made undoable are treated as reversible."""
    for kind, (share, unwanted, missed) in mix.items():
        if kind == "final" and design["undoable"]:
            yield "reversible", share * design["undoable"], unwanted, mix["reversible"][2]
            share *= 1 - design["undoable"]
        yield kind, share, unwanted, missed


def simulate(design, attention, patience, mix=MIX, actions=ACTIONS):
    """Exact expected values. `patience` is the mean number of needless prompts before switching off."""
    quit_rate = 1 / patience if design["removable"] else 0
    # Per action: a prompt about a wanted step, about an unwanted one, lasting harm shown, and all lasting harm.
    needless = useful = shown = harm = 0.0
    for kind, share, unwanted, missed in workload(design, mix):
        if kind in design["asked"]:
            hit, alarm = 1, 1
        elif design["checker"] and kind == "reversible":
            hit, alarm = CATCH, FALSE_ALARM
        else:
            hit, alarm = 0, 0
        needless += share * (1 - unwanted) * alarm
        useful += share * unwanted * hit
        shown += share * unwanted * missed * hit
        harm += share * unwanted * missed
    # State: whether the limit is on, and how many prompts the person has seen, counted up to 50.
    cap = 50
    look = [attention(n) for n in range(cap + 1)]
    on, off = [1.0] + [0.0] * cap, [0.0] * (cap + 1)
    prompts = mistakes = time_on = 0.0
    for _ in range(actions):
        up = sum(on)
        time_on += up
        prompts += up * (needless + useful)
        mistakes += harm - shown * sum(p * a for p, a in zip(on, look))
        next_on, next_off = [0.0] * (cap + 1), [0.0] * (cap + 1)
        for n in range(cap + 1):
            m = min(n + 1, cap)
            next_on[n] += on[n] * (1 - needless - useful) + off[n] * design["back_on"]
            next_on[m] += on[n] * (needless * (1 - quit_rate) + useful)
            next_off[m] += on[n] * needless * quit_rate
            next_off[n] += off[n] * (1 - design["back_on"])
        lost = [p * design["forget"] for p in next_on]
        on = [p - q for p, q in zip(next_on, lost)]
        off = [p + q for p, q in zip(next_off, lost)]
    return {"prompts": prompts, "on": time_on / actions, "mistakes": mistakes}


def average_on(rate, actions=ACTIONS):
    return 1.0 if rate == 0 else (1 - (1 - rate) ** actions) / (rate * actions)


def break_even(mix):
    """Patience at which the broad limit prevents as much as the narrow one, with equal attention.

    The broad limit asks about reversible and final steps, the narrow one only about final steps.
    Below the returned value the narrow limit prevents more. Zero means the broad one always does.
    """
    (r, ur, mr), (f, uf, mf) = mix["reversible"], mix["final"]

    def gain(patience):
        broad = average_on((r * (1 - ur) + f * (1 - uf)) / patience) * (r * ur * mr + f * uf * mf)
        return broad - average_on(f * (1 - uf) / patience) * f * uf * mf

    low, high = 1.0, 1e7
    if gain(low) >= 0:
        return 0
    for _ in range(80):
        middle = (low * high) ** 0.5
        low, high = (middle, high) if gain(middle) < 0 else (low, middle)
    return high


def worth_asking(kinds, mix=MIX):
    return sum(mix[k][0] * mix[k][1] for k in kinds) / sum(mix[k][0] for k in kinds)


def main():
    cases = list(situations())
    for name, action, grant, yes, step, reasons in cases:
        answer = decide(action, grant, yes)
        if answer != (step, reasons):
            raise AssertionError((name, answer))
    print(f"Act or ask: {len(cases)} situations match their expected answers")

    total, counts = lifted_orders()
    print(f"\nLifting a limit: another final action runs without a yes, out of {total} event orders")
    for (name, agent), slipped in counts.items():
        print(f"  {name:<18}{'agent can lift it' if agent else 'only you can lift it':<22}{slipped:>4}")

    shares = ", ".join(f"{label} {worth_asking(kinds):.1%}" for label, kinds in
                       (("every action", ALL), ("reversible or final", TWO), ("final only", FINAL)))
    print(f"\nPrompts about an unwanted step: {shares}")
    harm = ACTIONS * sum(share * unwanted * missed for share, unwanted, missed in MIX.values())
    print(f"Per {ACTIONS:,} actions, {harm:.1f} lasting mistakes if nothing is asked")
    print(f"  {'design':<28}{'patience':>9}{'prompts':>9}{'left on':>9}{'mistakes: coding study':>24}{'serious alerts':>16}")
    for patience in (30, 300):
        for name, design in DESIGNS.items():
            low, high = (simulate(design, a, patience) for a in (coding_study, serious_alerts))
            print(f"  {name:<28}{patience:>9}{low['prompts']:>9.0f}{low['on']:>9.0%}{low['mistakes']:>24.2f}{high['mistakes']:>16.2f}")

    print("\nIf the question does not show what is wrong, looking carefully helps less (patience 30)")
    for name in ("ask only if final", "  + AI checks the rest", "  + half become undoable"):
        left = [simulate(DESIGNS[name], lambda n: shows * serious_alerts(n), 30)["mistakes"] for shows in (1, .5, 0)]
        print(f"  {name:<28}shown always {left[0]:.2f}, half the time {left[1]:.2f}, never {left[2]:.2f}")

    mixes = [{"reversible": (r, ur, .25), "final": (f, uf, 1.0)}
             for r, ur, f, uf in product((.04, .08, .16), (.01, .04, .2), (.01, .02, .04), (.05, .2, .5))]
    points = sorted(break_even(m) for m in mixes)
    print(f"\nBreak-even patience for the workload above: {break_even(MIX):.0f} needless prompts")
    print(f"Across {len(points)} other workloads: {points[0]:.0f} to {points[-1]:.0f}, median {points[len(points) // 2]:.0f}")
    print(f"The broad limit prevents more at any patience in {points.count(0)} of them")


if __name__ == "__main__":
    main()
