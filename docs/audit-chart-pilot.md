# Education spending presentation pilot

**Status: public README option selected.** This document retains the design decision and alternatives. The public chart is linked in the [report](../README.md#education-spending-per-resident); other formats were not requested.

## Question and evidence

How did Alberta's reported education expense change after accounting for population and inflation? The [existing source table](../budget_data/education_per_resident.csv), column `education_2025_dollars_per_resident`, supports a provincial trend in 2025 dollars per Alberta resident. It includes schools and post-secondary education. It is not K–12 spending per student. The rows use a fiscal-year population average, not an April 1 headcount.

Alberta cautions that historical figures are not strictly comparable because of accounting-policy changes. This is a descriptive trend, not evidence that population growth caused any spending change. The separate [Statistics Canada primary and secondary series](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1010000501) covers provincial and local governments and excludes fixed-asset purchases and depreciation. Do not depict it as a subset of the provincial series; its 2025 observation is preliminary.

## Options for review

1. **Public readers: one line chart, recommended.** Plot the existing real spending-per-resident series for 2018–19 to 2025–26. Label the endpoints **$4,209** and **$3,597** in 2025 dollars, state **−14.6%** over the full period, and link the exact CSV beside the figure. This makes the baseline and intervening years visible; it does not answer whether a particular school system received more per pupil.
2. **Policy staff: two separate panels.** Use the per-resident trend in the first panel and the [per-pupil comparisons](../README.md#spending-and-allocations-per-pupil) as a compact table in the second. Label which values are reported expenses and which are allocations, the covered authorities and periods, and any preliminary status. Do not connect measures or present them on a shared axis. This supports scope comparisons but takes more space.
3. **Analysts: source-linked evidence table, no new chart.** Make fiscal period, dollars, denominator, expense scope, status, and source locators explicit. Link the machine-readable CSV and [headline evidence record](research/headline_evidence.json). Best for reproduction and exact values; less useful for seeing the trend at a glance.

## Acceptance checks after approval

- Plot the approved rows and series without changing their data, units, denominator, or dates. Reproduce the endpoints and percentage from the CSV before rounding for display.
- Show the population denominator, 2025-dollar basis, baseline and accounting caveat next to the presentation. Distinguish per resident from per pupil, and preserve the status of any estimate, forecast, or allocation shown.
- Keep labels readable at normal README width and on a narrow screen. Use accessible contrast, do not rely on colour alone, and add concise alt text plus a link to the exact values and sources.
- Review the rendered chart at its intended size for clipping, legibility, and a clear, non-misleading scale. Run the documented tests and offline build in a temporary output directory. Confirm no unrelated data or figures changed.

**Selected:** option 1, for public README readers. Keep the exact source table one click away.
