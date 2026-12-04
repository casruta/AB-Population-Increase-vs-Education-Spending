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

fiscal = rows("budget_data/education_per_resident.csv")
evidence = rows("budget_data/education_evidence.csv")
match = json.loads((ROOT / "docs/research/refresh-finance/comparative79_reviewed_summary.json").read_text())
f0, f1 = fiscal[0], fiscal[-1]
assert (f0["year"], f1["year"]) == ("2018", "2025")
assert (match["prior_school_year"], match["current_school_year"], match["common_authority_count"]) == ("2023-24", "2024-25", 79)

def find(prefix, year):
    return next(r for r in evidence if r["measure"].startswith(prefix) and r["period"] == year)

def pct(a, b):
    return 100 * (float(b) / float(a) - 1)

def change(a, b, key):
    return pct(a[key], b[key])

def signed(v):
    return f"{v:+.1f}%"

def bill(v):
    return f"${float(v) / 1e9:.3f}B"

def dollars(v):
    return f"${float(v):,.0f}"

nom = change(f0, f1, "education_actual_cad_millions")
realresident = change(f0, f1, "education_2025_dollars_per_resident")
pop = change(f0, f1, "average_population")
infl = change(f0, f1, "fiscal_cpi")
hist0, hist1 = (find("School-authority expenses", yr) for yr in ("2018-19", "2021-22"))
all0, all1 = (find("School operational allocation", yr) for yr in ("2024-25", "2025-26"))
m0, m1 = match["prior"], match["current"]
mnom = change(m0, m1, "expenses_excluding_amortization_cad")
mreal = change(m0, m1, "real_2025_per_student")
menrol = change(m0, m1, "headcount")
mcpi = change(m0, m1, "cpi_mean")
assert round(mreal, 6) == round(float(match["real_reported_expense_per_student_change_percent"]), 6)
for row in (hist0, hist1, all0, all1):
    real = float(row["amount_cad"]) / float(row["students"]) * 172.2 / float(row["cpi_school_year"])
    assert abs(real - float(row["real_2025_per_student"])) < .005

bg, panel, line = "#FFFFFF", "#F3F6F8", "#80909C"
ink, muted, aqua, amber = "#15212B", "#485665", "#00685E", "#8F4415"
W, H, L = 612, 792, 52
CW = W - 2*L
c = canvas.Canvas(str(OUT), pagesize=(W, H), pageCompression=1, invariant=1)
c.setTitle("Alberta schools and the risk of higher tech costs")
c.setSubject("Public evidence brief on education spending and school technology costs")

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

page(1,"THE SPENDING PICTURE")
title("Alberta schools and the", "risk of higher tech costs")
label(L,163,"Executive summary",16,aqua,"Brief-Bold")
p(L,174,"Alberta spent <b>$3.35 billion more on education</b> in 2025-26 than in 2018-19. "
  "That figure includes postsecondary education. In two separate comparisons of K-12 school authorities, "
  "reported spending per student fell after inflation even as total spending rose. The latest revised "
  "operating allocations per student increased, but they are not actual expenses. [1–5]")
p(L,248,"<b>Are technology contracts part of the squeeze?</b> Public records show Alberta schools buy licences, "
  "staff systems and infrastructure. Contract renewals, changes in licence counts and foreign-currency "
  "pricing can raise costs. Public records do not establish how large this effect is or whether it explains "
  "either decline in spending per student. [6–9]")
rect(L,331,CW,279,panel)
label(L+20,359,"All education: two different measures",16,ink,"Brief-Bold")
label(L+20,378,"2018-19 to 2025-26   /   % change across the period   /   Source [1]",9.5,muted)
cx = L+212
scale=8.2
rect(cx,399,1,136,muted)
for y,v,name,desc,col in [
    (425,nom,"Total spending, current dollars",
     f"${float(f0['education_actual_cad_millions'])/1000:.3f}B  to  ${float(f1['education_actual_cad_millions'])/1000:.3f}B",aqua),
    (509,realresident,"Spending per resident, 2025 dollars",
     f"{dollars(f0['education_2025_dollars_per_resident'])}  to  {dollars(f1['education_2025_dollars_per_resident'])}",amber)]:
    label(L+20,y-16,name,11,ink,"Brief-Bold")
    rect(min(cx,cx+v*scale),y,abs(v*scale),13,col)
    label(cx+v*scale+(9 if v>=0 else -53),y+11,signed(v),12,col,"Brief-Bold")
    label(L+20,y+32,desc,10,muted)
