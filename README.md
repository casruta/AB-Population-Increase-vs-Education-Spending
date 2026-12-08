# Alberta population growth and education spending

We compared Alberta’s education spending with population growth, school enrolment and inflation. The findings cover provincial education expenses, school-authority expenses and provincial operating allocations, each with its own population and period.

*Evidence checked December 1, 2026. All amounts are Canadian dollars. The provincial spending comparison begins in 2018–19, the last full fiscal year before the United Conservative Party took office.*

## Executive summary

Alberta’s reported spending on schools and post-secondary education rose from **$14.85 billion in 2018–19 to $18.20 billion in 2025–26**. Per resident, spending was **4.7% more in current dollars and 14.6% less after inflation**. Population growth and rising prices together outpaced the increase in spending. Inflation-adjusted spending per resident recovered 1.6% in the latest fiscal year. Changes in accounting policy limit comparisons across the provincial spending series. [Provincial accounts][accounts] · [Audited statement][operations]

School spending per pupil also fell in the historical comparisons. Reported expenses excluding amortization fell 9.1% after inflation from 2018–19 to 2021–22. For 79 continuing school authorities, the same measure fell 1.3% from 2023–24 to 2024–25. Changes in reporting and school coverage limit comparisons between periods. [Historical methods][methods] · [79-authority review][cohort-review]

Revised provincial operating allocations increased 4.6% per pupil after inflation from 2024–25 to 2025–26, using preliminary enrolment for the later year. Establishing actual spending per pupil for 2025–26 requires matched board financial statements and enrolment. [Allocation methods][methods]

Alberta’s population and school enrolment grew over the periods studied. International migration contributed the largest share of population growth in the two years to July 2024. The population and funding measures cover different groups, so each finding depends on the denominator and period used. [Population data][migration-data] · [Student population][enrolment]

## Education spending per resident

![Line chart of Alberta education spending per resident in 2025 dollars. Spending fell from $4,209 in 2018–19 to $3,597 in 2025–26, down 14.6% overall, and rose slightly in the latest year.](plots/education_expense_per_resident.png)

Provincial education spending fell from **\$4,209 per resident in 2018–19 to \$3,597 in 2025–26**, measured in 2025 dollars. The measure includes schools and post-secondary education. Across the same fiscal years, population rose 17.1% and consumer prices rose 22.5%. Spending would have needed to increase 43.45% in current dollars to maintain purchasing power per resident. Historical accounting changes limit the comparability of the reported expenses. [Provincial fiscal summary][accounts] · [Chart data](budget_data/education_per_resident.csv) · [Chart SVG](plots/education_expense_per_resident.svg)

A second measure covers primary and secondary education across provincial and local governments and excludes fixed-asset purchases and depreciation. Spending under that definition fell from **\$2,529 per resident in reference year 2018 to a preliminary \$1,998 in 2025**, measured in 2025 dollars. [Statistics Canada spending data][statcan-finance] · [Coverage and fiscal-year convention][finance-notes]

## Population and enrolment

![Stacked bars of Alberta’s annual population growth by source. Alberta added 213,763 residents in the year to June 2024, the peak year, and a preliminary 76,419 in the year to June 2026. Net international migration contributed most to the peak.](plots/population_growth_components.png)

Alberta added **745,673 residents** between July 2019 and July 2026. The two years to July 2024 accounted for **388,206 residents** of that gain. Net international migration contributed **68.8%** of the two-year increase, net migration from other provinces contributed **22.6%**, and births minus deaths contributed **8.6%**. [Population release][population-release] · [Population components][migration-data]

Across Alberta’s school systems, September enrolment rose from **745,770 students in 2021 to a preliminary 836,301 in 2025**. The provincewide student totals cover a wider set of schools than the matched per-pupil funding comparisons. [Student population, Tables 1–2][enrolment]

## Spending and allocations per pupil

| Measure | School years compared | Change after inflation |
|---|---|---:|
| School-authority expenses excluding amortization | 2018–19 to 2021–22 | −9.1% |
| Reported expenses excluding amortization, 79 continuing authorities | 2023–24 to 2024–25 | −1.3% |
| Revised provincial operating allocations, preliminary later enrolment | 2024–25 to 2025–26 | +4.6% |

The comparisons cover public, separate, francophone and charter authorities, including Early Childhood Services and excluding both Lloydminster boards. Amortization spreads the cost of an asset over its useful life. Excluding amortization gives the expense measure used in the historical comparisons. [Historical expenses and allocation inputs](budget_data/education_evidence.csv) · [Methods][methods]

The 79-authority result applies to school authorities present in both years. Restated financial statements, accounting changes and a qualified audit limit interpretation of the decline. The allocation comparison measures provincial funding assigned to school authorities and uses preliminary enrolment for 2025–26. [79-authority inputs][cohort-data] · [Independent review][cohort-review] · [Allocation methods][methods]

## Funding announcements

Budget 2026 planned **$10.755 billion** for school operations excluding child care, **7.2%** above the prior-year forecast available when the budget was tabled. The increase supports the current-dollar spending claim. Full-year 2026–27 actual spending and inflation-adjusted expense per pupil remain pending. [Government announcement][announcement] · [Budget 2026, pp. 78–79][budget]

