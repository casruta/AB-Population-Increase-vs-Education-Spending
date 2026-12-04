# Alberta school operating budgets and inflation, 2006–07 to 2026–27

**Takeaway:** The provincial school operating vote beat Alberta inflation in 14 of
20 completed fiscal years and fell short in six. In three of those six years
(2015–16, 2021–22 and 2022–23), the vote rose in dollars but fell in purchasing
power. This is a budget-to-budget result for the named vote, not a claim
about all school funding, actual expenditures or funding per student.

[Download the clean annual data](school-operating-vote.csv) ·
[Original budget records and PDF locations](budget-source.csv) ·
[Monthly CPI inputs](alberta-cpi-monthly.csv)

## Annual visual comparison

![Two-panel chart comparing annual budget growth with Alberta CPI and showing the resulting inflation-adjusted change. Fourteen of the 20 completed years beat inflation.](school-budget-inflation.svg)

The gold bars mark years when the vote rose in dollars but fell after inflation.
The last year has no real-change bar because full-year CPI is not available.
[Chart-ready CSV](chart-data.csv) · [Matplotlib script](chart.py)

## Examples

- **2022–23:** The vote rose **2.87%**, from $4.353B to $4.479B. Alberta
  fiscal-year CPI rose **6.04%**. Holding the previous vote's purchasing
  power would have required about **$4.616B**. The vote was **$137.9M
  below** that threshold, or **2.99% lower in real terms**.
- **2024–25:** The vote rose **2.75%** against **2.67%** inflation. It
  effectively held steady, coming in just **0.08% above inflation**.
- **2025–26:** The vote rose **3.52%** against **1.77%** inflation, a
  **1.71% real increase**, or **$87.9M above** the inflation threshold.
- **2026–27:** The province estimated **$5.558B**, **6.44% above** the
  comparable 2025–26 budget. Full-year actual CPI cannot be known until
  March 2027 is complete. The full-year real result is left blank.

## Which schools and which dollars?

The input is the operating subtotal in the Alberta Education (later Education
and Childcare) **Government Estimates**: *Operating Support to/for Public and
Separate Schools* through 2019–20 and *Operating Support for School Jurisdictions*
from 2020–21. This is school-system support, not kindergarten alone. The recent
program expressly covers **Early Childhood Services (ECS) through Grade 12**,
including kindergarten. ECS can also include eligible pre-kindergarten
programming. Recent provincial allocations cover public, separate (such as
Catholic), francophone and charter authorities; earlier figures retain the
scope and label of the vote then published. No separate kindergarten or
grade-by-grade amount is inferred.

This is the **voted program subtotal**, not all money school authorities
receive. It includes the published operating items such as instruction and
learning supports, maintenance, transportation and administration where
classified under this program. It excludes capital and distinct budget lines
for independent/private schools and independent ECS operators, as well as
postsecondary and child care. It also does not add separately reported
education-property-tax support, teacher pension amounts, or authorities' own
revenues. Do not treat it as the entire provincial school system budget.

For comparison, a different measure in this repo totals revised **provincial
operating allocations** to public-system authorities (excluding Lloydminster)
rather than the voted program alone. It rises from $7.717B to $8.362B between
2024–25 and 2025–26: **8.36% nominal**, **5.53% real total**, and **4.64% real
per student**, using school-year CPI, with preliminary later enrolment.
See [the underlying evidence CSV](../../budget_data/education_evidence.csv).
Those numbers do not extend the voted series or measure actual expenses.

## How to read the annual file

- **Status:** current-year *Estimate* versus the immediately previous year's
  *Budget* as presented in the same document. Neither is the actual outturn.
  Skip Forecast, Actual, supplementary appropriations and capital votes. Use
  the October 2015 budget. The archive supplies the revised 2020 estimates.
- **Reclassification:** using each document's own comparable prior-budget
  column helps avoid artificial jumps. For example, Budget 2008 shows a prior
  budget of $3.240B for comparison, while Budget 2007 originally showed
  $2.648B. Both are retained where the prior row is available. A flagged
  change is not counted as an increase in school funding. Prior-comparable
  columns mitigate, but do not eliminate, scope changes. Do not compound
  the annual changes into a single two-decade growth estimate.
- **Inflation:** use the average of 12 monthly Alberta all-items CPI values
  from April through March, matching the provincial fiscal year. Use
  unrounded values for calculation and household CPI as a purchasing-power
  benchmark, not as a school-specific price index.
- **Break-even:** prior comparable budget × (current fiscal CPI ÷ prior fiscal
  CPI). The inflation increment is break-even minus the prior budget. The
  dollar gap is current estimate minus break-even. The real percentage is
  current estimate ÷ break-even minus 1. This measures the amount of the
  budget change needed to keep pace, not whether inflation caused a decision.
- **Missing information:** April 2005–March 2006 CPI is a baseline only. The
  original 2005–06 estimate is not an output row. 2026–27 has no full-year CPI
  in this file. There is no interpolation, nor a per-student series for this
  narrower measure.

## Provenance and reproduction

Sources are the [Alberta budget archive](https://www.alberta.ca/budget-documents),
individual Government Estimates PDFs linked in each row,
[Alberta's K–12 funding framework](https://www.alberta.ca/k-12-education-funding-framework),
and [Statistics Canada table 18-10-0004-01](https://doi.org/10.25318/1810000401-eng)
(vector v41692327, Alberta, all items, 2002=100). The source ledger records
one-based PDF pages, exact printed subtotals/column order and PDF SHA-256.
Both the current estimate and comparable prior budget were also verified
against the sum of the numbered operating elements on each cited page.

Run `python research/school-budget-history/build.py` (standard library only)
to regenerate the annual file. Then run `python research/school-budget-history/chart.py`
with Matplotlib installed to regenerate the chart and its clean input CSV. All funding figures in the output are CAD
millions and percentage columns are in percentage units.
