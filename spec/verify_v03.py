"""Offline reference evaluator for AI Socket Data Custody and Portability v0.3.

Copyright (c) 2026 Ian Chou (ianTPE). AI Socket Original Research. Licensed under CC BY-NC-ND 4.0.
"""

import argparse
import json
from pathlib import Path

VECTORS = Path(__file__).with_name("test-vectors-v0.3.json")
MAX_INTEGER = 2**53 - 1


def require(ok, message):
    if not ok:
        raise ValueError(message)


def parse_json(text):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, f"duplicate key: {key}")
            result[key] = value
        return result

    def bad_number(token):
        raise ValueError(f"not an integer: {token}")

    return json.loads(text, object_pairs_hook=unique, parse_float=bad_number, parse_constant=bad_number)


def fields(row, names):
    require(isinstance(row, dict) and set(row) == set(names.split()), f"expected fields: {names}")


def identifier(value):
    require(isinstance(value, str) and value.isascii() and value.isprintable()
            and value and " " not in value, "expected a nonempty printable ASCII identifier without spaces")


def number(value, minimum=0):
    require(type(value) is int and minimum <= value <= MAX_INTEGER, "invalid time or version")


def operation(row):
    for key in ("actor", "object", "purpose"):
        identifier(row[key])
    require(row["action"] in ("store", "read", "use", "present"), "invalid action")
    if row["action"] == "present":
        identifier(row["recipient"])
    else:
        require(row["recipient"] is None, "unexpected recipient")


def access(query, context):
    fields(query, "type at actor object action purpose recipient")
    number(query["at"])
    operation(query)
    fields(context, "current_revision grants")
    revision = context["current_revision"]
    if revision is not None:
        number(revision, 1)
    grants = context["grants"]
    require(isinstance(grants, list), "expected grants array")
    seen = {}
    for grant in grants:
        fields(grant, "id revision actor object action purpose recipient from until revoked_at")
        identifier(grant["id"])
        operation(grant)
        number(grant["revision"], 1)
        number(grant["from"])
        number(grant["until"])
        require(grant["from"] < grant["until"], "empty grant interval")
        if grant["revoked_at"] is not None:
            number(grant["revoked_at"])
        require(seen.setdefault(grant["id"], grant) == grant, "inconsistent grant ID")

    # Only an independently established revision can authorize a restored record.
    if revision is None:
        return {"outcome": "suspended", "basis": []}
    at = query["at"]
    matching = sorted(g["id"] for g in seen.values()
                      if g["revision"] == revision and g["from"] <= at < g["until"]
                      and (g["revoked_at"] is None or at < g["revoked_at"])
                      and all(query[k] == g[k] for k in ("actor", "object", "action", "purpose", "recipient")))
    return {"outcome": "permitted" if matching else "refused", "basis": matching}


def recovery(query, context):
    fields(query, "type object holder")
    identifier(query["object"])
    identifier(query["holder"])
    fields(context, "confirmed_version copies")
    confirmed = context["confirmed_version"]
    if confirmed is not None:
        number(confirmed, 1)
    require(isinstance(context["copies"], list), "expected copies array")
    versions = []
    for row in context["copies"]:
        fields(row, "object holder version restored")
        identifier(row["object"])
        identifier(row["holder"])
        number(row["version"], 1)
        require(type(row["restored"]) is bool, "expected a restore result")
        if row["restored"] and row["object"] == query["object"] and row["holder"] == query["holder"]:
            versions.append(row["version"])
    version = max(versions, default=None)
    if version is None:
        result = "unproven"
    elif confirmed is None or version > confirmed:
        result = "unconfirmed"
    elif version < confirmed:
        result = "behind"
    else:
        result = "matched"
    return {"outcome": result, "version": version}


def review(query, context):
    fields(query, "type agent custodian")
    identifier(query["agent"])
    identifier(query["custodian"])
    fields(context, "controllers")
    require(isinstance(context["controllers"], list), "expected controllers array")
    owners = {}
    for entry in context["controllers"]:
        fields(entry, "provider controller")
        identifier(entry["provider"])
        identifier(entry["controller"])
        owners.setdefault(entry["provider"], set()).add(entry["controller"])
    a, b = query["agent"], query["custodian"]
    if a == b or a in owners.get(b, ()) or b in owners.get(a, ()) or owners.get(a, set()) & owners.get(b, set()):
        return {"outcome": "shared_control"}
    if a not in owners or b not in owners:
        return {"outcome": "undisclosed"}
    return {"outcome": "no_match"}


def evaluate(value):
    fields(value, "query context")
    query = value["query"]
    require(isinstance(query, dict), "expected query")
    kind = query.get("type")
    identifier(kind)
    functions = {"access": access, "recovery": recovery, "review": review}
    require(kind in functions, "unknown query")
    return functions[kind](query, value["context"])


def verify_suite(path=VECTORS):
    suite = parse_json(Path(path).read_text(encoding="utf-8"))
    require(suite["version"] == "0.3" and suite["cases"] and suite["malformed"], "wrong or empty suite")
    ids = set()
    for item in suite["cases"] + suite["malformed"]:
        require(item["id"] not in ids, "duplicate test ID")
        ids.add(item["id"])
    for item in suite["cases"]:
        sample = item["input"]
        # Check the published answer, then repeat and reverse the evidence.
        for context in (sample["context"], {k: v[::-1] + v if isinstance(v, list) else v
                                            for k, v in sample["context"].items()}):
            actual = evaluate({**sample, "context": context})
            require(json.dumps(actual, sort_keys=True) == json.dumps(item["expected"], sort_keys=True),
                    f"{item['id']}: {actual}")
    for item in suite["malformed"]:
        try:
            evaluate(parse_json(item["input_text"]) if "input_text" in item else item["input"])
        except ValueError:
            continue
        raise ValueError(f"{item['id']}: malformed input accepted")
    print(f"AI Socket v0.3 Python PASS | {len(suite['cases'])} cases + reversed repetitions | "
          f"{len(suite['malformed'])} malformed inputs rejected")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("vectors", nargs="?", type=Path, default=VECTORS)
    try:
        verify_suite(parser.parse_args().vectors)
    except (ValueError, OSError) as error:
        raise SystemExit(f"v0.3 FAIL: {error}")
