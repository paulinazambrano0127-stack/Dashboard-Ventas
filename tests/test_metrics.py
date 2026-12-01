"""Unit tests for src/metrics.py.

Test names reference the acceptance criteria in docs/requirements.md
(e.g. ac_03_2 = user story US-03, acceptance criterion 2), so every
criterion is traceable to an automated test (docs/traceability-matrix.md).
"""

import pandas as pd
import pytest

from src import metrics as m

# Sprint calendar (src/config.py): sprint 1 = Aug 3-16, sprint 2 = Aug 17-30, 2026


def item(key, **kw):
    base = {
        "issue_key": key, "project": "Client Portal", "epic": "Billing", "requirement_id": "REQ-001",
        "summary": f"Item {key}", "issue_type": "Story", "priority": "Medium", "status": "Done",
        "story_points": 3, "sprint": 1, "assignee": "Ana R.", "has_acceptance_criteria": True,
        "uat_first_pass": True, "created_date": "2026-07-20", "start_date": "2026-08-04",
        "done_date": "2026-08-10",
    }
    base.update(kw)
    return base


ROWS = [
    item("CP-1"),                                                        # done in sprint 1, 6 days
    item("CP-2", story_points=5, done_date="2026-08-20"),                # carry-over: done in sprint 2
    item("CP-3", issue_type="Bug", story_points=1, uat_first_pass=None,
         status="In Progress", done_date=None, sprint=2, start_date="2026-08-18"),
    item("MOB-1", project="Mobile App", requirement_id="REQ-002", has_acceptance_criteria=False,
         uat_first_pass=False, sprint=2, start_date="2026-08-17", done_date="2026-08-27"),
    item("MOB-2", project="Mobile App", requirement_id="REQ-002", status="Backlog", sprint=None,
         has_acceptance_criteria=False, story_points=None, priority="Highest",
         uat_first_pass=None, start_date=None, done_date=None),
    item("MOB-3", project="Mobile App", requirement_id="REQ-002", status="Ready", sprint=None,
         priority="Low", uat_first_pass=None, start_date=None, done_date=None),
    item("MOB-4", project="Mobile App", requirement_id="REQ-002", status="Backlog", sprint=None,
         story_points=None, priority="High", uat_first_pass=None, start_date=None, done_date=None),
]
REQS = [
    {"req_id": "REQ-001", "project": "Client Portal", "epic": "Billing", "title": "Pay invoices", "moscow": "Must"},
    {"req_id": "REQ-002", "project": "Mobile App", "epic": "Auth", "title": "Biometric login", "moscow": "Must"},
    {"req_id": "REQ-003", "project": "Mobile App", "epic": "Auth", "title": "Session timeout", "moscow": "Should"},
]


@pytest.fixture
def df():
    return m.issues_frame(ROWS)


@pytest.fixture
def reqs():
    return m.requirements_frame(REQS)


@pytest.fixture
def empty():
    return m.issues_frame([])


# ---------------------------------------------------------------- data loading
def test_loading_types_and_cycle_time(df):
    assert pd.api.types.is_datetime64_any_dtype(df["done_date"])
    assert df.loc[df["issue_key"] == "CP-1", "cycle_time_days"].item() == 6


def test_loading_rejects_missing_columns():
    with pytest.raises(ValueError, match="story_points"):
        m.issues_frame([{k: v for k, v in item("X").items() if k != "story_points"}])


# ---------------------------------------------------------------- US-01 KPIs
def test_ac_01_1_points_delivered_counts_only_done_items(df):
    assert m.kpis(df)["points_delivered"] == 3 + 5 + 3     # CP-1, CP-2, MOB-1


def test_ac_01_2_kpis_handle_empty_data(empty):
    k = m.kpis(empty)
    assert k["total_items"] == 0
    assert k["avg_cycle_time_days"] is None
    assert k["dor_compliance_pct"] is None
    assert k["uat_first_pass_pct"] is None


def test_ac_01_3_open_bugs(df):
    assert m.kpis(df)["open_bugs"] == 1


# ---------------------------------------------------------------- US-02 filters & status
def test_ac_02_1_filter_by_project(df):
    assert set(m.apply_filters(df, projects=["Mobile App"])["project"]) == {"Mobile App"}


def test_ac_02_2_empty_filter_returns_everything(df):
    assert len(m.apply_filters(df, projects=[], issue_types=None)) == len(df)


