# Process Flows

## 1. Work item lifecycle and quality gates

```mermaid
flowchart LR
    A[Backlog] -->|Refinement: add acceptance criteria + estimate| B{Definition of Ready met?}
    B -- No --> A
    B -- Yes --> C[Ready]
    C -->|Sprint planning| D[In Progress]
    D --> E[In Review]
    E --> F[UAT]
    F -->|Accepted on first try| G[Done]
    F -->|Rejected: rework| D
```

The dashboard measures each gate: **DoR compliance** (Backlog → Ready), **velocity and cycle time**
(In Progress → Done) and **UAT first-pass rate** (UAT → Done).

## 2. Data flow

```mermaid
flowchart LR
    J[Jira / Notion export] -->|CSV or SQL load| S[(Supabase PostgreSQL)]
    S -->|Row Level Security| P[Python data layer - src/db.py]
    P --> M[Metrics + insights - src/metrics.py]
    M --> U[Streamlit dashboard]
    U -->|CSV downloads| R[Refinement list / RTM for stakeholders]
```

## 3. How the BA uses it in a sprint

```mermaid
sequenceDiagram
    participant BA as Business Analyst
    participant D as Dashboard
    participant PO as Product Owner
    participant T as Dev team
    BA->>D: Check backlog readiness before planning
    D-->>BA: Items missing acceptance criteria / estimates
    BA->>PO: Refinement session on high-priority gaps
    PO->>T: Sprint planning with Ready items only
    T->>D: Work progresses (velocity, cycle time)
    BA->>D: Review UAT results and RTM at sprint review
    BA->>PO: Insights + RTM export for stakeholders
```
