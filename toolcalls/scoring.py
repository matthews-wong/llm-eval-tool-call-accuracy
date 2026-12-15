"""Score one recorded run against one case."""

ORDER_NA = None


def args_match(expected, actual, mode):
    if mode == "subset":
        return all(k in actual and actual[k] == v for k, v in expected.items())
    return expected == actual


def _pair_calls(expected, actual):
    """Greedy pairing by tool name; each actual call is used at most once.

    Returns (pairs, extras) where pairs are (expected_idx, actual_idx) and
    extras are actual indexes left unpaired. Prefers an argument match over a
    name-only match so a correct call is not stolen by an earlier wrong one.
    """
    used = set()
    pairs = {}
    for strict in (True, False):
        for ei, exp in enumerate(expected):
            if ei in pairs:
                continue
            for ai, act in enumerate(actual):
                if ai in used or act["name"] != exp["name"]:
                    continue
                if strict and not args_match(exp["arguments"], act["arguments"], exp["mode"]):
                    continue
                pairs[ei] = ai
                used.add(ai)
                break
    extras = [i for i in range(len(actual)) if i not in used]
    return sorted(pairs.items()), extras


def score_case(case, calls):
    expected = case["expected"]
    pairs, extras = _pair_calls(expected, calls)
    name_hits = len(pairs)
    arg_hits = sum(
        1 for ei, ai in pairs
        if args_match(expected[ei]["arguments"], calls[ai]["arguments"], expected[ei]["mode"])
    )
    ordered_ok = ORDER_NA
    if case["ordered"]:
        actual_positions = [ai for _, ai in pairs]
        ordered_ok = name_hits == len(expected) and actual_positions == sorted(actual_positions)
    extras_ok = case["allow_extra"] or not extras
    passed = (
        name_hits == len(expected)
        and arg_hits == len(expected)
        and ordered_ok is not False
        and extras_ok
    )
    return {
        "id": case["id"],
        "expected": len(expected),
        "name_hits": name_hits,
        "arg_hits": arg_hits,
        "extra_calls": len(extras),
        "ordered": ordered_ok,
        "passed": passed,
    }
