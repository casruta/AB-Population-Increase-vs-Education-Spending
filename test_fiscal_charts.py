"""Regression checks for the figures in the population and spending README."""

import json
import re
import unittest
from urllib.parse import urlsplit

from matplotlib.colors import to_hex, to_rgb
import pandas as pd

from fiscal_charts import (
    CHART_BG, CHART_BLUE, CHART_GOLD, CHART_MUTED, CHART_TEAL, CHART_TEXT,
    _complete_average, _population_figure, _spending_figure,
    load_fiscal_expenses, load_population_components,
)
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

    def test_public_chart_uses_reported_real_dollars_only(self):
        fiscal = load_fiscal_expenses()
        fig = _spending_figure(fiscal)
        ax = fig.axes[0]
        self.assertEqual(len(ax.lines), 1)
        self.assertEqual(list(ax.lines[0].get_xdata()), list(fiscal.year))
        self.assertEqual(list(ax.lines[0].get_ydata()), list(fiscal.education_2025_dollars_per_resident))
        self.assertEqual([label.get_text() for label in ax.texts], ["$4,209", "$3,597"])
        self.assertIn("14.6% below 2018–19", [label.get_text() for label in fig.texts])

    def test_public_charts_share_a_legible_dark_theme(self):
        def luminance(colour):
            channels = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
                        for c in to_rgb(colour)]
            return sum(k * c for k, c in zip((.2126, .7152, .0722), channels))

        for colour in (CHART_TEXT, CHART_MUTED, CHART_TEAL, CHART_BLUE, CHART_GOLD):
            self.assertGreaterEqual((luminance(colour) + .05) / (luminance(CHART_BG) + .05), 4.5)
        for fig in (_spending_figure(load_fiscal_expenses()), _population_figure(load_population_components())):
            ax = fig.axes[0]
            self.assertEqual(to_hex(fig.get_facecolor()), CHART_BG)
            self.assertEqual(to_hex(ax.get_facecolor()), CHART_BG)
            self.assertEqual(to_hex(fig.texts[0].get_color()), CHART_TEXT)
            self.assertTrue(all(to_hex(t.get_color()) == CHART_MUTED for t in ax.get_xticklabels()))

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

    def assert_headline_evidence(self, evidence, fiscal):
        for field in ("claim", "scope", "units", "denominator", "method"):
            self.assertTrue(evidence[field].strip(), f"Missing headline evidence field: {field}")

        for field, hosts in {
            "education_actual_cad_millions": {"open.alberta.ca", "www.alberta.ca"},
            "average_population": {"www150.statcan.gc.ca", "www.statcan.gc.ca"},
            "fiscal_cpi": {"www150.statcan.gc.ca", "www.statcan.gc.ca"},
        }.items():
            source = evidence["sources"][field]
            link = urlsplit(source["url"])
            self.assertTrue(
                link.scheme == "https" and link.netloc in hosts,
                f"{field}: expected an official government HTTPS source",
            )
            for detail in ("locator", "units", "status"):
                self.assertTrue(source[detail].strip(), f"{field}: missing {detail}")
            for endpoint, row in (("baseline", fiscal.iloc[0]), ("latest", fiscal.iloc[-1])):
                self.assertEqual(evidence[endpoint]["period"], row.period)
                self.assertAlmostEqual(
                    evidence[endpoint][field], row[field],
                    msg=f"{endpoint} {field}: evidence does not match retained chart inputs",
                )

        def real_per_resident(endpoint):
            return (endpoint["education_actual_cad_millions"] / endpoint["average_population"]
                    / endpoint["fiscal_cpi"])

        change = 100 * (real_per_resident(evidence["latest"]) / real_per_resident(evidence["baseline"]) - 1)
        self.assertEqual(round(change, 1), evidence["published_percent_change"])
        self.assertAlmostEqual(
            change, fiscal.education_2025_dollars_index.iloc[-1] - fiscal.education_2025_dollars_index.iloc[0]
        )
        return change

    def test_headline_evidence_matches_retained_inputs_and_readme(self):
        evidence = self.load_headline_evidence()
        change = self.assert_headline_evidence(evidence, load_fiscal_expenses())
        self.assert_real_spending_headline((ROOT / "README.md").read_text(encoding="utf-8"), change)

    def test_headline_evidence_rejects_missing_locator(self):
        evidence = self.load_headline_evidence()
        evidence["sources"]["fiscal_cpi"]["locator"] = ""
        with self.assertRaisesRegex(AssertionError, "fiscal_cpi: missing locator"):
            self.assert_headline_evidence(evidence, load_fiscal_expenses())

    def test_headline_evidence_rejects_altered_input(self):
        evidence = self.load_headline_evidence()
        evidence["latest"]["average_population"] += 1
        with self.assertRaisesRegex(AssertionError, "latest average_population: evidence does not match"):
            self.assert_headline_evidence(evidence, load_fiscal_expenses())

    def load_headline_evidence(self):
        path = ROOT / "docs" / "research" / "headline_evidence.json"
        return json.loads(path.read_text(encoding="utf-8"))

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
