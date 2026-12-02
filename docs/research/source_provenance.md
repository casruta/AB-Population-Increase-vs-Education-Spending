# Government source versions and refresh reviews

The [versioned register](source_provenance.json) records the two publication comparisons: real education spending per resident and real school operating allocations per matched pupil. It distinguishes government financial **actuals**, **forecasts**, and **revised allocations**, and keeps the October 2026 enrolment snapshot current while retaining the previous observation for historical review. The newspaper or search date is not a source release date. Where a catalogue upload timestamp is the only dated evidence, it is identified as such. A null checksum means the checksum was not recorded, not that the source was verified.

Run from the repository root:

```sh
python check_source_refresh.py --case enrolment-refresh
python check_source_refresh.py --case forecast-substitution
python check_source_refresh.py --candidate /path/to/reviewed-observations.json
```

The candidate JSON is a list in the same format as the register's `review_cases` lists. To check a newer source, save its exact URL, source date and type, table/row locator, value and units, and SHA-256 if a source file was retained. The checker compares only the matching series and periods that you supply. It reports changed values, status and provenance. A previously unsupported period needs a separately reviewed scope change.

Exit codes: **0** unchanged; **1** changes to review; **2** invalid comparison, including an attempted forecast substitution. The built-in enrolment example replays the archived-to-October revision and returns 1; the forecast example returns 2. Normal candidate comparisons use the current retained baseline. Neither example applies the refresh or modifies any files. The comparison runs fully offline; it does not fetch data, extract official PDFs or spreadsheets, recompute hashes, or prove that a manually entered status/value is correct. A reviewer should confirm the original document, the cited row, the comparison scope, and any retained-file checksum before updating published outputs.

- Enrolment case: the archived preliminary 2025–26 workbook's matched headcount is **754,880**. The October 16 catalogue upload gives **754,896** after both Lloydminster authorities are excluded.
- Forecast case: the audited 2025–26 provincial education expense is **$18,200 million**. The earlier **$18,478 million** forecast is ineligible for that actuals series.
