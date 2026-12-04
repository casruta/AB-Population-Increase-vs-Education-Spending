"""Build the public brief from the repository snapshot. Requires reportlab."""
import csv
import json
import os
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "alberta-school-technology-costs.pdf"
FONT_DIR = Path(os.environ.get("BRIEF_FONT_DIR", "/usr/share/fonts/truetype/liberation"))
for face in ("Regular", "Bold"):
    pdfmetrics.registerFont(TTFont(f"Brief-{face}", str(FONT_DIR / f"LiberationSans-{face}.ttf")))
pdfmetrics.registerFontFamily("Brief-Regular", normal="Brief-Regular", bold="Brief-Bold")

def rows(path):
    with (ROOT / path).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

evidence = rows("budget_data/education_evidence.csv")
components = rows("data/staging/k12/k12_components.csv")
months = {r["REF_DATE"]: float(r["VALUE"]) for r in rows("data/latest/alberta_monthly_cpi.csv")
          if r["VECTOR"] == "v41692327"}
basis = round(sum(months[f"2025-{m:02}"] for m in range(1, 13)) / 12, 1)
assert abs(basis - 172.2) < 1e-6
historical_sources = json.loads((ROOT / "data/staging/k12/k12_sources.json").read_text())
funding_inputs = json.loads((ROOT / "data/latest/school_funding_inputs.json").read_text())

def pct(a, b):
    return (b / a - 1) * 100

def signed(v):
    return f"{v:+.1f}%"

def bill(v):
    return f"${v / 1e9:.3f}B"

def dollars(v):
    return f"${v:,.0f}"

def school_cpi(year):
    dates = [f"{year}-{m:02}" for m in range(9, 13)]
    dates += [f"{year+1}-{m:02}" for m in range(1, 9)]
    return sum(months[d] for d in dates) / 12

def record(period, amount, students):
    cpi = school_cpi(int(period[:4]))
    real = amount * basis / cpi
    return dict(period=period, amount=amount, students=students, real=real, real_pp=real/students)

def compare(a,b,k):
    return signed(pct(a[k], b[k]))

historical = []
for gr in rows("data/spending.csv"):
    if gr["series_id"] != "k12_operating_grants" or gr["segment"] != "k12_grants_2018_2021":
        continue
    v = {r["component"]: int(r["amount_cad"]) for r in components if r["year"] == gr["year"]}
    deduct = ("capital_recognition_education", "capital_recognition_other_goa",
              "udcc_revenue_education", "udcc_revenue_other_goa", "interschool_revenue_in_goa")
    amount = v["statement_goa_revenue"] - sum(v[k] for k in deduct)
    assert amount == round(float(gr["amount_m"]) * 1e6)
    row = next(r for r in evidence if r["period"] == gr["period"]
               and r["measure"].startswith("School-authority expenses"))
    assert abs(school_cpi(int(gr["year"])) - float(row["cpi_school_year"])) < 1e-6
    historical.append(record(gr["period"], amount, int(float(row["students"]))))
assert [r["period"] for r in historical] == ["2018-19", "2019-20", "2020-21", "2021-22"]

recent = []
for data in funding_inputs[:2]:
    year = data["school_year"]
    amount = data["public_allocation_cad"] - data["lloydminster_allocation_cad"]
    students = data["public_headcount"] - data["lloydminster_headcount"]
    row = next(r for r in evidence if r["period"] == year and r["measure"] == "School operational allocation")
    assert amount == int(float(row["amount_cad"])) and students == int(float(row["students"]))
    rec = record(year, amount, students)
    assert abs(rec["real_pp"] - float(row["real_2025_per_student"])) < .005
    recent.append(rec)
assert [r["period"] for r in recent] == ["2024-25", "2025-26"]

h0,h1 = historical[0], historical[-1]
r0,r1 = recent
rebound = compare(historical[1], historical[2], "real_pp")

