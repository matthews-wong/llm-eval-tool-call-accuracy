import unittest

from toolcalls.loader import FormatError, parse_cases, parse_runs


class LoaderTest(unittest.TestCase):
    def test_valid_case_gets_defaults(self):
        cases = parse_cases([{"id": "a", "expected": [{"name": "t"}]}])
        self.assertEqual(cases[0]["expected"][0]["mode"], "exact")
        self.assertFalse(cases[0]["ordered"])

    def test_duplicate_id_names_the_id(self):
        raw = [{"id": "a", "expected": []}, {"id": "a", "expected": []}]
        with self.assertRaisesRegex(FormatError, "duplicate case id 'a'"):
            parse_cases(raw)

    def test_bad_mode_is_rejected(self):
        raw = [{"id": "a", "expected": [{"name": "t", "mode": "fuzzy"}]}]
        with self.assertRaisesRegex(FormatError, "mode 'fuzzy'"):
            parse_cases(raw)

    def test_run_for_unknown_case(self):
        with self.assertRaisesRegex(FormatError, "unknown case id 'zzz'"):
            parse_runs([{"id": "zzz", "calls": []}], {"a"})

    def test_non_object_arguments_rejected(self):
        raw = [{"id": "a", "calls": [{"name": "t", "arguments": "city=Oslo"}]}]
        with self.assertRaisesRegex(FormatError, "arguments of 't'"):
            parse_runs(raw, {"a"})


if __name__ == "__main__":
    unittest.main()
