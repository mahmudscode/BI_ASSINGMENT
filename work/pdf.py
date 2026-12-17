import sqlite3, re
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import *
con=sqlite3.connect('carrybee.db')
ss=getSampleStyleSheet(); H1=ss['Heading1']; H2=ss['Heading2']; B=ss['BodyText']
code=ParagraphStyle('c',fontName='Courier',fontSize=6.8,leading=8.2,backColor=colors.HexColor('#f4f6f9'),borderPadding=4,leftIndent=2)
W=A4[0]-30*mm
def run(sql):
    cur=con.execute(sql); return [d[0] for d in cur.description],cur.fetchall()
def tbl(h,rows,fs=7.5,cw=None):
    t=Table([h]+[[str(x) for x in r] for r in rows],repeatRows=1,colWidths=cw)
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#1f3a5f')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('FONTSIZE',(0,0),(-1,-1),fs),('GRID',(0,0),(-1,-1),.25,colors.grey),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f4f6f9')]),('TOPPADDING',(0,0),(-1,-1),1.5),('BOTTOMPADDING',(0,0),(-1,-1),1.5)]))
    return t
def sqlblock(n):
    txt=open(f'sql/q{n}.sql').read().replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
    return XPreformatted(txt,code)
def stmts(n):
    return [s.strip() for s in re.split(r';\s*\n',open(f'sql/q{n}.sql').read()) if re.search(r'(?im)^\s*(select|with)',re.sub(r'--.*','',s))]