bg, panel, line = "#FFFFFF", "#F3F6F8", "#80909C"
ink, muted, aqua, amber = "#15212B", "#485665", "#00685E", "#8F4415"
W, H, L = 612, 792, 52
CW = W - 2*L
c = canvas.Canvas(str(OUT), pagesize=(W, H), pageCompression=1, invariant=1)
c.setTitle("Did real school funding fall in Alberta?")
c.setSubject("Year-by-year evidence on Alberta K-12 funding and inflation")

def rect(x,y,w,h,fill):
    c.setFillColor(HexColor(fill))
    c.rect(x,H-y-h,w,h,stroke=0,fill=1)

def label(x,y,s,fs=10,fc=ink,font="Brief-Regular"):
    c.setFont(font,fs)
    c.setFillColor(HexColor(fc))
    c.drawString(x,H-y,s)

def p(x,y,s,w=CW,fs=11.5,leading=16,fc=ink):
    style=ParagraphStyle("body",fontName="Brief-Regular",fontSize=fs,leading=leading,textColor=HexColor(fc))
    node=Paragraph(s,style)
    _,h=node.wrap(w,700)
    node.drawOn(c,x,H-y-h)
    assert y+h < 742, (y,h,s)
    return y+h

def page(n,tag):
    rect(0,0,W,H,bg)
    rect(L,39,20,3,aqua)
    label(L+31,44,f"ALBERTA K-12  /  {tag}",9,aqua,"Brief-Bold")
    rect(L,750,CW,0.6,line)
    label(L,769,"PUBLIC EVIDENCE BRIEF  /  DECEMBER 2026",8.5,muted,"Brief-Bold")
    label(W-L-11,769,f"0{n}",8.5,muted,"Brief-Bold")

def title(a,b):
    label(L,91,a,33,ink,"Brief-Bold")
    label(L,128,b,33,ink,"Brief-Bold")

def section(y,title_,body):
    label(L,y,title_,15,aqua,"Brief-Bold")
    return p(L,y+9,body)

def source(y,n,name,url):
    s=f'<font color="{aqua}"><b>{escape(n)}</b></font>  <a href="{escape(url)}" color="{ink}">{escape(name)}</a>'
    return p(L,y,s,fs=10,leading=13)

def table(y, data, first="School year"):
    for x,t in [(0,first), (119,"Nominal total"), (222,"Real total"),
                (320,"Real per student"), (428,"YoY per student")]:
        label(L+x+8,y,t,9,muted,"Brief-Bold")
    for index,r in enumerate(data):
        top=y+9+index*34
        rect(L,top,CW,31,panel)
        prev=data[index-1] if index else None
        delta=compare(prev,r,"real_pp") if prev else "n/a"
        for x,t in [(0,r["period"]), (119,bill(r["amount"])), (222,bill(r["real"])),
                    (320,dollars(r["real_pp"])), (428,delta)]:
            color = amber if x==428 and delta.startswith("-") else aqua if x==428 and prev else ink
            label(L+x+8,top+20,t,11,color,"Brief-Bold" if x in (0,428) else "Brief-Regular")

page(1,"THE FUNDING TEST")
title("Did real school funding", "fall in Alberta?")
label(L,165,"The answer: it fell over one period, not every year.",16,aqua,"Brief-Bold")
p(L,176,f"From 2018-19 to 2021-22, school authorities recorded <b>{compare(h0,h1,'amount').lstrip('+')} more "
  f"in provincial revenue excluding capital</b>. After inflation the total fell <b>{compare(h0,h1,'real').lstrip('-')}</b>, "
  f"and funding per student fell <b>{compare(h0,h1,'real_pp').lstrip('-')}</b>. "
  f"Neither fell every year: real funding per student rebounded {rebound.lstrip('+')} in 2020-21. [1, 3, 4]")
