# Agile Delivery Plan — MetricGuard AI

> **Portfolio simulation:** Jira-style epics, user stories and a proposed Scrum roadmap for the project. This is not evidence of a live Jira board, historical sprint execution or a real Scrum team.

## Product goal
Build a synthetic-data analytics trust platform that generates commerce data, validates ingestion, models governed KPIs, detects anomalies, manages evidence-backed incidents and answers business questions using trusted data.

## Personas
- **Analytics engineer:** maintain reliable ingestion, transformations and metric definitions.
- **Business analyst:** understand whether KPIs are safe to use and what changed.
- **Data reliability operator:** investigate failures, affected metrics and incident status.
- **Business stakeholder:** ask questions and receive evidence-backed answers with freshness and trust context.

## Jira-style epics and prioritized backlog

| Epic | Story | Priority |
|---|---|---|
| MGA-EPIC-1 Foundation | MGA-101 — As an engineer, I want deterministic synthetic source data so that pipeline behavior is repeatable. | High |
| MGA-EPIC-2 Ingestion | MGA-201 — As an engineer, I want idempotent batch ingestion so that reruns do not duplicate source records. | High |
| MGA-EPIC-3 KPI governance | MGA-301 — As an analyst, I want a governed KPI catalogue so that business metrics have consistent definitions. | High |
| MGA-EPIC-3 KPI governance | MGA-302 — As an analyst, I want tested dbt models so that KPI outputs are structurally reliable. | High |
| MGA-EPIC-4 Quality and trust | MGA-401 — As an operator, I want freshness and quality checks so that unreliable data is identified. | High |
| MGA-EPIC-4 Quality and trust | MGA-402 — As a stakeholder, I want explainable trust states so that I know whether to rely on a KPI. | High |
| MGA-EPIC-5 Incidents | MGA-501 — As an operator, I want incidents linked to evidence and affected KPIs so that impact can be investigated. | High |
| MGA-EPIC-5 Incidents | MGA-502 — As an operator, I want duplicate open failures deduplicated so that incident queues remain actionable. | Medium |
| MGA-EPIC-6 BI | MGA-601 — As a business user, I want an executive dashboard so that I can monitor governed KPIs. | High |
| MGA-EPIC-6 BI | MGA-602 — As an analyst, I want a data-quality and impact view so that I can investigate trust changes. | Medium |
| MGA-EPIC-7 Copilot | MGA-701 — As a business user, I want evidence-grounded KPI answers so that I can understand changes without writing SQL. | Medium |
| MGA-EPIC-7 Copilot | MGA-702 — As a reviewer, I want the copilot to disclose stale or untrusted data so that answers are appropriately qualified. | High |
| MGA-EPIC-8 Automation and release | MGA-801 — As an operator, I want scheduled orchestration and run summaries so that pipeline health is observable. | High |
| MGA-EPIC-8 Automation and release | MGA-802 — As a reviewer, I want fault-scenario evaluation and release evidence so that reliability claims are measurable. | Medium |

## Example user stories and acceptance criteria

### MGA-401 — Detect data quality and freshness failures
**Story:** As a data reliability operator, I want automated freshness, schema and reconciliation checks so that unreliable inputs are identified before trusted KPIs are refreshed.

**Acceptance criteria**
1. Required checks run against the intended batch and relevant models.
2. Each failed check records its name, result, timestamp and diagnostic evidence.
3. Missing or stale inputs cannot be reported as healthy.
4. A failed run preserves the last successful data state where the architecture supports it.
5. Tests cover representative clean and fault-injected scenarios.

### MGA-402 — Explain KPI trust status
**Story:** As a business analyst, I want each KPI to display a rule-derived trust state and supporting reasons so that I can judge whether it is safe to use.

**Acceptance criteria**
1. Trust states are limited to the documented Healthy, At Risk and Untrusted categories.
2. The state is derived from explicit quality/freshness rules, not arbitrary manual scoring.
3. The user can inspect the checks contributing to the state.
4. Stale or untrusted KPIs are visibly qualified in downstream views and copilot responses.
5. State transitions are test-covered and traceable to evidence.

### MGA-701 — Evidence-backed KPI answer
**Story:** As a business stakeholder, I want to ask a question about a governed KPI and receive an answer with its definition, refresh time and trust state so that I can make an informed follow-up decision.

**Acceptance criteria**
1. Answers use only approved read-only data tools.
2. The response identifies the KPI definition and relevant time period.
3. Refresh timestamp and trust state are included.
4. Missing evidence or unsupported questions produce a clear abstention.
5. The copilot cannot execute unrestricted natural-language SQL or mutate business data.

## Proposed eight-sprint sequence aligned to the project phases

| Sprint | Goal | Candidate scope |
|---|---|---|
| 1 — Foundation | Contracts, deterministic generator and fault fixtures | MGA-101 |
| 2 — Ingestion | PostgreSQL raw/operations layers and idempotency | MGA-201 |
| 3 — KPI governance | dbt models, catalogue and baseline tests | MGA-301, MGA-302 |
| 4 — Quality and trust | Checks, anomaly detection and explainable states | MGA-401, MGA-402 |
| 5 — Incident impact | Evidence, severity, deduplication and lifecycle | MGA-501, MGA-502 |
| 6 — BI delivery | Executive and quality/impact dashboards | MGA-601, MGA-602 |
| 7 — Copilot | Read-only tools and evidence-grounded responses | MGA-701, MGA-702 |
| 8 — Automation and release | Dagster, CI, fault evaluation and portfolio evidence | MGA-801, MGA-802 |

## Scrum working agreement
Refine stories before sprint selection; agree a sprint goal and testable acceptance criteria; surface blockers in short progress checks; demonstrate completed increments at review; and record process improvements in a retrospective. For a solo portfolio build, these are recommended practices, not proof of ceremonies that occurred.

**Definition of Done:** story acceptance criteria pass; relevant tests and quality checks pass; data/KPI definitions and operational behavior are documented; limitations and known gaps are visible; and reproducible evidence is attached.

## Delivery status and honesty
The implementation roadmap and project plan remain authoritative for actual phase progress. This Agile document is a planning/communication layer; it does not mark unfinished phases as complete. Power BI Desktop validation, persistent production-clock scheduling and other open acceptance gates must remain explicitly pending until verified.