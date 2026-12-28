# MetricGuard AI — Complete Project Summary

## 1. Product purpose

MetricGuard AI is a portfolio-grade, synthetic-commerce data reliability platform. It demonstrates how a modern analytics platform can generate business data, ingest it safely, transform it into governed metrics, detect data-quality failures, calculate an explainable trust score, open evidence-backed incidents, expose analytics through an API and dashboard, and answer questions from a controlled evidence pack.

It is an engineering demonstration using synthetic records. It is not connected to real customer systems and must not be loaded with real personal, payment or customer information.

## 2. End-to-end architecture

```text
Deterministic synthetic data generator
        |
        v
Batch manifest + domain validation + content hash
        |
        v
PostgreSQL raw / ops schemas
        |
        v
dbt staging views -> fact models -> Gold KPI marts
        |
        v
Quality checks -> trust score/state -> persisted evaluation
        |
        v
Evidence-backed incidents + affected assets
        |
        +--------------------+
        |                    |
        v                    v
FastAPI read-only API   Dagster orchestration
        |
        +--------------------+
        |                    |
        v                    v
Streamlit command centre  Optional Power BI report
        |
        v
Evidence-grounded AI copilot
(optional OpenAI provider; deterministic fallback without key)
```

## 3. Data domains and storage

The generator produces synthetic products, customers, orders, payments, refunds and web/app events. PostgreSQL separates raw source records and ingestion operations from quality evaluations and incidents. The ingestion path validates batch structure, uses a transaction, tracks a batch manifest and supports idempotent re-ingestion for the same batch identity/content.

dbt turns JSONB source records into typed staging models, order/payment/refund facts and Gold marts for daily KPIs, category sales and city sales. The KPI dictionary defines business semantics including revenue, cancellation, refunds, payment outcomes, conversion and batch/date boundaries.

## 4. Quality, trust and incident handling

The quality evaluator checks missing payment data, invalid amounts, payment/order reconciliation, excessive refunds, unknown product/customer references, invalid timestamps, schema drift, unexpected categories, late batches, KPI-definition changes, simulated join-cardinality faults, row-count-drop scenarios and net-revenue reconciliation.

Each evaluation persists its checks and derives a transparent trust score from failed-check severity:
- Healthy: no failed checks.
- At Risk: one or more warning-level failures and no critical failure.
- Untrusted: at least one critical failure.

Failed checks create or update batch-scoped incidents with evidence, severity and affected assets. Repeated open failures are deduplicated. The API supports acknowledgement and resolution.

## 5. Application surfaces

### FastAPI
Read-only endpoints expose health, batch metadata, KPI marts, category/city sales, quality evaluation/results, incident lifecycle and copilot answers. User questions are not converted into arbitrary SQL.

### Streamlit
The command centre includes batch selection, executive KPI overview, business-performance breakdowns, quality/trust results, incident operations, Pipeline Operations and an AI copilot interface. Pipeline Operations reads the protected pipeline-run history endpoint and displays run counts, status, timestamps and failure context. Its dashboard regression test is covered by the full integration workflow. Browser-level visual acceptance remains a separate task from the passing automated smoke test.

### Power BI
An editable source-controlled PBIP project is now authored under `powerbi/`. It contains a nine-table semantic model, nine PostgreSQL M partitions, 14+ DAX measures, eight single-direction relationships, and four report pages (Executive Overview, Sales Performance, Data Trust and Incident Operations) with 15 data-bound visual definitions. A repository validator checks the project structure and visual field projections in CI. This is an authored PBIP scaffold, not a Power BI Desktop-validated PBIX: opening in Desktop, configuring local PostgreSQL credentials, refreshing all tables, rendering the pages and reconciling KPIs remain external acceptance checks.

### AI copilot
The copilot constructs a bounded evidence pack containing the selected batch, KPI values and quality checks. Without an API key, it returns a deterministic evidence summary. With a user-supplied OpenAI key, it can use the configured Responses API model. Live provider behaviour has not yet been verified with credentials.

## 6. Orchestration and automation

