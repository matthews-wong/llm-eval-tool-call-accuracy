import unittest

from toolcalls.scoring import score_case


def call(name, mode="exact", **arguments):
    return {"name": name, "arguments": arguments, "mode": mode}


def case(expected, ordered=False, allow_extra=False):
    return {"id": "c", "expected": expected, "ordered": ordered, "allow_extra": allow_extra}


class ScoreCaseTest(unittest.TestCase):
    def test_exact_match_passes(self):
        r = score_case(case([call("get_weather", city="Oslo")]), [call("get_weather", city="Oslo")])
        self.assertTrue(r["passed"])
        self.assertEqual((r["name_hits"], r["arg_hits"]), (1, 1))

    def test_wrong_argument_fails_but_name_counts(self):
        r = score_case(case([call("get_weather", city="Oslo")]), [call("get_weather", city="Rome")])
        self.assertFalse(r["passed"])
        self.assertEqual((r["name_hits"], r["arg_hits"]), (1, 0))

    def test_subset_mode_ignores_extra_arguments(self):
        exp = call("search", mode="subset", q="cats")
        r = score_case(case([exp]), [call("search", q="cats", limit=5)])
        self.assertTrue(r["passed"])

    def test_missing_call_fails(self):
        r = score_case(case([call("a"), call("b")]), [call("a")])
        self.assertFalse(r["passed"])
        self.assertEqual(r["name_hits"], 1)

    def test_extra_call_fails_unless_allowed(self):
        calls = [call("a"), call("b")]
        self.assertFalse(score_case(case([call("a")]), calls)["passed"])
        self.assertTrue(score_case(case([call("a")], allow_extra=True), calls)["passed"])

    def test_order_enforced_only_when_requested(self):
        exp = [call("a"), call("b")]
        swapped = [call("b"), call("a")]
        self.assertTrue(score_case(case(exp), swapped)["passed"])
        r = score_case(case(exp, ordered=True), swapped)
        self.assertFalse(r["passed"])
        self.assertIs(r["ordered"], False)

    def test_correct_call_not_stolen_by_earlier_wrong_one(self):
        exp = [call("fetch", url="x")]
        r = score_case(case(exp, allow_extra=True), [call("fetch", url="y"), call("fetch", url="x")])
        self.assertTrue(r["passed"])

    def test_no_calls_expected_and_none_made_passes(self):
        self.assertTrue(score_case(case([]), [])["passed"])
        self.assertFalse(score_case(case([]), [call("a")])["passed"])


if __name__ == "__main__":
    unittest.main()
