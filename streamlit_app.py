"""MetricGuard AI command centre — governed analytics and data trust."""
import os

import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="MetricGuard AI", page_icon="🛡️", layout="wide")
API = os.getenv("METRICGUARD_API_URL", "http://localhost:8000")
API_TOKEN = os.getenv("METRICGUARD_API_TOKEN", "").strip()
ADMIN_TOKEN = os.getenv("METRICGUARD_ADMIN_TOKEN", "").strip()


def api_headers(admin=False):
    token = ADMIN_TOKEN if admin else API_TOKEN
    variable = "METRICGUARD_ADMIN_TOKEN" if admin else "METRICGUARD_API_TOKEN"
    if not token:
        raise RuntimeError(f"{variable} is not configured for the dashboard.")
    return {"Authorization": f"Bearer {token}"}


def api_get(path, timeout=10):
    response = requests.get(f"{API}{path}", headers=api_headers(), timeout=timeout)
    response.raise_for_status()
    return response.json()


def api_post(path, payload=None, timeout=20, admin=False):
    response = requests.post(f"{API}{path}", json=payload, headers=api_headers(admin=admin), timeout=timeout)
    response.raise_for_status()
    return response.json()


def money(value):
    return "—" if value is None else f"₹{value:,.2f}"


def percent(value):
    return "—" if value is None else f"{value:.1%}"


st.title("🛡️ MetricGuard AI")
st.caption("Autonomous Data Trust & Analytics Copilot · Synthetic portfolio demo")

try:
    batches = api_get("/batches", timeout=5)
except (requests.RequestException, ValueError) as exc:
    st.error(f"MetricGuard API is unavailable: {exc}")
    st.info("Start the Docker Compose services and confirm the API health endpoint.")
    st.stop()

if not batches:
    st.warning("No data batches are available yet.")
    st.code("Generate → ingest → dbt build → evaluate trust", language="text")
    st.stop()

options = {
    f"#{batch['batch_id']} · {batch['business_date']} · {batch['scenario']}": batch["batch_id"]
    for batch in batches
}
with st.sidebar:
    st.header("Workspace")
    selected = st.selectbox("Data batch", list(options))
    batch_id = options[selected]
    st.divider()
    st.caption("Selected batch")
    st.metric("Batch ID", batch_id)
    selected_batch = next(item for item in batches if item["batch_id"] == batch_id)
    trust_state = selected_batch.get("trust_state") or "Not evaluated"
    st.metric("Trust state", trust_state)
    if selected_batch.get("loaded_at"):
        st.caption(f"Loaded: {selected_batch['loaded_at']}")

try:
    kpis = api_get(f"/kpis/{batch_id}")
except (requests.RequestException, ValueError) as exc:
    st.error(f"KPI mart unavailable: {exc}")
    st.stop()

st.subheader("Executive overview")
metric_columns = st.columns(5)
metrics = [
    ("Net revenue", money(kpis.get("net_revenue"))),
    ("Orders placed", f"{kpis.get('orders_placed', 0):,}"),
    ("Payment failure", percent(kpis.get("payment_failure_rate"))),
    ("Conversion", percent(kpis.get("session_conversion_rate"))),
    ("Trust score", f"{selected_batch.get('trust_score')}/100" if selected_batch.get("trust_score") is not None else "—"),
]
for column, (label, value) in zip(metric_columns, metrics):
    column.metric(label, value)

if trust_state != "Healthy":
    st.warning(f"Data trust requires attention: {trust_state}. Review failed checks before relying on these KPIs.")

overview_tab, trust_tab, incidents_tab, copilot_tab = st.tabs(
    ["Business performance", "Data trust", "Incident operations", "AI copilot"]
)