Dagster defines the daily pipeline:
1. Generate a batch for the India business date.
2. Ingest the batch transactionally.
3. Run dbt build.
4. Evaluate data quality and trust.
5. Optionally send a webhook summary.

The schedule is defined for 08:07 Asia/Kolkata and defaults to RUNNING. Compose Runtime Smoke #7, #8 and subsequent runtime runs verify that the Dagster daemon automatically triggers a successful scheduled pipeline run and persists it to PostgreSQL using a CI-only one-minute cron override. This proves the daemon-trigger mechanism, not an actual 08:07 production-clock tick in a persistent deployment. Retry policies and date-scoped backfill are implemented.

GitHub Actions runs unit tests and an integration workflow using PostgreSQL and Docker. It checks schema setup, generation, ingestion/idempotency, dbt, quality/fault scenarios, API/copilot and incident lifecycle. The fault-scenario script now writes a JSON evaluation artifact for CI to archive.

## 7. Eight-phase delivery status

| Phase | Scope | Current evidence / boundary |
|---|---|---|
| 1. Foundation | Repository, contracts, generator and scenarios | Implemented; unit/CI covered |
| 2. Data generation and storage | PostgreSQL, manifests, transactional ingestion and idempotency | Implemented; CI integration verified |
| 3. Transformation and KPI governance | dbt staging/facts/Gold marts and KPI dictionary | Implemented; dbt build/tests pass in CI |
| 4. Quality and trust engine | Quality rules, trust score and states | Implemented; seeded fault scenarios run in CI |
| 5. Incident and impact engine | Evidence, affected assets and lifecycle | Implemented; API lifecycle checks pass in CI |
| 6. BI dashboards | Streamlit and Power BI model | Streamlit implementation, AppTest and Compose runtime startup verified; local browser review and PBIX authoring/refresh remain pending |
| 7. AI analytics copilot | Evidence-grounded API/copilot | Fixed evidence-pack and deterministic fallback verified; live OpenAI provider test remains optional and pending |
| 8. Automation, evaluation and portfolio release | Dagster, CI, measured evaluation, deployment and demo assets | CI integration and accelerated daemon schedule acceptance verified; production-clock observation, environment-specific release gates and portfolio evidence remain |

## 8. Verification evidence

Latest verified repository state (2026-12-28):

- [Main MetricGuard CI](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52348655882) passed after PR #5 was merged to main at commit `0cb633d48d6d3709bf7f2520a93735110028d1d7`. The full `test-and-integration` job completed successfully.
- [Compose Runtime Smoke](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52348656429) passed on the same merge commit. Compose startup, API/dashboard readiness, accelerated Dagster daemon-triggered execution, browser acceptance, protected API rejection and cleanup completed successfully.
- PR #5 added responsive mobile dashboard polish. The 390×844 Playwright viewport verified KPI layout, no page-level horizontal overflow, and navigation across all five tabs. The archived screenshot was visually inspected and showed all five tabs readable across two rows.
- Earlier recorded full test suite: CI #324 reported 95 passed, 2 warnings. Do not treat that historical count as the latest run's count; check the linked current workflow output before quoting a current test total.
- The clean evaluation baseline scored Healthy / 100 with zero failed checks; all 14 deterministic seeded fault scenarios were detected. This is a deterministic test-catalogue result, not production precision, recall, false-positive rate or detection latency.
- Dependency audit: no known vulnerabilities were reported for auditable PyPI dependencies. Pillow is pinned to an upstream Git revision and its direct ImageMath integer-overflow regression tests pass, but `pip-audit` skips that Git-sourced build because it is not indexed on PyPI. This is an explicit audit limitation, not complete Pillow advisory coverage.

The automated repository/runtime checks are green. Remaining acceptance gates are Power BI Desktop open/credential setup/refresh/render/KPI reconciliation and PBIX save; observation of the actual 08:07 Asia/Kolkata tick in a persistent runtime; human physical-device and accessibility review; genuine portfolio demo capture/review/publication; optional live OpenAI provider validation; and hosted deployment only if explicitly selected and authorized. No PBIX, production-clock tick, live OpenAI response, public deployment or genuine application capture is claimed. Phase 8 and production release remain in progress.
## 9. Current security boundary and application limitations

