"""Streamlit dashboard — run: streamlit run app.py"""
import streamlit as st
import pandas as pd
import plotly.express as px
from analysis import load, answers, experiment, SQL

st.set_page_config(page_title="Zippto | Night Owl", page_icon="🌙", layout="wide")
st.markdown("""<style>
[data-testid="stMetric"]{border:1px solid #26374e;border-radius:12px;padding:16px;background:#142239}
[data-testid="stMetricLabel"],[data-testid="stMetricValue"]{color:#f4f6fa}
</style>""",unsafe_allow_html=True)
@st.cache_data(show_spinner="Calculating verified metrics…")
def prepare():
    d,l,ledger,a,c,g=load()
    return l,ledger,a,answers(d,l,a,g),experiment(d,l,c,g)
l,ledger,a,ans,(exp,balance,weekly,city,users)=prepare()
st.title("Zippto | Night Owl")
st.caption("Performance and experiment readout • 28 Sep–22 Nov 2026 • IST • Delivered orders only")
st.sidebar.header("Filters")
def pick(label,column):
    items=sorted(l[column].unique().tolist())
    return st.sidebar.multiselect(label,items,default=items)
cities=pick("City","city"); bands=pick("Hour band","band"); weeks=pick("Week after launch","week"); groups=pick("Experiment group","experiment_group")
x=l[l.city.isin(cities)&l.band.isin(bands)&l.week.isin(weeks)&l.experiment_group.isin(groups)]
if x.empty:
    st.warning("No matching orders. Change the filters.");st.stop()
def money(v):return f"₹{v:,.2f}"
def repeat(frame):
    return 100*frame.groupby('customer_id').size().ge(2).mean()
k=st.columns(6)
for cell,label,value in zip(k,["Orders","GMV","AOV","Margin / order","Repeat rate","On-time"],[f"{len(x):,}",money(x.gmv.sum()),money(x.gmv.mean()),money(x.margin.mean()),f"{repeat(x):.1f}%",f"{100*x.ontime.mean():.1f}%"]):
    cell.metric(label,value)
st.caption("Repeat rate: customers making 2+ orders within current filters. Fixed costs allocated at store-night level; empty nights spread across same city/date, with city/week fallback.")
overview,economics,ab,quality,questions,bonus=st.tabs(["Overview","Unit economics","Experiment","Data quality","12 answers","Bonus analysis"])
with overview:
    c1,c2=st.columns(2)
    trend=x.groupby(['week','band']).agg(orders=('order_id','size'),margin=('margin','mean')).reset_index()
    c1.plotly_chart(px.line(trend,x='week',y='orders',color='band',markers=True,title='Weekly order demand'),use_container_width=True)
    c2.plotly_chart(px.line(trend,x='week',y='margin',color='band',markers=True,title='Weekly margin per order (₹)'),use_container_width=True)
    by=x.groupby(['city','band']).agg(orders=('order_id','size'),margin_per_order=('margin','mean'),net_gmv=('net_gmv','sum'),on_time=('ontime','mean')).reset_index()
    st.plotly_chart(px.bar(by,x='city',y='margin_per_order',color='band',barmode='group',title='Margin by city and hour band'),use_container_width=True)
    st.dataframe(by,use_container_width=True,hide_index=True)
    st.subheader("Drill down: city → store → hour")
    city_choice=st.selectbox("City detail",sorted(x.city.unique()))
    drill=x[x.city==city_choice]
    store=st.selectbox("Store detail",sorted(drill.store_id.unique()))
    drill=drill[drill.store_id==store]
    st.dataframe(drill.groupby('hour').agg(orders=('order_id','size'),gmv=('gmv','sum'),margin_per_order=('margin','mean'),ontime=('ontime','mean')).reset_index(),hide_index=True,use_container_width=True)
