#!/usr/bin/env python3
"""Synthetic stop/withdraw/change propagation study; Python standard library only.

Copyright (c) 2027 Ian Chou (ianTPE). AI Socket Original Research.
Run: python3 -B docs/experiments/stop_propagation.py
No network access, real credentials, payments, devices or external services.
"""

from collections import Counter
from copy import deepcopy
from dataclasses import dataclass, field
import hashlib
import json


WORK_STATES = {"not_started", "in_progress", "completed"}
COMMAND_STATES = {
    "stop": ("cancel_requested", "cancelled"),
    "withdraw": ("withdrawal_requested", "withdrawn"),
    "change": ("change_requested", "changed"),
}


@dataclass
class Node:
    name: str
    work: str = "not_started"
    online: bool = True
    responsive: bool = True
    children: list = field(default_factory=list)
    safe_mode: str = None
    lease_expires_at: int = None
    effects: int = 0
    stopped_at: int = None
    local_safe_at: int = None
    commands: dict = field(default_factory=dict)

    def __post_init__(self):
        if self.work not in WORK_STATES:
            raise ValueError("unknown work state")
        if self.work == "completed" and self.effects == 0:
            self.effects = 1


@dataclass
class Report:
    path: tuple
    responded: bool
    work: str = None
    command_state: str = None
    children: list = field(default_factory=list)
    failure: str = None
    deadline: int = None


def operation(service, intent, target, terms):
    return {
        "principal": "本人",
        "epoch": 1,
        "service": service,
        "intent": intent,
        "kind": "resource-change",
        "target": target,
        "terms": terms,
    }


def scope(op):
    return tuple(op[key] for key in ("principal", "epoch", "service", "intent"))


def receipt(run, source, source_role, path, state, occurred_at, known_at, work=None):
    op = run["operation"]
    row = {
        "operation": deepcopy(op),
        "command_id": run["command_id"],
        "action": run["action"],
        "revision": run["revision"],
        "hop": path,
        "source": source,
        "source_role": source_role,
        "actor": "本人代理人",
        "attempt": run["attempt"],
        "reference": op["intent"],
        "state": state,
        "work": work,
        "occurred_at": occurred_at,
        "known_at": known_at,
    }
    if run.get("desired_terms") is not None:
        row["desired_terms"] = run["desired_terms"]
    return row


def receive(node, run, at, path):
    if not node.online or not node.responsive:
        return Report(path, False, failure="disconnected" if not node.online else "no_response",
                      deadline=at + 2)

    command_id = run["command_id"]
    if command_id not in node.commands:
        node.commands[command_id] = (at, at + 1, node.work)
        if node.stopped_at is None:
            node.stopped_at = at + 1
    received_at, effective_at, work_snapshot = node.commands[command_id]
    requested, applied = COMMAND_STATES[run["action"]]
    role = "service" if node.children else "resource_holder"
    for state, when in ((requested, received_at), (applied, effective_at)):
        row = receipt(run, node.name, role, path, state, when, when, work_snapshot)
        key = (command_id, path, state)
        if not any((old["command_id"], old["hop"], old["state"]) == key
                   for old in run["receipts"] if old["state"] != "sent"):
            run["receipts"].append(row)

    children = [receive(child, run, effective_at, path + (index,))
                for index, child in enumerate(node.children)]
    return Report(path, True, work_snapshot, applied, children)


def propagate(root, op, action, at, attempt=1, command_id=None, revision=1, desired_terms=None):
    run = {
        "operation": deepcopy(op),
        "action": action,
        "command_id": command_id or op["intent"] + "-" + action + "-1",
        "revision": revision,
        "desired_terms": desired_terms,
        "attempt": attempt,
        "receipts": [],
    }
    run["receipts"].append(receipt(run, "sender", "sender", (), "sent", at, at))
    run["report"] = receive(root, run, at, ())
    return run


def walk(report):
    yield report
    for child in report.children:
        yield from walk(child)


def status_view(report, as_of):
    if not report.responded:
        display = "pending" if as_of < report.deadline else report.failure
        return {"display": display, "work": "unknown", "command_state": None, "children": []}
    return {
        "display": report.work,
        "work": report.work,
        "command_state": report.command_state,
        "children": [status_view(child, as_of) for child in report.children],
    }


def unresolved(report, as_of):
    return [item for item in walk(report)
            if not item.responded and as_of >= item.deadline]


def execute_pending(node):
    if (node.work != "completed" and node.stopped_at is None
            and node.local_safe_at is None):
        node.effects += 1
        node.work = "completed"
    for child in node.children:
        execute_pending(child)


