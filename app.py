import pandas as pd, streamlit as st
st.set_page_config(page_title='Zippto Night Owl',layout='wide')
@st.cache_data
def load(): return pd.read_csv('dashboard_orders.csv.gz')
d=load(); st.title('Zippto Night Owl')
for col,label in [('city','City'),('band','Hour band'),('period','Night / day'),('week','Week'),('grp','Experiment group')]:
    pick=st.sidebar.multiselect(label,sorted(d[col].unique()))
    if pick: d=d[d[col].isin(pick)]
if d.empty: st.warning('No orders match these filters.'); st.stop()
d=d.assign(cm=d.cm_var-d.store_cost)
def kpis(x):
    night=x[x.period=='night'].groupby('customer_id').size()
    return {'orders':len(x),'gmv':x.gmv.sum(),'aov':x.gmv.mean(),'margin_per_order':x.cm.mean(),
            'repeat_pct':100*(night>=2).mean() if len(night) else None,'on_time_pct':100*x.on_time.mean()}
k=kpis(d)
for c,(n,v) in zip(st.columns(6),k.items()):
    c.metric(n.replace('_',' '),'n/a' if v is None else f'{v:,.2f}' if n!='orders' else f'{v:,}')
st.caption('Since-launch night store cost (empty store-nights included) is spread over night orders in each city. Repeat % = night customers with 2+ night orders in the filtered data.')
by=st.selectbox('Break down by',['week','city','band','grp','period','day','store_id'])
t=pd.DataFrame({key:kpis(g) for key,g in d.groupby(by)}).T
metric=st.selectbox('Chart metric',list(t.columns))
st.bar_chart(t[metric].astype(float))
st.dataframe(t)
st.subheader('Drill down')
val=st.selectbox(f'Pick a {by}',t.index)
sub=d[d[by]==val]
st.dataframe(pd.DataFrame({key:kpis(g) for key,g in sub.groupby('store_id')}).T)
st.dataframe(sub.head(500))