def test_ac_02_3_status_breakdown_in_workflow_order_with_zeros(df):
    out = m.status_breakdown(df)
    assert out["status"].tolist() == m.STATUS_ORDER
    assert out.set_index("status").loc["UAT", "items"] == 0


# ---------------------------------------------------------------- US-03 delivery
def test_ac_03_1_committed_points_per_sprint(df):
    vel = m.velocity(df).set_index("sprint")
    assert vel.loc[1, "committed"] == 8          # CP-1 (3) + CP-2 (5)
    assert vel.loc[2, "committed"] == 4          # CP-3 (1) + MOB-1 (3)


def test_ac_03_2_carry_over_does_not_count_as_completed(df):
    vel = m.velocity(df).set_index("sprint")
    assert vel.loc[1, "completed"] == 3          # CP-2 finished in sprint 2
    assert vel.loc[1, "completion_pct"] == 37.5


def test_ac_03_3_cycle_time_by_issue_type(df):
    ct = m.cycle_time_by(df, "project").set_index("project")
    assert ct.loc["Mobile App", "avg_cycle_time_days"] == 10.0


def test_cycle_time_rejects_unknown_column(df):
    with pytest.raises(ValueError):
        m.cycle_time_by(df, "colour")


# ---------------------------------------------------------------- US-04 Definition of Ready
def test_ac_04_1_dor_compliance_counts_only_committed_stories_and_bugs(df):
    # committed stories/bugs: CP-1, CP-2, CP-3, MOB-1 -> 3 of 4 have acceptance criteria
    assert m.dor_compliance(df) == 75.0


def test_ac_04_2_backlog_health_lists_gaps_sorted_by_priority(df):
    out = m.backlog_health(df)
    assert out["issue_key"].tolist() == ["MOB-2", "MOB-4"]
    assert out.loc[0, "gap"] == "Missing acceptance criteria, Not estimated"
    assert out.loc[1, "gap"] == "Not estimated"


def test_ac_04_3_ready_items_are_excluded(df):
    assert "MOB-3" not in m.backlog_health(df)["issue_key"].tolist()


# ---------------------------------------------------------------- US-05 UAT
def test_ac_05_1_first_pass_rate_ignores_untested_items(df):
    assert m.uat_first_pass_rate(df) == pytest.approx(66.7)    # 2 of 3 tested


def test_ac_05_2_first_pass_rate_split_by_acceptance_criteria(df):
    out = m.uat_by_readiness(df).set_index("group")
    assert out.loc["With acceptance criteria", "first_pass_pct"] == 100.0
    assert out.loc["Without acceptance criteria", "first_pass_pct"] == 0.0


# ---------------------------------------------------------------- US-06 traceability
def test_ac_06_1_requirement_without_work_items_is_a_gap(df, reqs):
    rtm = m.traceability_matrix(reqs, df).set_index("req_id")
    assert rtm.loc["REQ-003", "coverage"] == "Gap - no work items"


def test_ac_06_2_open_bug_prevents_delivered_status(df, reqs):
    rtm = m.traceability_matrix(reqs, df).set_index("req_id")
    assert rtm.loc["REQ-001", "open_bugs"] == 1
    assert rtm.loc["REQ-001", "coverage"] == "In progress"


def test_ac_06_3_delivered_when_all_items_done():
    rows = [item("A-1"), item("A-2")]
    rtm = m.traceability_matrix(m.requirements_frame(REQS[:1]), m.issues_frame(rows))
    assert rtm.loc[0, "coverage"] == "Delivered"
    assert rtm.loc[0, "completion_pct"] == 100.0


# ---------------------------------------------------------------- US-07 insights
def test_ac_07_1_flags_sprint_far_below_average():
    rows = []
    for s, done in [(1, True), (2, True), (3, False), (4, True), (5, True)]:
        start = (m.sprint_end(s) - pd.Timedelta(days=12)).date().isoformat()
        end = (m.sprint_end(s) - pd.Timedelta(days=2)).date().isoformat()
        rows.append(item(f"S{s}", sprint=s, start_date=start,
                         done_date=end if done else None, status="Done" if done else "In Progress"))
    text = " ".join(m.insights(m.issues_frame(rows)))
    assert "Sprint 3 completed only 0%" in text


def test_ac_07_2_insight_on_acceptance_criteria_vs_uat(df):
    assert any("acceptance criteria pass UAT" in s for s in m.insights(df))


def test_ac_07_3_empty_data_message(empty):
    assert m.insights(empty) == ["No data for the selected filters."]
