"""Zippto Night Owl: reproducible cleaning, SQL answers and experiment.
AI assistance: ChatGPT (https://chatgpt.com/); validate results before submission.
"""
from pathlib import Path
from zipfile import ZipFile
import json, sqlite3
import pandas as pd
import numpy as np
from scipy import stats

ROOT=Path(__file__).resolve().parent
LAUNCH=pd.Timestamp("2026-09-28")
END=pd.Timestamp("2026-11-23")
CITIES={'bangalore':'Bengaluru','blr':'Bengaluru','bengaluru':'Bengaluru','mumbai':'Mumbai','bombay':'Mumbai','gurgaon':'Gurugram','gurugram':'Gurugram','hyd':'Hyderabad','hyderabad':'Hyderabad'}

def load():
    with ZipFile(ROOT/'dataset.zip') as z:
        def read(name): return pd.read_csv(z.open(name+'.csv'))
        raw, stores, customers, assignment, riders, rates = [read(n) for n in ['orders','stores','customers','experiment_assignment','riders','cost_rider_by_hour']]
        costs=json.loads(z.read('cost_sheet.json'))
    q=[]
    def log(issue,before,after,affected,fix):
        q.append(dict(issue=issue, before=int(before),after=int(after),affected=int(affected),fix=fix))
    n=len(raw)
    utc=raw.created_at.str.endswith('Z')
    exact=int(raw.duplicated().sum())
    log('UTC timestamps (raw)',n,n,utc.sum(),'Parse Z as UTC; add 5:30 to IST. App timestamps are already IST.')
    assert utc.equals(raw.source_system.eq('legacy_pos'))
    o=raw.copy()
    o['timestamp']=pd.to_datetime(o.created_at.where(~utc),errors='coerce').fillna(pd.to_datetime(o.created_at.where(utc),utc=True,errors='coerce').dt.tz_convert('Asia/Kolkata').dt.tz_localize(None))
    assert o.timestamp.notna().all()
    canonical=o.city.str.strip().str.lower().map(CITIES)
    assert canonical.notna().all()
    log('City aliases (raw)',n,n,(o.city!=canonical).sum(),'Trim, case-normalize, map aliases to four canonical cities.')
    o.city=canonical
    # Same order ID is duplicated across source systems. Verify business fields agree after normalization.
    compare=[c for c in o.columns if c not in ['created_at','source_system']]
    assert not o.drop_duplicates(compare).order_id.duplicated().any()
    o=o.drop_duplicates('order_id').copy()
    log('Duplicate order IDs',n,len(o),n-len(o),f'{exact} exact raw duplicates; {n-len(o)-exact} semantic duplicates after normalization; retain one row per ID.')
    b=len(o); o=o[~o.is_test].copy();log('Test rows',b,len(o),b-len(o),'Remove is_test=True before analysis.')
    b=len(o); o=o[o.status!='CANCELLED'].copy();log('Cancelled rows',b,len(o),b-len(o),'Exclude cancelled rows.')
    refunds=o[o.status.eq('REFUNDED')].copy()
    refunds['parent']=refunds.order_id.str.removesuffix('-R')
    d=o[o.status.eq('DELIVERED')].copy()
    assert refunds.parent.isin(d.order_id).all()
    refund=refunds.groupby('parent').gmv.sum().mul(-1)
    d['refund']=d.order_id.map(refund).fillna(0)
    log('Separate refund rows',len(o),len(d),len(refunds),'Remove -R suffix and aggregate negative GMV as positive refund on original delivery; never count as orders.')
    assert d.order_id.is_unique and d.delivered_minutes.notna().all() and (d.refund<=d.gmv+0.01).all()
    assert d.store_id.isin(stores.store_id).all() and d.customer_id.isin(customers.customer_id).all() and d.rider_id.isin(riders.rider_id).all()
    assert d.city.eq(d.store_id.map(stores.set_index('store_id').city)).all()
    d['date']=d.timestamp.dt.normalize()
    d['hour']=d.timestamp.dt.hour
    d['band']=np.where(d.hour<4,'Night','Day')
    d['week']=((d.date-LAUNCH).dt.days//7+1).astype(int)
    d['net_gmv']=d.gmv-d.refund
    d['ontime']=(d.delivered_minutes<=d.promised_minutes).astype(int)
    d['rider_cost']=d.hour.map(rates.set_index('hour').rider_cost_per_order)
    d['packaging']=costs['packaging_cost_per_order']
    # Cost sheet explicitly defines net revenue using original GMV, not net GMV.
    d['revenue']=costs['gross_margin_on_goods']*(d.gmv-d.discount)+d.delivery_fee
    d['variable_margin']=d.revenue-d.rider_cost-d.packaging
    d=d.merge(assignment[['customer_id','experiment_group']],on='customer_id',how='left',validate='many_to_one')
    assert d.experiment_group.notna().all()
    launch=d[(d.timestamp>=LAUNCH)&(d.timestamp<END)].copy()
    assert len(launch)==(d.timestamp>=LAUNCH).sum()
    night=launch[launch.band.eq('Night')]
    enabled=stores[stores.night_enabled][['store_id','city']]
    ledger=enabled.merge(pd.DataFrame({'date':pd.date_range(LAUNCH,END-pd.Timedelta(days=1))}),how='cross')
    counts=night.groupby(['store_id','date']).size().rename('orders').reset_index()
    ledger=ledger.merge(counts,on=['store_id','date'],how='left').fillna({'orders':0})
    ledger['fixed_cost']=costs['night_store_cost_per_store_per_night_inr']
    ledger['week']=((ledger.date-LAUNCH).dt.days//7+1).astype(int)
    assert night.store_id.isin(enabled.store_id).all()
    # Allocate fixed cost of active store-nights to their orders; empty store-nights
    # are allocated across other night orders in the same city-date (or city-week).
    launch['store_cost']=0.
    active=ledger[ledger.orders>0].set_index(['store_id','date'])
    keys=pd.MultiIndex.from_frame(night[['store_id','date']])
    launch.loc[night.index,'store_cost']=(active.fixed_cost/active.orders).reindex(keys).to_numpy()
    empty=ledger[ledger.orders.eq(0)].groupby(['city','date']).fixed_cost.sum()
    for (city,date),cost in empty.items():
        mask=(launch.city==city)&(launch.date==date)&(launch.band=='Night')
        if not mask.any():
            w=(date-LAUNCH).days//7+1
            mask=(launch.city==city)&(launch.week==w)&(launch.band=='Night')
        assert mask.any()
        launch.loc[mask,'store_cost']+=cost/mask.sum()
    assert np.isclose(launch.store_cost.sum(),ledger.fixed_cost.sum())
    launch['margin']=launch.variable_margin-launch.store_cost
    launch['refund_adjusted_margin']=launch.margin-costs['gross_margin_on_goods']*launch.refund
    log('Empty night store-nights',len(ledger),len(ledger),ledger.orders.eq(0).sum(),'Charge every enabled store-night; allocate empty-night cost to city-date or city-week night orders.')
    audit=pd.DataFrame(q)
    return d,launch,ledger,audit,customers,assignment

SQL={
1:"SELECT COUNT(*) AS delivered_orders FROM delivered",
2:"SELECT city, ROUND(SUM(net_gmv),2) AS net_gmv FROM launch GROUP BY city ORDER BY net_gmv DESC",
3:"SELECT ROUND(100.0*AVG(CASE WHEN band='Night' THEN 1.0 ELSE 0 END),4) AS night_share_pct FROM launch",
4:"SELECT band, ROUND(AVG(gmv),2) AS aov FROM launch GROUP BY band",
5:"SELECT band, ROUND(100.0*AVG(ontime),4) AS on_time_pct FROM launch GROUP BY band",
6:"SELECT band, ROUND(SUM(revenue-rider_cost-packaging-store_cost)/COUNT(*),2) AS margin_per_order FROM launch GROUP BY band",
7:"SELECT city, ROUND(SUM(margin)/COUNT(*),2) AS margin_per_night_order FROM launch WHERE band='Night' GROUP BY city ORDER BY SUM(margin)/COUNT(*) LIMIT 1",
8:"WITH n AS (SELECT customer_id, COUNT(*) AS orders FROM launch WHERE band='Night' GROUP BY customer_id) SELECT ROUND(100.0*AVG(CASE WHEN orders>=2 THEN 1.0 ELSE 0 END),4) AS repeat_pct FROM n",
9:"SELECT band, ROUND(100.0*SUM(refund)/SUM(gmv),4) AS refund_rate_pct FROM launch GROUP BY band",
10:"SELECT affected AS duplicate_rows_removed FROM audit WHERE issue='Duplicate order IDs'",
11:"SELECT affected AS raw_utc_rows FROM audit WHERE issue='UTC timestamps (raw)'",
12:"WITH g AS (SELECT a.experiment_group, COUNT(l.order_id)*1.0/COUNT(DISTINCT a.customer_id) AS orders_per_assigned_user FROM assignment a LEFT JOIN launch l ON a.customer_id=l.customer_id AND l.band='Night' GROUP BY a.experiment_group) SELECT *, ROUND(100.0*(orders_per_assigned_user/(SELECT orders_per_assigned_user FROM g WHERE experiment_group='control')-1),4) AS lift_vs_control_pct FROM g"
}

def answers(d,l,a,assignment):
    with sqlite3.connect(':memory:') as db:
        for name,x in [('delivered',d),('launch',l),('audit',a),('assignment',assignment)]:
            x.to_sql(name,db,index=False)
        return {i:pd.read_sql_query(sql,db) for i,sql in SQL.items()}

def experiment(d,l,customers,assignment):
    # ITT: one row per assigned customer, including zero-order users.
    users=assignment.merge(customers,on='customer_id',validate='one_to_one')
    pre=d[d.timestamp<LAUNCH].groupby('customer_id').size()
    users['pre_orders']=users.customer_id.map(pre).fillna(0)
    night=l[l.band=='Night']
    agg=night.groupby('customer_id').agg(orders=('order_id','size'),gmv=('gmv','sum'),margin=('margin','sum'),variable_margin=('variable_margin','sum'))
    u=users.merge(agg,on='customer_id',how='left').fillna({'orders':0,'gmv':0,'margin':0,'variable_margin':0})
    u['converted']=(u.orders>0).astype(int)
    f=u[u.experiment_group=='free_delivery']; c=u[u.experiment_group=='control']
    out=[]
    def row(metric,x,y):
        x=np.asarray(x,float); y=np.asarray(y,float)
        delta=x.mean()-y.mean()
        se=np.sqrt(x.var(ddof=1)/len(x)+y.var(ddof=1)/len(y))
        p=stats.ttest_ind(x,y,equal_var=False).pvalue
        out.append([metric,x.mean(),y.mean(),delta,delta-1.96*se,delta+1.96*se,p])
    for metric,col in [('Night conversion (fraction)','converted'),('Night orders / assigned user','orders'),('Night margin / assigned user (INR)','margin'),('Variable margin / assigned user (INR)','variable_margin'),('Pre-launch orders / assigned user','pre_orders')]:
        row(metric,f[col],c[col])
    # Ratio-of-sums (AOV, margin/order), customer-clustered delta-method variance.
    for metric,col in [('Night AOV (INR)','gmv'),('Night margin / order (INR)','margin')]:
        def ratio(g):
            r=g[col].sum()/g.orders.sum()
            influence=(g[col]-r*g.orders)/g.orders.mean()
            return r,influence.var(ddof=1)/len(g)
        x,vx=ratio(f);y,vy=ratio(c);se=np.sqrt(vx+vy);delta=x-y
        out.append([metric,x,y,delta,delta-1.96*se,delta+1.96*se,2*stats.norm.sf(abs(delta/se))])
    table=pd.DataFrame(out,columns=['metric','free_delivery','control','difference','ci_low','ci_high','p_value'])
    city=pd.crosstab(u.city,u.experiment_group)
    balance={'n_free':len(f),'n_control':len(c),'sample_ratio_p':stats.binomtest(len(f),len(u),0.5).pvalue,'city_balance_p':stats.chi2_contingency(city).pvalue}
    weekly=night.groupby(['week','experiment_group']).size().unstack(fill_value=0).reindex(range(1,9),fill_value=0)
    weekly=weekly.div(assignment.experiment_group.value_counts(),axis=1)
    weekly['lift_pct']=100*(weekly.free_delivery/weekly.control-1)
    return table,balance,weekly.reset_index(),city.reset_index(),u

def main():
    d,l,ledger,a,customers,assignment=load()
    results=answers(d,l,a,assignment)
    e,b,w,city,u=experiment(d,l,customers,assignment)
    out=ROOT/'outputs';out.mkdir(exist_ok=True)
    a.to_csv(out/'data_quality.csv',index=False)
    e.to_csv(out/'experiment.csv',index=False);w.to_csv(out/'weekly_experiment.csv',index=False)
    city.to_csv(out/'randomization_city.csv',index=False)
    (out/'randomization.json').write_text(json.dumps(b,indent=2))
    ledger.to_csv(out/'store_night_costs.csv',index=False)
    econ=l.groupby(['city','hour','band']).agg(orders=('order_id','size'),gmv=('gmv','sum'),discount=('discount','sum'),revenue=('revenue','sum'),rider=('rider_cost','sum'),packaging=('packaging','sum'),store=('store_cost','sum'),margin=('margin','sum')).reset_index()
    econ['margin_per_order']=econ.margin/econ.orders
    econ.to_csv(out/'hourly_unit_economics.csv',index=False)
    with open(out/'answers.md','w') as f:
        f.write('# 12 business questions — verified SQL results\n\n')
        for i,t in results.items():
            f.write(f'## Q{i}\n\n'+('| '+' | '.join(t.columns)+' |\n| '+' | '.join(['---']*len(t.columns))+' |\n'+'\n'.join('| '+' | '.join(map(str,row))+' |' for row in t.itertuples(index=False,name=None)))+'\n\n```sql\n'+SQL[i]+'\n```\n\n')
    (ROOT/'queries.sql').write_text('\n\n'.join(f'-- Q{i}\n{sql};' for i,sql in SQL.items()))
    # Independent acceptance checks: reconcile counts and totals.
    assert results[1].iloc[0,0]==len(d)
    assert np.isclose(results[2].net_gmv.sum(),l.net_gmv.sum(),atol=.03)
    assert np.isclose(results[3].iloc[0,0],100*l.band.eq('Night').mean(),atol=.0001)
    print(a.to_string(index=False));print('\n',b);print(e.to_string(index=False));print(w.to_string(index=False))
    for i,t in results.items(): print('Q',i,'\n',t.to_string(index=False))

if __name__=='__main__':main()
