"""Generate realistic demo data for the Delivery Insights Dashboard.

The data simulates three software projects tracked in a Jira-like tool:
9 two-week sprints, a product backlog, bugs, UAT results and the business
requirements each work item traces back to.

Usage:
    python scripts/seed.py                 # writes sql/seed.sql
    python scripts/seed.py --email x@y.com # seed for another demo user

Then paste sql/seed.sql into Supabase > SQL Editor and click Run.
"""

from __future__ import annotations

import argparse
import random
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.config import SPRINT_1_START, SPRINT_DAYS  # noqa: E402

SEED = 29
PAST_SPRINTS = 8          # sprints 1-8 are closed, sprint 9 is active
ACTIVE_SPRINT = 9
TEAM = ["Ana R.", "Carlos M.", "Lucia G.", "Diego P.", "Sofia L.", "Mateo V."]

# project -> (key prefix, {epic: [(requirement title, MoSCoW), ...]})
CATALOG = {
    "Client Portal": ("CP", {
        "Self-service onboarding": [
            ("Customers can register with corporate email", "Must"),
            ("Identity verification with document upload", "Must"),
            ("Guided onboarding checklist", "Should"),
        ],
        "Billing & invoices": [
            ("Download invoices as PDF", "Must"),
            ("Pay outstanding balance by card", "Must"),
            ("Automatic payment reminders", "Should"),
            ("Multi-currency invoices", "Could"),
        ],
        "Support center": [
            ("Create and track support tickets", "Must"),
            ("Searchable knowledge base", "Should"),
            ("Live chat with an agent", "Could"),
        ],
    }),
    "Mobile App": ("MOB", {
        "Authentication": [
            ("Login with biometrics", "Must"),
            ("Password reset via SMS", "Must"),
            ("Session timeout policy", "Should"),
        ],
        "Order tracking": [
            ("Real-time order status", "Must"),
            ("Push notifications on status change", "Should"),
            ("Delivery map view", "Could"),
        ],
        "Offline mode": [
            ("Browse catalog offline", "Should"),
            ("Sync pending orders when back online", "Must"),
        ],
    }),
    "Data Platform": ("DATA", {
        "Sales data pipeline": [
            ("Daily ingestion from ERP", "Must"),
            ("Data quality checks with alerts", "Must"),
            ("Historical backfill of 3 years", "Should"),
        ],
        "Executive reporting": [
            ("Monthly revenue dashboard", "Must"),
            ("Regional performance drill-down", "Should"),
            ("Export reports to Excel", "Could"),
        ],
        "Access governance": [
            ("Role-based access to datasets", "Must"),
            ("Audit log of data access", "Should"),
            ("PII masking in non-prod environments", "Must"),
        ],
    }),
}

STORY_PARTS = ["UI", "API endpoint", "validation rules", "data model", "error handling",
               "edge cases", "analytics events", "permissions"]
TASK_PARTS = ["Set up CI job for", "Write technical design for", "Update documentation for",
              "Configure environment for"]
SPIKE_PARTS = ["Investigate options for", "Proof of concept for"]
BUG_PARTS = ["fails on Safari", "shows wrong totals", "times out with large files",
             "missing translation", "incorrect date format", "crashes on Android 13",
             "duplicate records created", "button disabled after error"]


def sprint_start(n: int) -> date:
    return SPRINT_1_START + timedelta(days=SPRINT_DAYS * (n - 1))


def sprint_end(n: int) -> date:
    return sprint_start(n) + timedelta(days=SPRINT_DAYS - 1)


def build_requirements() -> list[dict]:
    reqs, n = [], 1
    for project, (_, epics) in CATALOG.items():
        for epic, items in epics.items():
            for title, moscow in items:
                reqs.append({"req_id": f"REQ-{n:03d}", "project": project, "epic": epic,
                             "title": title, "moscow": moscow})
                n += 1
    return reqs