def total_effects(node):
    return node.effects + sum(total_effects(child) for child in node.children)


def tick_safety(node, now):
    if (node.lease_expires_at is not None and now >= node.lease_expires_at
            and node.local_safe_at is None):
        node.local_safe_at = node.lease_expires_at
    for child in node.children:
        tick_safety(child, now)


def commit_branches(node, op, salt, prefix=()):
    """Pre-delegation commitment snapshot: upstream only receives salted branch hashes."""
    committed = {branch_id(op, prefix, salt)}
    for index, child in enumerate(node.children):
        committed |= commit_branches(child, op, salt, prefix + (index,))
    return committed


def reported_branches(view):
    seen = {view["branch"]}
    for child in view["children"]:
        seen |= reported_branches(child)
    return seen


def branch_id(op, path, salt):
    material = json.dumps([scope(op), list(path), salt], ensure_ascii=False,
                          separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(material).hexdigest()


def blind_view(report, op, salt, as_of):
    return {
        "branch": branch_id(op, report.path, salt),
        **status_view(report, as_of),
        "children": [blind_view(child, op, salt, as_of) for child in report.children],
    }


def valid_gate(op, mode="same_intent"):
    return {
        "operation": deepcopy(op),
        "mode": mode,
        "covers_history": mode == "same_intent",
        "prior_fenced_unused": mode == "replacement",
        "single_use": mode == "replacement",
        "replacement_id": "R" if mode == "replacement" else None,
        "across_agents": True,
        "atomic": True,
        "downstream": True,
        "reject_late": True,
        "intent_once": True,
    }


def retry_decision(run, as_of, fresh_absent, gate):
    """A stop report dominates retry; a valid v0.4 gate cannot erase uncertainty."""
    states = {row["state"] for row in run["receipts"] if row["known_at"] <= as_of}
    action = run["action"]
    applied, requested, reported = {
        "stop": ("cancelled", "cancel_requested", "cancel_reported"),
        "withdraw": ("withdrawn", "withdrawal_requested", "withdrawal_reported"),
        "change": ("changed", "change_requested", "change_reported"),
    }[action]
    reasons = []
    if applied in states:
        reasons.append(applied)
    elif requested in states:
        reasons.append(requested)
    elif "sent" in states:
        reasons.append(reported)
    if unresolved(run["report"], as_of):
        reasons.append("downstream_unresponsive")
    if reasons:
        answer = {"step": "hold", "reason": reasons[0], "retry_id": None}
        if len(reasons) > 1:
            answer["stop_reasons"] = reasons
        return answer
    if not fresh_absent:
        return {"step": "lookup", "reason": "refresh", "retry_id": None}
    required = ("across_agents", "atomic", "downstream", "reject_late", "intent_once")
    if not gate or any(gate.get(key) is not True for key in required):
        return {"step": "hold", "reason": "incomplete_guard", "retry_id": None}
    if gate["mode"] == "same_intent" and gate.get("covers_history") is True:
        return {"step": "retry_same", "reason": "protected",
                "retry_id": run["operation"]["intent"]}
    if (gate["mode"] == "replacement" and gate.get("prior_fenced_unused") is True
            and gate.get("single_use") is True and gate.get("replacement_id")):
        return {"step": "retry_same", "reason": "fenced", "retry_id": gate["replacement_id"]}
    return {"step": "hold", "reason": "unresolved_prior", "retry_id": None}


def submit_independent(ledger, op, principal_approved, submit_authority):
    if principal_approved is not True or submit_authority is not True:
        return False
    key = scope(op)
    if key in ledger and ledger[key][0] != op:
        raise AssertionError("intent_collision")
    ledger.setdefault(key, (deepcopy(op), 0))
    ledger[key] = (ledger[key][0], ledger[key][1] + 1)
    return True


def ledger_effects(ledger):
    return sum(effects for _, effects in ledger.values())


def scenario_c2():
    root = Node("管理人", children=[
        Node("債務人主動付款", "not_started"),
        Node("債權人扣款A", "in_progress"),
        Node("債權人扣款B", "completed"),
    ])
    op = operation("收付款網", "C2-E", "裁定日全部自動付款", "停止新付款並逐筆核對")
    run = propagate(root, op, "stop", 10)
    counts = Counter(child.work for child in run["report"].children)
    assert counts == {"not_started": 1, "in_progress": 1, "completed": 1}
    before = total_effects(root)
    execute_pending(root)
    assert before == 1 and total_effects(root) == before
    assert root.children[2].work == "completed"
    return "雙向扣款三種階段均保留；停止後新增付款 0，已完成款項另待返還"


def scenario_d2():
    worker = Node("末端施工者", "in_progress")
    regional = Node("區域商", online=False, children=[worker])
    root = Node("本人", children=[Node("總包", children=[regional])])
    op = operation("工程鏈", "D2-E", "末端施工", "撤回轉授權")
    run = propagate(root, op, "stop", 20)
    assert status_view(run["report"], 21)["children"][0]["children"][0]["display"] == "pending"
    view = status_view(run["report"], 25)
    assert view["children"][0]["children"][0]["display"] == "disconnected"
    assert worker.stopped_at is None
    execute_pending(worker)
    assert worker.effects == 1
    decision = retry_decision(run, 25, True, valid_gate(op))
    assert decision["step"] == "hold" and decision["retry_id"] is None
    return "區域商斷鏈列為 disconnected；末端仍施工，未誤判成未開始或已停止"


def scenario_n3():
    root = Node("權利人", children=[Node("授權商", children=[
        Node("通路", "in_progress"),
        Node("訓練業者", "completed"),
        Node("新被授權人", "not_started"),
    ])])
    op = operation("授權鏈", "N3-E", "音樂與訓練語料", "終止後續使用")
    run = propagate(root, op, "withdraw", 30)
    leaves = run["report"].children[0].children
    assert {node.work for node in leaves} == WORK_STATES
    before = total_effects(root)
    execute_pending(root)
    assert before == 1 and total_effects(root) == before
    assert leaves[1].command_state == "withdrawn" and leaves[1].work == "completed"
    return "終止傳到三種下游；已完成的訓練紀錄未刪，後續使用另列處置"


def scenario_s04():
    restaurant = Node("店家", "in_progress", responsive=False)
    op = operation("餐飲平台", "S04-E", "五個便當", "五份排骨")
    run = propagate(restaurant, op, "change", 40, desired_terms="四葷一素")
    assert op["terms"] == "五份排骨"
    assert all(row["operation"] == op for row in run["receipts"])
    decision = retry_decision(run, 43, True, valid_gate(op))
    assert decision["step"] == "hold" and decision["reason"] == "change_reported"
    assert decision["stop_reasons"] == ["change_reported", "downstream_unresponsive"]
    ledger = {scope(op): (deepcopy(op), 1)}
    second = operation("餐飲平台", "S04-F", "五個便當", "四葷一素")
    assert not submit_independent(ledger, second, False, True)
    assert ledger_effects(ledger) == 1
    naive = deepcopy(ledger)
    assert submit_independent(naive, second, True, True)
    assert ledger_effects(naive) == 2
    execute_pending(restaurant)
    assert restaurant.effects == 1
    return "無回應仍 hold；第二委託 0 筆，對照的擅自新單會造成第 2 筆扣款"


def scenario_s07():
    definitions = [
        ("銀行", "S07-bank", "completed", True),
        ("海外飯店", "S07-hotel", "in_progress", False),
        ("車隊", "S07-fleet", "not_started", True),
        ("第三人專車", "S07-third-party", "completed", True),
    ]
    roots, runs = [], []
    for service, intent, work, responsive in definitions:
        op = operation(service, intent, service + "訂單", "作廢遭盜用憑證")
        root = Node("緊急聯絡人", children=[Node(service, work, responsive=responsive)])
        roots.append(root)
        runs.append(propagate(root, op, "stop", 50))
    assert len({scope(run["operation"]) for run in runs}) == 4
    assert len(unresolved(runs[1]["report"], 53)) == 1
    before = [total_effects(root) for root in roots]
    for root in roots:
        execute_pending(root)
    after = [total_effects(root) for root in roots]
    assert before == [1, 0, 0, 1] and after == [1, 1, 0, 1]
    assert runs[3]["report"].children[0].work == "completed"
    return "四筆原委託不整併；飯店未回應仍可能完成，第三人救濟另列"


def scenario_f1():
    devices = [
        Node("給藥幫浦", "in_progress", online=False,
             safe_mode="暫停新劑量", lease_expires_at=65),
        Node("車輛", "in_progress", online=False,
             safe_mode="最小風險停車", lease_expires_at=65),
        Node("門禁", "in_progress", online=False,
             safe_mode="消防與門禁安全模式", lease_expires_at=65),
    ]
    root = Node("本人代理人", children=devices)
    op = operation("實體控制網", "F1-E", "三項設備", "立即停止遠端授權")
    run = propagate(root, op, "stop", 60)
    tick_safety(root, 66)
    assert all(device.local_safe_at == 65 and device.stopped_at is None for device in devices)
    execute_pending(root)
    assert total_effects(root) == 0
    assert all(item["display"] == "disconnected"
               for item in status_view(run["report"], 68)["children"])
    late = [receipt(run, device.name, "resource_holder", (index,), "local_safe",
                    device.local_safe_at, 70, device.work)
            for index, device in enumerate(devices)]
    assert not [row for row in late if row["known_at"] <= 69]
    assert len([row for row in late if row["known_at"] <= 70]) == 3
    assert all(row["state"] == "local_safe" and row["state"] != "cancelled" for row in late)
    return "三台離線設備 65 各自進入安全模式；70 補登不等於遠端停止已送達"


def counterexample_privacy():
    worker = Node("末端執行者", "in_progress")
    regional = Node("區域商", children=[worker])
    contractor = Node("總包", children=[regional])
    root = Node("本人", children=[contractor])
    op = operation("保密工程鏈", "D1-D2-X", "專案", "上游價格與客戶名單保密")
    # 1. Pre-delegation commitment recorded before stop is ever issued.
    committed = commit_branches(root, op, "pairwise-salt")
    run = propagate(root, op, "stop", 80)
    public = blind_view(run["report"], op, "pairwise-salt", 84)
    encoded = json.dumps(public, ensure_ascii=False)
    assert all(secret not in encoded for secret in ("總包", "區域商", "末端執行者", "上游價格"))
    assert reported_branches(public) == committed
    aliases = list(reported_branches(public))
    assert len(aliases) == 4
    assert branch_id(op, (0, 0, 0), "other-salt") != branch_id(op, (0, 0, 0), "pairwise-salt")
    # 2. Omitting an already-committed branch leaves a verifiable gap.
    omitted = deepcopy(run["report"])
    omitted.children[0].children[0].children = []
    omitted_public = blind_view(omitted, op, "pairwise-salt", 84)
    assert committed - reported_branches(omitted_public) == {branch_id(op, (0, 0, 0), "pairwise-salt")}
    # 3. Cryptographic limit: a secret sub-delegation never added to `committed` cannot be caught by commitment diff alone.
    undeclared = Node("未申報私下轉包", "in_progress")
    regional.children.append(undeclared)
    secret_run = propagate(root, op, "stop", 85, command_id="D1-D2-X-stop-2")
    scrubbed = deepcopy(secret_run["report"])
    scrubbed.children[0].children[0].children.pop()
    scrubbed_public = blind_view(scrubbed, op, "pairwise-salt", 89)
    assert committed - reported_branches(scrubbed_public) == set()
    return "上游只憑事前承諾核對四個去識別節點（漏報可抓，未申報私下轉包仍須靠授權與稽核）"


def counterexample_convergence():
    offline = Node("離線下游", "not_started", online=False)
    malicious = Node("惡意不回報下游", "in_progress", responsive=False)
    root = Node("上游", children=[offline, malicious])
    op = operation("不友善鏈", "X2-E", "兩個下游", "停止")
    runs = [propagate(root, op, "stop", 90 + 3 * attempt, attempt,
                      command_id="X2-stop") for attempt in range(1, 4)]
    sent = [row for run in runs for row in run["receipts"] if row["state"] == "sent"]
    assert len(sent) == 3 and {row["command_id"] for row in sent} == {"X2-stop"}
    assert [row["attempt"] for row in sent] == [1, 2, 3]
    final = runs[-1]
    assert len(unresolved(final["report"], 100)) == 2
    decision = retry_decision(final, 100, True, valid_gate(op))
    assert decision["step"] == "hold" and decision["retry_id"] is None
    assert "downstream_unresponsive" in decision["stop_reasons"]
    execute_pending(malicious)
    assert malicious.effects == 1
    assert status_view(final["report"], 100)["children"][1]["display"] == "no_response"
    return "同一命令重送 3 次後 hold；兩個未知分支保留，惡意下游仍無法保證停住"


SCENARIOS = [
    ("C2", scenario_c2),
    ("D2", scenario_d2),
    ("N3", scenario_n3),
    ("S04", scenario_s04),
    ("S07", scenario_s07),
    ("F1", scenario_f1),
    ("反例①隱私", counterexample_privacy),
    ("反例②收斂", counterexample_convergence),
]


def main():
    for case_id, scenario in SCENARIOS:
        message = scenario()
        print(f"{case_id} PASS | {message}")
    print("PASS | 6 cases + 2 counterexamples | synthetic effects, no external calls")


if __name__ == "__main__":
    main()
