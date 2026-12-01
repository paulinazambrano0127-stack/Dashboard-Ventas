"""Delivery Insights Dashboard - Streamlit + Supabase.

Run locally:  streamlit run app.py
"""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src import db, metrics

st.set_page_config(page_title="Delivery Insights Dashboard", layout="wide")

URL = st.secrets["SUPABASE_URL"]
KEY = st.secrets["SUPABASE_KEY"]
DEMO_EMAIL = st.secrets.get("DEMO_EMAIL", "")
DEMO_PASSWORD = st.secrets.get("DEMO_PASSWORD", "")

BLUE, GREY, RED, GREEN = "#2563eb", "#cbd5e1", "#dc2626", "#16a34a"
LABELS = {
    "issue_key": "Key", "project": "Project", "epic": "Epic", "requirement_id": "Requirement",
    "summary": "Summary", "issue_type": "Type", "priority": "Priority", "status": "Status",
    "story_points": "Points", "sprint": "Sprint", "assignee": "Assignee",
    "has_acceptance_criteria": "Has AC", "uat_first_pass": "UAT 1st pass",
    "created_date": "Created", "start_date": "Started", "done_date": "Done", "gap": "Readiness gap",
    "req_id": "Requirement", "title": "Title", "moscow": "MoSCoW", "work_items": "Work items",
    "done_items": "Done", "open_bugs": "Open bugs", "completion_pct": "Completion", "coverage": "Coverage",
}


def table(data, **kwargs):
    """Show a DataFrame with human-friendly column names."""
    st.dataframe(data.rename(columns=LABELS), hide_index=True, width="stretch", **kwargs)

# One client per visitor (stored in session_state), never shared between users.
if "client" not in st.session_state:
    st.session_state.client = db.create_db_client(URL, KEY)
    st.session_state.user = None


# ------------------------------------------------------------------ login
def login_page():
    st.title("Delivery Insights Dashboard")
    st.caption("Agile delivery analytics for business analysts and product teams · "
               "Python · Supabase (PostgreSQL, Auth, RLS) · Streamlit")

    if DEMO_EMAIL:
        st.info(f"**Demo account** — email: `{DEMO_EMAIL}` · password: `{DEMO_PASSWORD}`")

    with st.form("login"):
        email = st.text_input("Email", value=DEMO_EMAIL)
        password = st.text_input("Password", type="password", value=DEMO_PASSWORD)
        submitted = st.form_submit_button("Sign in", type="primary")

    if submitted:
        try:
            session = db.sign_in(st.session_state.client, email, password)
            st.session_state.user = session.user.email
            st.rerun()
        except Exception as e:
            st.error(f"Could not sign in: {e}")


@st.cache_data(ttl=300, show_spinner="Loading delivery data…")
def load_data(_client, user: str):
    # 'user' is part of the cache key, so each user gets their own cached copy.
    return (metrics.issues_frame(db.fetch_issues(_client)),
            metrics.requirements_frame(db.fetch_requirements(_client)))


def fmt(value, suffix=""):
    return "—" if value is None else f"{value:,}{suffix}"


