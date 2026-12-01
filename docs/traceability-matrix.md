# Requirements Traceability Matrix (project RTM)

Traces each business requirement of **this dashboard** to its user stories, acceptance criteria,
implementation and verification. (The dashboard itself produces an RTM for the *demo projects* in
the "Traceability matrix" tab.)

| Business req. | User story | Acceptance criteria | Implementation | Automated test | UAT case | Status |
|---|---|---|---|---|---|---|
| BR-01 | US-01 KPIs | AC-01.1, AC-01.2, AC-01.3 | `metrics.kpis` | `test_ac_01_*` | UAT-01 | Delivered |
| BR-01 | US-02 Filters | AC-02.1, AC-02.2, AC-02.3 | `metrics.apply_filters`, `status_breakdown` | `test_ac_02_*` | UAT-02 | Delivered |
| BR-02 | US-03 Predictability | AC-03.1, AC-03.2, AC-03.3 | `metrics.velocity`, `cycle_time_by` | `test_ac_03_*` | UAT-03 | Delivered |
| BR-03 | US-04 Backlog readiness | AC-04.1, AC-04.2, AC-04.3 | `metrics.dor_compliance`, `backlog_health` | `test_ac_04_*` | UAT-04 | Delivered |
| BR-04 | US-05 Quality vs UAT | AC-05.1, AC-05.2 | `metrics.uat_first_pass_rate`, `uat_by_readiness`, `uat_by_project` | `test_ac_05_*` | UAT-05 | Delivered |
| BR-05 | US-06 RTM | AC-06.1, AC-06.2, AC-06.3 | `metrics.traceability_matrix` | `test_ac_06_*` | UAT-06 | Delivered |
| BR-01, BR-04 | US-07 Insights | AC-07.1, AC-07.2, AC-07.3 | `metrics.insights` | `test_ac_07_*` | UAT-07 | Delivered |
| BR-06 | US-08 Data isolation | AC-08.1, AC-08.2 | `sql/schema.sql` (RLS policies) | `test_ac_08_*` (integration) | UAT-08 | Delivered |
| BR-06 | US-09 Sign in | AC-09.1, AC-09.2 | `app.login_page`, `db.sign_in` | `test_ac_09_1_*` | UAT-08 | Delivered |

**Coverage:** 6/6 business requirements · 9/9 user stories · 24/24 acceptance criteria traced to a test or UAT case.
