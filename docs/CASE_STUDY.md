# MetricGuard AI — Portfolio Case Study

## At a glance

**MetricGuard AI** is a synthetic-commerce data reliability platform that checks whether analytics data is trustworthy before business users rely on dashboard KPIs.

- **Problem addressed:** a dashboard can refresh successfully while its upstream data is incomplete, inconsistent or misleading.
- **Solution:** combine ingestion validation, dbt transformations, quality checks, trust scoring, incident evidence, pipeline run history and a grounded analytics copilot.
- **Primary users:** analytics engineers, BI developers, data analysts and data operations teams.
- **Data safety:** all project records are generated synthetic data; no real customer/payment data is used.

## The business problem

Traditional reporting workflows often focus on whether a report refreshed. That does not prove that the underlying data is complete or reconciled. Missing payment files, unexpected schema changes, invalid references, excessive refunds or sudden row-count drops can quietly distort KPIs.

The project treats data trust as part of the analytics product rather than a separate manual checklist.

## What the platform does

1. Generates reproducible batches of synthetic products, customers, orders, payments, refunds and web events.
2. Validates batch contracts and identifiers before loading.
3. Ingests records transactionally into PostgreSQL and supports idempotent reruns.
4. Uses dbt to create typed staging models, fact tables and Gold KPI/category/city marts.
5. Evaluates quality rules and calculates an explainable 0–100 trust score with Healthy, At Risk and Untrusted states.
6. Creates evidence-backed incidents with severity, affected assets and open/acknowledged/resolved lifecycle.
7. Exposes governed data through token-protected FastAPI endpoints.
8. Presents business performance, trust, incidents, pipeline run outcomes and a copilot in Streamlit.
9. Orchestrates the daily generate → ingest → dbt → evaluate workflow with Dagster and optional webhook notifications.

## Architecture

```text
Synthetic source batches
        |
        v
Validation + manifest + content hash
        |
        v
PostgreSQL raw / ops
        |
        v
dbt staging -> facts -> Gold marts
        |
        +-------------------------------+
        |                               |
        v                               v
Quality evaluation                 Dagster run history
        |                               |
        v                               |
Trust score + incidents                 |
        |                               |
        +---------------+---------------+
                        |
                        v
                 FastAPI (read/admin tokens)
                        |
             +----------+-----------+
             |                      |
             v                      v
       Streamlit command       Power BI PBIP report
       centre + copilot        (authored four-page report)
```

## Business and data-quality decisions

- **Batch is the analysis boundary.** Each generated batch has a reproducible identity and business date. Clean and faulted scenarios should not be silently combined.
- **KPI totals use governed marts.** Payment and refund facts are aggregated independently before joining into the daily KPI mart, avoiding amount multiplication from one-to-many joins.
- **Trust is explicit.** Critical failures force Untrusted; warning failures can produce At Risk. The score is accompanied by failed checks and evidence rather than presented alone.
- **Incidents are actionable records.** A failed check is linked to severity, affected assets and lifecycle state.
- **The copilot is evidence-bounded.** It receives a controlled evidence pack and does not execute user-provided SQL. Without an OpenAI key, the deterministic evidence fallback is used.
- **Pipeline history is distinct from data trust.** A successful orchestration run does not automatically mean all data-quality checks passed; the dashboard shows run outcomes separately from trust evaluations.

## Technology

| Layer | Tools |
|---|---|
| Data generation and contracts | Python, typed validation, deterministic seeds |
| Storage and ingestion | PostgreSQL, transactional/idempotent ingestion |
| Transformation | dbt Core, PostgreSQL adapter, SQL |
| Quality and incidents | Python rule engine, PostgreSQL persistence |
| API | FastAPI, bearer-token read/admin boundary |
| Dashboard | Streamlit, pandas |
| Orchestration | Dagster, daily Asia/Kolkata schedule |
| BI handoff | Source-controlled PBIP report, nine-table semantic model, 15 visuals, DAX measures and report theme |
| Engineering quality | pytest, Docker Compose, GitHub Actions |

## Verification evidence

Latest main-branch verification (2026-12-28):

