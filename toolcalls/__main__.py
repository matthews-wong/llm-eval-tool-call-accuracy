"""python3 -m toolcalls CASES RUNS [--json] [--min-pass-rate R]"""
import argparse
import json
import sys

from .loader import FormatError, load_json, parse_cases, parse_runs
from .report import render, summarize
from .scoring import score_case

EXIT_BELOW_THRESHOLD = 1
EXIT_BAD_INPUT = 2


def main(argv=None):
    ap = argparse.ArgumentParser(prog="toolcalls", description="Score recorded tool calls against expected calls.")
    ap.add_argument("cases")
    ap.add_argument("runs")
    ap.add_argument("--json", action="store_true", help="print machine-readable results")
    ap.add_argument("--min-pass-rate", type=float, default=0.0, help="exit 1 if the case pass rate is lower")
    args = ap.parse_args(argv)

    try:
        cases = parse_cases(load_json(args.cases))
        runs = parse_runs(load_json(args.runs), {c["id"] for c in cases})
    except (FormatError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_BAD_INPUT

    # A case with no recorded run is scored as if the model made no calls.
    results = [score_case(c, runs.get(c["id"], [])) for c in cases]
    summary = summarize(results)
    if args.json:
        print(json.dumps({"summary": summary, "results": results}, indent=2))
    else:
        print(render(results, summary))
    return EXIT_BELOW_THRESHOLD if summary["passed"] / summary["cases"] < args.min_pass_rate else 0


if __name__ == "__main__":
    sys.exit(main())
