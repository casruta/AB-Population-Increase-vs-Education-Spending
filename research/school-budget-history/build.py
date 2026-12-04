"""Build annual Alberta school operating vote data from pinned official extracts."""
import csv
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent

def read(name):
    with (HERE / name).open(newline="") as f:
        return list(csv.DictReader(f))

cpi_rows = read("alberta-cpi-monthly.csv")
cpi = {r["month"]: D(r["cpi_all_items_2002_100"]) for r in cpi_rows}
assert len(cpi) == len(cpi_rows) == 252

def fiscal_cpi(y):
    months = [f"{y}-{m:02}" for m in range(4, 13)]
    months += [f"{y+1}-{m:02}" for m in range(1, 4)]
    available = [cpi[m] for m in months if m in cpi]
    return sum(available) / 12 if len(available) == 12 else None

def growth(x, y):
    return (y / x - 1) * 100

def fmt(x):
    return "" if x is None else f"{x:.6f}"

data = read("budget-source.csv")
assert [int(r["fiscal_year_start"]) for r in data] == list(range(2006, 2027))
last = None
output = []
for source in data:
    y = int(source["fiscal_year_start"])
    cur = D(source["estimate_cad_thousands"]) / 1000
    prior = D(source["prior_comparable_budget_cad_thousands"]) / 1000
    now_cpi, prev_cpi = fiscal_cpi(y), fiscal_cpi(y-1)
    assert prev_cpi is not None and (now_cpi is None) == (y == 2026)
    rate = now_cpi / prev_cpi if now_cpi is not None else None
    required = prior * rate if rate is not None else None
    gap = cur - required if required is not None else None
    output.append(dict(
        fiscal_year=f"{y}-{str(y+1)[-2:]}",
        estimate_nominal_cad_m=fmt(cur),
        prior_budget_as_shown_same_edition_cad_m=fmt(prior),
        prior_budget_as_originally_shown_in_this_series_cad_m=fmt(last),
        prior_baseline_changed_vs_previous_row=("" if last is None else "yes" if prior != last else "no"),
        nominal_change_cad_m=fmt(cur-prior),
        nominal_change_pct=fmt(growth(prior, cur)),
        alberta_fiscal_cpi_index=fmt(now_cpi),
        alberta_fiscal_inflation_pct=fmt(growth(prev_cpi, now_cpi)) if rate is not None else "",
        inflation_break_even_cad_m=fmt(required),
        inflation_increment_cad_m=fmt(required-prior) if required is not None else "",
        above_below_inflation_break_even_cad_m=fmt(gap),
        real_change_pct=fmt(growth(required, cur)) if required is not None else "",
        outcome=("full_fiscal_cpi_not_available" if gap is None else "kept_pace" if gap==0 else
                 "above_inflation" if gap>0 else "below_inflation"),
        program_line=source["program_line"],
        budget_edition=source["budget_edition"],
        source_url=source["source_url"],
        source_pdf_page=source["pdf_page"],
    ))
    last = cur
with (HERE / "school-operating-vote.csv").open("w", newline="") as f:
    w = csv.DictWriter(f, output[0].keys(), lineterminator="\n")
    w.writeheader()
    w.writerows(output)
