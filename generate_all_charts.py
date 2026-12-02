"""Build the publication figures and tables offline and export the current README."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from shutil import copyfile

from analysis import ROOT, build_analysis
from chart_rendering import plans_delivery, resources
from report_analysis import build_current_report
from extended_report import build_extended_report
from fiscal_charts import build_fiscal_charts


def build(destination: Path) -> dict:
    destination = Path(destination).resolve()
    result = build_analysis(ROOT)
    destination.mkdir(parents=True, exist_ok=True)
    tables = destination / "budget_data"
    plots = destination / "plots"
    tables.mkdir(exist_ok=True)
    for key in ("per_learner", "coverage", "demand", "delivery", "population"):
        result[key].to_csv(tables / f"{key}.csv", index=False, float_format="%.6f")
    (tables / "summary.json").write_text(json.dumps(result["summary"], indent=2) + "\n", encoding="utf-8")
    resources(result, "grants", plots)
    resources(result, "expenses", plots)
    plans_delivery(result, plots)
    current = build_current_report(destination)
    build_extended_report(destination)
    build_fiscal_charts(destination)
    if destination != ROOT:
        copyfile(ROOT / "README.md", destination / "README.md")
    result["current_report"] = current
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT,
                        help="Destination for plots and tables (default: repository root); also copies the README to other destinations")
    args = parser.parse_args()
    build(args.output_dir.resolve())
