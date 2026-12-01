# Business Requirements & User Stories

**Product:** Delivery Insights Dashboard  **Version:** 2.0  **Status:** Approved for development

## 1. Context and problem statement

Delivery teams track their work in Jira, but stakeholders lack a single, trustworthy view of
*how well requirements turn into working software*. Today:

- Sprint reviews rely on screenshots and manual spreadsheets; numbers differ between meetings.
- Stories often enter a sprint without acceptance criteria, causing rework found late in UAT.
- Nobody can quickly answer "which business requirements are delivered, in progress or forgotten?"

**Goal:** give Business Analysts, Product Owners and delivery leads one dashboard that turns tracker
data into delivery, quality and traceability insights, so decisions are data-driven.

## 2. Stakeholders

| Stakeholder | Interest |
|---|---|
| Product Owner | Backlog readiness, requirement coverage, release scope |
| Business Analyst | Definition of Ready compliance, refinement priorities, traceability |
| Delivery / Scrum lead | Velocity, predictability, cycle time |
| QA / UAT coordinator | UAT first-pass rate, open defects |
| Client sponsor | High-level progress against business requirements |

## 3. Business requirements

| ID | Requirement | MoSCoW |
|---|---|---|
| BR-01 | Stakeholders can see headline delivery KPIs in one place | Must |
| BR-02 | The team can measure sprint predictability (committed vs completed) | Must |
| BR-03 | The BA can identify backlog items not ready for sprint planning | Must |
| BR-04 | The team can quantify the impact of requirement quality on UAT outcomes | Should |
| BR-05 | Every business requirement can be traced to work items and delivery status | Must |
| BR-06 | Each user only accesses their own organization's data | Must |

## 4. User stories and acceptance criteria

### US-01 — Headline KPIs (BR-01)
**As a** stakeholder **I want** to see key delivery indicators at a glance **so that** I understand project health in seconds.

- **AC-01.1** Given work items exist, when the dashboard loads, then *Points delivered* sums story points of items in status *Done* only.
- **AC-01.2** Given there is no data, when the dashboard loads, then KPIs show "—" instead of errors.
- **AC-01.3** Given open bugs exist, then *Open bugs* counts bugs whose status is not *Done*.

### US-02 — Filter the portfolio (BR-01)
**As a** delivery lead **I want** to filter by project and issue type **so that** I can focus on one team or work type.

- **AC-02.1** Given I select one or more projects, then all KPIs, charts and tables include only those projects.
- **AC-02.2** Given no filter is selected, then all data is included.
- **AC-02.3** The status chart always shows every workflow status in order (Backlog → Done), including statuses with zero items.

### US-03 — Sprint predictability (BR-02)
**As a** Scrum lead **I want** to compare committed vs completed points per sprint **so that** I can improve planning.

- **AC-03.1** *Committed* = story points of items assigned to the sprint.
- **AC-03.2** *Completed* counts only items finished by the last day of that sprint; carry-over finished later does not count.
- **AC-03.3** Cycle time = days from *start date* to *done date*, averaged per issue type.

### US-04 — Backlog readiness (BR-03)
**As a** Business Analyst **I want** a list of backlog items that do not meet the Definition of Ready **so that** I know what to refine before sprint planning.

- **AC-04.1** *DoR compliance* = % of stories and bugs committed to a sprint that had acceptance criteria.
- **AC-04.2** The refinement list shows uncommitted items missing acceptance criteria and/or an estimate, with the gap reason, sorted by priority (Highest first).
- **AC-04.3** Items that already meet the Definition of Ready are not listed.

### US-05 — Requirement quality vs UAT (BR-04)
**As a** UAT coordinator **I want** to see UAT first-pass rates **so that** I can show the value of clear acceptance criteria.

- **AC-05.1** First-pass rate = stories accepted in UAT on the first attempt ÷ stories that went through UAT (untested items are excluded).
- **AC-05.2** The rate is shown separately for stories with and without acceptance criteria, and per project.

### US-06 — Requirements traceability matrix (BR-05)
**As a** Product Owner **I want** each requirement traced to its work items **so that** nothing in scope is forgotten.

- **AC-06.1** A requirement with no work items is flagged *Gap - no work items*.
- **AC-06.2** A requirement is *Delivered* only when all its items are *Done* and it has no open bugs.
- **AC-06.3** Otherwise it is *Not started* (no items done) or *In progress*. The RTM can be downloaded as CSV.

### US-07 — Automated insights (BR-01, BR-04)
**As a** stakeholder **I want** plain-language findings **so that** I do not have to interpret every chart myself.

- **AC-07.1** If a closed sprint completed 10+ percentage points below the average, an insight names that sprint.
- **AC-07.2** If stories with acceptance criteria pass UAT 10+ points more often than those without, an insight states it.
- **AC-07.3** With no data, the panel shows "No data for the selected filters."

### US-08 — Data isolation (BR-06)
**As a** client **I want** my data to be private **so that** other organizations cannot see it.

- **AC-08.1** A signed-in user only reads rows where `user_id` equals their own id (Row Level Security).
- **AC-08.2** A user cannot insert rows on behalf of another user.

### US-09 — Sign in (BR-06)
- **AC-09.1** Given valid credentials, the user reaches the dashboard.
- **AC-09.2** Given invalid credentials, a clear error message is shown and the dashboard is not displayed.

## 5. Definition of Ready (used by this project)
A story is *Ready* when it has: a clear user story statement, testable acceptance criteria,
a story-point estimate, no unresolved dependencies, and a linked business requirement.

## 6. Definition of Done
Code reviewed and merged · automated tests passing in CI · acceptance criteria verified ·
documentation (README, data dictionary, release notes) updated.

## 7. Out of scope (v2.0)
Live Jira API sync (data is loaded via SQL/CSV), editing work items from the dashboard,
forecasting / Monte Carlo predictions.