- [MetricGuard CI #437](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52355691267) passed on commit `13f1d7adbe6f522a1d2b9dc7cbd6990af93f4a3a`. The integration job passed dependency audit, package/wheel build, PostgreSQL integration, unit tests, API/Dagster imports, Compose security validation, transactional/idempotent ingestion, dbt build/tests, seeded fault scenarios, API checks, Power BI source reconciliation and PBIP structure validation.
- [Compose Runtime Smoke #152](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52355691008) passed on the same commit. It verified Compose startup/readiness, accelerated Dagster daemon execution, Playwright browser acceptance at desktop and mobile viewport sizes, protected API rejection and cleanup.
- Runtime Smoke #152 archived desktop and mobile screenshots in artifact [metricguard-browser-acceptance](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52355691008) (artifact ID `18075168442`, 30-day retention). Both images were downloaded and visually inspected; this is automated CI capture evidence, not a human review on a physical device.
- The deterministic fault catalogue checks 14 seeded scenarios. Its 14/14 result is test-catalogue coverage, not production precision/recall, false-positive rate, detection latency, throughput or availability.
- Pillow is Git-sourced and is not covered by pip-audit's PyPI advisory resolution. Direct regression tests exist, but full advisory coverage for that package is not claimed.

## Current limitations and release acceptance

- The project is a verified local-demo codebase, not a public production deployment.
- Automated desktop and 390×844 mobile browser navigation and screenshot capture are verified. Human physical-device visual review and a complete accessibility audit remain outstanding.
- The Dagster daemon's automatic schedule trigger is verified in CI using an accelerated one-minute override. An actual 08:07 Asia/Kolkata tick in a persistent deployment has not been observed.
- The source-controlled PBIP scaffold is authored with four pages and 15 data-bound visual definitions, nine model tables and PostgreSQL partitions, 14+ measures and eight relationships. It has not yet been opened, refreshed or rendered in Power BI Desktop; a validated PBIX is not claimed.
- The deterministic copilot fallback is verified; live OpenAI-backed behaviour requires a privately configured key and remains untested.
- The API's shared read/admin tokens are a basic access boundary, not enterprise identity/RBAC.
- Hosted deployment, gateway refresh, monitoring, backup/restore and production operations are not claimed.
- CI desktop/mobile screenshots are automated acceptance artifacts, not genuine portfolio capture from a reviewed local/hosted deployment. Final portfolio demo capture/publication remains outstanding.

## Two-minute interview explanation

> MetricGuard AI is a data trust layer built upstream of BI dashboards. It generates reproducible commerce batches, validates and ingests them into PostgreSQL, transforms them with dbt, and checks whether the resulting data is reliable. When a quality rule fails, it calculates a trust state and creates an evidence-backed incident. FastAPI exposes governed data, while Streamlit gives analysts business KPIs, quality status, incident operations and pipeline history. The copilot answers from a controlled evidence pack instead of generating arbitrary SQL. I also added CI integration coverage for the database, dbt, fault scenarios and application smoke tests.

## Repository

Source code, setup and implementation history: [gurusumiran25/metricguard-ai](https://github.com/gurusumiran25/metricguard-ai)

For a live demo, follow [the demo walkthrough](DEMO_WALKTHROUGH.md) and use only synthetic data. Do not describe the pending acceptance gates above as completed.

## 2026-12-28 — Power BI reconciliation toolkit and latest verification

- Added six source-side SQL reconciliation groups for Power BI: KPI grain, net revenue, category/city totals, trust and quality counts, incident lifecycle, and duplicate-key checks.
- Latest commit `ae5ef96802d4e7af08e568f38f6152efc2ba77bb` passed [Main CI #335](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52238563459) and [Compose Runtime Smoke #50](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52238563573).
- CI verified dependency audit, package build, PostgreSQL/dbt integration, tests and fault scenarios. Runtime smoke verified Compose startup, API/dashboard readiness, accelerated Dagster schedule execution and API authentication.
- The SQL validation toolkit is not evidence of a locally executed Power BI refresh. PBIX authoring and Desktop reconciliation remain outstanding, as do the other environment-dependent release gates above.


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


## 2026-12-28 — Current repository verification

- Current main commit: `984f460cce148e9a9aa109263a0e030d3379c298`.
- [MetricGuard CI #401](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52290053648) and [Compose Runtime Smoke #116](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52290053599) both passed on that exact commit.
- The PBIP report scaffold is authored and source-validated; it is not a Desktop-validated PBIX.
- External acceptance gates remain open. The accelerated CI schedule is not evidence of a real persistent-runtime 08:07 tick, and no public production deployment is claimed.


## Verification evidence update — 2026-12-30

The earlier dated CI references above are historical examples and are superseded by the latest main-branch evidence:

- PR #9 was squash-merged as commit `438288b50f28458e31a2ca976e170d7469d1c96b`.
- [MetricGuard CI #456](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52785229283) and [Compose Runtime Smoke #171](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52785229339) both passed after merge.
- The dependency audit pins patched Pillow to an immutable upstream Git commit and source-pin checks it. Pillow is excluded from pip-audit's PyPI-resolvable scan; the audit's CVE exception is narrowly scoped. Do not present this as pip-audit having scanned Pillow or as complete Pillow advisory coverage.
- The latest documentation-only status update is commit `e73b24283b75728d912090fe2d326c0d7a2b9fa0`; its CI #457 is queued separately and must pass before that documentation commit is called CI-verified.

Power BI Desktop/PBIX validation, persistent production-clock schedule observation, physical-device/accessibility review, genuine demo capture/publication, optional live OpenAI validation and any authorized hosted deployment remain outstanding. Phase 8 is not complete.


## 2027-01-01 — Latest main-branch acceptance evidence

- PR [#18](https://github.com/gurusumiran25/metricguard-ai/pull/18), “Remove residual mobile tab indicator”, was squash-merged as `100c6385b0e755d175057cc4de2dafc68652c67e`. Its PR-head MetricGuard CI and Compose Runtime Smoke both passed before merge.
- Post-merge [MetricGuard CI](https://github.com/gurusumiran25/metricguard-ai/actions/runs/53100363573) and [Compose Runtime Smoke](https://github.com/gurusumiran25/metricguard-ai/actions/runs/53100363597) both passed on main.
- Browser acceptance asserts Copilot is selected at desktop and 390×844 mobile viewports and waits for the tab-indicator transition before screenshots. Both screenshots were inspected; the selected label and indicator align, and the five mobile navigation labels remain readable.
- The superseded PR #17 was closed. No open pull requests or issues were present at the checkpoint.
- These checks strengthen automated browser acceptance; they do not replace physical-device accessibility review, Power BI Desktop/PBIX validation, persistent production-clock schedule evidence, live OpenAI validation, genuine portfolio demo capture, or hosted deployment acceptance. The Git-sourced Pillow audit limitation described above is unchanged.

