import sqlite3, pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
con=sqlite3.connect('carrybee.db')
o=pd.read_sql("select * from orders",con,parse_dates=['order_pickup_date','order_delivery_date'])
dm=pd.read_sql("select * from delivery_men",con,parse_dates=["joining_date"])
o['aging']=(o.order_delivery_date-o.order_pickup_date).dt.total_seconds()/3600
o['same']=o.pickup_city==o.delivery_city
o['breach']=o.aging>np.where(o.same,24,48)
o['deliv']=o.order_status=='Delivery'; o['ret']=o.order_status=='Return'; o['lost']=o.order_status=='Lost'
NAVY,TEAL,RED,AMB,GRY='#1f3a5f','#2a9d8f','#e76f51','#e9c46a','#8d99ae'
SC={'Delivery':TEAL,'Return':AMB,'Lost':RED}
plt.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','axes.titlesize':11,'axes.titlelocation':'left'})
def kpis(fig,items,y=0.86):
    for i,(l,v,c) in enumerate(items):
        x=0.03+i*0.19
        fig.patches.append(plt.Rectangle((x,y-0.01),0.175,0.09,transform=fig.transFigure,color='#f4f6f9',zorder=0))
        fig.text(x+0.01,y+0.05,v,fontsize=22,weight='bold',color=c); fig.text(x+0.01,y+0.012,l,fontsize=9,color=GRY)
def head(fig,t,s): 
    fig.patches.append(plt.Rectangle((0,0.955),1,0.045,transform=fig.transFigure,color=NAVY))
    fig.text(0.02,0.968,t,color='w',fontsize=15,weight='bold'); fig.text(0.98,0.97,s,color='w',fontsize=9,ha='right')
sub=f"CarryBee Express · {o.order_pickup_date.min():%d %b}–{o.order_delivery_date.max():%d %b %Y} · closed consignments"
N=len(o)
# ---- Page 1
f=plt.figure(figsize=(14,8.5)); head(f,'Operations Overview',sub)
kpis(f,[('Total orders',f'{N}',NAVY),('Delivery success rate',f'{o.deliv.mean():.1%}',TEAL),('Return rate',f'{o.ret.mean():.1%}',AMB),('Lost rate',f'{o.lost.mean():.1%}',RED),('SLA breaches',f'{o.breach.sum()} ({o.breach.mean():.1%})',RED)])
ax=f.add_axes([0.03,0.47,0.25,0.30]); vc=o.order_status.value_counts()
ax.pie(vc,labels=[f'{k}\n{v} ({v/N:.0%})' for k,v in vc.items()],colors=[SC[k] for k in vc.index],wedgeprops=dict(width=0.4),startangle=90,textprops={'fontsize':9}); ax.set_title('Status mix')
ax=f.add_axes([0.36,0.47,0.62,0.30]); d=o.groupby(o.order_delivery_date.dt.date).agg(n=('deliv','size'),r=('ret','mean'))
ax.bar(d.index,d.n,color=NAVY,alpha=.85); ax.set_ylabel('Orders closed / day'); ax.set_title('Daily closed orders (bars) & return ratio (line)')
a2=ax.twinx(); a2.plot(d.index,d.r*100,color=AMB,lw=2); a2.set_ylabel('Return ratio %'); a2.spines['top'].set_visible(False)
ax=f.add_axes([0.06,0.08,0.28,0.28]); g=o.groupby('same').breach.agg(['mean','sum']); lab=['Outside-city\n(48h SLA)','Same-city\n(24h SLA)']
ax.bar(lab,[g.loc[False,'mean']*100,g.loc[True,'mean']*100],color=[RED,AMB]); ax.set_title('SLA breach rate by segment (%)')
for i,k in enumerate([False,True]): ax.text(i,g.loc[k,'mean']*100+1,f"{g.loc[k,'mean']:.1%}\n({g.loc[k,'sum']} orders)",ha='center',fontsize=9)
ax.set_ylim(0,55)
ax=f.add_axes([0.42,0.08,0.26,0.28]); ax.hist(o.aging.clip(upper=120),bins=30,color=GRY); ax.axvline(24,color=AMB,ls='--'); ax.axvline(48,color=RED,ls='--'); ax.set_title('Aging distribution (hrs; dashed = 24h / 48h SLA)'); ax.set_xlabel('Pickup → final status (hrs)')
ax=f.add_axes([0.76,0.08,0.22,0.28]); w=o.groupby(o.order_pickup_date.dt.to_period('W').dt.start_time).deliv.mean()*100
ax.plot(w.index,w.values,marker='o',color=TEAL); ax.set_title('Weekly success rate (%)'); ax.tick_params(axis='x',labelrotation=45,labelsize=8)
f.savefig('dash1.png',dpi=110); plt.close()
# ---- Page 2 City
c=o.groupby('delivery_city').agg(n=('deliv','size'),succ=('deliv','mean'),ret=('ret','mean'),lost=('lost','mean'),br=('breach','mean'),age=('aging','mean')).sort_values('n')
f=plt.figure(figsize=(14,8.5)); head(f,'City-level Performance (delivery_city)',sub)
ax=f.add_axes([0.07,0.55,0.26,0.33]); ax.barh(c.index,c.n,color=NAVY); ax.set_title('Orders by delivery city')
for i,v in enumerate(c.n): ax.text(v+1,i,v,va='center',fontsize=8)
ax=f.add_axes([0.40,0.55,0.26,0.33]); ax.barh(c.index,c.succ*100,color=[TEAL if v>=o.deliv.mean() else AMB for v in c.succ]); ax.axvline(o.deliv.mean()*100,color='k',ls='--',lw=1); ax.set_title('Success rate % (dashed = overall)'); ax.set_yticklabels([])
ax=f.add_axes([0.73,0.55,0.25,0.33]); ax.barh(c.index,c.br*100,color=[RED if v>=o.breach.mean() else GRY for v in c.br]); ax.axvline(o.breach.mean()*100,color='k',ls='--',lw=1); ax.set_title('SLA breach % (dashed = overall)'); ax.set_yticklabels([])
ax=f.add_axes([0.09,0.14,0.38,0.30]); m=pd.crosstab(o.pickup_city,o.delivery_city); im=ax.imshow(m,cmap='Blues'); ax.set_xticks(range(len(m.columns))); ax.set_xticklabels(m.columns,rotation=60,ha='right',fontsize=8); ax.set_yticks(range(len(m.index))); ax.set_yticklabels(m.index,fontsize=8); ax.set_title('Pickup city (rows) → Delivery city (cols), orders'); ax.spines[:].set_visible(False)
for i in range(m.shape[0]):
    for j in range(m.shape[1]): ax.text(j,i,m.iloc[i,j],ha='center',va='center',fontsize=7,color='w' if m.iloc[i,j]>m.values.max()*.55 else 'k')
