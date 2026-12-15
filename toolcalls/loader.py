"""Load and validate cases and recorded runs.

Recorded model output is untrusted: every field is checked before scoring and
errors name the offending case id.
"""
import json

ARG_MODES = ("exact", "subset")


class FormatError(ValueError):
    pass


def _require(cond, message):
    if not cond:
        raise FormatError(message)


def _check_call(call, where):
    _require(isinstance(call, dict), f"{where}: call must be an object, got {type(call).__name__}")
    name = call.get("name")
    _require(isinstance(name, str) and name, f"{where}: call needs a non-empty string 'name'")
    args = call.get("arguments", {})
    _require(isinstance(args, dict), f"{where}: arguments of '{name}' must be an object")
    return {"name": name, "arguments": args, "mode": call.get("mode", "exact")}


def parse_cases(raw):
    _require(isinstance(raw, list) and raw, "cases must be a non-empty list")
    cases, seen = [], set()
    for item in raw:
        _require(isinstance(item, dict), "each case must be an object")
        cid = item.get("id")
        _require(isinstance(cid, str) and cid, "case needs a non-empty string 'id'")
        _require(cid not in seen, f"duplicate case id '{cid}'")
        seen.add(cid)
        expected = item.get("expected")
        _require(isinstance(expected, list), f"case '{cid}': 'expected' must be a list")
        calls = [_check_call(c, f"case '{cid}'") for c in expected]
        for call in calls:
            _require(call["mode"] in ARG_MODES,
                     f"case '{cid}': mode '{call['mode']}' of '{call['name']}' not in {ARG_MODES}")
        cases.append({"id": cid, "expected": calls, "ordered": bool(item.get("ordered", False)),
                      "allow_extra": bool(item.get("allow_extra", False))})
    return cases


def parse_runs(raw, case_ids):
    _require(isinstance(raw, list), "runs must be a list")
    runs = {}
    for item in raw:
        _require(isinstance(item, dict), "each run must be an object")
        cid = item.get("id")
        _require(cid in case_ids, f"run references unknown case id {cid!r}")
        _require(cid not in runs, f"duplicate run for case '{cid}'")
        calls = item.get("calls", [])
        _require(isinstance(calls, list), f"run '{cid}': 'calls' must be a list")
        runs[cid] = [_check_call(c, f"run '{cid}'") for c in calls]
    return runs


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        try:
            return json.load(fh)
        except json.JSONDecodeError as exc:
            raise FormatError(f"{path}: invalid JSON: {exc}") from exc
