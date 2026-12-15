"""Aggregate per-case results and render a table."""

PASS_LABEL = {True: "pass", False: "FAIL"}
ORDER_LABEL = {None: "-", True: "ok", False: "bad"}


def summarize(results):
    total = len(results)
    expected = sum(r["expected"] for r in results)
    return {
        "cases": total,
        "passed": sum(r["passed"] for r in results),
        "expected_calls": expected,
        "name_hits": sum(r["name_hits"] for r in results),
        "arg_hits": sum(r["arg_hits"] for r in results),
        "extra_calls": sum(r["extra_calls"] for r in results),
    }


def _ratio(hits, total):
    return f"{hits}/{total}"


def render(results, summary):
    width = max(len(r["id"]) for r in results)
    lines = [f"{'case':<{width}}  result  names  args  order  extra"]
    for r in results:
        lines.append(
            f"{r['id']:<{width}}  {PASS_LABEL[r['passed']]:<6}  "
            f"{_ratio(r['name_hits'], r['expected']):<5}  {_ratio(r['arg_hits'], r['expected']):<4}  "
            f"{ORDER_LABEL[r['ordered']]:<5}  {r['extra_calls']}"
        )
    lines.append("")
    lines.append(
        f"{summary['passed']}/{summary['cases']} cases passed; "
        f"names {_ratio(summary['name_hits'], summary['expected_calls'])}, "
        f"args {_ratio(summary['arg_hits'], summary['expected_calls'])}, "
        f"extra calls {summary['extra_calls']}"
    )
    return "\n".join(lines)