The API now has two shared Bearer credentials:
- `METRICGUARD_API_TOKEN` protects read-only data, KPI, quality-read and copilot endpoints.
- `METRICGUARD_ADMIN_TOKEN` protects quality evaluation and incident acknowledgement/resolution endpoints.
- `GET /health` provides database readiness and `GET /health/live` provides process liveness; both remain public for health monitoring.
- The Streamlit app uses the read token for reads/copilot and the admin token for state-changing actions.

The CI suite includes regression coverage for the read/admin boundary and a route-audit test requiring every application route other than the public health endpoints to declare the expected authorization dependency. This is a basic shared-secret boundary, not enterprise RBAC or individual user identity. HTTPS, ingress rate limiting, secret-manager integration, audit trails, network isolation and production monitoring are still required before public deployment.

The repository also includes a recruiter-oriented case study at `docs/CASE_STUDY.md`, covering the business problem, architecture, implementation choices, verified evidence and current limitations.

## 10. Remaining acceptance gates

1. Run the Compose stack on the target Windows machine and complete the browser-level visual/interaction review; GitHub-hosted Compose smoke is already passing.
2. Keep a persistent Dagster runtime running through an actual 08:07 Asia/Kolkata tick and record its run history. The daemon auto-trigger mechanism is CI-verified with an accelerated one-minute schedule, not the production-clock tick.
3. Open the authored `powerbi/MetricGuard_AI.pbip` in Power BI Desktop, configure local PostgreSQL credentials, refresh all nine tables, render all four pages, reconcile KPIs against the API/source validator, and save a PBIX only after successful validation. The repository contains PBIP source definitions, not a validated PBIX.
4. Optionally configure an OpenAI key outside Git and verify a live provider response against the bounded evidence pack; deterministic fallback is already verified.
5. If public hosting is desired, choose a provider and configure HTTPS, managed secrets, private database/orchestration networking, backups, monitoring and deployed smoke tests. No provider has been selected or deployed.
6. Capture genuine dashboard screenshots and a short demo using synthetic data; review all images for secrets and local-only configuration before publishing.

## 10. Run locally

See [DEPLOYMENT_RUNBOOK.md](DEPLOYMENT_RUNBOOK.md) for the complete local stack, generation/ingestion, dbt, fault scenario, Dagster, copilot and Power BI acceptance steps. Start with Docker Desktop and the environment template; keep the database and orchestration UI private.

## 11. Completion rule

A code path is not the same as an operational deployment. Mark a task complete only when its acceptance check has actually run and the evidence is recorded. Do not claim a live schedule, hosted deployment, PBIX, live OpenAI integration or production metric without the corresponding real-world verification.

## 2026-12-28 — Power BI reconciliation assets and latest CI verification

