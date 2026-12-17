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
S+= [Spacer(1,40*mm),Paragraph('CarryBee Express Ltd.',ParagraphStyle('t',parent=H1,fontSize=26,alignment=1)),
 Paragraph('Data Analyst Technical Assessment — Solution',ParagraphStyle('t2',parent=H2,alignment=1)),Spacer(1,8*mm),
 Paragraph('<b>Task 1</b> — SQL Assessment (Q1–Q6)<br/><b>Task 2</b> — Operations Dashboard',ParagraphStyle('t3',parent=B,alignment=1,fontSize=12,leading=18)),Spacer(1,10*mm),
 Paragraph('<b>General notes.</b> Queries were written and executed in SQLite (data imported from the four supplied .xlsx files: 700 orders, 4,052 order_logs rows, 48 delivery men, 180 customers). Datetimes are stored as ISO text. All 700 orders have a closing timestamp and a final status (Delivery 473 / Return 188 / Lost 39). Orders, customers and delivery men join with no orphan keys. Where the brief was ambiguous, the assumption is stated in the comments at the top of each query.',B),PageBreak()]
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
 Paragraph('<b>Public dashboard link:</b> [INSERT LOOKER STUDIO / POWER BI "PUBLISH TO WEB" LINK HERE]<br/><b>PBIX download link (optional):</b> [INSERT GOOGLE DRIVE LINK HERE]',B),
 Paragraph('The three pages below cover total orders, delivery success rate, SLA breach count/rate, status mix, delivery_city performance and delivery man performance, using only the supplied datasets. Metric definitions are identical to Task 1 (success = Delivery/total; breach = pickup→final-status hours above 24h same-city / 48h outside-city; city dimensions = pickup_city and delivery_city).',B),
 Paragraph('<b>Key insights:</b> Barishal has the worst SLA breach rate (60.6%) and Chattogram the lowest success rate (56.7%) and highest lost rate (11.7%); Cumilla is best (76.5% success). 32 of 48 delivery men with &gt;30 days tenure exceed a 20% return ratio, so returns look systemic rather than individual. Sylhet and Dhaka carry 35% of volume.',B)]
for i,t in enumerate(['Page 1 — Operations Overview','Page 2 — City-level Performance','Page 3 — Delivery Man Performance'],1):
    S+=[Paragraph(t,H2),Image(f'dash{i}.png',width=W,height=W*8.5/14)]
S+=[Paragraph('Source tables for the dashboard are provided as orders_enriched.csv and delivery_man_summary.csv.',B)]
def foot(c,d): c.setFont('Helvetica',7); c.setFillColor(colors.grey); c.drawString(15*mm,8*mm,'CarryBee Express Ltd. | Data Analyst Technical Assessment'); c.drawRightString(A4[0]-15*mm,8*mm,f'Page {d.page}')
SimpleDocTemplate('CarryBee_Assessment_Solution.pdf',pagesize=A4,leftMargin=15*mm,rightMargin=15*mm,topMargin=15*mm,bottomMargin=15*mm).build(S,onFirstPage=foot,onLaterPages=foot)
