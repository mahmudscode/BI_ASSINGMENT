# CarryBee Express — Data Analyst Technical Assessment

SQL analysis and an interactive operations dashboard for 700 closed courier consignments (1 Mar – 21 Apr 2026).

**Live dashboard:** https://mahmudscode.github.io/BI_ASSINGMENT/
**Final report (PDF):** [work/CarryBee_Assessment_Solution.pdf](work/CarryBee_Assessment_Solution.pdf)

## Headline results

| Question | Answer |
|---|---|
| Q1 Delivery success rate | 67.57% (473 / 700) |
| Q1 Daily average return ratio | 28.55% |
| Q1 SLA breaches | 282 (40.29%): 120 same-city, 162 outside-city |
| Q2 Customers with >1 order in last 7 days | 34 |
| Q3 Customers delivered outside registered city | 85 |
| Q4 Top 3 delivery men per city | [sql/q4.sql](work/sql/q4.sql) |
| Q5 Tenure >30 days and return ratio >20% | 32 delivery men |
| Q6 City Change orders / ultimately returned | 111 / 26 |

## Repository layout

| Path | What it is |
|---|---|
| `work/sql/q1.sql` … `q6.sql` | The six queries, with assumptions in comments (SQLite dialect) |
| `work/CarryBee_Assessment_Solution.pdf` | Problem statement, methods, SQL, results, dashboard screenshots, findings |
| `docs/index.html` | Dashboard served by GitHub Pages (HTML/CSS/JS, data embedded, no dependencies) |
| `work/web_template.html`, `work/web.py` | Dashboard source and the script that embeds the data |
| `work/load.py` | Imports the four .xlsx files into `carrybee.db` (SQLite) |
| `work/dash.py`, `work/pdf.py` | Builds the static charts and the PDF report |
| `work/orders_enriched.csv`, `work/delivery_man_summary.csv` | Flat exports for Power BI / Looker Studio |

## Reproduce

```bash
pip install pandas openpyxl reportlab matplotlib pillow
cd work
python load.py                       # needs the dataset folder from the assessment
sqlite3 -header -column carrybee.db < sql/q1.sql
python web.py                        # rebuilds dashboard.html
python dash.py && python pdf.py      # rebuilds charts and the PDF
```

## Key assumptions

- SLA aging = `order_delivery_date − order_pickup_date`; breach if > 24h (same city) or > 48h (outside city), applied to all closed orders.
- "Last 7 days" is counted back from the latest `order_delivery_date`, since the data is historical.
- Registered city = text after the last comma of the customer address.
- A City Change is an `order_logs` row whose description contains "City Change processed".

The original datasets and assessment brief are not included in this repository.
