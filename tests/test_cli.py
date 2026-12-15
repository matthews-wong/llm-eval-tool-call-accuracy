import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout

from toolcalls.__main__ import EXIT_BAD_INPUT, EXIT_BELOW_THRESHOLD, main

CASES = "fixtures/cases.json"
RUNS = "fixtures/runs.json"


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


class CliTest(unittest.TestCase):
    def test_fixture_summary_is_stable(self):
        code, out, _ = run(CASES, RUNS, "--json")
        data = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(data["summary"]["cases"], 6)
        self.assertEqual(data["summary"]["passed"], 3)
        failed = sorted(r["id"] for r in data["results"] if not r["passed"])
        self.assertEqual(failed, ["book-then-email", "calc-two-calls", "no-tool-needed"])

    def test_threshold_gate_fails_below_rate(self):
        code, _, _ = run(CASES, RUNS, "--min-pass-rate", "0.9")
        self.assertEqual(code, EXIT_BELOW_THRESHOLD)

    def test_missing_file_is_bad_input(self):
        code, _, err = run("missing.json", RUNS)
        self.assertEqual(code, EXIT_BAD_INPUT)
        self.assertIn("missing.json", err)


if __name__ == "__main__":
    unittest.main()