ax=f.add_axes([0.55,0.07,0.43,0.36]); ax.axis('off'); ax.set_title('City scorecard (sorted by volume)')
t=c.iloc[::-1].reset_index(); rows=[[r.delivery_city,r.n,f'{r.succ:.1%}',f'{r.ret:.1%}',f'{r.lost:.1%}',f'{r.br:.1%}',f'{r.age:.0f}'] for r in t.itertuples()]
tb=ax.table(cellText=rows,colLabels=['City','Orders','Success','Return','Lost','SLA breach','Avg hrs'],loc='upper center',cellLoc='center'); tb.auto_set_font_size(False); tb.set_fontsize(8); tb.scale(1,1.3)
for k,cell in tb.get_celld().items():
    if k[0]==0: cell.set_facecolor(NAVY); cell.set_text_props(color='w',weight='bold')
f.savefig('dash2.png',dpi=110); plt.close()
# ---- Page 3 Delivery men
s=o.groupby('delivery_man_id').agg(n=('deliv','size'),d=('deliv','sum'),r=('ret','sum'),br=('breach','mean')).join(dm.set_index('id'))
s['rr']=s.r/s.n; mx=o.order_delivery_date.max(); s['ten']=(mx-s.joining_date).dt.days
s['flag']=(s.ten>30)&(s.rr>0.2)
f=plt.figure(figsize=(14,8.5)); head(f,'Delivery Man Performance',sub)
kpis(f,[('Active delivery men',f'{len(s)}',NAVY),('Avg orders / man',f'{s.n.mean():.1f}',NAVY),('Avg return ratio',f'{s.r.sum()/s.n.sum():.1%}',AMB),('Flagged (tenure>30d, return>20%)',f'{int(s.flag.sum())}',RED),('Top performer',f'{s.d.idxmax()} ({int(s.d.max())})',TEAL)])
t=s.sort_values('d').tail(12)
ax=f.add_axes([0.14,0.10,0.22,0.62]); ax.barh([f'{i} {n} ({a})' for i,n,a in zip(t.index,t.name,t.working_area)],t.d,color=TEAL); ax.set_title('Top 12 by delivered orders'); ax.tick_params(labelsize=8)
ax=f.add_axes([0.47,0.10,0.27,0.62]); ax.scatter(s.n,s.rr*100,s=s.ten*1.2,c=[RED if x else GRY for x in s.flag],alpha=.7); ax.axhline(20,color='k',ls='--',lw=1); ax.set_xlabel('Total orders'); ax.set_ylabel('Return ratio %'); ax.set_title('Volume vs return ratio (red = flagged)')
ax=f.add_axes([0.78,0.10,0.20,0.62]); ax.axis('off'); ax.set_title('Highest return ratio (flagged)')
tt=s[s.flag].sort_values('rr',ascending=False).head(12)
tb=ax.table(cellText=[[i,r['name'],int(r.n),f'{r.rr:.0%}'] for i,r in tt.iterrows()],colLabels=['ID','Name','Orders','Return'],loc='upper center'); tb.auto_set_font_size(False); tb.set_fontsize(8); tb.scale(1,1.4)
for k,cell in tb.get_celld().items():
    if k[0]==0: cell.set_facecolor(NAVY); cell.set_text_props(color='w',weight='bold')
f.savefig('dash3.png',dpi=110); plt.close()
# CSV for Looker/Power BI
o.drop(columns=[]).to_csv('orders_enriched.csv',index=False); s.reset_index().to_csv('delivery_man_summary.csv',index=False)
