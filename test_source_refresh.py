import contextlib
import copy
import hashlib
import io
import json
import unittest

from check_source_refresh import MANIFEST, compare, main


class SourceRefreshTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.retained = cls.manifest["retained"]

    def case(self, name):
        return copy.deepcopy(self.manifest["review_cases"][name])

    def test_retained_observations_compare_identically(self):
        self.assertEqual(compare(self.retained, self.retained), [])

    def test_enrolment_drift_reports_value_and_source_vintage(self):
        changes = compare(self.retained, self.case("enrolment-refresh"))
        self.assertIn("matched_school_enrolment 2025-26: 754880 -> 754896 students", changes)
        self.assertTrue(any("2026-02-05" in row and "2026-10-16" in row for row in changes))
        self.assertTrue(any("sha256" in row for row in changes))

    def test_forecast_cannot_replace_actual(self):
        with self.assertRaisesRegex(ValueError, "rejected status 'forecast'.*actual"):
            compare(self.retained, self.case("forecast-substitution"))

    def test_non_official_url_is_rejected(self):
        candidate = self.case("enrolment-refresh")
        candidate[0]["source"]["url"] = "https://www.alberta.ca.example.com/figures"
        with self.assertRaisesRegex(ValueError, "not an approved official"):
            compare(self.retained, candidate)

    def test_missing_locator_is_rejected(self):
        candidate = self.case("enrolment-refresh")
        del candidate[0]["source"]["locator"]
        with self.assertRaisesRegex(ValueError, "missing publisher, URL, locator, or vintage"):
            compare(self.retained, candidate)

    def test_no_comparison_across_periods(self):
        candidate = self.case("enrolment-refresh")
        candidate[0]["period"] = "2026-27"
        with self.assertRaisesRegex(ValueError, "no retained observation"):
            compare(self.retained, candidate)

    def test_cli_fixture_never_changes_the_manifest(self):
        before = hashlib.sha256(MANIFEST.read_bytes()).hexdigest()
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main(["--case", "enrolment-refresh"]), 1)
        self.assertIn("No files were changed.", out.getvalue())
        self.assertEqual(before, hashlib.sha256(MANIFEST.read_bytes()).hexdigest())
        with contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(main(["--case", "forecast-substitution"]), 2)
        self.assertIn("rejected status", err.getvalue())


if __name__ == "__main__":
    unittest.main()