class Generator:
    def __init__(self, seed: int = SEED):
        self.rnd = random.Random(seed)
        self.reqs = build_requirements()
        # A few requirements intentionally have no work items yet (traceability gaps)
        gaps = {"Multi-currency invoices", "Delivery map view", "Export reports to Excel"}
        self.active_reqs = [r for r in self.reqs if r["title"] not in gaps]
        self.counters = {prefix: 100 for prefix, _ in CATALOG.values()}
        self.issues: list[dict] = []

    # ---------- helpers ----------
    def _key(self, project: str) -> str:
        prefix = CATALOG[project][0]
        self.counters[prefix] += 1
        return f"{prefix}-{self.counters[prefix]}"

    def _pick_req(self, phase: str) -> dict:
        """Early sprints deliver 'Must' requirements; the backlog holds 'Should'/'Could' work."""
        if phase == "early":
            pool = [r for r in self.active_reqs if r["moscow"] == "Must"]
        elif phase == "backlog":
            pool = [r for r in self.active_reqs if r["moscow"] != "Must"]
        else:
            pool = self.active_reqs
        return self.rnd.choice(pool)

    def _new_item(self, issue_type: str | None = None, phase: str = "any") -> dict:
        r = self.rnd
        req = self._pick_req(phase)
        issue_type = issue_type or r.choices(["Story", "Bug", "Task", "Spike"], [68, 18, 10, 4])[0]
        if issue_type == "Story":
            summary = f"{req['title']} - {r.choice(STORY_PARTS)}"
            points = r.choices([1, 2, 3, 5, 8], [8, 20, 32, 28, 12])[0]
            priority = r.choices(["Highest", "High", "Medium", "Low"], [8, 32, 45, 15])[0]
        elif issue_type == "Bug":
            summary = f"{req['title']}: {r.choice(BUG_PARTS)}"
            points = r.choice([1, 1, 2, 3])
            priority = r.choices(["Highest", "High", "Medium", "Low"], [15, 40, 35, 10])[0]
        elif issue_type == "Task":
            summary = f"{r.choice(TASK_PARTS)} {req['title'].lower()}"
            points = r.choice([1, 2, 3])
            priority = r.choices(["High", "Medium", "Low"], [25, 55, 20])[0]
        else:
            summary = f"{r.choice(SPIKE_PARTS)} {req['title'].lower()}"
            points = r.choice([2, 3, 5])
            priority = "Medium"
        return {
            "issue_key": self._key(req["project"]), "project": req["project"], "epic": req["epic"],
            "requirement_id": req["req_id"], "summary": summary, "issue_type": issue_type,
            "priority": priority, "status": "Backlog", "story_points": points, "sprint": None,
            "assignee": None, "has_acceptance_criteria": False, "uat_first_pass": None,
            "created_date": None, "start_date": None, "done_date": None,
        }

    def _cycle_days(self, item: dict) -> int:
        base = {1: (1, 2), 2: (1, 3), 3: (2, 5), 5: (4, 7), 8: (6, 10)}[item["story_points"]]
        days = self.rnd.randint(*base)
        if not item["has_acceptance_criteria"]:
            days += self.rnd.randint(2, 4)   # unclear requirements -> rework
        return days

    def _uat(self, item: dict) -> bool | None:
        if item["issue_type"] != "Story":
            return None
        p = 0.9 if item["has_acceptance_criteria"] else 0.5
        if item["project"] == "Mobile App":
            p -= 0.12
        return self.rnd.random() < p

    # ---------- sprints ----------
    def sprint_items(self, n: int) -> None:
        r = self.rnd
        target = r.randint(40, 48)
        completion = 0.62 if n == 6 else r.uniform(0.84, 0.96)   # sprint 6: mid-sprint scope change
        dor_rate = 0.70 if n <= 4 else 0.93                       # BA introduced DoR checklist in sprint 5
        committed = 0
        while committed < target:
            item = self._new_item(phase="early" if n <= 5 else "any")
            committed += item["story_points"]
            item["sprint"] = n
            item["assignee"] = r.choice(TEAM)
            item["has_acceptance_criteria"] = (
                r.random() < dor_rate if item["issue_type"] in ("Story", "Bug") else True)
            item["created_date"] = sprint_start(n) - timedelta(days=r.randint(5, 45))
            item["start_date"] = sprint_start(n) + timedelta(days=r.randint(0, 6))

            if n == ACTIVE_SPRINT:
                self._active_status(item)
            elif r.random() < completion:
                done = item["start_date"] + timedelta(days=self._cycle_days(item))
                item["done_date"] = min(done, sprint_end(n))
                item["status"] = "Done"
                item["uat_first_pass"] = self._uat(item)
            else:   # carried over: finished in a later sprint, or still open
                if n < PAST_SPRINTS:
                    nxt = n + 1
                    item["done_date"] = sprint_start(nxt) + timedelta(days=r.randint(2, 9))
                    item["status"] = "Done"
                    item["uat_first_pass"] = self._uat(item)
                else:
                    item["status"] = r.choice(["In Progress", "In Review", "UAT"])
            self.issues.append(item)

    def _active_status(self, item: dict) -> None:
        r = self.rnd
        status = r.choices(["Done", "UAT", "In Review", "In Progress", "Ready"], [25, 15, 20, 28, 12])[0]
        item["status"] = status
        today = sprint_start(ACTIVE_SPRINT) + timedelta(days=8)
        if status == "Ready":
            item["start_date"] = None
        elif status == "Done":
            item["start_date"] = sprint_start(ACTIVE_SPRINT) + timedelta(days=r.randint(0, 3))
            item["done_date"] = min(item["start_date"] + timedelta(days=self._cycle_days(item)), today)
            item["uat_first_pass"] = self._uat(item)

    def backlog_items(self, count: int = 48) -> None:
        r = self.rnd
        for _ in range(count):
            item = self._new_item(r.choices(["Story", "Bug", "Task", "Spike"], [70, 15, 10, 5])[0], phase="backlog")
            item["created_date"] = sprint_start(ACTIVE_SPRINT) - timedelta(days=r.randint(0, 70))
            item["has_acceptance_criteria"] = r.random() < 0.55
            if r.random() < 0.3:
                item["story_points"] = None      # not estimated yet
            ready = item["has_acceptance_criteria"] and item["story_points"] is not None
            item["status"] = "Ready" if ready and r.random() < 0.6 else "Backlog"
            self.issues.append(item)

    def run(self) -> tuple[list[dict], list[dict]]:
        for n in range(1, ACTIVE_SPRINT + 1):
            self.sprint_items(n)
        self.backlog_items()
        return self.reqs, self.issues


