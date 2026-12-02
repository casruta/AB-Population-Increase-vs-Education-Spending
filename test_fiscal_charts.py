"""Regression checks for the figures in the population and spending README."""

import re
import unittest

import pandas as pd

from fiscal_charts import _complete_average, load_fiscal_expenses, load_population_components
from report_analysis import ROOT


class FiscalChartTests(unittest.TestCase):
    def test_fiscal_index_endpoints(self):
        fiscal = load_fiscal_expenses()
        early, recent = fiscal.iloc[0], fiscal.iloc[-1]
        self.assertEqual(early.average_population, 4301173.25)
        self.assertEqual(recent.average_population, 5035320.75)
        self.assertAlmostEqual(recent.fiscal_cpi, 173.05)
        self.assertEqual(recent.education_actual_cad_millions, 18200)
        self.assertEqual(recent.primary_secondary_status, "preliminary")
        for measure, expected in [
            ("education_nominal_index", 104.7039883353),
            ("education_2025_dollars_index", 85.4482562997),
            ("primary_secondary_2025_dollars_index", 79.0175021948),
        ]:
            with self.subTest(measure=measure):
                self.assertEqual(early[measure], 100)
                self.assertAlmostEqual(recent[measure], expected)

    def assert_real_spending_headline(self, markdown, index_change):
        summary = markdown.partition("## Executive summary\n")[2].partition("\n## ")[0]
        matches = re.findall(r"(\d+\.\d% (?:more|less)) after inflation\*\*", summary)
        self.assertEqual(
            len(matches), 1, "Expected one real spending-per-resident claim in the README executive summary"
        )
        direction = "less" if index_change < 0 else "more"
        expected = f"{abs(index_change):.1f}% {direction}"
        actual = matches[0]
        self.assertEqual(
            actual, expected,
            f"README real spending per resident: expected {expected}, found {actual}",
        )

    def test_readme_real_spending_headline_matches_chart_data(self):
        fiscal = load_fiscal_expenses()
        index_change = fiscal.education_2025_dollars_index.iloc[-1] - fiscal.education_2025_dollars_index.iloc[0]
        markdown = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assert_real_spending_headline(markdown, index_change)

    def test_readme_real_spending_headline_rejects_wrong_rounding(self):
        markdown = "## Executive summary\nPer resident, that was **4.7% more in current dollars and 14.7% less after inflation**.\n"
        with self.assertRaisesRegex(AssertionError, r"expected 14\.6% less, found 14\.7% less"):
            self.assert_real_spending_headline(markdown, -14.5517437003)

    def test_missing_month_cannot_be_averaged(self):
        values = pd.Series({"2025-04": 172.1})
        with self.assertRaisesRegex(ValueError, "Missing or invalid observations"):
            _complete_average(values, ["2025-04", "2025-05"], "test CPI")

    def test_migration_bar_totals(self):
        rows = load_population_components()
        self.assertEqual(rows["Population growth"].tolist(), [82058, 174443, 213763, 122836, 76419])
        peak = rows.loc[rows.period.eq("2023/2024")].iloc[0]
        self.assertEqual(peak["Net international migration"], 147593)
        self.assertEqual(peak["Net interprovincial migration"], 48394)
        self.assertEqual(peak["Natural increase"], 17776)


if __name__ == "__main__":
    unittest.main()
