"""Rebuild the README's fiscal spending and population charts from retained data."""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.ticker import StrMethodFormatter
import pandas as pd

from report_analysis import GRAY, NAVY, REPORT_STYLE, ROOT


CPI_2025 = 172.2
MIGRATION_COMPONENTS = [
    "Net international migration",
    "Net interprovincial migration",
    "Natural increase",
]


def _population(path):
    rows = pd.read_csv(path, usecols=["REF_DATE", "GEO", "VECTOR", "VALUE"])
    alberta = rows.loc[rows.GEO.eq("Alberta") & rows.VECTOR.eq("v15")].copy()
    alberta["month"] = alberta["REF_DATE"].str.slice(0, 7)
    if alberta["month"].duplicated().any():
        raise ValueError(f"Population quarters must be unique in {path.name}")
    return alberta.set_index("month")["VALUE"].sort_index()


def _complete_average(series, months, label):
    observations = pd.to_numeric(series.reindex(months), errors="raise")
    if observations.isna().any() or not observations.between(0, float("inf"), inclusive="neither").all():
        raise ValueError(f"Missing or invalid observations for {label}")
    return observations.mean()


def load_fiscal_expenses(root=ROOT):
    """Match fiscal expenses with four quarterly populations and 12 CPI observations."""
    fiscal = pd.read_csv(root / "data/latest/fiscal_expense_actuals.csv").sort_values("year")
    if fiscal.year.tolist() != list(range(2018, 2026)):
        raise ValueError("Fiscal expenses require one observation per year from 2018 to 2025")
    for column in ("education_actual_cad_millions", "primary_secondary_cad_millions"):
        if not fiscal[column].between(0, float("inf"), inclusive="neither").all():
            raise ValueError(f"{column} requires a positive amount in each year")
    if not fiscal.primary_secondary_status.isin(["published", "revised", "preliminary"]).all():
        raise ValueError("Unrecognized Statistics Canada expense status")

    archive = _population(root / "data/raw/shared/population-17100009-archive/17100009.csv")
    revised = _population(root / "docs/research/migration/17100009-alberta.csv")
    population = pd.concat([archive.loc[archive.index < revised.index.min()], revised])

    monthly = pd.read_csv(root / "data/latest/alberta_monthly_cpi.csv")
    if not (
        monthly.GEO.eq("Alberta")
        & monthly["Products and product groups"].eq("All-items")
        & monthly.VECTOR.eq("v41692327")
    ).all():
        raise ValueError("Use Alberta all-items CPI, vector v41692327")
    if monthly["REF_DATE"].duplicated().any():
        raise ValueError("Fiscal CPI months must be unique")
    cpi = monthly.set_index("REF_DATE")["VALUE"]

    quarter_months = [
        [f"{year}-04", f"{year}-07", f"{year}-10", f"{year + 1}-01"]
        for year in fiscal.year
    ]
    fiscal["period"] = [f"{year}–{(year + 1) % 100:02d}" for year in fiscal.year]
    fiscal["average_population"] = [
        _complete_average(population, months, f"population starting {months[0]}")
        for months in quarter_months
    ]
    fiscal["fiscal_cpi"] = [
        _complete_average(
            cpi, pd.period_range(f"{year}-04", periods=12, freq="M").astype(str), f"CPI starting {year}-04"
        )
        for year in fiscal.year
    ]
    fiscal["education_nominal_per_resident"] = fiscal.education_actual_cad_millions * 1e6 / fiscal.average_population
    fiscal["education_2025_dollars_per_resident"] = fiscal.education_nominal_per_resident * CPI_2025 / fiscal.fiscal_cpi
    fiscal["primary_secondary_nominal_per_resident"] = fiscal.primary_secondary_cad_millions * 1e6 / fiscal.average_population
    fiscal["primary_secondary_2025_dollars_per_resident"] = (
        fiscal.primary_secondary_nominal_per_resident * CPI_2025 / fiscal.fiscal_cpi
    )
    for measure in ("education_nominal", "education_2025_dollars", "primary_secondary_2025_dollars"):
        values = fiscal[f"{measure}_per_resident"]
        fiscal[f"{measure}_index"] = 100 * values / values.iloc[0]
    return fiscal.reset_index(drop=True)


def load_population_components(root=ROOT):
    """Return additive July–June components tied to the opening and closing stocks."""
    rows = pd.read_csv(root / "docs/research/migration/annual-all-age.csv").sort_values("period")
    if rows.period.tolist() != [f"{year}/{year + 1}" for year in range(2021, 2026)]:
        raise ValueError("Population chart requires the five reviewed July–June periods")
    components = rows[MIGRATION_COMPONENTS]
    if (
        components.isna().any().any()
        or (components < 0).any().any()
        or not components.sum(axis=1).eq(rows["Population growth"]).all()
        or not (rows.population_end - rows.population_start).eq(rows["Population growth"]).all()
    ):
        raise ValueError("Population components must add up to the change in resident counts")
    return rows


