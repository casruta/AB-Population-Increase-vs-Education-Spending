"""Read-only comparison of reviewed government-source observations."""

import argparse
from datetime import date
import json
import math
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

MANIFEST = Path(__file__).with_name("docs") / "research" / "source_provenance.json"
PUBLISHERS = {
    "Government of Alberta": {"www.alberta.ca", "open.alberta.ca"},
    "Statistics Canada": {"www150.statcan.gc.ca", "www.statcan.gc.ca"},
}
POLICY = {
    "education_expense": ("CAD millions", {"actual"}),
    "population_fiscal_mean": ("persons", {"estimate"}),
    "cpi_fiscal_mean": ("CPI index (2002=100)", {"published"}),
    "cpi_school_mean": ("CPI index (2002=100)", {"published"}),
    "school_operating_allocation": ("CAD", {"revised_allocation"}),
    "matched_school_enrolment": ("students", {"preliminary", "final"}),
}


def index_records(records):
    if not isinstance(records, list) or not records:
        raise ValueError("expected a non-empty list of records")
    index = {}
    for record in records:
        if not isinstance(record, dict):
            raise ValueError("each record must be an object")
        series, period = record.get("series"), record.get("period")
        if not isinstance(series, str) or series not in POLICY:
            raise ValueError(f"unknown series: {series!r}")
        if not isinstance(period, str) or not re.fullmatch(r"\d{4}-\d{2}", period):
            raise ValueError(f"{series}: period must be YYYY-YY")
        if (int(period[:4]) + 1) % 100 != int(period[5:]):
            raise ValueError(f"{series}: invalid year pair {period}")
        key = (series, period)
        if key in index:
            raise ValueError(f"duplicate observation: {series} {period}")
        unit, statuses = POLICY[series]
        if record.get("unit") != unit:
            raise ValueError(f"{series} {period}: expected unit {unit!r}")
        if not isinstance(record.get("status"), str) or record["status"] not in statuses:
            raise ValueError(
                f"{series} {period}: rejected status {record.get('status')!r}; "
                f"expected one of {', '.join(sorted(statuses))}"
            )
        value = record.get("value")
        if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
            raise ValueError(f"{series} {period}: expected a positive finite value")
        if unit == "students" and type(value) is not int:
            raise ValueError(f"{series} {period}: expected an integer headcount")
        source = record.get("source")
        if not isinstance(source, dict) or any(
            not isinstance(source.get(field), str) or not source[field].strip()
            for field in ("publisher", "url", "locator", "date", "date_kind")
        ):
            raise ValueError(f"{series} {period}: missing publisher, URL, locator, or vintage")
        url = urlsplit(source["url"])
        if url.scheme != "https" or url.netloc not in PUBLISHERS.get(source["publisher"], set()):
            raise ValueError(f"{series} {period}: source is not an approved official HTTPS publisher")
        try:
            if date.fromisoformat(source["date"]).isoformat() != source["date"]:
                raise ValueError
        except ValueError:
            raise ValueError(f"{series} {period}: source date must be YYYY-MM-DD") from None
        if source["date_kind"] not in {"release", "schedule_date", "catalogue_upload", "retrieval"}:
            raise ValueError(f"{series} {period}: invalid source date kind")
        digest = source.get("sha256")
        if digest is not None and (not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest)):
            raise ValueError(f"{series} {period}: malformed SHA-256")
        index[key] = record
    return index


def compare(retained, candidate):
    old, new = index_records(retained), index_records(candidate)
    changes = []
    for key, record in new.items():
        label = " ".join(key)
        if key not in old:
            raise ValueError(f"{label}: no retained observation for this period")
        prior = old[key]
        if prior["value"] != record["value"]:
            changes.append(f"{label}: {prior['value']} -> {record['value']} {prior['unit']}")
        if prior["status"] != record["status"]:
            changes.append(f"{label}: status {prior['status']} -> {record['status']}")
        for field in ("publisher", "url", "locator", "date", "date_kind", "sha256"):
            before, after = prior["source"].get(field), record["source"].get(field)
            if before != after:
                changes.append(f"{label}: source {field} {before!r} -> {after!r}")
    return changes


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group(required=True)
    options.add_argument("--candidate", type=Path, help="local JSON list of reviewed observations")
    options.add_argument("--case", choices=("enrolment-refresh", "forecast-substitution"),
                         help="compare an example official source against the retained version")
    args = parser.parse_args(argv)
    try:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        if manifest["schema_version"] != 1:
            raise ValueError("unsupported provenance schema version")
        candidate = (json.loads(args.candidate.read_text(encoding="utf-8")) if args.candidate
                     else manifest["review_cases"][args.case])
        retained = manifest["retained"]
        if args.case == "enrolment-refresh":
            historical = manifest["historical_enrolment"]
            # Replay the reviewed revision without treating the old value as current.
            retained = [
                historical if (record["series"], record["period"]) ==
                (historical["series"], historical["period"]) else record
                for record in retained
            ]
        changes = compare(retained, candidate)
    except (OSError, KeyError, TypeError, ValueError) as exc:
        print(f"Comparison rejected: {exc}", file=sys.stderr)
        return 2
    if changes:
        print("\n".join(changes))
        print("Changes require review. No files were changed.")
        return 1
    print("No observed changes. No files were changed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
