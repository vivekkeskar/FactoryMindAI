import httpx
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from api_client import (
    download_digital_twin,
    generate_report,
    get_history,
    get_machines,
    resolve_approval,
    run_analysis,
)
from factory_scene import build_factory_scene

st.set_page_config(
    page_title="FactoryMind AI",
    page_icon="🏭",
    layout="wide",
)


st.markdown(
    """
    <style>
        [data-testid="stToolbar"] {
            display: none !important;
        }
        [data-testid="stDecoration"] {
            display: none !important;
        }
        #MainMenu {
            visibility: hidden;
        }
        footer {
            visibility: hidden;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


SCENARIOS = {
    "Normal operation": "normal",
    "Motor overheating": "overheating",
    "High vibration": "high_vibration",
    "Pressure fault": "pressure_fault",
    "Machine overload": "overload",
}

COLORS = {
    "normal": "#5EAA8B",
    "warning": "#E5B85C",
    "critical": "#EF6464",
    "unknown": "#64748B",
}


@st.cache_data(ttl=300, show_spinner=False)
def cached_machines():
    return get_machines()


@st.cache_data(max_entries=8, show_spinner=False)
def cached_factory_scene(machines, latest):
    return build_factory_scene(machines, latest)


def latest_records(history):
    records = {}

    for record in history:
        records.setdefault(record["machine_id"], record)

    return records


def overview(machines, history):
    st.header("Factory overview")
    st.caption("Operational intelligence and machine health")

    latest = latest_records(history)

    normal = sum(
        record["result"]["monitoring"]["status"] == "normal"
        for record in latest.values()
    )

    critical = sum(
        record["result"]["monitoring"]["status"] == "critical"
        for record in latest.values()
    )

    pending = sum(
        record["execution_status"] == "pending_approval"
        for record in history
    )

    columns = st.columns(4)

    columns[0].metric("Total machines", len(machines))
    columns[1].metric("Normal machines", normal)
    columns[2].metric("Critical machines", critical)
    columns[3].metric("Pending approvals", pending)

    st.subheader("Machine health")

    for machine in machines:
        machine_id = machine["machine_id"]
        record = latest.get(machine_id)

        with st.container(border=True):
            left, middle, right = st.columns([2, 1, 1])

            left.markdown(f"**{machine_id} — {machine['name']}**")
            left.caption(machine["production_line"])

            if record:
                result = record["result"]

                middle.metric(
                    "Status",
                    result["monitoring"]["status"].title(),
                )

                right.metric(
                    "Risk score",
                    result["prediction"]["risk_score"],
                )
            else:
                middle.caption("Not analyzed")
                right.caption("No readings")


def show_analysis(record):
    result = record["result"]
    reading = result["reading"]
    monitoring = result["monitoring"]
    prediction = result["prediction"]
    decision = result["decision"]
    execution = result["execution"]

    st.subheader("Sensor readings")

    columns = st.columns(5)

    columns[0].metric(
        "Temperature", f"{reading['temperature']} °C"
    )
    columns[1].metric("Vibration", reading["vibration"])
    columns[2].metric("Pressure", reading["pressure"])
    columns[3].metric("Load", f"{reading['load']}%")
    columns[4].metric("Motor speed", f"{reading['rpm']} RPM")

    if monitoring["status"] == "critical":
        st.error(monitoring["summary"])
    elif monitoring["status"] == "warning":
        st.warning(monitoring["summary"])
    else:
        st.success(monitoring["summary"])

    left, right = st.columns(2)

    with left:
        figure = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=prediction["risk_score"],
                title={"text": "Operational risk"},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": "#E5EAF0"},
                    "steps": [
                        {"range": [0, 25], "color": "#397A60"},
                        {"range": [25, 60], "color": "#B18C42"},
                        {"range": [60, 100], "color": "#A84242"},
                    ],
                },
            )
        )

        figure.update_layout(
            height=280,
            margin={"l": 25, "r": 25, "t": 50, "b": 20},
            paper_bgcolor="rgba(0,0,0,0)",
            font={"color": "#E5EAF0"},
        )

        st.plotly_chart(figure, width="stretch")

    with right:
        st.subheader("Predictive intelligence")
        st.write("Risk level:", prediction["risk_level"])
        st.write("ML anomaly:", prediction["ml_anomaly"])
        st.write("Algorithm:", prediction["ml_algorithm"])
        st.write(prediction["summary"])

    st.subheader("Agent workflow")

    agents = [
        ("Monitoring", monitoring["status"]),
        ("Predictive", prediction["risk_level"]),
        ("Decision", decision["action"]),
        ("Execution", execution["status"]),
    ]

    for column, (name, status) in zip(
        st.columns(4), agents
    ):
        with column, st.container(border=True):
            st.markdown(f"**{name} Agent**")
            st.write(status.replace("_", " ").title())

    st.subheader("Decision and recommendations")
    st.write(decision["reason"])

    for recommendation in decision["recommendations"]:
        st.write(f"- {recommendation}")

    st.caption(execution["message"])

    if execution["status"] == "pending_approval":
        st.warning("Supervisor approval required.")

    if monitoring["anomalies"]:
        st.subheader("Detected anomalies")

        st.dataframe(
            pd.DataFrame(monitoring["anomalies"]),
            hide_index=True,
            width="stretch",
        )

    st.subheader("NVIDIA maintenance report")

    if st.button(
        "Generate knowledge-based report",
        key=f"report_{record['id']}",
    ):
        try:
            with st.spinner("Retrieving maintenance knowledge..."):
                report = generate_report(record["id"])

            st.session_state["reports"][record["id"]] = report

        except httpx.HTTPError:
            st.error(
                "NVIDIA report unavailable. "
                "The core agent analysis remains valid."
            )

    report = st.session_state["reports"].get(record["id"])

    if report:
        if report.get("retrieval_status") == "unavailable":
            st.warning(
                "Knowledge retrieval is currently unavailable. "
                "This NVIDIA Nemotron report is based on agent "
                "findings only, without retrieved references."
            )

        st.write(report["explanation"])

        if report.get("sources"):
            with st.expander("Retrieved knowledge sources"):
                for source in report["sources"]:
                    st.markdown(
                        f"**{source['source']} — {source['title']}**"
                    )
                    st.write(source["content"])


def machine_analysis(machines):
    st.header("Machine analysis")
    st.caption("Run a simulated operational scenario")

    machine_names = {
        machine["machine_id"]: machine["name"]
        for machine in machines
    }

    left, right = st.columns(2)

    machine_id = left.selectbox(
        "Select machine",
        list(machine_names),
        format_func=lambda value: (
            f"{value} — {machine_names[value]}"
        ),
    )

    scenario = right.selectbox(
        "Operating scenario",
        list(SCENARIOS),
    )

    if st.button("Run analysis", type="primary"):
        with st.spinner("Running agent workflow..."):
            st.session_state["analysis"] = run_analysis(
                machine_id,
                SCENARIOS[scenario],
            )

    if st.session_state.get("analysis"):
        show_analysis(st.session_state["analysis"])


def approvals(history):
    st.header("Supervisor approvals")
    st.caption("Review proposed simulated machine actions")

    pending = [
        record for record in history
        if record["execution_status"] == "pending_approval"
    ]

    if not pending:
        st.info("No actions awaiting approval.")
        return

    for record in pending:
        decision = record["result"]["decision"]

        with st.container(border=True):
            st.subheader(record["machine_id"])
            st.write(
                "Proposed action:",
                decision["action"].replace("_", " "),
            )
            st.write("Priority:", decision["priority"])
            st.write(decision["reason"])

            left, right = st.columns(2)

            approved = left.button(
                "Approve action",
                key=f"approve_{record['id']}",
            )

            rejected = right.button(
                "Reject action",
                key=f"reject_{record['id']}",
            )

            if approved or rejected:
                updated = resolve_approval(
                    record["id"],
                    approved,
                )

                current = st.session_state.get("analysis")

                if current and current["id"] == record["id"]:
                    st.session_state["analysis"] = updated

                st.rerun()


def analysis_history(history):
    st.header("Analysis history")

    if not history:
        st.info("No analysis records available.")
        return

    rows = []

    for record in history:
        result = record["result"]

        rows.append({
            "Machine": record["machine_id"],
            "Scenario": record["scenario"],
            "Risk": result["prediction"]["risk_score"],
            "Decision": result["decision"]["action"],
            "Execution": record["execution_status"],
            "Created (UTC)": record["created_at"],
        })

    frame = pd.DataFrame(rows)

    st.dataframe(
        frame,
        hide_index=True,
        width="stretch",
    )

    st.download_button(
        "Download history",
        frame.to_csv(index=False),
        file_name="factory_history.csv",
        mime="text/csv",
        on_click="ignore",
    )


def digital_twin(machines, history):
    st.header("Digital twin")
    st.caption("Interactive smart factory layout")

    latest = latest_records(history)

    columns = st.columns(4)

    statuses = [
        ("Normal", "#5EAA8B"),
        ("Warning", "#E5B85C"),
        ("Critical", "#EF6464"),
        ("Not analyzed", "#64748B"),
    ]

    for column, (label, color) in zip(columns, statuses):
        column.markdown(
            f":{color}[●] {label}"
            if not color.startswith("#")
            else (
                f'<span style="color:{color}">●</span> {label}'
            ),
            unsafe_allow_html=True,
        )

    figure = cached_factory_scene(machines, latest)

    st.plotly_chart(
        figure,
        width="stretch",
    )

    st.caption(
        "Simulated factory layout. Rotate, zoom or hover over "
        "machine indicators to inspect operational status."
    )

    st.subheader("OpenUSD scene")

    st.caption(
        "Export the factory scene with available sensor readings "
        "and machine health attributes."
    )

    if st.button("Prepare OpenUSD export"):
        try:
            st.session_state["usd_scene"] = download_digital_twin()
        except httpx.HTTPError:
            st.error("Unable to generate the OpenUSD scene.")

    if st.session_state.get("usd_scene"):
        st.download_button(
            "Download factory scene (.usda)",
            data=st.session_state["usd_scene"],
            file_name="factory_twin.usda",
            mime="application/octet-stream",
            on_click="ignore",
        )


def main():
    st.session_state.setdefault("reports", {})

    with st.sidebar:
        st.title("FactoryMind AI")
        st.caption("Industrial Intelligence Platform")
        st.divider()

        pages = [
            "Overview",
            "Machine Analysis",
            "Digital Twin",
            "Approvals",
            "History",
        ]

        page_slugs = {
            name: name.lower().replace(" ", "-")
            for name in pages
        }

        saved_page = st.query_params.get("page", "overview")

        default_index = next(
            (
                index
                for index, name in enumerate(pages)
                if page_slugs[name] == saved_page
            ),
            0,
        )

        page = st.radio(
            "Workspace",
            pages,
            index=default_index,
            key="workspace_navigation",
        )

        if st.query_params.get("page") != page_slugs[page]:
            st.query_params["page"] = page_slugs[page]

        st.divider()

    try:
        machines = (
            cached_machines()
            if page in ("Overview", "Machine Analysis", "Digital Twin")
            else []
        )

        history = (
            get_history()
            if page != "Machine Analysis"
            else []
        )


        if page == "Overview":
            overview(machines, history)
        elif page == "Machine Analysis":
            machine_analysis(machines)
        elif page == "Digital Twin":
            digital_twin(machines, history)
        elif page == "Approvals":
            approvals(history)
        elif page == "History":
            analysis_history(history)

    except httpx.HTTPError:
        st.error(
            "Unable to complete the backend request. "
            "Check the FastAPI server and try again."
        )


if __name__ == "__main__":
    main()