label(cx-4,564,"0",9,muted)
p(L+20,579,f"Over the same period: Alberta consumer prices rose {infl:.1f}% and population rose {pop:.1f}%.",
  CW-40,10,14,muted)
section(649,"What this does not show",
        "The province-wide decline is <b>per resident</b>, not per student. Its numerator includes higher "
        "education. The school-authority comparisons on the next page use matched K-12 enrolment instead.")
c.showPage()

page(2,"THE K-12 COMPARISONS")
title("More dollars did not always", "buy more per student")
p(L,149,"These comparisons cover different periods and scopes. Read each row on its own; do not join "
  "them into a single trend. The reported-expense rows exclude amortization. [2–5]")
label(L+10,226,"MEASURE AND PERIOD",8.5,muted,"Brief-Bold")
label(L+257,226,"NOMINAL TOTAL",8.5,muted,"Brief-Bold")
label(L+370,226,"REAL PER STUDENT",8.5,muted,"Brief-Bold")
pairs = [
    ("Reported K-12 expenses", "2018-19 to 2021-22 [2]", hist0, hist1, "amount_cad"),
    ("Reported expenses, 79 authorities", "2023-24 to 2024-25 [3]", m0, m1, "expenses_excluding_amortization_cad"),
    ("Revised K-12 operating allocations", "2024-25 to 2025-26 [4, 5]", all0, all1, "amount_cad"),
]
for i,(name,span,a,b,amt) in enumerate(pairs):
    top=239+i*70
    rect(L,top,CW,63,panel)
    label(L+10,top+24,name,11,ink,"Brief-Bold")
    label(L+10,top+44,span,10,muted)
    n,r=change(a,b,amt),change(a,b,"real_2025_per_student")
    label(L+257,top+24,signed(n),15,aqua,"Brief-Bold")
    label(L+257,top+44,f"{bill(a[amt])} to {bill(b[amt])}",8.3,muted)
    label(L+370,top+24,signed(r),15,amber if r<0 else aqua,"Brief-Bold")
    label(L+370,top+44,f"{dollars(a['real_2025_per_student'])} to {dollars(b['real_2025_per_student'])}",8.3,muted)
section(480,"How the most recent spending decline happened",
        f"Across the same 79 authorities, expenses increased {mnom:.1f}%, but enrolment rose {menrol:.1f}% "
        f"and school-year CPI rose {mcpi:.1f}%. Expenses per student rose about 0.8% before inflation "
        "but fell after it. That arithmetic does not tell us which bills went up. [3, 5]")
section(575,"What the allocation increase means",
        "Revised operating allocations bought more per student on an Alberta CPI basis in 2025-26. "
        "The enrolment denominator is preliminary. The allocation is not a full measure of what schools "
        "actually spent or of the prices they paid. [4, 5]")
p(L,680,"<b>Scope note:</b> The 79-authority comparison is not province-wide. Restatements, accounting "
  "changes and one qualified audit limit interpretation. No comparable 2025-26 actual per-student result was verified.",fs=10,leading=14,fc=muted)
c.showPage()

page(3,"WHERE THE RISK SITS")
title("Where technology costs", "can squeeze a school budget")
section(169,"Licences: renewal prices and rules can change",
        "Alberta's 2019-20 Microsoft agreement anticipated a small cost increase when the vendor changed "
        "how users were counted. The opt-in agreement also offered volume discounts. It is evidence of a "
        "pricing mechanism, not a current price or proof of foreign-currency billing. [6]")
section(270,"Staff systems and equipment can carry ongoing costs",
        "Calgary's public school board sought a cloud service for staff training in 2026. Edmonton Catholic "
        "awarded a $281,324.87 data-centre hardware and licensing contract. The award does not split hardware "
        "from licences, specify billing currency or show what was paid. More seats and device replacement can "
        "also raise bills even when unit prices are flat. [7, 8]")
section(386,"Foreign suppliers do not necessarily mean foreign-currency bills",
        "A weaker Canadian dollar raises the Canadian cost of an unchanged, unhedged foreign-currency "
        "invoice. A fixed Canadian-dollar contract may shield a board until renewal. A Canadian reseller "
        "can still pass through upstream costs. At Bank of Canada annual average rates, the same US-dollar "
        "bill would cost about 2.0% more in Canadian dollars in 2025 than in 2024. That is an illustration, "
        "not a measured school expense. [6, 9]")
rect(L,479,CW,83,panel)
p(L+16,492,"<b>The distinction that matters:</b> A higher licence bill can make a school budget buy "
  "less. It does not automatically reduce the amount of funding or cause the Alberta consumer inflation "
  "used in this report. Consumer CPI tracks household prices, not the mix of costs school boards face. [5]",CW-32,11,15)