- Added `powerbi/validation_queries.sql` with six source-side reconciliation groups: KPI mart grain, executive KPI/net revenue, category/city totals, trust and quality counts, incident lifecycle, and duplicate-key checks. The Power BI README documents the validation asset.
- Latest code/documentation commit `ae5ef96802d4e7af08e568f38f6152efc2ba77bb` passed [Main CI #335](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52238563459) and [Compose Runtime Smoke #50](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52238563573).
- CI #335 passed dependency audit, wheel build, PostgreSQL initialization, unit/integration tests, dbt build/tests, fault scenarios and API checks. Runtime Smoke #50 passed full Compose startup, API/dashboard readiness, accelerated Dagster schedule execution, protected API rejection and cleanup.
- These SQL checks are committed source assets; execution against the user's local database and Power BI Desktop PBIX authoring/refresh/reconciliation are not claimed. Phase 8 remains open for the environment-dependent acceptance gates in this document.


## 2026-12-28 — Latest repository acceptance evidence

- The current main-branch documentation checkpoint `bf6105debac0dadc50e34ef5d6f4c6c9f5871fda` passed [MetricGuard CI #342](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52241125183) and [Compose Runtime Smoke #57](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52241125319).
- Both workflows completed successfully on the same commit. This is the latest verified repository CI and Compose runtime evidence.
- Environment-dependent gates remain open: local Windows/browser visual acceptance; an actual 08:07 Asia/Kolkata schedule tick in a persistent runtime; Power BI Desktop PBIX authoring, refresh and KPI reconciliation; optional live OpenAI provider validation; genuine application screenshots/demo capture; and hosted deployment only if explicitly selected and configured.
- The accelerated CI schedule does not prove the production-clock tick. Power BI source assets are not a finished PBIX. No public production deployment, live OpenAI response or genuine application screenshots are claimed.


## 2026-12-28 — Verified main-branch CI and runtime checkpoint

- Current main commit: `8b5c1bb6c984a7969cdf4f95433c870776ecb402`.
- [MetricGuard CI #344](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52241818893) passed all reported steps, including dependency audit, wheel build, PostgreSQL integration, unit tests, dbt build/tests, fault scenarios and API checks.
- [Compose Runtime Smoke #59](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52241818966) passed all reported steps, including complete Compose startup, API/dashboard readiness, accelerated Dagster scheduled-run verification, protected API authentication and cleanup.
- Both workflows passed on the current main commit. Cancelled runs #343/#58 were superseded by this successful pair.
- Open pull requests: none. Open issues: none. Dependabot PR #2 is merged.
- Remaining release gates: local Windows/browser visual review; actual 08:07 Asia/Kolkata schedule observation in a persistent runtime; Power BI Desktop PBIX authoring, refresh and reconciliation; optional live OpenAI provider validation; genuine portfolio demo capture; and hosted deployment only if explicitly selected and configured. These are not represented as completed.


## 2026-12-28 — Latest verified CI and runtime checkpoint

- Current verified main commit: `c0b06b7d0ad7e28eca46dbeae426316ea381ffa7`.
- [MetricGuard CI #368](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52279151681) passed all reported steps, including package/wheel verification, dependency audit, PostgreSQL integration, **100 passing tests**, dbt build/tests, fault scenarios, API checks and live Power BI source reconciliation.
- [Compose Runtime Smoke #83](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52279151754) passed on the same commit.
- Fault evaluation: 14/14 deterministic seeded scenarios detected; clean baseline Healthy / 100 / zero failed checks; duplicate-order rejection verified. This is seeded catalogue coverage, not production detection-performance evidence.
- The immediately preceding CI #367 failure was a malformed regular expression in the new DAX source-column test; the follow-up commit fixed it and CI #368 passed.
- No open pull requests or issues were found.
- Phase 8 remains in progress. Local Windows/browser acceptance, real production-clock Dagster tick, Power BI Desktop PBIX authoring/refresh/reconciliation, optional live OpenAI provider validation, genuine portfolio demo capture and any chosen hosted deployment remain separate acceptance gates.


## 2026-12-28 — Latest main-branch verification

- Current main commit: `401f0fd2b503dea616cd99cecd3f1ae22efccaf6`.
- [MetricGuard CI #371](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52279895083) passed; 100 tests passed and integration checks completed successfully.
- [Compose Runtime Smoke #86](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52279895149) passed on the same commit, including container startup/readiness, accelerated Dagster schedule execution, protected API rejection and cleanup.
- Cancelled runs #369/#370 and #84/#85 were superseded by the successful #371/#86 pair.
- The Git-sourced Pillow development build remains outside pip-audit's PyPI advisory coverage; its direct regression tests pass, but complete Pillow advisory coverage is not claimed.
- Phase 8 remains in progress. Local Windows/browser review, a real production-clock 08:07 Asia/Kolkata schedule observation, Power BI Desktop PBIX authoring/refresh/reconciliation, optional live OpenAI validation, genuine portfolio demo capture and any explicitly selected hosted deployment remain open gates.


## 2026-12-28 — Current release checkpoint (authoritative)

- Current main commit: `984f460cce148e9a9aa109263a0e030d3379c298`.
- [MetricGuard CI #401](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52290053648) and [Compose Runtime Smoke #116](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52290053599) both passed on this exact commit.
- Runtime smoke verified Compose service startup/readiness, accelerated daemon-triggered schedule execution, protected API rejection and cleanup. The accelerated cron does not prove a real 08:07 Asia/Kolkata tick in a persistent deployment.
- The authored PBIP contains four pages, 15 visual definitions, nine model tables/partitions, 14+ measures and eight relationships. Desktop validation and a PBIX remain pending.
- Remaining gates: target Windows/browser visual review; persistent production-clock schedule observation; Power BI Desktop open/refresh/render/KPI reconciliation; optional live OpenAI provider validation; genuine portfolio demo capture; and hosted deployment only if explicitly selected and configured.
- Pillow is Git-sourced and excluded from pip-audit's PyPI advisory resolution; direct regression tests exist, but complete advisory coverage is not claimed.
- Phase 8 and production release remain in progress.


## 2026-12-28 — Latest CI, runtime and build-artifact acceptance (authoritative)

- Current verified `main` commit: `1fe740e80ca4546d8377d6d2a899be575892ff7f`.
- [MetricGuard CI #409](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52296586748) passed on this exact commit. All 26 substantive integration steps completed successfully, including dependency audit, installable package verification, wheel build/archive, PostgreSQL setup, unit tests, API/Dagster imports, Compose security validation, deterministic generation, transactional/idempotent ingestion, dbt build/tests, seeded fault scenarios, API checks, live Power BI source reconciliation and PBIP structure validation.
- [Compose Runtime Smoke #124](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52296586772) passed on the same commit. Compose startup, API/dashboard readiness, accelerated Dagster scheduled execution, protected API authentication rejection and cleanup all succeeded.
- CI #409 archived `metricguard-python-wheel` and `metricguard-fault-evaluation`. The downloaded wheel archive was independently checked: ZIP integrity passed and it contains `metricguard_ai-0.1.0-py3-none-any.whl`.
- The preceding CI #408 failure was a stale README contract assertion. The test was updated in commit `1fe740e`; CI #409 now passes. It is a resolved test/documentation mismatch, not an outstanding defect.
- Repository search found no open pull requests and no open issues at this checkpoint.
- The PBIP remains a source-controlled authored project, not a Power BI Desktop-validated PBIX. The CI source reconciliation is not a substitute for opening the report in Desktop, refreshing all tables with local credentials, rendering all pages and saving a validated PBIX.
- Remaining acceptance gates: local Windows/browser visual and interaction review; an actual 08:07 Asia/Kolkata tick in a persistent runtime (CI uses an accelerated schedule); Power BI Desktop refresh/render/KPI reconciliation; optional live OpenAI provider validation; genuine portfolio demo capture/publication; and hosted deployment only if explicitly selected and configured.
- Pillow is Git-sourced and outside pip-audit's PyPI advisory resolution. Its direct regression tests exist, but complete Pillow advisory coverage is not claimed.
- Phase 8 and production release remain in progress. No PBIX, live OpenAI response, production-clock tick, public deployment or genuine application capture is claimed.


## 2026-12-28 — Latest CI #411 and Runtime Smoke #126 checkpoint

- Current main commit at verification: `87195e10fe623e1fa2c56c9e04d74eacc3fbb819`.
- [MetricGuard CI #411](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52297511452) passed its integration job, including dependency audit, installable package/wheel build, PostgreSQL integration, tests, dbt build/tests, deterministic fault evaluation, API checks, Power BI source reconciliation and PBIP structural validation.
- [Compose Runtime Smoke #126](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52297511579) passed full Compose startup/readiness, accelerated Dagster daemon-triggered execution, protected API rejection and cleanup.
- This is the latest verified CI/runtime pair and supersedes the #409/#124 checkpoint above. The accelerated CI schedule does not establish a real 08:07 Asia/Kolkata tick in a persistent runtime.
- Phase 8 remains open for target-machine browser acceptance, persistent production-clock schedule evidence, Power BI Desktop refresh/render/KPI reconciliation and PBIX creation, genuine portfolio demo capture, and optional live OpenAI validation. Hosted deployment remains unselected and is not claimed.
- The PBIP remains an authored source-controlled report project, not a Desktop-validated PBIX. Git-sourced Pillow remains outside pip-audit's PyPI advisory resolution; direct regression tests do not imply complete advisory coverage.
