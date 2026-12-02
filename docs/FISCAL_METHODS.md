# Current fiscal methodology

This note covers the README’s education spending-per-resident chart for fiscal years 2018–19 through 2025–26. It does not measure school-authority spending or allocations per pupil. The [historical point-in-time estimate](CURRENT_METHODS.md#historical-point-in-time-estimate-of-education-spending-per-resident) used April 1 population alone; the current chart uses the four-quarter average below.

## What the series measure

- **Alberta provincial education expense:** Reported actual basic and advanced education spending, not a budget or forecast. Use the [2025–26 annual report’s historical fiscal summary, printed p. 12](https://open.alberta.ca/dataset/7714457c-7527-443a-a7db-dd8c1c8ead86/resource/3d001693-e3c4-47ac-824c-604440df2eb0/download/goa-annual-report-2025-2026.pdf#page=14). The [audited statement, printed p. 26](https://open.alberta.ca/dataset/7714457c-7527-443a-a7db-dd8c1c8ead86/resource/3d001693-e3c4-47ac-824c-604440df2eb0/download/goa-annual-report-2025-2026.pdf#page=28) confirms the latest reported actual. Alberta cautions that accounting-policy changes limit historical comparability.
- **Statistics Canada primary and secondary education expense:** A separate measure across Alberta’s provincial and local governments that excludes fixed-asset purchases and depreciation. Use [Table 10-10-0005-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1010000501), vector `v116700249`, from the [November 26, 2026 release](https://www150.statcan.gc.ca/n1/daily-quotidien/261126/dq261126b-eng.htm). The 2025 observation is preliminary. For the denominator and inflation adjustment, align reference year 2025 with fiscal year 2025–26 and use the same start-year convention throughout. Some local fiscal year-ends differ, so this alignment is a convention, not a claim that all entities use the same fiscal year.

## Denominator, price basis and chart baseline

For a fiscal year beginning in April, use the mean of the April, July, October and following January Alberta population estimates from [Statistics Canada Table 17-10-0009-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1710000901), vector `v15`. Average all 12 April–March months of Alberta all-items CPI from [Table 18-10-0004-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1810000401), vector `v41692327`.

```text
current CAD per resident = expense in CAD / four-quarter mean population
2025 CAD per resident = current CAD per resident × (172.2 / fiscal-year mean CPI)
retained CSV index = 100 × CAD per resident / same series’ CAD per resident in 2018–19
```

The CPI value 172.2 is the Alberta [calendar-2025 annual average](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1810000501), not the reference for the CSV’s index. The public README chart shows the provincial series in 2025 dollars per resident, not as an index. The CSV retains separate indices, each with 2018–19 set to 100. The README’s per-pupil measures instead use matched pupil counts and September–August CPI; allocations and actual expenses also remain separate.

Rebuild from the [retained fiscal inputs](../data/latest/fiscal_expense_actuals.csv) using the commands in [Sources and reproduction](../README.md#sources-and-reproduction). The [output CSV](../budget_data/education_per_resident.csv) retains the denominators, CPI means, status and indexed results. The [headline evidence record](research/headline_evidence.json) records the baseline and latest inputs and calculation.
