# Alberta schools and the risk of higher tech costs

A public brief using the repository's existing education evidence plus official
procurement, licensing and exchange-rate sources. It separates actual expenses
from allocations, and documented procurement from an unmeasured cost hypothesis.

Open [the PDF](alberta-school-technology-costs.pdf). To regenerate it, install
Python 3, ReportLab and the Liberation Sans TrueType fonts, then run from the
repository root:

```sh
python reports/technology-costs/build.py
```

If the fonts are not in `/usr/share/fonts/truetype/liberation`, set
`BRIEF_FONT_DIR` to the directory containing `LiberationSans-Regular.ttf` and
`LiberationSans-Bold.ttf`. Source links and definitions are in the PDF appendix.