section(595,"What would test the hypothesis",
        "Match school authorities' contracts and invoices over time. Compare the same licence or device "
        "per seat or unit; track original and Canadian-dollar prices, renewal dates, quantities, and "
        "one-time versus recurring costs. Separate capital purchases from operating expense. Then compare "
        "technology's contribution to costs per student with pay, benefits, transportation and utilities. "
        "Without this, neither the size of the exposure nor its contribution to the spending gap is verified.")
c.showPage()

page(4,"SOURCES AND METHOD")
title("How to check", "the numbers")
p(L,153,"All data sources are official. Figures are in Canadian dollars unless noted. Source titles below "
  "are clickable. The three K-12 comparisons are separate measures, not a continuous series.")
label(L,216,"01  /  Spending, enrolment and inflation",14,aqua,"Brief-Bold")
sources = [
 ("[1]","Alberta Annual Report 2025-26, printed p. 12 (consolidated education actuals)","https://open.alberta.ca/dataset/7714457c-7527-443a-a7db-dd8c1c8ead86/resource/3d001693-e3c4-47ac-824c-604440df2eb0/download/goa-annual-report-2025-2026.pdf#page=14"),
 ("[1]","Statistics Canada 17-10-0009-01 (quarterly population estimates)","https://doi.org/10.25318/1710000901-eng"),
 ("[2]","Alberta school-authority combined financial statements, 2018-19","https://open.alberta.ca/dataset/9143ae0f-225c-4244-bade-6a6284df24d9"),
 ("[2]","Alberta school-authority combined financial statements, 2021-22","https://open.alberta.ca/dataset/4f61292c-b3dd-4379-9c42-6c9ef561cac1"),
 ("[3]","Alberta school-authority audited statements, 2024-25 (Schedule 3 comparatives)","https://open.alberta.ca/dataset/2f4b0aa9-b327-4bfa-86ba-783583eae157"),
 ("[4]","Alberta operational allocations, Budget 2025 (revised 2024-25)","https://www.alberta.ca/system/files/educ-budget-2025-projected-operational-funding-school-jurisdictions.pdf"),
 ("[4]","Alberta operational allocations, Budget 2026 (revised 2025-26)","https://www.alberta.ca/system/files/ecc-projected-operational-funding-school-authorities.pdf"),
 ("[5]","Alberta student population by authority and grade (matched headcounts)","https://open.alberta.ca/dataset/ccbcf0fb-615e-44a0-b7ec-681e2ea4e1e7"),
 ("[5]","Statistics Canada 18-10-0004-01 (monthly CPI, Alberta all items)","https://doi.org/10.25318/1810000401-eng"),
 ("[5]","Statistics Canada CPI reference (household basket and index scope)","https://www150.statcan.gc.ca/n1/en/pub/62-553-x/62-553-x2023001-eng.pdf#page=11"),
]
for idx,(n,name,url) in enumerate(sources):
    source(230+idx*16,n,name,url)
p(L,400,"<b>Calculation:</b> Divide the applicable expense or allocation by matched students, then multiply "
  "by 172.2 (calendar 2025 Alberta CPI) divided by the September-August mean CPI for the source school "
  "year. For the consolidated per-resident series, use fiscal-year mean population and April-March CPI "
  "instead. Percentage change is the end value divided by the start value, less one.",fs=10.5,leading=14)
label(L,498,"02  /  Technology exposure",14,aqua,"Brief-Bold")
for idx,(n,name,url) in enumerate([
    ("[6]","Alberta Education: historical provincial Microsoft licensing agreement","https://www.alberta.ca/k-12-education-provincial-licensing"),
    ("[7]","Alberta Purchasing Connection: Calgary staff learning system (AB-2026-04578)","https://purchasing.alberta.ca/posting/AB-2026-04578"),
    ("[8]","Alberta Purchasing Connection: Edmonton Catholic data centre (AB-2026-06894)","https://purchasing.alberta.ca/posting/AB-2026-06894"),
    ("[9]","Bank of Canada: annual exchange rates (CAD per USD, 2024 and 2025)","https://www.bankofcanada.ca/rates/exchange/annual-average-exchange-rates/")
]):
    source(512+idx*17,n,name,url)
p(L,603,"<b>Reproduction:</b> The accompanying builder reads the repository's fiscal and K-12 CSVs and "
  "the 79-authority audit JSON. It calculates the percentage changes displayed in the brief. "
  "Operating allocations exclude Lloydminster; later enrolment is preliminary (754,896).",fs=10.5,leading=14)
c.showPage()
c.save()
