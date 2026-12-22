"""MetricGuard AI command centre."""
import os,requests,pandas as pd,streamlit as st
st.set_page_config(page_title="MetricGuard AI",page_icon="🛡️",layout="wide")
st.title("🛡️ MetricGuard AI"); st.caption("Autonomous Data Trust & Analytics Copilot · Synthetic portfolio demo")
api=os.getenv("METRICGUARD_API_URL","http://localhost:8000")
try: batches=requests.get(f"{api}/batches",timeout=5).json()
except Exception as exc: st.error(f"API unavailable: {exc}"); st.stop()
if not batches: st.warning("No batches available. Generate, ingest and transform data first."); st.stop()
opts={f"#{b['batch_id']} · {b['business_date']} · {b['scenario']}":b['batch_id'] for b in batches}
batch_id=opts[st.sidebar.selectbox("Data batch",list(opts))]
try: k=requests.get(f"{api}/kpis/{batch_id}",timeout=10).json()
except Exception as exc: st.error(f"KPI mart unavailable: {exc}"); st.stop()
cols=st.columns(5)
for col,label,key in zip(cols,["Net revenue","Orders","Payment failure","Conversion","Trust score"],
 ["net_revenue","orders_placed","payment_failure_rate","session_conversion_rate","trust_score"]):
 v=next((b.get("trust_score") for b in batches if b["batch_id"]==batch_id),None) if key=="trust_score" else k.get(key)
 col.metric(label,(f"₹{v:,.2f}" if key=="net_revenue" and v is not None else f"{v:.1%}" if key in ("payment_failure_rate","session_conversion_rate") and v is not None else f"{v:,.0f}" if v is not None else "—"))
a,b=st.columns(2)
with a: st.subheader("Governed KPI evidence"); st.json(k)
with b:
 st.subheader("Quality and trust")
 if st.button("Evaluate selected batch",type="primary"):
  r=requests.post(f"{api}/quality/{batch_id}/evaluate",timeout=30)
  st.success(f"{r.json()['trust_state']} · {r.json()['trust_score']}/100") if r.ok else st.error(r.text)
 q=requests.get(f"{api}/quality/{batch_id}",timeout=10)
 if q.ok: st.dataframe(pd.DataFrame(q.json()),use_container_width=True)
st.subheader("Sales breakdown")
cat=requests.get(f"{api}/sales/category/{batch_id}",timeout=10)
city=requests.get(f"{api}/sales/city/{batch_id}",timeout=10)
x,y=st.columns(2)
if cat.ok:
 with x:
  st.caption("Gross order value by category")
  st.bar_chart(pd.DataFrame(cat.json()).set_index("category")["gross_order_value"])
if city.ok:
 with y:
  st.caption("Gross order value by city")
  st.bar_chart(pd.DataFrame(city.json()).set_index("city")["gross_order_value"])
st.subheader("Incident centre")
ir=requests.get(f"{api}/incidents",timeout=10)
if ir.ok:
 incident_rows=ir.json()
 st.dataframe(pd.DataFrame(incident_rows),use_container_width=True)
 for incident in incident_rows:
  left,right=st.columns([4,1])
  left.write(f"#{incident['incident_id']} · {incident['title']} · {incident['status']}")
  if incident["status"]=="open":
   if right.button("Acknowledge",key=f"ack-{incident['incident_id']}"):
    requests.post(f"{api}/incidents/{incident['incident_id']}/acknowledge",timeout=10)
    st.rerun()
  elif incident["status"]=="acknowledged":
   if right.button("Resolve",key=f"resolve-{incident['incident_id']}"):
    requests.post(f"{api}/incidents/{incident['incident_id']}/resolve",timeout=10)
    st.rerun()
st.subheader("AI analytics copilot")
question=st.chat_input("Ask about revenue, conversion, quality or incidents")
if question:
 r=requests.post(f"{api}/copilot/ask",json={"question":question,"batch_id":batch_id},timeout=45)
 if r.ok:
  data=r.json(); st.markdown(data["answer"])
  with st.expander("Evidence used"): st.json(data["evidence"])
 else: st.error(r.text)
