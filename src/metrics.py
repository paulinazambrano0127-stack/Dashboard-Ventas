"""Delivery metrics for the dashboard.

Pure pandas functions (no I/O) so every calculation is covered by unit tests.
Each function references the user story / acceptance criteria it implements
(see docs/requirements.md and docs/traceability-matrix.md).
"""

from __future__ import annotations

from datetime import date

import pandas as pd

from src.config import SPRINT_1_START, SPRINT_DAYS

STATUS_ORDER = ["Backlog", "Ready", "In Progress", "In Review", "UAT", "Done"]
PRIORITY_ORDER = ["Highest", "High", "Medium", "Low"]
ISSUE_COLUMNS = [
    "issue_key", "project", "epic", "requirement_id", "summary", "issue_type", "priority",
    "status", "story_points", "sprint", "assignee", "has_acceptance_criteria",
    "uat_first_pass", "created_date", "start_date", "done_date",
]
REQUIREMENT_COLUMNS = ["req_id", "project", "epic", "title", "moscow"]
DATE_COLUMNS = ["created_date", "start_date", "done_date"]


# ---------------------------------------------------------------- loading
def issues_frame(rows: list[dict]) -> pd.DataFrame:
    """Build a typed DataFrame from tracker rows. Adds cycle_time_days."""
    df = pd.DataFrame(rows, columns=ISSUE_COLUMNS) if not rows else pd.DataFrame(rows)
    missing = set(ISSUE_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    df = df[ISSUE_COLUMNS].copy()
    for col in DATE_COLUMNS:
        df[col] = pd.to_datetime(df[col])
    df["story_points"] = pd.to_numeric(df["story_points"]).astype("Int64")
    df["sprint"] = pd.to_numeric(df["sprint"]).astype("Int64")
    df["has_acceptance_criteria"] = df["has_acceptance_criteria"].fillna(False).astype(bool)
    df["uat_first_pass"] = df["uat_first_pass"].astype("boolean")
    df["cycle_time_days"] = (df["done_date"] - df["start_date"]).dt.days
    return df


def requirements_frame(rows: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(rows, columns=REQUIREMENT_COLUMNS) if not rows else pd.DataFrame(rows)
    missing = set(REQUIREMENT_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    return df[REQUIREMENT_COLUMNS].copy()


def apply_filters(df: pd.DataFrame, projects=None, issue_types=None) -> pd.DataFrame:
    """US-02: filter by project and issue type. Empty/None means no filter."""
    mask = pd.Series(True, index=df.index)
    if projects:
        mask &= df["project"].isin(projects)
    if issue_types:
        mask &= df["issue_type"].isin(issue_types)
    return df[mask]


# ---------------------------------------------------------------- KPIs
def _pct(part: float, whole: float) -> float | None:
    return round(100 * float(part) / float(whole), 1) if whole else None


def dor_compliance(df: pd.DataFrame) -> float | None:
    """US-04: % of Stories/Bugs committed to a sprint that had acceptance criteria."""
    committed = df[df["sprint"].notna() & df["issue_type"].isin(["Story", "Bug"])]
    return _pct(committed["has_acceptance_criteria"].sum(), len(committed))


def uat_first_pass_rate(df: pd.DataFrame) -> float | None:
    """US-05: % of stories that passed UAT on the first attempt."""
    tested = df["uat_first_pass"].dropna()
    return _pct(int(tested.sum()), len(tested))


def kpis(df: pd.DataFrame) -> dict:
    """US-01: headline indicators for stakeholders."""
    done = df[df["status"] == "Done"]
    open_ = df[df["status"] != "Done"]
    cycle = done["cycle_time_days"].dropna()
    return {
        "total_items": int(len(df)),
        "open_items": int(len(open_)),
        "points_delivered": int(done["story_points"].fillna(0).sum()),
        "avg_cycle_time_days": round(float(cycle.mean()), 1) if len(cycle) else None,
        "dor_compliance_pct": dor_compliance(df),
        "uat_first_pass_pct": uat_first_pass_rate(df),
        "open_bugs": int((open_["issue_type"] == "Bug").sum()),
    }


# ---------------------------------------------------------------- delivery
def sprint_end(sprint: int, first_start: date = SPRINT_1_START, days: int = SPRINT_DAYS) -> pd.Timestamp:
    return pd.Timestamp(first_start) + pd.Timedelta(days=days * sprint - 1)


def velocity(df: pd.DataFrame, first_start: date = SPRINT_1_START, days: int = SPRINT_DAYS) -> pd.DataFrame:
    """US-03: committed vs completed story points per sprint.

    Committed = points of items assigned to the sprint.
    Completed = points of those items that were Done by the last day of the sprint
    (carry-over finished later does not count for the original sprint).
    """
    sprinted = df[df["sprint"].notna()]
    if sprinted.empty:
        return pd.DataFrame(columns=["sprint", "committed", "completed", "completion_pct"])
    rows = []
    for s in sorted(int(s) for s in sprinted["sprint"].unique()):
        items = sprinted[sprinted["sprint"] == s]
        committed = int(items["story_points"].fillna(0).sum())
        done_in_sprint = items["done_date"].notna() & (items["done_date"] <= sprint_end(s, first_start, days))
        completed = int(items.loc[done_in_sprint, "story_points"].fillna(0).sum())
        rows.append({"sprint": s, "committed": committed, "completed": completed,
                     "completion_pct": _pct(completed, committed)})
    return pd.DataFrame(rows)


def status_breakdown(df: pd.DataFrame) -> pd.DataFrame:
    """US-02: item count per workflow status, in workflow order."""
    counts = df["status"].value_counts().reindex(STATUS_ORDER, fill_value=0)
    return counts.rename_axis("status").reset_index(name="items")


def cycle_time_by(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """US-03: average cycle time (start -> done, in days) grouped by a column."""
    if column not in df.columns:
        raise ValueError(f"Unknown column: {column}")
    done = df.dropna(subset=["cycle_time_days"])
    if done.empty:
        return pd.DataFrame(columns=[column, "avg_cycle_time_days", "items"])
    out = (done.groupby(column)["cycle_time_days"]
           .agg(avg_cycle_time_days="mean", items="count").reset_index())
    out["avg_cycle_time_days"] = out["avg_cycle_time_days"].round(1)
    return out.sort_values("avg_cycle_time_days", ascending=False).reset_index(drop=True)


# ---------------------------------------------------------------- quality
def uat_by_readiness(df: pd.DataFrame) -> pd.DataFrame:
    """US-05: UAT first-pass rate for stories with vs without acceptance criteria."""
    tested = df[df["uat_first_pass"].notna()]
    rows = []
    for has_ac, label in [(True, "With acceptance criteria"), (False, "Without acceptance criteria")]:
        group = tested[tested["has_acceptance_criteria"] == has_ac]["uat_first_pass"]
        rows.append({"group": label, "stories": int(len(group)),
                     "first_pass_pct": _pct(int(group.sum()), len(group))})
    return pd.DataFrame(rows)


def uat_by_project(df: pd.DataFrame) -> pd.DataFrame:
    tested = df[df["uat_first_pass"].notna()]
    if tested.empty:
        return pd.DataFrame(columns=["project", "stories", "first_pass_pct"])
    out = tested.groupby("project")["uat_first_pass"].agg(["count", "sum"]).reset_index()
    out["first_pass_pct"] = (100 * out["sum"] / out["count"]).round(1)
    return (out.rename(columns={"count": "stories"})[["project", "stories", "first_pass_pct"]]
            .sort_values("first_pass_pct").reset_index(drop=True))


# ---------------------------------------------------------------- backlog
def backlog_health(df: pd.DataFrame) -> pd.DataFrame:
    """US-04: uncommitted items that do NOT meet the Definition of Ready.

    Definition of Ready = has acceptance criteria AND is estimated.
    Sorted by priority so the BA knows what to refine first.
    """
    backlog = df[df["sprint"].isna() & (df["status"] != "Done")].copy()
    reasons = []
    for _, row in backlog.iterrows():
        r = []
        if not row["has_acceptance_criteria"]:
            r.append("Missing acceptance criteria")
        if pd.isna(row["story_points"]):
            r.append("Not estimated")
        reasons.append(", ".join(r))
    backlog["gap"] = reasons
    not_ready = backlog[backlog["gap"] != ""].copy()
    not_ready["priority"] = pd.Categorical(not_ready["priority"], PRIORITY_ORDER, ordered=True)
    cols = ["issue_key", "project", "summary", "issue_type", "priority", "gap"]
    return not_ready.sort_values(["priority", "issue_key"])[cols].reset_index(drop=True)


def traceability_matrix(reqs: pd.DataFrame, df: pd.DataFrame) -> pd.DataFrame:
    """US-06: requirements traceability matrix (requirement -> work items -> status)."""
    linked = df.dropna(subset=["requirement_id"])
    agg = (linked.assign(is_done=linked["status"] == "Done")
           .groupby("requirement_id")
           .agg(work_items=("issue_key", "count"), done_items=("is_done", "sum"))
           .reset_index())
    bugs = (linked[(linked["issue_type"] == "Bug") & (linked["status"] != "Done")]
            .groupby("requirement_id").size())
    agg["open_bugs"] = agg["requirement_id"].map(bugs).fillna(0).astype(int)
    rtm = reqs.merge(agg, how="left", left_on="req_id", right_on="requirement_id").drop(columns="requirement_id")
    for col in ["work_items", "done_items", "open_bugs"]:
        rtm[col] = rtm[col].fillna(0).astype(int)

    def coverage(row):
        if row["work_items"] == 0:
            return "Gap - no work items"
        if row["done_items"] == row["work_items"] and row["open_bugs"] == 0:
            return "Delivered"
        if row["done_items"] == 0:
            return "Not started"
        return "In progress"

    rtm["coverage"] = rtm.apply(coverage, axis=1) if not rtm.empty else pd.Series(dtype=str)
    rtm["completion_pct"] = [(_pct(d, w) or 0.0) for d, w in zip(rtm["done_items"], rtm["work_items"])]
    return rtm


# ---------------------------------------------------------------- insights
def insights(df: pd.DataFrame, rtm: pd.DataFrame | None = None) -> list[str]:
    """US-07: plain-language findings for stakeholders, generated from the data."""
    out: list[str] = []
    if df.empty:
        return ["No data for the selected filters."]

    vel = velocity(df)
    closed = vel[vel["sprint"] < vel["sprint"].max()] if len(vel) > 1 else vel
    if len(closed) >= 3:
        avg = closed["completion_pct"].mean()
        worst = closed.loc[closed["completion_pct"].idxmin()]
        if worst["completion_pct"] < avg - 10:
            out.append(f"Sprint {int(worst['sprint'])} completed only {worst['completion_pct']:.0f}% of committed "
                       f"points vs a {avg:.0f}% average. Review what changed in that sprint (scope, capacity, blockers).")

    uat = uat_by_readiness(df).set_index("group")["first_pass_pct"]
    with_ac, without_ac = uat.get("With acceptance criteria"), uat.get("Without acceptance criteria")
    if pd.notna(with_ac) and pd.notna(without_ac) and with_ac - without_ac >= 10:
        out.append(f"Stories with acceptance criteria pass UAT on the first try {with_ac:.0f}% of the time, "
                   f"vs {without_ac:.0f}% without them. Enforcing the Definition of Ready reduces rework.")

    committed = df[df["sprint"].notna() & df["issue_type"].isin(["Story", "Bug"])]
    if committed["sprint"].nunique() >= 4:
        mid = committed["sprint"].median()
        early = dor_compliance(committed[committed["sprint"] <= mid])
        late = dor_compliance(committed[committed["sprint"] > mid])
        if early is not None and late is not None and abs(late - early) >= 5:
            trend = "improved" if late > early else "dropped"
            out.append(f"Definition of Ready compliance {trend} from {early:.0f}% to {late:.0f}% "
                       f"between the first and second half of the sprints.")

    by_proj = uat_by_project(df)
    if len(by_proj) >= 2:
        low = by_proj.iloc[0]
        rest = by_proj.iloc[1:]["first_pass_pct"].mean()
        if rest - low["first_pass_pct"] >= 8:
            out.append(f"{low['project']} has the lowest UAT first-pass rate ({low['first_pass_pct']:.0f}% vs "
                       f"{rest:.0f}% for other projects). Consider extra refinement sessions with its stakeholders.")

    not_ready = backlog_health(df)
    high = not_ready[not_ready["priority"].isin(["Highest", "High"])]
    if len(high):
        out.append(f"{len(high)} high-priority backlog items are not ready for sprint planning "
                   f"(missing acceptance criteria or estimate).")

    if rtm is not None and not rtm.empty:
        gaps = rtm[rtm["coverage"] == "Gap - no work items"]
        if len(gaps):
            must = int((gaps["moscow"] == "Must").sum())
            out.append(f"{len(gaps)} business requirement(s) have no work items yet"
                       + (f", including {must} 'Must have'." if must else ".")
                       + " Confirm with the Product Owner whether they are still in scope.")
    return out or ["No significant risks detected for the selected filters."]
