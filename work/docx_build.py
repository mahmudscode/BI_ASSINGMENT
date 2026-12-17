import sqlite3, re
from docx import Document
from docx.shared import Pt, Mm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
con=sqlite3.connect('carrybee.db')
d=Document()
sec=d.sections[0]; sec.page_width=Mm(210); sec.page_height=Mm(297)
for m in ('left_margin','right_margin','top_margin','bottom_margin'): setattr(sec,m,Mm(18))
st=d.styles['Normal']; st.font.name='Calibri'; st.font.size=Pt(10.5)
NAVY=RGBColor(0x1f,0x3a,0x5f)
for h,sz in (('Heading 1',18),('Heading 2',14)):
    d.styles[h].font.color.rgb=NAVY; d.styles[h].font.size=Pt(sz); d.styles[h].font.name='Calibri'
def para(t,size=None,bold=False,center=False,color=None,after=6):
    p=d.add_paragraph(); r=p.add_run(t); r.bold=bold
    if size: r.font.size=Pt(size)
    if color: r.font.color.rgb=color
    if center: p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after=Pt(after); return p
def rich(parts):
    p=d.add_paragraph()
    for t,b in parts: p.add_run(t).bold=b
    return p
def shade(cell,hexc):
    tcPr=cell._tc.get_or_add_tcPr(); s=OxmlElement('w:shd'); s.set(qn('w:val'),'clear'); s.set(qn('w:fill'),hexc); tcPr.append(s)
def table(h,rows,fs=8.5):
    t=d.add_table(rows=1,cols=len(h)); t.style='Table Grid'; t.alignment=WD_TABLE_ALIGNMENT.CENTER
    for i,x in enumerate(h):
        c=t.rows[0].cells[i]; c.text=''; r=c.paragraphs[0].add_run(str(x)); r.bold=True; r.font.size=Pt(fs); r.font.color.rgb=RGBColor(255,255,255); shade(c,'1F3A5F')
    for row in rows:
        cs=t.add_row().cells
        for i,x in enumerate(row):
            cs[i].text=''; cs[i].paragraphs[0].add_run(str(x)).font.size=Pt(fs)
    d.add_paragraph().paragraph_format.space_after=Pt(2); return t
def code(txt):
    for line in txt.rstrip().split('\n'):
        p=d.add_paragraph(); p.paragraph_format.space_after=Pt(0); p.paragraph_format.left_indent=Mm(2)
        r=p.add_run(line if line else ' '); r.font.name='Courier New'; r.font.size=Pt(7.5)
        r._element.rPr.rFonts.set(qn('w:eastAsia'),'Courier New')
    d.add_paragraph().paragraph_format.space_after=Pt(2)
def stmts(n):
    return [s.strip() for s in re.split(r';\s*\n',open(f'sql/q{n}.sql').read()) if re.search(r'(?im)^\s*(select|with)',re.sub(r'--.*','',s))]
def run(sql): c=con.execute(sql); return [x[0] for x in c.description],c.fetchall()
def sqlsec(n): code(open(f'sql/q{n}.sql').read())
# ---------- cover
para('Daffodil International University',24,True,True,NAVY,2)
para('Department of Computer Science and Engineering',12,False,True,after=0)
para('Faculty of Science and Information Technology',12,False,True,after=18)
para('ASSIGNMENT REPORT',11,False,True,RGBColor(0x80,0x80,0x80),4)
para('CarryBee Express Ltd.',24,True,True,after=0); para('Data Analyst Technical Assessment',20,True,True,after=6)
para('Task 1: SQL Assessment (Q1–Q6)   |   Task 2: Operations Dashboard',11,False,True,after=18)
t=d.add_table(rows=2,cols=2); t.style='Table Grid'
for i,x in enumerate([['Course Code: CSE438','Course Title: Business Intelligence'],['Semester: ____________','Section: ____________']]):
    for j,v in enumerate(x): t.rows[i].cells[j].text=v
d.add_paragraph()
t=d.add_table(rows=3,cols=1); t.style='Table Grid'
for i,v in enumerate(['Submitted To','Teacher Name: Md Hefzul Hossain Papon','Designation: Lecturer, Department of Computer Science & Engineering, Daffodil International University']):
    t.rows[i].cells[0].text=''; r=t.rows[i].cells[0].paragraphs[0].add_run(v); 
    if i==0: r.bold=True; r.font.color.rgb=RGBColor(255,255,255); shade(t.rows[0].cells[0],'1F3A5F')
