"""MetricGuard AI command centre — governed analytics and data trust."""
import os
from datetime import datetime
from zoneinfo import ZoneInfo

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

# Keep the command centre readable on narrow screens without changing desktop layout.
st.markdown(
    """
    <style>
    @media (max-width: 640px) {
        [data-testid="stAppViewBlockContainer"] {
            padding: 1rem 1rem 2rem;
        }
        h1 {
            font-size: clamp(1.8rem, 8vw, 2.15rem) !important;
            line-height: 1.12 !important;
            overflow-wrap: anywhere;
        }
        [data-testid="stMetric"] {
            padding: 0.7rem 0.85rem;
            border: 1px solid rgba(128, 128, 128, 0.24);
            border-radius: 0.75rem;
            background: rgba(128, 128, 128, 0.055);
        }
        [data-testid="stMetricLabel"] p {
            font-size: 0.8rem;
        }
        [data-testid="stMetricValue"] {
            font-size: 1.55rem;
            line-height: 1.2;
        }
        [data-testid="stTabs"] [role="tablist"],
        [data-testid="stTabs"] div[data-baseweb="tab-list"] {
            display: grid !important;
            grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
            align-items: stretch !important;
            gap: 0.45rem !important;
            overflow: visible !important;
            width: 100% !important;
        }
        [data-testid="stTabs"] button[role="tab"],
        [data-testid="stTabs"] div[data-baseweb="tab"] {
            box-sizing: border-box !important;
            width: 100% !important;
            min-width: 0 !important;
            height: auto !important;
            min-height: 2.8rem !important;
            padding: 0.6rem 0.45rem !important;
            font-size: 0.78rem !important;
            line-height: 1.25 !important;
            white-space: normal !important;
            justify-content: center !important;
            text-align: center !important;
        }
        [data-testid="stTabs"] [role="tablist"] > :last-child,
        [data-testid="stTabs"] div[data-baseweb="tab-list"] > :last-child {
            grid-column: 1 / -1 !important;
            width: 50% !important;
            justify-self: center !important;
        }
        /* BaseWeb's animated indicator assumes one horizontal row. The
           responsive grid breaks its positioning, so use a selected-tab
           surface instead of an underline that can cross the final label. */
        [data-testid="stTabs"] [data-baseweb="tab-highlight"],
        [data-testid="stTabs"] [data-baseweb="tab-border"] {
            display: none !important;
            height: 0 !important;
            border: 0 !important;
        }
        [data-testid="stTabs"] [role="tab"] {
            border-bottom: 0 !important;
            box-shadow: none !important;
        }
        /* removed original highlight selector */
        /*
            display: none !important;
        }
        [data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
            background: rgba(255, 75, 75, 0.09) !important;
            border-radius: 0.5rem !important;
            font-weight: 650 !important;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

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
revenue_column, other_metric_area = st.columns([1.6, 4])
revenue_column.metric("Net revenue (INR)", money(kpis.get("net_revenue")))
other_metric_columns = other_metric_area.columns(4)
other_metrics = [
    ("Orders placed", f"{kpis.get('orders_placed', 0):,}"),
    ("Payment failure", percent(kpis.get("payment_failure_rate"))),
    ("Conversion", percent(kpis.get("session_conversion_rate"))),
    ("Trust score", f"{selected_batch.get('trust_score')}/100" if selected_batch.get("trust_score") is not None else "—"),
]
for column, (label, value) in zip(other_metric_columns, other_metrics):
    column.metric(label, value)

if trust_state != "Healthy":
    st.warning(f"Data trust requires attention: {trust_state}. Review failed checks before relying on these KPIs.")

overview_tab, trust_tab, incidents_tab, pipeline_tab, copilot_tab = st.tabs(
    ["Business performance", "Data trust", "Incident operations", "Pipeline operations", "AI copilot"]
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


with pipeline_tab:
    st.subheader("Pipeline operations")
    st.caption("Recent automated generate → ingest → dbt → trust runs, including failure context.")
    try:
        pipeline_rows = api_get("/pipeline/runs?limit=50")
        if not isinstance(pipeline_rows, list):
            raise ValueError("Pipeline history returned an unexpected response format.")

        if not pipeline_rows:
            st.info("No pipeline runs have been recorded yet. Run the scheduled pipeline to populate this history.")
        else:
            pipeline_frame = pd.DataFrame(pipeline_rows)
            status_values = pipeline_frame.get("status", pd.Series(dtype="object")).fillna("unknown").astype(str).str.lower()
            total_runs = len(pipeline_frame)
            successful_runs = int(status_values.isin(["succeeded", "success"]).sum())
            failed_runs = int(status_values.eq("failed").sum())
            running_runs = int(status_values.eq("running").sum())

            metric_columns = st.columns(4)
            metric_columns[0].metric("Recorded runs", f"{total_runs:,}")
            metric_columns[1].metric("Successful", f"{successful_runs:,}")
            metric_columns[2].metric("Failed", f"{failed_runs:,}")
            metric_columns[3].metric("Running", f"{running_runs:,}")

            display_columns = [
                ("run_id", "Run ID"),
                ("job_name", "Pipeline"),
                ("status", "Status"),
                ("started_at", "Started"),
                ("finished_at", "Finished"),
                ("failed_step", "Failed step"),
                ("error", "Error details"),
                ("updated_at", "Last updated"),
            ]
            available_columns = [column for column, _ in display_columns if column in pipeline_frame.columns]
            readable_names = {column: label for column, label in display_columns if column in available_columns}
            if available_columns:
                st.dataframe(
                    pipeline_frame[available_columns].rename(columns=readable_names),
                    use_container_width=True,
                    hide_index=True,
                )
            else:
                st.warning("Pipeline history exists, but it does not contain the expected run fields.")

            failed_rows = pipeline_frame[status_values.eq("failed")]
            if not failed_rows.empty:
                st.warning(f"{len(failed_rows)} pipeline run(s) failed. Check the Failed step and Error details columns above.")
            elif running_runs:
                st.info("A pipeline run is currently in progress.")
            else:
                st.success("No failed pipeline runs are present in the returned history.")
    except (requests.RequestException, ValueError, TypeError) as exc:
        st.warning(f"Pipeline history is temporarily unavailable: {exc}")
        st.caption("Business KPIs, data-trust checks, incidents and the copilot remain available.")


with copilot_tab:
    st.subheader("MetricGuard AI assistant")
    st.caption("Your data-trust and analytics copilot · Answers are grounded in the selected batch.")

    # Use India Standard Time so the greeting matches the user's local business day.
    ist_now = datetime.now(ZoneInfo("Asia/Kolkata"))
    if 5 <= ist_now.hour < 12:
        greeting = "Good morning"
    elif 12 <= ist_now.hour < 17:
        greeting = "Good afternoon"
    elif 17 <= ist_now.hour < 21:
        greeting = "Good evening"
    else:
        greeting = "Hello"

    if "metricguard_chat_history" not in st.session_state:
        st.session_state.metricguard_chat_history = [
            {
                "role": "assistant",
                "content": (
                    f"{greeting}! I'm MetricGuard AI, your data-trust and analytics assistant. "
                    "I help you understand whether the data behind your business KPIs is reliable.\n\n"
                    "**Why MetricGuard matters in today's data-driven market**\n"
                    "- **Prevent bad data from reaching decisions:** catch quality failures before teams rely on misleading dashboards.\n"
                    "- **Detect issues early:** identify missing or late data, schema drift, duplicates, reconciliation failures and unusual KPI movements.\n"
                    "- **Build confidence in analytics:** connect KPI results to quality checks and traceable evidence.\n"
                    "- **Speed up incident response:** surface what failed, which batch is affected and where teams should investigate.\n"
                    "- **Reduce manual monitoring:** automate repeatable data validation and trust checks across the analytics pipeline.\n\n"
                    "Ask me about this batch's revenue, orders, conversion, data quality or incidents."
                ),
            }
        ]

    for message in st.session_state.metricguard_chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message.get("provider"):
                st.caption(f"Answer mode: {message['provider']}")
            if message.get("evidence"):
                with st.expander("Evidence used"):
                    st.json(message["evidence"])

    question = st.chat_input("Message MetricGuard AI…")
    if question:
        st.session_state.metricguard_chat_history.append(
            {"role": "user", "content": question}
        )
        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            with st.spinner("Checking the selected batch's evidence..."):
                try:
                    answer = api_post(
                        "/copilot/ask",
                        {"question": question, "batch_id": batch_id},
                        timeout=45,
                    )
                    answer_text = answer["answer"]
                    st.markdown(answer_text)
                    provider = answer.get("provider", "unknown")
                    st.caption(f"Answer mode: {provider}")
                    evidence = answer.get("evidence", {})
                    if evidence:
                        with st.expander("Evidence used"):
                            st.json(evidence)
                    st.session_state.metricguard_chat_history.append(
                        {
                            "role": "assistant",
                            "content": answer_text,
                            "provider": provider,
                            "evidence": evidence,
                        }
                    )
                except (requests.RequestException, ValueError, KeyError) as exc:
                    error_text = f"Copilot request failed: {exc}"
                    st.error(error_text)
                    st.session_state.metricguard_chat_history.append(
                        {"role": "assistant", "content": error_text}
                    )
