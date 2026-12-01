# Delivery Insights Dashboard

**Agile delivery analytics for Business Analysts and product teams** — turns Jira-style tracker data
into insights on requirements quality, sprint predictability, UAT outcomes and requirements traceability.

**Live demo:** `https://YOUR-APP.streamlit.app` · demo account `demo@ejemplo.com` / `Demo12345!`

![Tests](https://github.com/paulinazambrano0127-stack/Dashboard-Ventas/actions/workflows/tests.yml/badge.svg)

## Why this project

Stakeholders in software projects keep asking the same questions:
*"Are we on track?", "Why did UAT fail again?" and "Is every requirement covered?"*
This dashboard answers them from the data instead of from opinions:

| Question | Where the dashboard answers it |
|---|---|
| How predictable are our sprints? | Velocity — committed vs completed points |
| Is the backlog ready for sprint planning? | Backlog readiness list (Definition of Ready gaps, sorted by priority) |
| Do clear acceptance criteria reduce rework? | UAT first-pass rate with vs without acceptance criteria |
| Is every business requirement covered? | Requirements Traceability Matrix (RTM) with coverage status |
| What should stakeholders pay attention to? | Automated plain-language **Key insights** |

**Example insight from the demo data:** stories with acceptance criteria passed UAT on the first try
89% of the time vs 50% without them — a data-driven case for enforcing the Definition of Ready.

## Business Analysis artifacts

The project was run like a real engagement. The [`docs/`](docs) folder contains:

| Artifact | File |
|---|---|
| Business requirements, user stories & acceptance criteria (Given/When/Then) | [requirements.md](docs/requirements.md) |
| Data dictionary | [data-dictionary.md](docs/data-dictionary.md) |
| Requirements traceability matrix (BR → US → AC → code → test) | [traceability-matrix.md](docs/traceability-matrix.md) |
| UAT test cases | [uat-test-cases.md](docs/uat-test-cases.md) |
| Process flows (Mermaid diagrams) | [process-flow.md](docs/process-flow.md) |
| Release notes | [release-notes.md](docs/release-notes.md) |

Every acceptance criterion maps to an automated test (e.g. `test_ac_04_2_...` verifies AC-04.2).

## Tech stack

| Layer | Tool |
|---|---|
| Database | Supabase (PostgreSQL) |
| Authentication | Supabase Auth |
| Security | Row Level Security — each user only sees their own data |
| Data & metrics | Python 3.12, pandas |
| UI & charts | Streamlit, Plotly |
| Testing | pytest — 27 unit/mocked tests + 4 RLS integration tests |
| CI | GitHub Actions (tests on every push) |

## AI-assisted workflow

I used AI tools (Claude) as a force multiplier: to draft the first version of the user stories and
acceptance criteria, generate test cases from those criteria, produce the realistic demo dataset and
accelerate the code. Every artifact was reviewed, adjusted and validated by me (tests in CI and UAT run
on the live demo).

## Project structure

```
app.py                    # Streamlit UI (login, KPIs, insights, 4 analysis tabs)
src/metrics.py            # All calculations - pure functions, fully unit-tested
src/db.py                 # Supabase data access
src/config.py             # Sprint calendar
sql/schema.sql            # Tables + Row Level Security policies
sql/seed.sql              # Demo data (3 projects, 9 sprints, 27 requirements)
scripts/seed.py           # Generates sql/seed.sql
tests/                    # pytest suites
docs/                     # BA artifacts
```

---

## Setup

### 1. Supabase
1. Create a free project at [supabase.com](https://supabase.com).
2. **SQL Editor → New query**: paste `sql/schema.sql` → **Run**.
3. **Authentication → Users → Add user**: `demo@ejemplo.com` / `Demo12345!`, tick **Auto Confirm User**.
4. **SQL Editor → New query**: paste `sql/seed.sql` → **Run**.
5. Copy the **Project URL** and the **anon / publishable** key (never the `service_role` key).

### 2. Run locally
```bash
pip install -r requirements-dev.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # then fill in your values
streamlit run app.py
pytest -v
```

### 3. Deploy for free
[Streamlit Community Cloud](https://share.streamlit.io) → **Create app** → select this repo, branch `main`,
file `app.py` → paste your secrets under **Advanced settings** → **Deploy**.

> Free tiers sleep when idle: open the demo once before sharing it so it is awake.
