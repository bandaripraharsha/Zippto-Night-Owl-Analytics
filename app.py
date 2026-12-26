"""Streamlit dashboard — run: python -m streamlit run app.py.
AI assistance: ChatGPT (https://chatgpt.com/); review and validate.
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from analysis import load, answers, experiment, SQL

st.set_page_config(page_title="Zippto | Night Owl", page_icon="🌙", layout="wide")
st.markdown("""<style>
.stApp {background:#F7F8FB;}
[data-testid="stHeader"] {background:#F7F8FB;}
[data-testid="stMainBlockContainer"], .block-container {padding-top:2.5rem;padding-bottom:2rem;max-width:1500px;}
[data-testid="stSidebar"] {background:#E9EDF3;border-right:1px solid #D5DDE8;}
[data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2,[data-testid="stSidebar"] h3 {color:#132d46;}
[data-testid="stMain"] h1,[data-testid="stMain"] h2,[data-testid="stMain"] h3 {color:#122d46;}
[data-testid="stTabs"] button {font-weight:600; padding:9px 10px;}
[data-testid="stPlotlyChart"] {background:#fff;border:1px solid #dce4ee;border-radius:14px;overflow:hidden;padding:4px;}
[data-testid="stDataFrame"] {border:1px solid #dce4ee;border-radius:12px;overflow:hidden;}
 .no-equation {display:grid;grid-template-columns:1fr auto 1fr auto 1fr;align-items:stretch;gap:9px;margin:10px 0 17px;}
.no-equation>div:not(.no-op){background:white;border:1px solid #dce4ee;border-radius:12px;padding:16px;min-width:0;}
.no-equation span{display:block;color:#52677c;font-size:12px;font-weight:600;}
.no-equation strong{display:block;font-size:clamp(19px,2.2vw,29px);font-weight:750;color:#132d46;margin:8px 0;font-variant-numeric:tabular-nums;}
.no-equation small{color:#687e91;font-size:11px;line-height:1.3;display:block;}
.no-equation .no-result{background:#fff3f1!important;border-color:#ebc6c1!important;}
.no-equation .no-result strong{color:#a33839;}
.no-equation .no-op{color:#668099;font-weight:600;font-size:22px;align-self:center;}
@media(max-width:760px){.no-equation{grid-template-columns:1fr}.no-equation .no-op{justify-self:center;line-height:1;}}
.no-kpis {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:10px 0 12px;}
.no-kpi {min-width:0;background:white;border:1px solid #dce4ee;border-radius:12px;padding:15px 17px;box-shadow:0 2px 7px rgba(20,45,73,.04);}
.no-kpi .label {font-size:12px;color:#52677c;font-weight:600;margin-bottom:7px;}
.no-kpi .value {font-size:clamp(17px,2.1vw,28px);font-weight:750;color:#132d46;line-height:1.25;letter-spacing:-.035em;overflow-wrap:anywhere;font-variant-numeric:tabular-nums;}
.no-kpi .loss {color:#b43f3f;}
.no-kpi .gain {color:#087d73;}
.no-kpi .small {font-size:12px;color:#687e91;margin-top:5px;line-height:1.3;}
@media(max-width:760px){.no-kpis{grid-template-columns:repeat(2,minmax(0,1fr));}}
@media(max-width:430px){.no-kpis{grid-template-columns:1fr}.no-kpi .value{font-size:24px}}
</style>""",unsafe_allow_html=True)
@st.cache_data(show_spinner="Calculating verified metrics…")
def prepare():
    d,l,ledger,a,c,g=load()
    return l,ledger,a,answers(d,l,a,g),experiment(d,l,c,g)
l,ledger,a,ans,(exp,balance,weekly,city,users)=prepare()
st.title("Zippto | Night Owl")
st.caption("Delivery performance, profitability and experiment analysis  |  28 Sep–22 Nov 2026  |  IST")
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
def indian_inr(v):
    sign="−" if v<0 else ""
    p=f"{abs(v):.2f}".split(".")
    whole=p[0]
    if len(whole)>3:
        tail=whole[-3:];head=whole[:-3]; groups=[]
        while head:
            groups.insert(0,head[-2:]);head=head[:-2]
        whole=",".join(groups+[tail])
    return f"{sign}₹{whole}.{p[1]}"

def compact_inr(v):
    if abs(v)>=1e7: return f"₹{v/1e7:,.2f} crore"
    if abs(v)>=1e5: return f"₹{v/1e5:,.2f} lakh"
    return money(v)

night=l[l.band.eq('Night')]
night_total=float(night.margin.sum())
def show_chart(container, fig, **kwargs):
    fig.update_layout(template="plotly_white",paper_bgcolor="white",plot_bgcolor="white",
        font=dict(family="Arial, sans-serif",size=12,color="#29435c"),
        title_font=dict(size=17,color="#132d46"),colorway=["#3D5C80","#17857D","#C15B48","#7967AE"],
        margin=dict(l=35,r=22,t=65,b=42),height=340,
        legend=dict(orientation="h",yanchor="bottom",y=1.01,xanchor="right",x=1,title=None))
    fig.update_xaxes(showgrid=False,zeroline=False)
    fig.update_yaxes(gridcolor="#e5ebf2",zerolinecolor="#c6d4e1")
    container.plotly_chart(fig,theme=None,**kwargs)

overview,stores,economics,ab,bonus,questions,quality=st.tabs(["Overview","Locations","Profitability","Delivery Fees","Forecast","Business Questions","Data Integrity"])
with overview:
    st.subheader("Performance scorecard")
    st.caption("The headline metrics respond to your city, hour band, launch week and experiment filters.")
    metrics=[
        ("Delivered orders",f"{len(x):,}","Selected filters",""),
        ("Gross GMV",indian_inr(x.gmv.sum()),compact_inr(x.gmv.sum()),""),
        ("Average order value",indian_inr(x.gmv.mean()),"Gross GMV / order",""),
        ("Contribution per order",indian_inr(x.margin.mean()),"After allocated costs","loss" if x.margin.mean()<0 else "gain"),
        ("Repeat rate",f"{repeat(x):.2f}%","Customers with 2+ orders",""),
        ("On-time delivery",f"{100*x.ontime.mean():.2f}%","Within promised minutes",""),
    ]
    cards="".join(f'<div class="no-kpi"><div class="label">{label}</div><div class="value {cls}">{value}</div><div class="small">{detail}</div></div>' for label,value,detail,cls in metrics)
    st.markdown(f'<div class="no-kpis">{cards}</div>',unsafe_allow_html=True)
    st.caption(f"Selected-filter net GMV after refunds: {indian_inr(x.net_gmv.sum())}.")

    st.caption("Repeat rate is the share of purchasing customers with two or more orders in the current filters.")
    st.markdown("### Night economics at a glance")
    st.caption("Full launch period | All cities and both experiment groups")
    before=float(night.variable_margin.mean())
    store_cost=float(night.store_cost.mean())
    contribution=float(night.margin.mean())
    st.markdown(f"""
<div class="no-equation">
  <div><span>Variable contribution</span><strong>{indian_inr(before)}</strong><small>Per night order, before store cost</small></div>
  <div class="no-op">−</div>
  <div><span>Store operating cost</span><strong>{indian_inr(store_cost)}</strong><small>Allocated per night order</small></div>
  <div class="no-op">=</div>
  <div class="no-result"><span>Net contribution</span><strong>{indian_inr(contribution)}</strong><small>{indian_inr(night_total)} total</small></div>
</div>
""",unsafe_allow_html=True)
    st.info("Recommendation: do not expand blanket free delivery. Prioritize a controlled Bengaluru pilot and use the break-even simulator in Profitability to explore the size of the operating-cost and fee changes needed.")
    c1,c2=st.columns(2)
    trend=x.groupby(['week','band']).agg(orders=('order_id','size'),margin=('margin','mean')).reset_index()
    show_chart(c1,px.bar(trend,x='week',y='orders',color='band',color_discrete_map={'Day':'#91A9BF','Night':'#3D5C80'},barmode='group',title='Weekly demand',labels={'week':'Launch week','orders':'Delivered orders','band':'Hour band'}),use_container_width=True)
    show_chart(c2,px.line(trend,x='week',y='margin',color='band',color_discrete_map={'Day':'#17857D','Night':'#3D5C80'},markers=True,title='Weekly contribution per order',labels={'week':'Launch week','margin':'INR/order','band':'Hour band'}),use_container_width=True)
with stores:
    st.subheader("City performance")
    by=x.groupby(['city','band']).agg(orders=('order_id','size'),margin_per_order=('margin','mean'),net_gmv=('net_gmv','sum'),on_time=('ontime','mean')).reset_index()
    show_chart(st,px.bar(by,x='city',y='margin_per_order',color='band',color_discrete_map={'Day':'#17857D','Night':'#3D5C80'},barmode='group',title='Contribution per order by city (INR)',labels={'margin_per_order':'Contribution / order (INR)','city':'City','band':'Hour band'}),use_container_width=True)
    by_display=by.copy()
    by_display['net_gmv']=by_display['net_gmv'].map(indian_inr)
    by_display['on_time']=by_display['on_time'].map(lambda v:f"{v*100:.2f}%")
    by_display['margin_per_order']=by_display['margin_per_order'].map(indian_inr)
    st.dataframe(by_display.rename(columns={'city':'City','band':'Hour band','orders':'Orders','margin_per_order':'Contribution / order','net_gmv':'Net GMV','on_time':'On-time'}),use_container_width=True,hide_index=True)
    st.subheader("Store performance")
    city_choice=st.selectbox("Select a city",sorted(x.city.unique()),key="city_detail")
    city_rows=x[x.city==city_choice]
    store_summary=city_rows.groupby('store_id').agg(orders=('order_id','size'),margin_per_order=('margin','mean'),net_gmv=('net_gmv','sum'),on_time=('ontime','mean')).reset_index().sort_values('margin_per_order',ascending=False)
    show_chart(st,px.bar(store_summary,x='store_id',y='margin_per_order',title=f'Store contribution per order — {city_choice}',labels={'store_id':'Store','margin_per_order':'Contribution / order (INR)'},color_discrete_sequence=['#3D5C80']),use_container_width=True)
    st.dataframe(store_summary.round(2),hide_index=True,use_container_width=True)
    st.subheader("Hourly delivery performance")
    store_choice=st.selectbox("Select a store",sorted(city_rows.store_id.unique()),key="store_detail")
    drill=city_rows[city_rows.store_id==store_choice]
    hours=drill.groupby('hour').agg(orders=('order_id','size'),gmv=('gmv','sum'),margin_per_order=('margin','mean'),ontime=('ontime','mean')).reset_index()
    show_chart(st,px.bar(hours,x='hour',y='orders',title=f'Hourly demand — {store_choice}',labels={'hour':'Hour (IST)','orders':'Delivered orders'},color_discrete_sequence=['#3D5C80']),use_container_width=True)
    st.dataframe(hours.round(2),hide_index=True,use_container_width=True)
with economics:
    st.subheader("Contribution margin bridge")
    st.caption("Cost-sheet formula: 22% × (GMV − discount) + delivery fee − rider − packaging − allocated night store cost. Refund-adjusted sensitivity shown separately.")
    m=x.groupby(['city','band']).agg(orders=('order_id','size'),gmv=('gmv','sum'),discount=('discount','sum'),revenue=('revenue','sum'),rider=('rider_cost','sum'),packaging=('packaging','sum'),store=('store_cost','sum'),margin=('margin','sum'),refund_adjusted_margin=('refund_adjusted_margin','sum')).reset_index()
    m['margin_per_order']=m.margin/m.orders
    m['refund_adjusted_margin_per_order']=m.refund_adjusted_margin/m.orders
    st.dataframe(m,hide_index=True,use_container_width=True)
    hour=x.groupby(['hour','city']).margin.mean().reset_index()
    show_chart(st,px.line(hour,x='hour',y='margin',color='city',markers=True,title='Hourly margin per order (₹)'),use_container_width=True)
    st.subheader("Store operating cost ledger")
    st.dataframe(ledger[ledger.city.isin(cities)&ledger.week.isin(weeks)].groupby(['city','week']).agg(store_nights=('store_id','size'),empty_nights=('orders',lambda s:s.eq(0).sum()),fixed_cost=('fixed_cost','sum')).reset_index(),hide_index=True,use_container_width=True)
with ab:
    st.subheader("Delivery fee performance")
    st.caption("Observed night deliveries for selected cities and weeks, comparing both assigned experiment groups. This descriptive order-level view is separate from the randomized customer-level analysis below.")
    fee_rows=night[night.city.isin(cities)&night.week.isin(weeks)]
    if fee_rows.empty:
        st.warning("No night deliveries for these cities and weeks.")
    else:
        fee_summary=fee_rows.groupby("experiment_group").agg(
            Orders=("order_id","size"),
            Average_fee_INR=("delivery_fee","mean"),
            Fee_revenue_INR=("delivery_fee","sum"),
            Zero_fee_order_pct=("delivery_fee",lambda v:100*v.eq(0).mean()),
            Contribution_per_order_INR=("margin","mean")).reset_index()
        fee_summary["experiment_group"]=fee_summary["experiment_group"].map({"control":"Control","free_delivery":"Free delivery"})
        st.dataframe(fee_summary.rename(columns={"experiment_group":"Group","Average_fee_INR":"Average fee (INR)","Fee_revenue_INR":"Fee revenue (INR)","Zero_fee_order_pct":"Zero-fee orders (%)","Contribution_per_order_INR":"Contribution / order (INR)"}).round(2),hide_index=True,use_container_width=True)
    st.divider()
    st.subheader("Randomized free-delivery experiment")
    st.info("This panel is intentionally unfiltered to preserve randomization and all assigned users, including zero-order users. 95% confidence intervals are customer-level; p-values are exploratory, unadjusted for multiple comparisons.")
    st.write(f"Assigned users: {balance['n_free']:,} free delivery; {balance['n_control']:,} control. Sample-ratio p={balance['sample_ratio_p']:.3f}; city balance p={balance['city_balance_p']:.3f}.")
    st.dataframe(city,hide_index=True,use_container_width=True)
    st.dataframe(exp,hide_index=True,use_container_width=True)
    show_chart(st,px.line(weekly,x='week',y=['free_delivery','control'],markers=True,title='Night orders per assigned user by week'),use_container_width=True)
    show_chart(st,px.line(weekly,x='week',y='lift_pct',markers=True,title='Weekly experiment lift (%)'),use_container_width=True)
    st.caption("Week-by-week lift is descriptive, not a formal trend significance test. Fixed store costs are shared and allocated; variable margin is the cleaner incremental experiment metric.")
with economics:
    st.divider()
    st.subheader("Break-even simulator")
    st.caption("Planning scenario | Uses entire selected city/week night operations, including both experiment groups. The hour-band and experiment filters do not change this cost base.")
    scenario_night=night[night.city.isin(cities)&night.week.isin(weeks)].copy()
    scenario_ledger=ledger[ledger.city.isin(cities)&ledger.week.isin(weeks)]
    if scenario_night.empty:
        st.warning("No night operations in the selected cities/weeks.")
    else:
        base_orders=len(scenario_night)
        fixed=float(scenario_ledger.fixed_cost.sum())
        variable=float(scenario_night.variable_margin.sum())
        original=float(scenario_night.margin.sum())
        # Ledger reconciliation prevents partial fixed-cost exclusion.
        assert np.isclose(variable-fixed,original,atol=0.01)
        st.markdown("#### Test a pricing and operating-cost scenario")
        p1,p2,p3=st.columns(3)
        with p1:
            fee=st.slider("Additional fee per order (INR)",0,80,0,1,key="be_fee")
        with p2:
            reduction=st.slider("Store operating cost reduction (%)",0,100,0,5,key="be_cost")
        with p3:
            drop=st.slider("Assumed order volume decline (%)",0,50,0,5,key="be_drop")
        def scenario_values(orders,variable_margin,fixed_cost,fee,reduction,drop):
            retained=orders*(1-drop/100.0)
            kept_fixed=fixed_cost*(1-reduction/100.0)
            variable_per=variable_margin/orders
            total=retained*(variable_per+fee)-kept_fixed
            required_fee=max(0.0,kept_fixed/retained-variable_per)
            return retained,total,total/retained,required_fee

        retained,total,per_order,required_fee=scenario_values(base_orders,variable,fixed,fee,reduction,drop)
        left,right=st.columns(2)
        left.metric("Observed contribution",indian_inr(original))
        right.metric("Scenario contribution",indian_inr(total),delta=indian_inr(total-original))
        st.markdown(f"""
<div class="no-kpis">
 <div class="no-kpi"><div class="label">Expected retained orders</div><div class="value">{retained:,.0f}</div><div class="small">Based on assumed volume decline</div></div>
 <div class="no-kpi"><div class="label">Scenario contribution / order</div><div class="value {'gain' if per_order>=0 else 'loss'}">{indian_inr(per_order)}</div><div class="small">Includes remaining fixed store costs</div></div>
 <div class="no-kpi"><div class="label">Minimum extra fee for break-even</div><div class="value">{indian_inr(required_fee)}</div><div class="small">At selected volume and cost settings</div></div>
</div>
""",unsafe_allow_html=True)
        st.subheader("Market-by-market break-even")
        table=[]
        for market,rows in scenario_night.groupby("city"):
            market_fixed=float(scenario_ledger.loc[scenario_ledger.city.eq(market),"fixed_cost"].sum())
            kept,market_total,market_per,market_gap=scenario_values(len(rows),float(rows.variable_margin.sum()),market_fixed,fee,reduction,drop)
            table.append({"City":market,"Observed contribution / order":rows.margin.mean(),"Scenario contribution / order":market_per,"Extra fee required for break-even":market_gap,"Estimated retained orders":round(kept)})
        market_result=pd.DataFrame(table).sort_values("Extra fee required for break-even")
        chart=px.bar(market_result,x="Extra fee required for break-even",y="City",orientation="h",title="Required extra delivery fee (INR/order)",color_discrete_sequence=["#3D5C80"],text_auto=".2f")
        show_chart(st,chart,use_container_width=True)
        st.dataframe(market_result.round(2),hide_index=True,use_container_width=True)
        st.caption("The scenario assumes uniform volume reduction within cities, unchanged basket and variable cost per order, and the full fixed cost unless explicitly reduced. Extra fees accrue to revenue. This is a sensitivity calculation, not a predicted customer response or randomized experiment result.")
        st.download_button("Download scenario results (CSV)",market_result.round(2).to_csv(index=False),"night_owl_break_even.csv","text/csv")

with quality:
    st.subheader("Cleaning and reconciliation")
    st.caption("From 340,249 raw records to 316,981 valid delivered orders. Timestamp and city normalization do not remove rows.")
    cleaning=a[a['issue'].isin(['Duplicate order IDs','Test rows','Cancelled rows','Separate refund rows'])].copy()
    cleaning['step']=cleaning['issue'].map({'Duplicate order IDs':'Duplicates','Test rows':'Test orders','Cancelled rows':'Cancelled orders','Separate refund rows':'Linked refunds'})
    show_chart(st,px.bar(cleaning,x='step',y='affected',title='Records removed from delivered-order analysis',labels={'step':'Cleaning step','affected':'Records'},color_discrete_sequence=['#3D5C80'],text_auto=True),use_container_width=True)
    st.dataframe(a,hide_index=True,use_container_width=True)
    st.caption("Counts are sequential except raw UTC and city counts. Empty store-nights are cost-ledger rows, not order rows.")
with questions:
    st.subheader("Business Questions & SQL")
    st.caption("Verified answers use the required full time window. Sidebar filters do not alter these results.")
    labels=['Delivered orders','Net GMV by city','Night order share','Average order value','On-time rate','Contribution margin per order','Worst night city','Night repeat rate','Refund rate','Duplicates removed','Raw UTC rows','Experiment lift']
    # Each answer is visible immediately, with the original verified SQL available below.
    def value_text(v):
        if isinstance(v,(float,np.floating)):
            return f"{v:,.6f}".rstrip("0").rstrip(".")
        if isinstance(v,(int,np.integer)):
            return f"{v:,}"
        return str(v)
    summaries=[]
    for i,label in enumerate(labels,1):
        lines=[]
        for row in ans[i].itertuples(index=False,name=None):
            lines.append(" / ".join(value_text(v) for v in row))
        summaries.append({"Question":f"Q{i}. {label}","Verified result":"; ".join(lines)})
    st.table(pd.DataFrame(summaries))
    st.subheader("Inspect the query")
    selected_question=st.selectbox("Business question",list(range(1,13)),format_func=lambda n:f"Q{n}. {labels[n-1]}",key="question_sql")
    st.dataframe(ans[selected_question],hide_index=True,use_container_width=True)
    st.code(SQL[selected_question],language="sql")
with bonus:
    st.subheader("4-week night-demand baseline forecast")
    hist=l[l.band=='Night'].groupby('week').size()
    holdout=hist.iloc[-2:]
    pred=hist.iloc[:-2].tail(4).mean()
    mae=(holdout-pred).abs().mean()
    forecast=hist.tail(4).mean()
    f=pd.DataFrame({'week':range(1,13),'actual':list(hist.values)+[None]*4,'forecast':[None]*8+[forecast]*4})
    show_chart(st,px.line(f,x='week',y=['actual','forecast'],markers=True,title='Weekly night orders: trailing 4-week mean'),use_container_width=True)
    st.caption(f"Holdout weeks 7–8 MAE: {mae:,.0f} orders. Baseline forecast {forecast:,.0f}/week; only 8 historical weeks, no causal or seasonal claim.")


    st.divider()
    st.subheader("Demand forecasting: model comparison")
    st.caption("Unfiltered daily night deliveries. Train on weeks 1–4, choose the model on weeks 5–6, and evaluate on untouched weeks 7–8. The original weekly baseline above remains unchanged.")
    daily=l[l.band.eq('Night')].groupby('date').size().reindex(pd.date_range(l.date.min(),l.date.max(),freq='D'),fill_value=0).astype(float)
    daily.index.name='date'

    def predict_daily(train, target, model):
        if model=="Trailing 28-day mean":
            return np.repeat(train.tail(28).mean(),len(target))
        if model=="Weekday seasonal mean":
            return np.array([train[train.index.dayofweek==d.dayofweek].mean() for d in target])
        # Trend + weekday indicators estimated using ordinary least squares.
        origin=daily.index[0]
        def design(idx):
            ix=pd.DatetimeIndex(idx)
            trend=(ix-origin).days.to_numpy()/7.0
            return np.column_stack([np.ones(len(ix)),trend,*[(ix.dayofweek==i).astype(float) for i in range(1,7)]])
        beta=np.linalg.lstsq(design(train.index),train.to_numpy(),rcond=None)[0]
        return np.maximum(0,design(target)@beta)

    models=["Trailing 28-day mean","Weekday seasonal mean","Trend + weekday regression"]
    train=daily.iloc[:28]; valid=daily.iloc[28:42]; test=daily.iloc[42:56]
    scores=[]
    for model in models:
        val_pred=predict_daily(train,valid.index,model)
        test_pred=predict_daily(daily.iloc[:42],test.index,model)
        scores.append({'Model':model,'Validation MAE / day':float(np.mean(np.abs(valid.to_numpy()-val_pred))),'Test MAE / day':float(np.mean(np.abs(test.to_numpy()-test_pred)))})
    score=pd.DataFrame(scores).sort_values('Validation MAE / day').reset_index(drop=True)
    selected=score.loc[0,'Model']
    st.dataframe(score.round(1),hide_index=True,use_container_width=True)
    st.success(f"Selected by validation: {selected} | Untouched test MAE: {score.loc[0,'Test MAE / day']:.1f} orders/day")
    future_index=pd.date_range(daily.index[-1]+pd.Timedelta(days=1),periods=28,freq='D')
    daily_forecast=predict_daily(daily,future_index,selected)
    combined=pd.concat([daily.rename('Actual orders'),pd.Series(daily_forecast,index=future_index,name='Forecast orders')],axis=1).reset_index()
    combined=combined.rename(columns={combined.columns[0]:'Date'})
    show_chart(st,px.line(combined,x='Date',y=['Actual orders','Forecast orders'],title='Daily night demand — 28-day outlook',color_discrete_sequence=['#3D5C80','#17857D']),use_container_width=True)
    outlook=pd.DataFrame({'Launch week':range(9,13),'Expected night orders':np.rint(daily_forecast.reshape(4,7).sum(axis=1)).astype(int)})
    st.dataframe(outlook,hide_index=True,use_container_width=True)
    st.caption("Planning estimates only: 56 observed days, no holidays or promotions modelled, no confidence interval. Model selection uses validation, not the final test. Daily MAE is not directly comparable to the original weekly MAE.")

    st.divider()
    st.subheader("Do night users also order in the day?")
    userset=set(l[l.band=='Night'].customer_id)
    day=l[l.band=='Day'].groupby('customer_id').size()
    all_users=users[['customer_id']].copy()
    all_users['night_user']=all_users.customer_id.isin(userset)
    all_users['day_orders']=all_users.customer_id.map(day).fillna(0)
    cmp=all_users.groupby('night_user').day_orders.agg(['count','mean']).reset_index()
    st.dataframe(cmp,hide_index=True,use_container_width=True)
    st.caption("Descriptive association, not causal: users who already order more may select into night delivery.")