The Alberta Teachers’ Association’s claim that Alberta ranked at the bottom nationally refers to **2022–23 school-board operating spending per student**. A more recent ranking requires spending and enrolment for the same public-school coverage, a common year and consistent treatment of capital. Funding structures and fiscal periods differ across provinces, and some Newfoundland and Labrador school-board data for 2023–24 are estimates. [ATA statement][ata] · [National comparability note][school-board-comparability]

## Enrolment funding

The Calgary Board of Education says the former grant formula “causes funded enrolment to lag actual enrolment for growing school divisions.” Starting in 2025–26, most grants use **30% of the current school year’s enrolment estimate and 70% of the next school year’s projected enrolment**. Calgary reported a modest effect on its finances after a separate growth grant ended. Actual enrolment, funded enrolment and the dates of funding adjustments by board would help identify remaining gaps. [Calgary Board of Education, Appendix I][cbe] · [Alberta funding model][funding-model]

## Sources and reproduction

We use official provincial and federal data for the calculations. The spending-per-resident series uses a four-quarter population average and April–March consumer price index (CPI) data, with amounts expressed in 2025 dollars. Per-pupil comparisons use matched enrolment and September–August CPI. CPI measures general purchasing power, and school operating costs can change at a different rate. [Fiscal methodology](docs/FISCAL_METHODS.md) · [Quarterly population][quarterly-pop] · [Monthly CPI][monthly-cpi] · [Per-pupil methods][methods]

The fiscal methodology documents the alignment of Statistics Canada reference years with provincial fiscal years. The earlier report retains the historical analysis and supporting evidence. [Fiscal methodology](docs/FISCAL_METHODS.md) · [October report][october-report]

Install the pinned packages, run the tests and build the publication offline. The output directory receives the figures, data tables and a copy of the README.

```bash
python -m pip install -r requirements.txt -c constraints.txt
python -m unittest discover -v
python generate_all_charts.py --output-dir validation-output
```

## Contributor workflow

Follow the repository’s evidence rules and editorial guide when updating the report. Verify each numerical claim against official sources and retained inputs, record the period and scope, and flag unresolved evidence gaps. Run the publication checks for changes to data, calculations or charts, then compare the report, figures and CSVs. [Repository instructions](AGENTS.md) · [Data analysis harness](docs/data-analysis-harness.md)

[accounts]: https://open.alberta.ca/dataset/7714457c-7527-443a-a7db-dd8c1c8ead86/resource/3d001693-e3c4-47ac-824c-604440df2eb0/download/goa-annual-report-2025-2026.pdf#page=14
[operations]: https://open.alberta.ca/dataset/7714457c-7527-443a-a7db-dd8c1c8ead86/resource/3d001693-e3c4-47ac-824c-604440df2eb0/download/goa-annual-report-2025-2026.pdf#page=28
[statcan-finance]: https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1010000501
[finance-notes]: https://www150.statcan.gc.ca/n1/daily-quotidien/261126/dq261126b-eng.htm
[population-release]: https://www150.statcan.gc.ca/n1/daily-quotidien/260923/dq260923a-eng.htm
[migration-data]: https://github.com/casruta/AB-Population-Increase-vs-Education-Spending/blob/a61ab886a14de3b63f3381af8e3226427a584cf6/docs/research/migration/annual-all-age.csv
[enrolment]: https://www.alberta.ca/student-population-statistics
[methods]: https://github.com/casruta/AB-Population-Increase-vs-Education-Spending/blob/a61ab886a14de3b63f3381af8e3226427a584cf6/docs/CURRENT_METHODS.md
[cohort-data]: https://github.com/casruta/AB-Population-Increase-vs-Education-Spending/blob/a61ab886a14de3b63f3381af8e3226427a584cf6/docs/research/refresh-finance/comparative79_reviewed_summary.json
[cohort-review]: https://github.com/casruta/AB-Population-Increase-vs-Education-Spending/blob/a61ab886a14de3b63f3381af8e3226427a584cf6/docs/research/refresh-finance/comparative79_review.md
[announcement]: https://www.alberta.ca/whats-new-this-school-year
[budget]: https://open.alberta.ca/dataset/3393a7b5-07bf-4b9f-8aaf-a6d89273297b/resource/58a8d024-398f-482e-b1c2-81a754a97253/download/budget-2026-fiscal-plan-2026-29.pdf#page=81
[ata]: https://teachers.ab.ca/news/alberta-student-funding-still-least-canada
[school-board-comparability]: https://www150.statcan.gc.ca/n1/daily-quotidien/260203/dq260203a-eng.htm
[cbe]: https://www.cbe.ab.ca/documents/85969496-9606-49d0-8b3b-5e69aa5e34c2/Financial-Results-2024-25.pdf?fingerprint=ppb20260507070721#page=20
[funding-model]: https://www.alberta.ca/k-to-12-education-funding-model
[quarterly-pop]: https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1710000901
[monthly-cpi]: https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1810000401
[october-report]: https://github.com/casruta/AB-Population-Increase-vs-Education-Spending/blob/a61ab886a14de3b63f3381af8e3226427a584cf6/README.md
