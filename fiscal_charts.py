"""Rebuild the README's fiscal spending and population charts from retained data."""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.ticker import MultipleLocator, StrMethodFormatter
import pandas as pd

from report_analysis import REPORT_STYLE, ROOT


# Shared theme for the figures embedded in the public GitHub README.
CHART_BG = "#0d1117"
CHART_TEXT = "#e6edf3"
CHART_MUTED = "#aebbc8"
CHART_GRID = "#30363d"
CHART_TEAL = "#5ad9c8"
CHART_BLUE = "#79b8ff"
CHART_GOLD = "#f2cc60"
GITHUB_CHART_STYLE = {
    **REPORT_STYLE,
    "figure.facecolor": CHART_BG,
    "axes.facecolor": CHART_BG,
    "savefig.facecolor": CHART_BG,
    "axes.edgecolor": CHART_GRID,
    "axes.labelcolor": CHART_TEXT,
    "text.color": CHART_TEXT,
    "xtick.color": CHART_MUTED,
    "ytick.color": CHART_MUTED,
    "legend.labelcolor": CHART_TEXT,
}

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
    fig = Figure(figsize=(10, 4.85), facecolor=CHART_BG)
    fig.text(.045, .92, title, fontsize=22, weight="bold", color=CHART_TEXT)
    fig.text(.045, .855, subtitle, fontsize=12.5, color=CHART_MUTED)
    ax = fig.subplots()
    ax.set_facecolor(CHART_BG)
    ax.grid(axis="y", color=CHART_GRID, linewidth=.85)
    ax.set_axisbelow(True)
    ax.tick_params(axis="both", length=0, labelsize=11.5, pad=8, labelcolor=CHART_MUTED)
    for side in ("left", "right", "top"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(CHART_GRID)
    return fig, ax


def _spending_figure(fiscal):
    values = fiscal["education_2025_dollars_per_resident"]
    years = fiscal["year"]
    change = 100 * (values.iloc[-1] / values.iloc[0] - 1)
    direction = "below" if change < 0 else "above"
    comparison = (
        f"{abs(change):.1f}% {direction} {fiscal.period.iloc[0]}"
        if change else f"Unchanged from {fiscal.period.iloc[0]}"
    )
    fig, ax = _figure(
        "Alberta education spending per resident",
        "Provincial expenses for schools and post-secondary, in 2025 dollars",
    )
    fig.subplots_adjust(left=.105, right=.96, top=.74, bottom=.205)
    colour = CHART_TEAL
    ax.plot(years, values, color=colour, marker="o", linewidth=3.0, markersize=6,
            markeredgecolor=CHART_BG, markeredgewidth=1.1, zorder=3)
    ax.margins(x=.060, y=.23)
    ax.set_xticks(years, fiscal.period, fontsize=11.5)
    ax.yaxis.set_major_locator(MultipleLocator(250))
    ax.yaxis.set_major_formatter(StrMethodFormatter("${x:,.0f}"))

    for position, alignment in ((0, "left"), (-1, "right")):
        ax.annotate(
            f"${values.iloc[position]:,.0f}",
            (years.iloc[position], values.iloc[position]),
            xytext=(0, 11), textcoords="offset points", ha=alignment,
            color=CHART_TEXT, fontsize=14, fontweight="bold",
        )
    fig.text(.96, .772, comparison, ha="right", fontsize=13, color=colour, fontweight="bold")
    fig.text(.105, .091, "Sources: Alberta annual report; Statistics Canada population and CPI.",
             fontsize=11, color=CHART_MUTED)
    fig.text(.105, .047, "Accounting changes limit comparisons across years. Figures are per resident, not per student.",
             fontsize=11, color=CHART_MUTED)
    return fig


def _spending_chart(fiscal, target):
    fig = _spending_figure(fiscal)
    fig.savefig(target, dpi=160, facecolor=CHART_BG)
    fig.savefig(Path(target).with_suffix(".svg"), metadata={"Date": None}, facecolor=CHART_BG)


def _population_figure(rows):
    fig, ax = _figure(
        "Alberta’s population growth slowed after 2023–24",
        "Change in residents by component, July through June",
    )
    fig.subplots_adjust(left=.105, right=.96, top=.70, bottom=.205)
    x = range(len(rows))
    bottom = pd.Series(0, index=rows.index)
    labels = ["Net international migration", "Net interprovincial migration", "Births minus deaths"]
    colors = [CHART_TEAL, CHART_BLUE, CHART_GOLD]
    for column, label, color, hatch in zip(MIGRATION_COMPONENTS, labels, colors, ["", "///", ".."]):
        ax.bar(x, rows[column], bottom=bottom, label=label, width=.57,
               color=color, edgecolor=CHART_BG, linewidth=.8, hatch=hatch)
        bottom += rows[column]
    for position, total in enumerate(rows["Population growth"]):
        ax.text(position, total + 4200, f"{total:,}", ha="center", va="bottom", fontsize=12, weight="bold")

    periods = [f"{period[:4]}–{period[-2:]}" for period in rows.period]
    periods[-1] += "*"
    ax.set_xticks(x, periods)
    ax.set_ylim(0, 240000)
    ax.set_yticks([0, 50000, 100000, 150000, 200000])
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.038), ncols=3, frameon=False,
              fontsize=11.2, labelcolor=CHART_TEXT)
    fig.text(.105, .075, "* Preliminary for 2025–26. Statistics Canada, September 2026 population estimates.",
             fontsize=11, color=CHART_MUTED)
    return fig


def _population_chart(rows, target):
    _population_figure(rows).savefig(target, dpi=160, facecolor=CHART_BG)


@plt.rc_context(GITHUB_CHART_STYLE)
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
