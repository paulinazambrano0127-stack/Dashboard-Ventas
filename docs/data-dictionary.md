# Data Dictionary

Database: Supabase (PostgreSQL). Both tables have Row Level Security enabled: users can only
read and insert rows where `user_id = auth.uid()`.

## Table `issues` — work items exported from the tracker

| Column | Type | Required | Description | Example / allowed values |
|---|---|---|---|---|
| id | bigint | yes | Surrogate key (auto) | 42 |
| user_id | uuid | yes | Owner of the row (Supabase Auth user) | auto-filled |
| issue_key | text | yes | Tracker key, unique per user | `CP-104` |
| project | text | yes | Project / product | `Client Portal`, `Mobile App`, `Data Platform` |
| epic | text | yes | Epic the item belongs to | `Billing & invoices` |
| requirement_id | text | no | Business requirement it traces to (`requirements.req_id`) | `REQ-005` |
| summary | text | yes | Short description | `Download invoices as PDF - UI` |
| issue_type | text | yes | Work item type | `Story`, `Bug`, `Task`, `Spike` |
| priority | text | yes | Business priority | `Highest`, `High`, `Medium`, `Low` |
| status | text | yes | Workflow status | `Backlog` → `Ready` → `In Progress` → `In Review` → `UAT` → `Done` |
| story_points | integer | no | Estimate. Null = not estimated | 1, 2, 3, 5, 8 |
| sprint | integer | no | Sprint number. Null = not committed | 1–9 |
| assignee | text | no | Team member | `Ana R.` |
| has_acceptance_criteria | boolean | yes | Item has testable acceptance criteria | true / false |
| uat_first_pass | boolean | no | Story accepted in UAT on first attempt. Null = not tested in UAT | true / false / null |
| created_date | date | yes | Date the item was created | 2026-08-10 |
| start_date | date | no | Date work started (moved to *In Progress*) | 2026-08-12 |
| done_date | date | no | Date the item reached *Done* | 2026-08-18 |

## Table `requirements` — business requirements

| Column | Type | Required | Description | Example / allowed values |
|---|---|---|---|---|
| id | bigint | yes | Surrogate key (auto) | 7 |
| user_id | uuid | yes | Owner of the row | auto-filled |
| req_id | text | yes | Requirement identifier, unique per user | `REQ-012` |
| project | text | yes | Project | `Mobile App` |
| epic | text | yes | Epic | `Authentication` |
| title | text | yes | Requirement statement | `Login with biometrics` |
| moscow | text | yes | MoSCoW priority | `Must`, `Should`, `Could`, `Won't` |

## Derived metrics (calculated in `src/metrics.py`)

| Metric | Definition |
|---|---|
| Points delivered | Sum of `story_points` where `status = 'Done'` |
| Cycle time (days) | `done_date - start_date` |
| Committed points (sprint *n*) | Sum of `story_points` where `sprint = n` |
| Completed points (sprint *n*) | Committed items with `done_date` ≤ last day of sprint *n* |
| DoR compliance % | Committed stories/bugs with `has_acceptance_criteria` ÷ committed stories/bugs |
| UAT first-pass % | `uat_first_pass = true` ÷ items where `uat_first_pass` is not null |
| Requirement coverage | *Delivered* / *In progress* / *Not started* / *Gap - no work items* (see US-06) |

Sprint calendar: 2-week sprints starting 2026-08-03 (configured in `src/config.py`).
