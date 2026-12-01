# UAT Test Cases

Environment: public demo URL · Account: `demo@ejemplo.com` / `Demo12345!`

| ID | Story | Steps | Expected result | Result |
|---|---|---|---|---|
| UAT-01 | US-01 | Sign in and look at the KPI row | Six KPIs are shown with values; no errors | Pass |
| UAT-02 | US-02 | Select *Mobile App* in **Project**; then clear it | KPIs, charts and tables change to Mobile App only; clearing restores totals | Pass |
| UAT-03 | US-03 | Open **Sprint delivery** | Grouped bars per sprint (committed vs completed); last sprint labeled *(active)* | Pass |
| UAT-04 | US-04 | Open **Backlog readiness**; download CSV | List sorted Highest → Low with a gap reason per item; CSV matches the table | Pass |
| UAT-05 | US-05 | Open **Quality & UAT** | Two charts: with vs without acceptance criteria, and by project | Pass |
| UAT-06 | US-06 | Open **Traceability matrix**; download CSV | Every requirement listed with coverage; 3 shown as *Gap - no work items* | Pass |
| UAT-07 | US-07 | Read **Key insights**; then filter to one project | Insights are plain English and update with the filter | Pass |
| UAT-08 | US-08/09 | Sign out; sign in with a wrong password | Error message shown; dashboard not displayed | Pass |