S=[]
ctr=lambda n,**k: ParagraphStyle(n,parent=B,alignment=1,**k)
def kv(rows,cw,hdr=True):
    t=Table(rows,colWidths=cw); t.setStyle(TableStyle([('FONTSIZE',(0,0),(-1,-1),10),('GRID',(0,0),(-1,-1),.5,colors.HexColor('#8d99ae')),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]+([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#1f3a5f')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold')] if hdr else []))); return t
S+=[Spacer(1,6*mm),Paragraph('Daffodil International University',ctr('u',fontSize=22,leading=26,fontName='Helvetica-Bold',textColor=colors.HexColor('#1f3a5f'))),
 Paragraph('Department of Computer Science and Engineering',ctr('d',fontSize=12,leading=16)),Paragraph('Faculty of Science and Information Technology',ctr('f',fontSize=12,leading=16)),Spacer(1,10*mm),
 Paragraph('ASSIGNMENT REPORT',ctr('r',fontSize=11,leading=14,textColor=colors.grey)),Spacer(1,2*mm),
 Paragraph('CarryBee Express Ltd.<br/>Data Analyst Technical Assessment',ctr('t',fontSize=22,leading=28,fontName='Helvetica-Bold')),Spacer(1,3*mm),
 Paragraph('Task 1: SQL Assessment (Q1–Q6) &nbsp;|&nbsp; Task 2: Operations Dashboard',ctr('s',fontSize=11,leading=15)),Spacer(1,10*mm),
 kv([['Course Code','Course Title'],['______________','______________________________'],['Semester','Section'],['______________','______________']],[W*.45,W*.55]) if False else
 kv([['Course Code: CSE438','Course Title: Business Intelligence'],['Semester: ____________','Section: ____________']],[W*.4,W*.6],hdr=False),Spacer(1,6*mm),
 kv([['Submitted To',''],['Teacher Name: Md Hefzul Hossain Papon',''],['Designation: Lecturer, Department of Computer Science &amp; Engineering, Daffodil International University','']],[W*.7,W*.3]) if False else
 kv([['Submitted To'],['Teacher Name: Md Hefzul Hossain Papon'],['Designation: Lecturer, Department of Computer Science &amp; Engineering, Daffodil International University']],[W]),Spacer(1,6*mm),
 kv([['SL','Student ID','Name'],['1','0242310005101419','MD. Mahmudur Rahman Supto'],['2','0242310005101627','Ayrin Akter Mitu'],['3','0242310005101465','Tasnia Ahmed Era']],[W*.1,W*.35,W*.55]),Spacer(1,8*mm),
 Paragraph('Submission date: ____________________<br/>Live dashboard: https://mahmudscode.github.io/BI_ASSINGMENT/<br/>Source code: https://github.com/mahmudscode/BI_ASSINGMENT',ctr('x',fontSize=9,leading=14,textColor=colors.grey)),PageBreak(),
 Paragraph('Contents',H1),Paragraph('1. Problem Statement and Method<br/>2. Task 1 — SQL Assessment: Q1 Delivery success and SLA breach; Q2 Repeat customers; Q3 City mismatch; Q4 Top delivery men; Q5 Tenure and return ratio; Q6 City change cases<br/>3. Task 2 — Operations Dashboard (live link, screenshots)<br/>4. Findings and Recommendations<br/><br/><b>Data used:</b> orders (700), order_logs (4,052), delivery_men (48), customers (180). Environment: SQLite for SQL; HTML/CSS/JS for the dashboard.',B),PageBreak()]
S+=[Paragraph('Problem Statement',H1),Paragraph('CarryBee Express Ltd. is a courier company whose operations team needs visibility into delivery performance. Using four datasets (orders, order_logs, delivery_men, customers) covering 700 closed consignments from 1 Mar to 21 Apr 2026, this work answers: (1) how reliably are orders delivered and how often is SLA breached; (2) which customers, cities and delivery men drive repeat deliveries, address mismatches, returns and city changes; and (3) what a monitoring dashboard should show so operations can act on city-level and delivery-man-level problems.',B),
Paragraph('Method and Formulas',H2),
Paragraph('<b>Tooling:</b> data imported from the .xlsx files into SQLite; analysis in SQL; dashboard as an interactive HTML/CSS/JS page; static charts for this PDF drawn in Python.<br/><b>Delivery success rate</b> = orders with status Delivery / total orders.<br/><b>Return ratio</b> = Return orders / total orders (per day for the daily average, per delivery man for Q5).<br/><b>Aging hours</b> = order_delivery_date - order_pickup_date.<br/><b>SLA breach</b> = aging hours &gt; 24 if pickup_city = delivery_city, else &gt; 48.<br/><b>Tenure days</b> = max(order_delivery_date) - joining_date.<br/><b>Last 7 days</b> = the 7 days ending at the dataset max delivery date (historical data).<br/><b>Registered city</b> = text after the last comma of the customer address.<br/><b>City change</b> = order_logs row whose description contains "City Change processed"; reason parsed from text after "Reason:".<br/><b>Techniques used:</b> aggregation, CTEs, window function (RANK) for Q4, conditional aggregation, string parsing, date arithmetic and joins.',B),PageBreak()]
S+=[Paragraph('Task 1 — SQL Assessment',H1)]
# Q1
S+=[Paragraph('Q1. Delivery Success Rate and SLA Breach',H2),sqlblock(1),Paragraph('<b>Results</b>',B)]
for s in stmts(1): h,r=run(s); S+=[tbl(h,r,cw=None),Spacer(1,2*mm)]
S+=[Paragraph('<b>Answer:</b> success rate = <b>67.57%</b> (473/700); daily average return ratio = <b>28.55%</b> (over 51 days); SLA breaches = <b>282</b> of 700 (40.29%): 120 same-city, 162 outside-city.',B),PageBreak()]
S+=[Paragraph('Q2. Multiple Deliveries to the Same Customer',H2),sqlblock(2)]
for i,s in enumerate(stmts(2)):
    h,r=run(s)
    if i==1:
        S+=[Paragraph('<b>Supporting table — customers with &gt;1 order in the window</b>',B),tbl(h,r,fs=7)]
    else: S+=[Paragraph('<b>Result</b>',B),tbl(h,r),Spacer(1,2*mm)]
S+=[Paragraph('<b>Answer:</b> <b>34</b> customers (23 if only delivered orders are counted). Window = 14 Apr 05:16 to 21 Apr 05:16 2026, anchored on the dataset max date. Note customer 1030 has 28 orders in the window, a likely bulk/merchant account.',B),PageBreak()]
S+=[Paragraph('Q3. Registered City vs. Delivery City Mismatch',H2),sqlblock(3)]
h,r=run(stmts(3)[0]); S+=[tbl(h,r),Paragraph('<b>Answer: 85</b> distinct customers (of 180) received at least one order in a city different from the registered city.',B),Spacer(1,4*mm)]
S+=[Paragraph('Q4. Top 3 Delivery Men per Delivery City',H2),sqlblock(4)]
h,r=run(stmts(4)[0]); S+=[tbl(h,r,fs=7),Paragraph('Ties share a rank (e.g. Bogura, Feni, Gazipur, Narayanganj), so a few cities list more than three rows.',B),PageBreak()]
S+=[Paragraph('Q5. Delivery Men with Tenure &gt; 30 Days and Return Ratio &gt; 20%',H2),sqlblock(5)]
h,r=run(stmts(5)[0]); S+=[Paragraph(f'<b>Result — {len(r)} delivery men</b>',B),tbl(h,r,fs=7),PageBreak()]
S+=[Paragraph('Q6. City Change Cases from Order Logs',H2),sqlblock(6)]
st=stmts(6); h,r=run(st[1]); S+=[Paragraph('<b>Summary</b>',B),tbl(h,r),Paragraph('<b>Answer:</b> 111 orders had a City Change; <b>26</b> (23.4%) were ultimately returned (vs. 26.9% across all orders). Each order has exactly one City Change log.',B)]
h,r=run(st[0]); S+=[Paragraph(f'<b>All {len(r)} City Change orders</b>',B),tbl(h,r,fs=6.8,cw=[W*.14,W*.34,W*.16,W*.18,W*.18]),PageBreak()]
# Task 2
S+=[Paragraph('Task 2 — Operations Dashboard',H1),
 Paragraph('<b>Public dashboard link:</b> <a href="https://mahmudscode.github.io/BI_ASSINGMENT/" color="blue">https://mahmudscode.github.io/BI_ASSINGMENT/</a> (interactive HTML/CSS/JS dashboard with filters; source: github.com/mahmudscode/BI_ASSINGMENT)',B),
 Paragraph('The screenshots below cover total orders, delivery success rate, SLA breach count/rate, status mix, delivery_city performance and delivery man performance, using only the supplied datasets. Metric definitions are identical to Task 1 (success = Delivery/total; breach = pickup→final-status hours above 24h same-city / 48h outside-city; city dimensions = pickup_city and delivery_city).',B),
 Paragraph('<b>Key insights:</b> Barishal has the worst SLA breach rate (60.6%) and Chattogram the lowest success rate (56.7%) and highest lost rate (11.7%); Cumilla is best (76.5% success). 32 of 48 delivery men with &gt;30 days tenure exceed a 20% return ratio, so returns look systemic rather than individual. Sylhet and Dhaka carry 35% of volume.',B)]
from PIL import Image as PI
def shot(f): w,h=PI.open(f).size; return Image(f,width=W,height=W*h/w)
S+=[Paragraph('Dashboard screenshots (live interactive page)',H2),Paragraph('Screenshot 1 — full dashboard, no filters. KPIs, status mix, SLA breach by segment, daily closed orders, delivery_city success chart and scorecard, and the delivery man table (sortable; red = tenure &gt; 30 days and return ratio &gt; 20%).',B),shot('shot1.png'),PageBreak(),
 Paragraph('Screenshot 2 — filtered to delivery city = Chattogram (60 orders, 56.7% success, 11.7% lost, 48.3% SLA breach). The dropdowns for pickup city, delivery city and status re-calculate every tile, chart and table; clicking a city bar also applies the filter.',B),shot('shot2.png'),PageBreak(),
 Paragraph('Supplementary static views (same metrics, drawn in Python)',H2)]
for i,t in enumerate(['Operations Overview','City-level Performance','Delivery Man Performance'],1):
    S+=[Paragraph(t,B),Image(f'dash{i}.png',width=W,height=W*8.5/14)]
S+=[PageBreak(),Paragraph('Findings and Recommendations',H1),Paragraph('<b>Headline findings</b><br/>1. Only <b>67.6%</b> of orders are delivered; 26.9% are returned and 5.6% lost. The daily average return ratio is 28.6%.<br/>2. <b>40.3%</b> of orders (282) breach SLA, and the rate is nearly the same for same-city (39.3%) and outside-city (41.0%) orders, which points to a handling-time problem, not distance. Median aging is 35.5 hours, so even same-city orders (24h SLA) typically take longer than a day.<br/>3. <b>Barishal</b> (60.6%), Chattogram (48.3%), Feni (47.8%) and Khulna (46.0%) have the worst SLA breach rates. <b>Chattogram</b> also has the lowest success rate (56.7%) and the highest lost rate (11.7%). <b>Cumilla</b> is the best city (76.5% success, 15.7% returns).<br/>4. <b>32 of 48</b> delivery men with more than 30 days of tenure have a return ratio above 20%, against a company-wide 26.9%, so returns look systemic. The extreme cases are lyam (80%), lyay (71%) and lyaq (60%), but on small volumes (5-10 orders).<br/>5. <b>111 orders</b> (15.9%) had a city change after pickup. 43% of them were logged as customer-provided wrong address and 32% as customer-requested change. <b>60.4%</b> of them breached SLA versus 40.3% overall, so re-routing is costly; 26 (23.4%) ended as returns.<br/>6. <b>85 of 180 customers</b> (47%) received an order outside their registered city. <b>34 customers</b> got more than one order in the last 7 days; customer 1030 received 28, which looks like a business account.<br/>7. Sylhet and Dhaka carry 35% of delivery volume; delivery man 529 in Sylhet alone delivered 41 orders.<br/><br/><b>Recommendations</b><br/>- Audit hub handling time between pickup and dispatch, since SLA breaches do not depend on distance.<br/>- Investigate Chattogram and Barishal first (lost orders and SLA).<br/>- Review return reasons and coach delivery men with high return ratios and real volume (for example 531 lybf: 25 orders, 44%).<br/>- Validate addresses at order creation to cut city changes; treat customer 1030 as a key account.',B),PageBreak()]
S+=[Paragraph('Source tables for the dashboard are provided as orders_enriched.csv and delivery_man_summary.csv.',B)]
def foot(c,d): c.setFont('Helvetica',7); c.setFillColor(colors.grey); c.drawString(15*mm,8*mm,'CarryBee Express Ltd. | Data Analyst Technical Assessment'); c.drawRightString(A4[0]-15*mm,8*mm,f'Page {d.page}')
SimpleDocTemplate('CarryBee_Assessment_Solution.pdf',pagesize=A4,leftMargin=15*mm,rightMargin=15*mm,topMargin=15*mm,bottomMargin=15*mm).build(S,onFirstPage=foot,onLaterPages=foot)