with economics:
    st.subheader("Contribution margin bridge")
    st.caption("Cost-sheet formula: 22% × (GMV − discount) + delivery fee − rider − packaging − allocated night store cost. Refund-adjusted sensitivity shown separately.")
    m=x.groupby(['city','band']).agg(orders=('order_id','size'),gmv=('gmv','sum'),discount=('discount','sum'),revenue=('revenue','sum'),rider=('rider_cost','sum'),packaging=('packaging','sum'),store=('store_cost','sum'),margin=('margin','sum'),refund_adjusted_margin=('refund_adjusted_margin','sum')).reset_index()
    m['margin_per_order']=m.margin/m.orders
    m['refund_adjusted_margin_per_order']=m.refund_adjusted_margin/m.orders
    st.dataframe(m,hide_index=True,use_container_width=True)
    hour=x.groupby(['hour','city']).margin.mean().reset_index()
    st.plotly_chart(px.line(hour,x='hour',y='margin',color='city',markers=True,title='Hourly margin per order (₹)'),use_container_width=True)
    st.subheader("Store operating cost ledger")
    st.dataframe(ledger[ledger.city.isin(cities)&ledger.week.isin(weeks)].groupby(['city','week']).agg(store_nights=('store_id','size'),empty_nights=('orders',lambda s:s.eq(0).sum()),fixed_cost=('fixed_cost','sum')).reset_index(),hide_index=True,use_container_width=True)
with ab:
    st.subheader("Randomized free-delivery experiment")
    st.info("This panel is intentionally unfiltered to preserve randomization and all assigned users, including zero-order users. 95% confidence intervals are customer-level; p-values are exploratory, unadjusted for multiple comparisons.")
    st.write(f"Assigned users: {balance['n_free']:,} free delivery; {balance['n_control']:,} control. Sample-ratio p={balance['sample_ratio_p']:.3f}; city balance p={balance['city_balance_p']:.3f}.")
    st.dataframe(city,hide_index=True,use_container_width=True)
    st.dataframe(exp.style.format({c:'{:.5f}' for c in exp.columns if c!='metric'}),hide_index=True,use_container_width=True)
    st.plotly_chart(px.line(weekly,x='week',y=['free_delivery','control'],markers=True,title='Night orders per assigned user by week'),use_container_width=True)
    st.plotly_chart(px.line(weekly,x='week',y='lift_pct',markers=True,title='Weekly experiment lift (%)'),use_container_width=True)
    st.caption("Week-by-week lift is descriptive, not a formal trend significance test. Fixed store costs are shared and allocated; variable margin is the cleaner incremental experiment metric.")
with quality:
    st.subheader("Cleaning and reconciliation")
    st.dataframe(a,hide_index=True,use_container_width=True)
    st.caption("Counts are sequential except raw UTC and city counts. Empty store-nights are cost-ledger rows, not order rows.")
with questions:
    st.info("Official answers use the required full time window; sidebar filters do not change these answers.")
    labels=['Delivered orders','Net GMV by city','Night order share','Average order value','On-time rate','Contribution margin/order','Worst night city','Night repeat rate','Refund rate','Duplicates removed','Raw UTC rows','Experiment lift']
    for i,label in enumerate(labels,1):
        with st.expander(f"Q{i}. {label}",expanded=i==1):
            st.dataframe(ans[i],hide_index=True,use_container_width=True)
            st.code(SQL[i],language='sql')
with bonus:
    st.subheader("Do night users also order in the day?")
    userset=set(l[l.band=='Night'].customer_id)
    day=l[l.band=='Day'].groupby('customer_id').size()
    all_users=users[['customer_id']].copy()
    all_users['night_user']=all_users.customer_id.isin(userset)
    all_users['day_orders']=all_users.customer_id.map(day).fillna(0)
    cmp=all_users.groupby('night_user').day_orders.agg(['count','mean']).reset_index()
    st.dataframe(cmp,hide_index=True,use_container_width=True)
    st.caption("Descriptive association, not causal: users who already order more may select into night delivery.")
    st.subheader("4-week night-demand baseline forecast")
    hist=l[l.band=='Night'].groupby('week').size()
    holdout=hist.iloc[-2:]
    pred=hist.iloc[:-2].tail(4).mean()
    mae=(holdout-pred).abs().mean()
    forecast=hist.tail(4).mean()
    f=pd.DataFrame({'week':range(1,13),'actual':list(hist.values)+[None]*4,'forecast':[None]*8+[forecast]*4})
    st.plotly_chart(px.line(f,x='week',y=['actual','forecast'],markers=True,title='Weekly night orders: trailing 4-week mean'),use_container_width=True)
    st.caption(f"Holdout weeks 7–8 MAE: {mae:,.0f} orders. Baseline forecast {forecast:,.0f}/week; only 8 historical weeks, no causal or seasonal claim.")
