# Did real school funding fall in Alberta?

A white-page public brief testing the year-by-year funding claim. It compares
historical provincial revenue excluding capital and recent revised operating
allocations separately, with nominal, real and real per-student figures.

Open [the PDF](alberta-school-technology-costs.pdf). To regenerate it, install
Python 3, ReportLab and the Liberation Sans TrueType fonts, then run from the
repository root:

```sh
python reports/technology-costs/build.py
```

If the fonts are not in `/usr/share/fonts/truetype/liberation`, set
`BRIEF_FONT_DIR` to the directory containing `LiberationSans-Regular.ttf` and
`LiberationSans-Bold.ttf`. Source links and definitions are in the PDF appendix.
