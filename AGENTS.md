# Working in this repository

## Data accuracy comes first

- Use only official Government of Canada or Government of Alberta publications and datasets for data, including Statistics Canada and Alberta's published accounts. Do not use third-party figures, even if they cite official data; trace the figures back to the original government source.
- For each figure, record the official link and table, series or PDF page, along with the period, units, denominator where applicable, and whether the figure is preliminary or revised. For derived figures, document the official inputs and formula, and reproduce the result before publishing.
- Never guess, silently fill gaps, or present estimates as actuals. If a figure cannot be verified, or official sources disagree and the difference cannot be reconciled, flag the issue and omit the figure from published findings until resolved.
- Keep reported expenses, budget allocations, and forecasts distinct. State whether dollar figures are current or inflation-adjusted. Check that the spending and population or enrolment figures cover comparable periods and populations.

## Scope and verification

- Start with [Sources and reproduction](README.md#sources-and-reproduction) and follow its methodology links. Make only the requested changes. Flag unrelated issues separately; ask before changing an out-of-scope data source or method.
- For changes to data, calculations, or charts, install the pinned dependencies as described in the README and run:

  ```bash
  python -m unittest discover -v
  python generate_all_charts.py --output-dir validation-output
  ```

- Check that affected figures agree across the report, charts, and CSVs. In the change summary, cite the official sources, report the verified results, and state what could not be verified.

## Presentation approval

- Follow the [government-data analysis harness](docs/data-analysis-harness.md). Before creating or materially redesigning a chart, table, or other presentation, identify the intended audience and what the data supports. Propose viable formats, recommend one with a reason, and wait for the user's choice unless the audience and format are already specified.
- Continue evidence review while waiting, but do not render the proposed output. Keep project-specific data paths, methods, and commands here and in the README; the shared guide should work in other repositories.

## Bounded fix-and-test loop

- After an authorized edit, run the relevant checks. If a check fails, read the failure and fix only the smallest issue that is within scope and supported by verified evidence. For example, correct a prose typo only after confirming the figure against the evidence record and the chart calculation.
- Rerun the failing check after each fix. Allow at most two corrective attempts per task; when the targeted check passes, run the applicable full validation before handing back the change.
- Stop immediately if an official source is missing, sources or inputs disagree, the fix would require changing data or methodology outside the approved scope, or a test would have to be weakened or bypassed. Report the failure and the evidence needed to resolve it. Do not silently revise inputs, weaken a test, or merge to make a check pass.
- The [headline evidence record](docs/research/headline_evidence.json) covers the real education expense change per resident. Automated checks compare it with retained inputs; a human reviewer must confirm changed source values or methodology against the original government publications before merge. A passing check alone is not source verification.