def _figure(title, subtitle):
    fig = Figure(figsize=(10, 4.85))
    fig.text(.045, .92, title, fontsize=22, weight="bold")
    fig.text(.045, .855, subtitle, fontsize=12.5, color=GRAY)
    ax = fig.subplots()
    ax.grid(axis="y", color="#DFE6EB", linewidth=.85)
    ax.set_axisbelow(True)
    ax.tick_params(axis="both", length=0, labelsize=11, pad=8)
    return fig, ax


def _spending_chart(fiscal, target):
    fig, ax = _figure(
        "Education spending per Alberta resident",
        "Index of dollars per resident (2018–19 = 100)",
    )
    fig.subplots_adjust(left=.085, right=.735, top=.792, bottom=.206)
    ax.axhline(100, color="#A2ABB5", linewidth=1.3)
    series = [
        ("education_nominal_index", NAVY, "o", "All education\nCurrent dollars"),
        ("education_2025_dollars_index", "#006C72", "s", "All education\nAfter inflation"),
        ("primary_secondary_2025_dollars_index", "#A34722", "^", "K–12\nAfter inflation"),
    ]
    for column, color, marker, label in series:
        values = fiscal[column]
        is_preliminary = column.startswith("primary_secondary") and fiscal.primary_secondary_status.iloc[-1] == "preliminary"
        displayed = fiscal.iloc[:-1] if is_preliminary else fiscal
        ax.plot(displayed.year, displayed[column], color=color, marker=marker, linewidth=2.8, markersize=5.2)
        if is_preliminary:
            ax.plot(
                fiscal.year.iloc[-2:], values.iloc[-2:], color=color, linestyle="--", linewidth=2.5,
                marker=marker, markevery=[1], markerfacecolor="white", markersize=6.7, markeredgewidth=1.8,
            )
        latest = values.iloc[-1]
        percentage = f"{latest - 100:+.1f}%".replace("-", "−")
        ax.text(fiscal.year.iloc[-1] + .26, latest, f"{percentage}  {label}", va="center",
                fontsize=11.2, color=color, weight="bold", linespacing=1.15, clip_on=False)

    ax.set_xticks(fiscal.year, fiscal.period)
    ax.set_xlim(fiscal.year.iloc[0] - .24, fiscal.year.iloc[-1] + .18)
    ax.set_ylim(75, 110)
    ax.set_yticks([80, 90, 100, 110])
    fig.text(.045, .086, "All education covers schools and post-secondary in Alberta’s annual report.", fontsize=10.2, color=GRAY)
    fig.text(.045, .043, "K–12 uses Statistics Canada’s primary and secondary series. Reference year 2025 is preliminary.", fontsize=10.2, color=GRAY)
    fig.savefig(target, dpi=160)


def _population_chart(rows, target):
    fig, ax = _figure(
        "Alberta’s population growth slowed after 2023–24",
        "Change in residents by component, July through June",
    )
    fig.subplots_adjust(left=.11, right=.965, top=.72, bottom=.183)
    x = range(len(rows))
    bottom = pd.Series(0, index=rows.index)
    labels = ["Net international migration", "Net interprovincial migration", "Births minus deaths"]
    colors = ["#00737A", "#415993", "#D6A348"]
    for column, label, color, hatch in zip(MIGRATION_COMPONENTS, labels, colors, ["", "//", ""]):
        ax.bar(x, rows[column], bottom=bottom, label=label, width=.57,
               color=color, edgecolor="white", linewidth=.65, hatch=hatch)
        bottom += rows[column]
    for position, total in enumerate(rows["Population growth"]):
        ax.text(position, total + 4200, f"{total:,}", ha="center", va="bottom", fontsize=12, weight="bold")

    periods = [f"{period[:4]}–{period[-2:]}" for period in rows.period]
    periods[-1] += "*"
    ax.set_xticks(x, periods)
    ax.set_ylim(0, 240000)
    ax.set_yticks([0, 50000, 100000, 150000, 200000])
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.035), ncols=3, frameon=False, fontsize=11.2)
    fig.text(.045, .051, "* Preliminary for 2025–26. Statistics Canada, September 2026 population estimates.", fontsize=10.2, color=GRAY)
    fig.savefig(target, dpi=160)


@plt.rc_context(REPORT_STYLE)
def build_fiscal_charts(destination):
    fiscal = load_fiscal_expenses()
    migration = load_population_components()
    plots = Path(destination) / "plots"
    plots.mkdir(parents=True, exist_ok=True)
    tables = Path(destination) / "budget_data"
    tables.mkdir(parents=True, exist_ok=True)
    _spending_chart(fiscal, plots / "education_expense_per_resident.png")
    _population_chart(migration, plots / "population_growth_components.png")
    fiscal.to_csv(tables / "education_per_resident.csv", index=False, float_format="%.6f")