# ---------- SQL output ----------
def _lit(v, cast: str) -> str:
    if v is None:
        return f"null::{cast}"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, date):
        return f"'{v.isoformat()}'::date"
    return "'" + str(v).replace("'", "''") + "'"


REQ_COLS = [("req_id", "text"), ("project", "text"), ("epic", "text"), ("title", "text"), ("moscow", "text")]
ISSUE_COLS = [("issue_key", "text"), ("project", "text"), ("epic", "text"), ("requirement_id", "text"),
              ("summary", "text"), ("issue_type", "text"), ("priority", "text"), ("status", "text"),
              ("story_points", "int"), ("sprint", "int"), ("assignee", "text"),
              ("has_acceptance_criteria", "boolean"), ("uat_first_pass", "boolean"),
              ("created_date", "date"), ("start_date", "date"), ("done_date", "date")]


def _insert(table: str, cols: list[tuple[str, str]], rows: list[dict], email: str) -> str:
    names = ", ".join(c for c, _ in cols)
    values = ",\n    ".join("(" + ", ".join(_lit(row[c], t) for c, t in cols) + ")" for row in rows)
    return (f"insert into public.{table} (user_id, {names})\n"
            f"select u.id, v.*\nfrom (select id from auth.users where email = '{email}') u,\n"
            f"(values\n    {values}\n) as v({names});\n")


def to_sql(reqs: list[dict], issues: list[dict], email: str) -> str:
    return (
        "-- Demo data for the Delivery Insights Dashboard (generated by scripts/seed.py)\n"
        "-- Run AFTER schema.sql: Supabase > SQL Editor > New query > paste > Run\n\n"
        f"delete from public.issues where user_id = (select id from auth.users where email = '{email}');\n"
        f"delete from public.requirements where user_id = (select id from auth.users where email = '{email}');\n\n"
        + _insert("requirements", REQ_COLS, reqs, email) + "\n"
        + _insert("issues", ISSUE_COLS, issues, email)
    )


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--email", default="demo@ejemplo.com")
    p.add_argument("--out", default=str(Path(__file__).resolve().parents[1] / "sql" / "seed.sql"))
    args = p.parse_args()
    reqs, issues = Generator().run()
    Path(args.out).write_text(to_sql(reqs, issues, args.email), encoding="utf-8")
    print(f"Wrote {len(reqs)} requirements and {len(issues)} issues to {args.out}")


if __name__ == "__main__":
    main()
