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