label(L,265,"1  /  Historical provincial revenue, excluding capital",15,ink,"Brief-Bold")
label(L,286,"Recognized revenue in school-authority accounts   /   Real values in 2025 dollars",9.5,muted)
table(312,historical)
label(L,487,"2  /  Recent revised provincial operating allocations",15,ink,"Brief-Bold")
label(L,508,"A different measure, not a continuation of the historical revenue series",9.5,muted)
table(534,recent)
p(L,618,f"From 2024-25 to 2025-26, revised allocations rose <b>{compare(r0,r1,'amount').lstrip('+')}</b> "
  f"in current dollars, <b>{compare(r0,r1,'real').lstrip('+')}</b> after inflation and "
  f"<b>{compare(r0,r1,'real_pp').lstrip('+')}</b> per student after inflation. The later enrolment count "
  "is preliminary. [2–4]")
p(L,690,"YoY means change from the preceding school year in the same table. n/a marks the baseline.",
  fs=9.5,leading=13,fc=muted)
c.showPage()

page(2,"HOW TO READ THE NUMBERS")
title("What we can", "say with confidence")
section(166,"Funding is not the same as spending",
        "The historical measure records provincial revenue in school authorities' accounts, excluding "
        "capital recognition and transfers from other Alberta school authorities. It includes certain "
        "pension contributions and excludes the separate property-tax line. It is not a measure of all "
        "public support, cash paid out or actual spending. Recent allocations are revised provincial "
        "funding schedules, not what schools ultimately spent. [1, 2]")
section(274,"Why the report does not fill the gap",
        "The 2022-23 historical returns omit one authority and introduce an accounting change. The "
        "2023-24 combined data include draft reporting from Northland. Neither is used to bridge to the "
        "revised allocations. The 2026-27 allocation is a projection without a verified full-year "
        "inflation adjustment and comparable enrolment denominator in this analysis. [1–4]")
section(379,"How the inflation adjustment works",
        "Multiply nominal funding by the calendar-2025 Alberta CPI (172.2) divided by average Alberta "
        "CPI for the September-August school year. Then divide by matched enrolment for the per-student "
        "figure. The recent totals exclude the two Lloydminster divisions on both sides. CPI reflects "
        "household prices, not the exact costs schools face. [2–4]")
label(L,478,"Sources",14,ink,"Brief-Bold")
sources = [
 ("[1]","Alberta combined financial statements, 2018-19 through 2021-22 (source directory)",
  "https://www.alberta.ca/k-12-education-financial-statements"),
 ("[1]","Historical source notes: original statements, line items and comparability",
  "https://github.com/casruta/AB-Population-Increase-vs-Education-Spending/blob/main/data/staging/k12/K12_EVIDENCE_NOTES.md"),
 ("[2]","Budget 2025 allocation schedule, revised 2024-25 (pp. 1-3)",
  "https://www.alberta.ca/system/files/educ-budget-2025-projected-operational-funding-school-jurisdictions.pdf"),
 ("[2]","Budget 2026 allocation schedule, revised 2025-26 (pp. 1-3)",
  "https://www.alberta.ca/system/files/ecc-projected-operational-funding-school-authorities.pdf"),
 ("[3]","Alberta enrolment by authority and grade (final and preliminary workbooks)",
  "https://open.alberta.ca/dataset/ccbcf0fb-615e-44a0-b7ec-681e2ea4e1e7"),
 ("[4]","Statistics Canada monthly CPI, Alberta all-items (vector v41692327)",
  "https://doi.org/10.25318/1810000401-eng"),
]
for yr in range(2018,2022):
    src=historical_sources[f"k12_{yr}_statement_of_operations"]
    sources.insert(yr-2016,("[1]",f"Alberta statement of operations, {yr}-{str(yr+1)[-2:]} (p. 1)",src["url"]))
for i,(n,name,url) in enumerate(sources):
    source(491+i*17,n,name,url)
p(L,685,"The builder reproduces both tables from the pinned grants components, matched enrolment, "
  "revised allocation inputs and monthly CPI stored in the repository.",fs=10,leading=14,fc=muted)
c.showPage()
c.save()