d.add_paragraph()
table(['SL','Student ID','Name'],[[1,'0242310005101419','MD. Mahmudur Rahman Supto'],[2,'0242310005101627','Ayrin Akter Mitu'],[3,'0242310005101465','Tasnia Ahmed Era']],10)
para('Submission date: ____________________',9,after=2)
para('Live dashboard: https://mahmudscode.github.io/BI_ASSINGMENT/',9,after=0); para('Source code: https://github.com/mahmudscode/BI_ASSINGMENT',9,after=0)
d.add_page_break()
# ---------- contents
d.add_heading('Contents',1)
for l in ['1. Problem Statement and Method','2. Task 1 — SQL Assessment (Q1–Q6)','3. Task 2 — Operations Dashboard','4. Findings and Recommendations']: para(l,after=2)
para('Data used: orders (700), order_logs (4,052), delivery_men (48), customers (180). SQL environment: SQLite. Dashboard: HTML/CSS/JS.',after=8)
# ---------- problem
d.add_heading('1. Problem Statement and Method',1)
para('CarryBee Express Ltd. is a courier company whose operations team needs visibility into delivery performance. Using four datasets (orders, order_logs, delivery_men, customers) covering 700 closed consignments from 1 Mar to 21 Apr 2026, this work answers: (1) how reliably are orders delivered and how often is SLA breached; (2) which customers, cities and delivery men drive repeat deliveries, address mismatches, returns and city changes; and (3) what a monitoring dashboard should show so operations can act on city-level and delivery-man-level problems.')
d.add_heading('Method and formulas',2)
for b,t_ in [('Tooling: ','data imported from the .xlsx files into SQLite; analysis in SQL; dashboard as an interactive HTML/CSS/JS page.'),('Delivery success rate = ','orders with status Delivery / total orders.'),('Return ratio = ','Return orders / total orders (per day for the daily average; per delivery man for Q5).'),('Aging hours = ','order_delivery_date − order_pickup_date.'),('SLA breach = ','aging hours > 24 if pickup_city = delivery_city, otherwise > 48.'),('Tenure days = ','max(order_delivery_date) − joining_date.'),('Last 7 days = ','the 7 days ending at the dataset’s latest delivery date (historical data).'),('Registered city = ','text after the last comma of the customer address.'),('City change = ','order_logs row whose description contains “City Change processed”; reason parsed from the text after “Reason:”.'),('Techniques: ','aggregation, CTEs, window function (RANK) for Q4, conditional aggregation, string parsing, date arithmetic and joins.')]:
    p=rich([(b,True),(t_,False)]); p.paragraph_format.space_after=Pt(1)