with overview_tab:
    st.subheader("Governed KPI evidence")
    with st.expander("View source KPI record", expanded=False):
        st.json(kpis)

    st.subheader("Sales breakdown")
    category_col, city_col = st.columns(2)
    try:
        categories = api_get(f"/sales/category/{batch_id}")
        with category_col:
            st.caption("Gross order value by category")
            if categories:
                frame = pd.DataFrame(categories)
                st.bar_chart(frame.set_index("category")["gross_order_value"])
            else:
                st.info("No category sales records for this batch.")
    except (requests.RequestException, ValueError) as exc:
        category_col.error(f"Category data unavailable: {exc}")

    try:
        cities = api_get(f"/sales/city/{batch_id}")
        with city_col:
            st.caption("Gross order value by city")
            if cities:
                frame = pd.DataFrame(cities)
                st.bar_chart(frame.set_index("city")["gross_order_value"])
            else:
                st.info("No city sales records for this batch.")
    except (requests.RequestException, ValueError) as exc:
        city_col.error(f"City data unavailable: {exc}")

with trust_tab:
    st.subheader("Quality and trust")
    if st.button("Evaluate selected batch", type="primary"):
        try:
            result = api_post(f"/quality/{batch_id}/evaluate", admin=True)
            st.success(f"{result['trust_state']} · {result['trust_score']}/100")
            st.rerun()
        except (requests.RequestException, ValueError, KeyError) as exc:
            st.error(f"Evaluation failed: {exc}")
    try:
        quality_rows = api_get(f"/quality/{batch_id}")
        if quality_rows:
            quality_frame = pd.DataFrame(quality_rows)
            st.dataframe(quality_frame, use_container_width=True, hide_index=True)
            failed = quality_frame[quality_frame["passed"] == False]  # noqa: E712
            st.caption(f"{len(failed)} failed checks out of {len(quality_frame)} displayed checks.")
        else:
            st.info("No quality checks are recorded for this batch.")
    except requests.HTTPError as exc:
        if exc.response is not None and exc.response.status_code == 404:
            st.info("This batch has not been evaluated yet. Select Evaluate selected batch to run checks.")
        else:
            st.error(f"Quality records unavailable: {exc}")
    except (requests.RequestException, ValueError) as exc:
        st.error(f"Quality records unavailable: {exc}")

with incidents_tab:
    st.subheader("Incident centre")
    try:
        incident_rows = api_get("/incidents")
        batch_incidents = [row for row in incident_rows if row.get("batch_id") == batch_id]
        if batch_incidents:
            st.dataframe(pd.DataFrame(batch_incidents), use_container_width=True, hide_index=True)
            for incident in batch_incidents:
                left, right = st.columns([4, 1])
                left.write(f"**#{incident['incident_id']} · {incident['title']}**")
                left.caption(f"{incident['severity']} · {incident['status']}")
                if incident["status"] == "open":
                    action, label = "acknowledge", "Acknowledge"
                elif incident["status"] == "acknowledged":
                    action, label = "resolve", "Resolve"
                else:
                    action, label = None, None
                if action and right.button(label, key=f"{action}-{incident['incident_id']}"):
                    try:
                        api_post(f"/incidents/{incident['incident_id']}/{action}", admin=True)
                        st.rerun()
                    except requests.RequestException as exc:
                        st.error(f"Incident update failed: {exc}")
        else:
            st.success("No incidents recorded for this batch.")
    except (requests.RequestException, ValueError) as exc:
        st.error(f"Incident records unavailable: {exc}")

with copilot_tab:
    st.subheader("AI analytics copilot")
    st.caption("Answers are grounded in the selected batch's KPI and quality evidence.")
    question = st.chat_input("Ask about revenue, conversion, quality or incidents")
    if question:
        with st.spinner("Checking the evidence pack..."):
            try:
                answer = api_post(
                    "/copilot/ask",
                    {"question": question, "batch_id": batch_id},
                    timeout=45,
                )
                st.markdown(answer["answer"])
                st.caption(f"Answer mode: {answer.get('provider', 'unknown')}")
                with st.expander("Evidence used"):
                    st.json(answer.get("evidence", {}))
            except (requests.RequestException, ValueError, KeyError) as exc:
                st.error(f"Copilot request failed: {exc}")
