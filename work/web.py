import pandas as pd, json, sqlite3
con=sqlite3.connect('carrybee.db')
o=pd.read_sql("select order_id id,order_status st,customer_id cu,delivery_man_id dm,pickup_city pc,delivery_city dc,order_pickup_date p,order_delivery_date d from orders",con)
m=pd.read_sql("select id,name,working_area wa,joining_date j from delivery_men",con)
html=open('web_template.html').read().replace('__ORDERS__',o.to_json(orient='records')).replace('__MEN__',m.to_json(orient='records'))
open('dashboard.html','w').write(html)