# ------------------------------------------------------------------ dashboard
def dashboard_page():
    client = st.session_state.client
    issues, reqs = load_data(client, st.session_state.user)

    with st.sidebar:
        st.write(f"Signed in as {st.session_state.user}")
        if st.button("Sign out"):
            client.auth.sign_out()
            st.session_state.clear()
            st.cache_data.clear()
            st.rerun()
        st.header("Filters")
        projects = st.multiselect("Project", sorted(issues["project"].unique()) if len(issues) else [])
        types = st.multiselect("Issue type", sorted(issues["issue_type"].unique()) if len(issues) else [])
        st.caption("Leave empty to include everything.")

    st.title("Delivery Insights Dashboard")
    st.caption("Requirements quality, sprint delivery and UAT outcomes across the project portfolio.")

    if issues.empty:
        st.warning("No data yet. Run `sql/seed.sql` in the Supabase SQL Editor to load demo data.")
        return

    df = metrics.apply_filters(issues, projects, types)
    req_view = reqs[reqs["project"].isin(projects)] if projects else reqs
    rtm = metrics.traceability_matrix(req_view, df)
    k = metrics.kpis(df)

    c = st.columns(6)
    c[0].metric("Points delivered", fmt(k["points_delivered"]))
    c[1].metric("Open items", fmt(k["open_items"]))
    c[2].metric("Avg cycle time", fmt(k["avg_cycle_time_days"], " days"),
                help="Days from 'In Progress' to 'Done'.")
    c[3].metric("Definition of Ready", fmt(k["dor_compliance_pct"], "%"),
                help="Share of committed stories and bugs that had acceptance criteria.")
    c[4].metric("UAT first-pass rate", fmt(k["uat_first_pass_pct"], "%"),
                help="Stories accepted in UAT on the first attempt.")
    c[5].metric("Open bugs", fmt(k["open_bugs"]))

    with st.container(border=True):
        st.subheader("Key insights")
        for line in metrics.insights(df, rtm):
            st.markdown(f"- {line}")

    tab_delivery, tab_quality, tab_backlog, tab_rtm = st.tabs(
        ["Sprint delivery", "Quality & UAT", "Backlog readiness", "Traceability matrix"])

    # ---------------- Sprint delivery
    with tab_delivery:
        vel = metrics.velocity(df)
        if not vel.empty:
            active = int(vel["sprint"].max())
            labels = [f"S{s}" + (" (active)" if s == active else "") for s in vel["sprint"]]
            fig = go.Figure([
                go.Bar(name="Committed", x=labels, y=vel["committed"], marker_color=GREY),
                go.Bar(name="Completed", x=labels, y=vel["completed"], marker_color=BLUE),
            ])
            fig.update_layout(title="Velocity: committed vs completed story points", barmode="group",
                              yaxis_title="Story points", legend_orientation="h", legend_y=1.12)
            st.plotly_chart(fig, width="stretch")

        left, right = st.columns(2)
        with left:
            status = metrics.status_breakdown(df)
            st.plotly_chart(
                px.bar(status, x="items", y="status", orientation="h", title="Work items by status",
                       color_discrete_sequence=[BLUE])
                .update_layout(yaxis={"categoryorder": "array", "categoryarray": metrics.STATUS_ORDER[::-1]},
                               xaxis_title="Items", yaxis_title=None),
                width="stretch")
        with right:
            ct = metrics.cycle_time_by(df, "issue_type")
            st.plotly_chart(
                px.bar(ct, x="issue_type", y="avg_cycle_time_days", title="Average cycle time by issue type",
                       text="avg_cycle_time_days", color_discrete_sequence=[BLUE])
                .update_layout(xaxis_title=None, yaxis_title="Days"),
                width="stretch")

    # ---------------- Quality & UAT
    with tab_quality:
        left, right = st.columns(2)
        with left:
            ready = metrics.uat_by_readiness(df)
            st.plotly_chart(
                px.bar(ready, x="group", y="first_pass_pct", text="first_pass_pct",
                       title="UAT first-pass rate: impact of acceptance criteria",
                       color="group", color_discrete_sequence=[GREEN, RED],
                       hover_data={"stories": True, "group": False})
                .update_traces(texttemplate="%{text:.0f}%")
                .update_layout(showlegend=False, xaxis_title=None, yaxis_title="% passed first time",
                               yaxis_range=[0, 100]),
                width="stretch")
        with right:
            by_proj = metrics.uat_by_project(df)
            st.plotly_chart(
                px.bar(by_proj, x="project", y="first_pass_pct", text="first_pass_pct",
                       title="UAT first-pass rate by project", color_discrete_sequence=[BLUE],
                       hover_data={"stories": True})
                .update_traces(texttemplate="%{text:.0f}%")
                .update_layout(xaxis_title=None, yaxis_title="% passed first time", yaxis_range=[0, 100]),
                width="stretch")

        bugs = df[(df["issue_type"] == "Bug") & (df["status"] != "Done")]
        st.subheader(f"Open bugs ({len(bugs)})")
        table(bugs[["issue_key", "project", "summary", "priority", "status", "requirement_id"]])

    # ---------------- Backlog readiness
    with tab_backlog:
        not_ready = metrics.backlog_health(df)
        st.subheader(f"Backlog items not meeting the Definition of Ready ({len(not_ready)})")
        st.caption("Definition of Ready: the item has acceptance criteria and a story-point estimate. "
                   "Sorted by priority — refine these before the next sprint planning.")
        table(not_ready)
        st.download_button("Download refinement list (CSV)", not_ready.to_csv(index=False),
                           "refinement_list.csv", "text/csv")

    # ---------------- Traceability matrix
    with tab_rtm:
        st.subheader("Requirements traceability matrix")
        st.caption("Each business requirement traced to its work items, delivery status and open defects.")
        summary = rtm["coverage"].value_counts()
        cols = st.columns(4)
        for col, label in zip(cols, ["Delivered", "In progress", "Not started", "Gap - no work items"]):
            col.metric(label, int(summary.get(label, 0)))
        table(
            rtm[["req_id", "title", "moscow", "work_items", "done_items",
                 "open_bugs", "completion_pct", "coverage"]],
            column_config={"Completion": st.column_config.ProgressColumn(
                "Completion", format="%.0f%%", min_value=0, max_value=100)})
        st.download_button("Download RTM (CSV)", rtm.to_csv(index=False), "traceability_matrix.csv", "text/csv")

    with st.expander("All work items"):
        table(df.drop(columns=["cycle_time_days"]))


if st.session_state.user:
    dashboard_page()
else:
    login_page()
