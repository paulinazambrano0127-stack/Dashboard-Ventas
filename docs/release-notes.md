# Release Notes

## v2.0 — Delivery Insights Dashboard
- **New focus:** Agile delivery analytics (replaces the v1 sales demo).
- **New:** KPIs for points delivered, cycle time, Definition of Ready compliance, UAT first-pass rate and open bugs.
- **New:** Velocity chart (committed vs completed) with carry-over handling.
- **New:** Backlog readiness list with downloadable refinement CSV.
- **New:** Requirements traceability matrix with coverage status and CSV export.
- **New:** Automated plain-language insights panel.
- **New:** BA documentation set: requirements & user stories, data dictionary, RTM, UAT cases, process flows.
- **Changed:** Database schema (`requirements`, `issues`) with Row Level Security; demo data loaded via `sql/seed.sql`.
- **Quality:** 27 automated tests (unit + mocked data layer) and 4 RLS integration tests, run on every push via GitHub Actions.

## v1.0 — Sales dashboard (retired)
- Login with Supabase Auth, sales KPIs and charts, CSV export, RLS per user.
