import pandas as pd, sqlite3, os
D="/home/rashedul/project/BI_ASSINGMENT/Dataset (1)/"
if os.path.exists('carrybee.db'): os.remove('carrybee.db')
con=sqlite3.connect('carrybee.db')
for f in ['orders','order_logs','delivery_men','customers']:
    d=pd.read_excel(D+f+'.xlsx')
    for c in d.columns:
        if str(d[c].dtype).startswith('datetime'): d[c]=d[c].dt.strftime('%Y-%m-%d %H:%M:%S')
    d.to_sql(f,con,index=False)
