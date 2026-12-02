"""Regression checks for the figures in the population and spending README."""

import unittest

import pandas as pd

from fiscal_charts import _complete_average, load_fiscal_expenses, load_population_components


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