d.add_page_break()
# ---------- task 1
d.add_heading('2. Task 1 — SQL Assessment',1)
d.add_heading('Q1. Delivery Success Rate and SLA Breach',2); sqlsec(1)
para('Results',bold=True)
for s in stmts(1): h,r=run(s); table(h,r)
rich([('Answer: ',True),('success rate = 67.57% (473/700); daily average return ratio = 28.55% (51 days); SLA breaches = 282 of 700 (40.29%): 120 same-city and 162 outside-city.',False)])
d.add_page_break()
d.add_heading('Q2. Multiple Deliveries to the Same Customer',2); sqlsec(2)
S=stmts(2)
h,r=run(S[0]); para('Result',bold=True); table(h,r)
h,r=run(S[1]); para('Supporting table — customers with more than one order in the window',bold=True); table(h,r,8)
rich([('Answer: ',True),('34 customers (23 if only delivered orders are counted). Window: 14 Apr 05:16 to 21 Apr 05:16 2026, anchored on the dataset’s latest date. Customer 1030 has 28 orders in the window, a likely bulk or business account.',False)])
d.add_page_break()
d.add_heading('Q3. Registered City vs. Delivery City Mismatch',2); sqlsec(3)
h,r=run(stmts(3)[0]); table(h,r)
rich([('Answer: ',True),('85 distinct customers (of 180) received at least one order in a city different from their registered city.',False)])
d.add_heading('Q4. Top 3 Delivery Men per Delivery City',2); sqlsec(4)
h,r=run(stmts(4)[0]); table(h,r,8)
para('Ties share a rank, so a few cities list more than three rows (Bogura, Feni, Gazipur, Narayanganj).')
d.add_page_break()
d.add_heading('Q5. Delivery Men with Tenure > 30 Days and Return Ratio > 20%',2); sqlsec(5)
h,r=run(stmts(5)[0]); para(f'Result — {len(r)} delivery men',bold=True); table(h,r,8)
d.add_page_break()
d.add_heading('Q6. City Change Cases from Order Logs',2); sqlsec(6)
S=stmts(6); h,r=run(S[1]); para('Summary',bold=True); table(h,r)
rich([('Answer: ',True),('111 orders had a City Change; 26 (23.4%) were ultimately returned (overall return rate: 26.9%). Each order has exactly one City Change log.',False)])
h,r=run(S[0]); para(f'All {len(r)} City Change orders',bold=True); table(h,r,7.5)
d.add_page_break()
# ---------- task 2
d.add_heading('3. Task 2 — Operations Dashboard',1)
rich([('Public dashboard link: ',True),('https://mahmudscode.github.io/BI_ASSINGMENT/',False)])
rich([('Source code: ',True),('https://github.com/mahmudscode/BI_ASSINGMENT',False)])
para('The dashboard is an interactive HTML/CSS/JS page with filters for pickup city, delivery city and order status. It covers total orders, delivery success rate, SLA breach count and rate, status mix, performance by delivery_city and delivery man performance, using only the supplied datasets. Metric definitions are identical to Task 1.')
para('Screenshot 1 — full dashboard, no filters.',bold=True); d.add_picture('shot1.png',width=Mm(170))
d.add_page_break()
para('Screenshot 2 — filtered to delivery city = Chattogram (60 orders, 56.7% success, 11.7% lost, 48.3% SLA breach). Every tile, chart and table recalculates when a filter changes.',bold=True); d.add_picture('shot2.png',width=Mm(170))
d.add_page_break()
para('Supplementary static views (same metrics, drawn in Python)',bold=True)
for i in (1,2,3): d.add_picture(f'dash{i}.png',width=Mm(170))
d.add_page_break()
# ---------- findings
d.add_heading('4. Findings and Recommendations',1)
para('Headline findings',bold=True)
for t_ in ['Only 67.6% of orders are delivered; 26.9% are returned and 5.6% lost. The daily average return ratio is 28.6%.',
 '40.3% of orders (282) breach SLA, and the rate is nearly the same for same-city (39.3%) and outside-city (41.0%) orders, which points to a handling-time problem, not distance. Median aging is 35.5 hours, so even same-city orders (24h SLA) typically take longer than a day.',
 'Barishal (60.6%), Chattogram (48.3%), Feni (47.8%) and Khulna (46.0%) have the worst SLA breach rates. Chattogram also has the lowest success rate (56.7%) and the highest lost rate (11.7%). Cumilla is the best city (76.5% success, 15.7% returns).',
 '32 of 48 delivery men with more than 30 days of tenure have a return ratio above 20%, against a company-wide 26.9%, so returns look systemic. The extreme cases are lyam (80%), lyay (71%) and lyaq (60%), but on small volumes (5–10 orders).',
 '111 orders (15.9%) had a city change after pickup. 43% were logged as customer-provided wrong address and 32% as customer-requested change. 60.4% of them breached SLA versus 40.3% overall, so re-routing is costly; 26 (23.4%) ended as returns.',
 '85 of 180 customers (47%) received an order outside their registered city. 34 customers got more than one order in the last 7 days; customer 1030 received 28, which looks like a business account.',
 'Sylhet and Dhaka carry 35% of delivery volume; delivery man 529 in Sylhet alone delivered 41 orders.']:
    d.add_paragraph(t_,style='List Number')
para('Recommendations',bold=True)
for t_ in ['Audit hub handling time between pickup and dispatch, since SLA breaches do not depend on distance.','Investigate Chattogram and Barishal first (lost orders and SLA).','Review return reasons and coach delivery men with high return ratios and real volume (for example 531 lybf: 25 orders, 44%).','Validate addresses at order creation to cut city changes; treat customer 1030 as a key account.']:
    d.add_paragraph(t_,style='List Bullet')
d.save('CarryBee_Assessment_Report.docx')
