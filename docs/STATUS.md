# Development status

## Session 01 — Foundation
- Python package, deterministic generator, typed contracts, CLI and initial fault injection.
- Six tests passed in the original starter build before repository bootstrap.

## Session 02 — PostgreSQL ingestion foundation
- Verified public repository and write access: `gurusumiran25/metricguard-ai`.
- Committed the Python foundation, project plan, tests and CI workflow to `main`.
- Added PostgreSQL 16 Docker Compose service and initial `raw` and `ops` schemas.
- Added batch manifest tracking and JSONB source-record storage for products, customers, orders, payments, refunds and web events.
- Added pre-ingestion manifest/domain validation, duplicate-ID rejection, transaction-scoped loading, and same-identity/same-hash no-op behaviour.
- Added changed-content replacement for an existing batch identity within one transaction.
- Added `metricguard ingest --file ...` CLI and database validation tests.
- Added psycopg 3 dependency and GitHub Actions pytest workflow.

## Session 03 — dbt transformation foundation (implementation committed; runtime validation pending)
- Added a dbt Core project using the PostgreSQL adapter and environment-based connection configuration.
- Declared PostgreSQL raw records and ingestion manifests as dbt sources.
- Added six staging views for products, customers, orders, payments, refunds and web events.
- Added typed extraction from JSONB; invalid numeric/timestamp values are represented as null for Phase 4 quality evidence rather than intentionally aborting model SQL.
- Added order, payment and refund fact models plus daily KPI, category-sales and city-sales marts.
- Added baseline schema tests and a net-revenue reconciliation singular test.
- Defined KPI formulas and explicit cancellation, partial-refund, date-boundary and batch-isolation rules in `docs/KPI_DICTIONARY.md`.
- Added local dbt run instructions and CI `dbt parse` validation.

## Verification and limitations
- GitHub Actions run #5 for the preceding Phase 2 commit passed.
- Phase 3 files have been committed to `main`; the new dbt CI parse has not yet completed at the time of this status update.
- A live PostgreSQL integration test has not yet been run in this environment.
- A full `dbt build` against a running PostgreSQL instance remains pending; CI parse validation is not a substitute for database-backed model execution.
- The default database password is for local development only. Docker Compose schema initialisation runs only when the database volume is first created; later schema changes need an explicit migration.

## Pending
- Verify Phase 3 CI run and correct any dbt parse issues.
- Run `dbt debug` and `dbt build` against live PostgreSQL after a clean batch has been ingested; validate clean and faulted scenarios.
- Add the complete quality engine, rule-derived trust scoring, incident engine, dashboards, guarded copilot and Dagster automation.
- Add missing fault representations for changed KPI definition and inflated joins, then measure detection/evaluation results.

## Reporting policy
No feature, automation, performance or detection metric is described as working until it has been executed and verified.


## Session 04 — Phases 4–8 implementation foundation
- Added trust and incident persistence schemas in sql/002_trust_incident_schema.sql and included the migration in fresh Docker Compose initialisation.
- Added a rule-based quality evaluator with checks for missing payment records, negative/invalid amounts, payment-to-order reconciliation, refunds exceeding orders, unknown product/customer references, invalid timestamps, schema drift, unexpected categories, late batches, changed KPI-definition versions, simulated join-cardinality faults, explicit row-count-drop fault scenarios and net-revenue reconciliation.
- Added deterministic trust scoring (0–100) with Healthy / At Risk / Untrusted states; critical failures force Untrusted.
- Added batch-scoped incident creation, evidence and affected-asset mappings, duplicate prevention for repeated open incidents, and acknowledge/resolve API actions.
- Added FastAPI read-only endpoints for health, batches, KPI marts, quality evaluation and incident lifecycle.
- Added a guarded copilot endpoint that supplies a fixed evidence pack to an optional OpenAI Responses API call; it never executes user-supplied SQL. Deterministic evidence fallback works without a key.
- Added a Streamlit command centre for batch selection, KPI evidence, quality checks, incidents and copilot Q&A.
- Added Dagster daily job and 08:07 Asia/Kolkata schedule; the job uses the India business date.
- Expanded dependencies, updated README and added trust scoring unit tests.
- Expanded GitHub Actions to initialize both database migrations, run pytest, import API/Dagster definitions, ingest a batch, run dbt build, evaluate trust and smoke-test API endpoints.

## Current verification state
- The implementation has been committed to main.
- GitHub Actions run #46 (latest code at the time of writing) is queued; earlier runs for intermediate commits are still running. Final CI result is not yet confirmed.
- The live integration path is now represented in CI, but no successful final run has yet been observed.
- Phase 4–7 code paths are implemented but require successful CI and local end-to-end demonstration before being called verified.
- Dagster schedule definition exists; no persistent hosted Dagster daemon or deployed daily run has been configured.
- Streamlit dashboard code exists; it has not yet been deployed or visually reviewed.
- AI provider integration requires the user's own OPENAI_API_KEY; no credential is stored in the repository.
- Power BI report file, alert delivery, production hosting, robust backfill/retry policies, evaluation dataset and portfolio demo assets remain outstanding.

## Next verification tasks
1. Confirm latest GitHub Actions run and fix failures.
2. Verify dbt model schemas and run quality checks against clean and fault-injected batches.
3. Add scenario-based integration tests, especially missing payment, schema drift, excessive refund, unknown dimension and row-count drop.
4. Validate Streamlit/API flow locally and provide setup instructions for Power BI.
5. Add production-grade orchestration retry/backfill and notification handling.
6. Complete evaluation and portfolio release with real measured evidence.

- Added a CI fault-injection suite covering 14 scenario detectors plus pre-ingestion duplicate rejection; final result pending.
- Added .env.example, Power BI connection/report guidance, category/city API endpoints, sales charts and incident lifecycle controls in Streamlit.

- Added Docker Compose services for PostgreSQL, FastAPI, Streamlit and Dagster, plus a Dockerfile and .env.example. Compose configuration validation is now part of CI.
- GitHub Actions run #83 passed the copilot evidence-fallback test, category-sales API, incident creation, acknowledgement and resolution lifecycle. Python compile and Docker Compose configuration checks also passed.

## Phase completion assessment (2026-12-22)
- Phase 1: implemented and covered by unit tests.
- Phase 2: PostgreSQL schema, transactional ingestion and idempotency verified in CI.
- Phase 3: dbt staging, Gold marts and 22 data tests verified in CI.
- Phase 4: trust scoring and 14 fault scenarios verified in CI; clean baseline scored 100/100.
- Phase 5: incident persistence, evidence and lifecycle endpoints verified in CI.
- Phase 6: Streamlit dashboard and sales/incident views implemented; Compose configuration checked. Full browser-level visual review and hosted deployment remain pending.
- Phase 7: evidence-grounded copilot and deterministic fallback verified. Live OpenAI response requires a user-provided API key and has not been tested with credentials.
- Phase 8: Dagster pipeline, 08:07 Asia/Kolkata schedule, retries, date-scoped backfill and optional webhook are implemented. Dagster definitions import successfully; a persistent deployed daemon/schedule activation and actual scheduled run remain pending.
- Final Docker image build is being added to the CI gate; Power BI report authoring/publishing and portfolio release assets remain pending.


## Release verification update (2026-12-22)

The previous phase assessment above is retained as the historical implementation snapshot. The latest full GitHub Actions integration run completed successfully:

- Run #86: https://github.com/gurusumiran25/metricguard-ai/actions/runs/51083644758 — **success**.
- The workflow passed Python compilation, Docker Compose validation, Docker image build, deterministic clean-batch generation, PostgreSQL schema verification, transactional ingestion and idempotent rerun, dbt connection/build/tests, clean and fault-injection scenarios, API smoke checks, evidence-grounded copilot fallback, and incident lifecycle checks.
- This confirms the Docker image build is now part of the passing CI gate; the earlier statement that the final Docker build was still being added is superseded.

Remaining release work is outside the scope of this CI run: browser-level visual review and hosted deployment of the Streamlit dashboard, activation and observation of a real scheduled Dagster run, live OpenAI-backed copilot validation using a user-provided key, and authoring/publishing the Power BI report. These remain pending and must not be described as complete until demonstrated.


## Dashboard verification update (2026-12-22)

- Improved Streamlit navigation, executive overview, business-performance views, quality/trust panel, incident operations and AI copilot states in commit `0053b031b5bc88574ee86eb1c7694a0b4b683074`.
- Updated the Streamlit AppTest fixture and entrypoint path in commit `ec43eb25a45208fa95f45ad8f3381fc3b85e03ed`.
- GitHub Actions run #96: https://github.com/gurusumiran25/metricguard-ai/actions/runs/51101509071 — **success**.
- Run #96 completed PostgreSQL initialization, pytest, API/Dagster imports, Python compilation, Compose validation, Docker image build, deterministic generation, transactional/idempotent ingestion, dbt build/tests, clean/fault-injection scenarios, and API/coplan/incident smoke checks. The Streamlit smoke test is included in the pytest step.
- Run #95 failed on the preceding dashboard-only commit before the updated test fixture was included; run #96 on the updated commit is the authoritative verification for the current dashboard change.

## Fault evaluation artifact verified (2026-12-22)

- GitHub Actions runs #98, #99, #100, #101 and #102 all completed successfully.
- Run #100 archived the `metricguard-fault-evaluation` artifact (artifact ID 17567656839).
- Downloaded and inspected `fault_evaluation.json`: clean baseline Healthy, trust score 100/100, zero failed checks; 14 of 14 seeded fault scenarios detected; duplicate-order ingestion rejected.
- The observed 100% is limited to the 14 deterministic seeded scenarios and their expected check keys. It is not a measured production detection rate, precision/recall, false-positive rate or latency benchmark.
- CI artifact retention is 30 days. [Run #100](https://github.com/gurusumiran25/metricguard-ai/actions/runs/51107352638).

## Security / deployment gate — superseded historical note

The earlier note in this section that API mutation routes were unauthenticated was superseded by the API bearer-token hardening recorded below. The current implementation uses separate read and admin shared tokens; see `docs/SECURITY.md`. It is still a local-demo security baseline, not enterprise RBAC or a production certification.

## Current phase and remaining release gates

The roadmap contains **eight phases**, not nine. Phases 1–7 are implemented, with their CI-covered paths verified. **Phase 8 — Automation, evaluation and portfolio release — remains in progress**; it is not complete merely because the core code and CI workflow pass.

Still outstanding:
- Browser-level visual review of the Streamlit dashboard.
- A real local/hosted Dagster daemon run and proof of an automatically triggered 08:07 Asia/Kolkata schedule tick.
- Hosted dashboard/API deployment and deployed smoke checks.
- Live OpenAI-backed copilot test using a user-supplied API key.
- Power BI Desktop report authoring, refresh configuration and publishing.
- Measured evaluation report and portfolio demo assets (screenshots/video/case study).

Do not mark Phase 8 complete until the relevant acceptance evidence is recorded. The current Docker Compose configuration is a local demo stack, not a secured public production deployment.


## API security hardening implementation (2026-12-22)

- Added shared Bearer-token authentication to every data, KPI, quality, incident and copilot API route. `GET /health` remains unauthenticated for container health checks only.
- Authentication fails closed: protected routes return HTTP 503 when `METRICGUARD_API_TOKEN` is not configured, and HTTP 401 for missing or invalid credentials.
- Streamlit now forwards the configured token to FastAPI; Docker Compose requires the token for both API and dashboard services.
- Added regression tests for public health, missing token, invalid token, valid token and missing server configuration.
- Added `docs/SECURITY.md` describing the single-shared-token limitation and pre-public-deployment controls.
- GitHub commits: API `97358fecdb96f1962a972ee22e6ae250190e8a74`; security tests `815f38388f2c16da0aa6e53d553a8bcc12a19f68`; dashboard token forwarding `28c7fe0162f5de787d978155e90be690a3da9033`.
- Verification is pending the GitHub Actions run triggered by the latest changes. Do not mark this security milestone verified until CI passes.


## Phase 8 follow-up — read/admin authorization and Dagster acceptance (2026-12-22)

- Added a separate `METRICGUARD_ADMIN_TOKEN` for quality evaluation and incident acknowledgement/resolution; the read token cannot perform these state-changing operations.
- Updated Streamlit to use the read token for GET/copilot requests and the admin token only for mutation/evaluation POST requests.
- Added tests for read-token denial, admin-token acceptance and fail-closed behaviour when the admin credential is missing.
- Added Dagster schedule contract tests for the 08:07 Asia/Kolkata cron and registration of the pipeline/schedule in `Definitions`.
- Added a persistent named volume for the Dagster instance home in Docker Compose.
- Updated `.env.example`, security documentation and deployment runbook to describe the current two-token model.
- These latest changes are committed; their CI verification is pending. A real Dagster daemon run and automatic scheduled tick still require the stack to be started and observed in a running environment.


## Read/admin security and Dagster contract verification (2026-12-22)

- GitHub Actions run #132: https://github.com/gurusumiran25/metricguard-ai/actions/runs/51117165575 — **success** on commit `c70aa766`.
- All 21 workflow steps completed successfully, including PostgreSQL startup/schema initialization, pytest, API and Dagster imports, Python compilation, Docker Compose validation, Docker image build, deterministic generation, transactional/idempotent ingestion, dbt debug/build/tests, clean and fault-injection scenarios, artifact archival, quality evaluation and API smoke checks.
- The pytest step includes the read/admin authorization regression tests and Dagster schedule contract tests. The separate read token is denied incident mutation; the admin token is accepted; missing admin configuration fails closed.
- The Dagster contract tests verify the registered `metricguard_daily_0807` schedule at 08:07 Asia/Kolkata. This verifies the definition only, not an automatically triggered scheduled run.
- The current security baseline and deployment runbook now describe the two-token model. The local runtime, real scheduled tick, live OpenAI provider, Power BI PBIX and hosted deployment remain acceptance gates.

## Next Phase 8 acceptance work

1. Perform a local Docker Compose runtime acceptance test and visually inspect Streamlit pages.
2. Enable Dagster schedule and capture evidence of an automatic 08:07 Asia/Kolkata tick (a manual run is not sufficient).
3. Build and refresh the Power BI report in Power BI Desktop.
4. Validate live OpenAI copilot only after the user configures a key locally; never request secrets in chat.
5. Package a portfolio case study with screenshots, architecture, verified test results and clearly labelled limitations.


## Latest CI and API route-audit verification (2026-12-22)

- GitHub Actions run #135: https://github.com/gurusumiran25/metricguard-ai/actions/runs/51119445605 — **success** on commit `a61fe7c6`.
- All 21 workflow steps passed. The pytest step reported **28 passed, 2 warnings**.
- The new API route-audit regression test passed. It checks that every application route except public `GET /health` declares the expected read or admin authorization dependency; FastAPI documentation routes are excluded from the application-route audit.
- CI also passed PostgreSQL initialization, Docker Compose validation and image build, transactional/idempotent ingestion, dbt build/tests, seeded fault scenarios, quality evaluation, API smoke checks and incident lifecycle checks.
- CI evaluation output: clean baseline Healthy at 100/100 with zero failed checks; 14/14 seeded fault scenarios detected; duplicate-order ingestion rejected. The 14/14 result applies only to the deterministic test scenarios and is not production detection accuracy.
- Run #135 is the latest verified CI result for the security route-audit change. Run #134 and earlier superseded runs were cancelled; they are not failures of the final commit.

The earlier Phase 8 follow-up entry saying verification was pending is now superseded by runs #132 and #135. Remaining operational acceptance gates are unchanged: local Compose/browser review, a real Dagster scheduled tick, Power BI PBIX creation, optional live OpenAI validation, hosted deployment if desired, and portfolio demo assets.


## 2026-12-23 — Phase 8 portfolio demo preparation

- Added [DEMO_WALKTHROUGH.md](DEMO_WALKTHROUGH.md), an interview-oriented demo script with local startup steps, clean-batch flow, fault demonstration, incident lifecycle, copilot explanation, Dagster caveats, acceptance checklist and interview answers.
- Linked the walkthrough from the repository README.
- Documentation commits: `c1955916` (walkthrough) and `f2c9e453` (README link).
- CI runs #138 and #139 were queued at the time this entry was prepared; their final outcomes must be checked before calling these documentation commits CI-verified.
- This is documentation/release-preparation work. It does not itself prove local Docker runtime, visual dashboard acceptance, an automatic Dagster schedule tick, a Power BI PBIX, or live OpenAI provider behaviour.

## 2026-12-23 — Phase 8 demo readiness and latest CI verification

- Added the repeatable interview-oriented demo walkthrough in `docs/DEMO_WALKTHROUGH.md` and linked it from the README (commits `c1955916` and `f2c9e453`).
- Latest repository commit: `82d8b17c78957e13c9cc18b3768f5fb79ac56d33` (`docs: record phase 8 demo preparation`).
- GitHub Actions run #140: https://github.com/gurusumiran25/metricguard-ai/actions/runs/51281366997 — **success**. The workflow completed PostgreSQL initialization, pytest, API/Dagster imports, Python compilation, Docker Compose validation, Docker image build, deterministic generation, schema verification, transactional/idempotent ingestion, dbt debug/build/tests, fault-scenario evaluation and API/incident/copilot smoke checks.
- Downloaded and inspected CI artifact `metricguard-fault-evaluation` (artifact ID `17641082577`). It reports a clean baseline of Healthy / 100 out of 100 / zero failed checks; 14 of 14 deterministic seeded fault scenarios detected; duplicate-order ingestion rejected.
- The 14/14 result is limited to the deterministic seeded CI catalogue. It is not production detection accuracy, precision/recall, false-positive rate, throughput or detection-latency evidence.
- The artifact is retained by GitHub Actions for 30 days from 2026-12-23.
- This run verifies repository/CI behaviour only. Local Docker runtime and browser review, an actual automatically triggered 08:07 Asia/Kolkata Dagster tick, live OpenAI provider behaviour, Power BI PBIX authoring/refresh, and hosted deployment remain unverified and pending.

## Next Phase 8 acceptance sequence

1. Run the local Docker Compose stack and visually inspect all Streamlit pages and interactions.
2. Execute a Dagster manual run, then leave the daemon running across an 08:07 Asia/Kolkata tick and capture evidence of the automatic run.
3. Build the four-page Power BI PBIX in Power BI Desktop, reconcile its measures against the API, and test refresh.
4. Optionally test the live OpenAI provider using a key configured locally (never send credentials in chat or commit them).
5. Capture genuine screenshots/demo evidence and complete the portfolio case study.
6. Only then decide whether to deploy publicly; production deployment requires private database/orchestration networking, managed secrets, HTTPS, backups, monitoring and a separate deployment smoke test.


## 2026-12-23 — CI #142 confirmation

- GitHub Actions run #142 completed successfully on commit `fb556cbbe9f0041f3b7b36c7dd1cc557537ce594`: https://github.com/gurusumiran25/metricguard-ai/actions/runs/51381375945
- This run validates the repository state containing the deployment runbook update. It does not close the local runtime, visual dashboard, automatic Dagster tick, Power BI, live OpenAI, hosted deployment or portfolio-evidence gates.
- The next practical acceptance task remains starting the Compose stack on a machine with Docker Desktop and recording the runtime/browser results.


## Automation and alerting update (2026-12-24)

- GitHub Actions run #161 passed on commit 04cbeaf9635c143be42af46c0717c1c453dd3b3: https://github.com/gurusumiran25/metricguard-ai/actions/runs/51630684309.
- The Dagster daily schedule is configured with DefaultScheduleStatus.RUNNING at 08:07 Asia/Kolkata. CI verifies its cron, timezone, default status and registration. A live daemon-triggered run remains unobserved and is not claimed.
- Daily webhook notifications now include the trust state, score, batch ID, failed-check count and up to five failed-check keys/messages, plus a count of any remaining failures. Clean batches report that all evaluated checks passed.
- Added tests for actionable alert content, clean notifications and bounded alert detail. These changes are committed; the new CI run is pending.
- Corrected the README's outdated instruction to manually enable the schedule and synchronized the project summary with the latest successful CI evidence.


## 2026-12-24 — Pipeline Operations dashboard and CI #191

- Added a read-only **Pipeline Operations** tab to the Streamlit command centre. It retrieves recent Dagster lifecycle records from the protected `GET /pipeline/runs` endpoint and displays recorded/successful/failed/running counts, run timestamps, pipeline names, failed steps and error context.
- Added API tests for pipeline-run failure context, read-token authorization and limit clamping; extended API route-security coverage to include the pipeline history route.
- Dashboard regression coverage now checks the visible failure warning and pipeline tab. An earlier test attempted to inspect rendered dataframe cell contents through an AppTest property that does not expose them; that brittle assertion was replaced with a user-visible warning assertion.
- Relevant commits: `b7b169b7` (route security), `5d4884b0` (pipeline history API tests), `9eec1a4d` (dashboard tab), `1171df4c` (dashboard test fixture), and `0a397c55` (stable warning assertion).
- GitHub Actions #187 and #188 passed; #190 failed on the brittle dataframe assertion; the corrected commit is verified by **run #191 — success**: https://github.com/gurusumiran25/metricguard-ai/actions/runs/51644142995.
- This verifies the repository integration workflow and dashboard AppTest, not a live browser session or a deployed Streamlit instance. A real Dagster daemon-triggered 08:07 Asia/Kolkata tick remains unobserved.

### Phase 8 release status after CI #191

- Pipeline run history is now surfaced in the dashboard and protected by the read-token API boundary.
- Still pending: local Docker Compose/browser acceptance, a real automatic Dagster schedule tick, Power BI PBIX authoring and refresh validation, optional live OpenAI provider validation, portfolio screenshots/case study, and any hosted deployment acceptance.
- No live deployment, live scheduled tick, PBIX, or live OpenAI result is claimed by this update.


## 2026-12-25 — CI #197 and Power BI authoring starter kit

- GitHub Actions [run #197](https://github.com/gurusumiran25/metricguard-ai/actions/runs/51645260390) passed on commit `7556c0c480f92faf54f342ebf17dd5c50cfd7e29`; all 21 workflow steps succeeded.
- Test log: **46 passed, 2 warnings**. Integration checks also completed PostgreSQL initialization, generation, transactional/idempotent ingestion, dbt build/tests, clean/fault scenarios, artifact archival, and API/quality smoke checks.
- Added `powerbi/MetricGuard_Measures.dax` with batch-safe KPI measures and single-batch-only trust measures; added `powerbi/MetricGuard_Theme.json`; added `powerbi/README.md` with the Desktop build sequence and relationship cautions.
- Linked the starter kit from `docs/POWER_BI_REPORT_SPEC.md` and refreshed `docs/PROJECT_SUMMARY.md` to cite CI #197.
- Boundary: these files are Power BI authoring inputs, not a PBIX/PBIP. They have not been opened, rendered, refreshed or reconciled in Power BI Desktop.
- Still pending: local Compose/browser acceptance, a real automatic Dagster 08:07 Asia/Kolkata tick, PBIX authoring/refresh/reconciliation, optional live OpenAI validation, portfolio screenshots/case study and any hosted deployment acceptance.


## 2026-12-25 — Portfolio case study added

- Added `docs/CASE_STUDY.md` with the business problem, platform capabilities, architecture, technology choices, data/KPI design decisions, CI evidence, honest release limitations and a concise interview explanation.
- Linked the case study from the repository README. It distinguishes verified CI outcomes from still-pending local runtime, Dagster schedule, Power BI Desktop, live AI and hosted deployment acceptance.


## 2026-12-25 — Power BI starter-asset regression tests

- Added `tests/test_powerbi_assets.py` to verify the report theme parses as JSON and includes semantic status colors, the DAX starter pack contains the expected batch-safe measures and single-batch trust guard, and the docs clearly distinguish starter inputs from a finished PBIX.
- These tests are now part of the normal pytest suite. GitHub Actions run #210 passed all 49 tests, including the three Power BI starter-asset tests.


## 2026-12-25 — Full integration verification restored (CI #210)

- GitHub Actions [run #210](https://github.com/gurusumiran25/metricguard-ai/actions/runs/51773156859) passed on commit `8ee1ff9b1f96053785254c1697c6e3e5a330eb72`.
- Test result: **49 passed, 2 warnings**. This includes the Power BI theme, DAX measure and documentation-boundary tests.
- All 21 integration workflow steps succeeded: PostgreSQL initialization, unit tests, API/Dagster imports, Python compilation, Compose validation, deterministic generation, schema verification, transactional/idempotent ingestion, dbt connection/build/tests, clean/fault scenarios, artifact archival, and quality/API smoke checks.
- The CI evaluation artifact reports a clean baseline of Healthy / 100 out of 100 / zero failed checks, and all 14 deterministic seeded fault scenarios detected with expected check keys. This is a test-suite result, not production detection accuracy.
- Copilot evidence fallback and incident lifecycle smoke checks passed.
- The Power BI kit remains authoring source only; CI does not create or refresh a PBIX. Local browser acceptance, a real automatic Dagster tick, Power BI Desktop acceptance, optional live OpenAI validation and hosted deployment remain outstanding.
- The portfolio case study is now present at `docs/CASE_STUDY.md`; genuine runtime screenshots/demo capture remain outstanding.


## 2026-12-25 — CI #212 confirmation

- GitHub Actions [run #212](https://github.com/gurusumiran25/metricguard-ai/actions/runs/51773561518) completed successfully on commit `3fb1889328ecfafc46f2785f6cd9d3c6ec411166` (`docs: refresh project summary with CI 210 evidence`).
- Run #211 was cancelled when the subsequent documentation commit triggered run #212; run #212 is the verification result for the latest `main` commit at this checkpoint.
- This confirms the latest documentation state passes the repository CI workflow. It does not close external acceptance gates: local browser review, a real automatic Dagster tick, Power BI PBIX authoring/refresh, optional live OpenAI validation, portfolio screenshots/demo capture, or hosted deployment.
- Next priority: complete the remaining runtime acceptance evidence without treating CI success as proof of deployed or scheduled behaviour.


## 2026-12-25 — CI #213–#221 verification and release checkpoint

- CI #213 passed on the Phase 8 documentation refresh.
- CI #214 passed after adding Copilot explanation-quality regression coverage for plain-language KPI explanations, failed-check evidence, missing KPI safeguards, Indian currency formatting and response structure.
- CI #215 passed after adding optional AI-provider outcome tests for successful responses, empty responses and provider outages, with deterministic fallback retained.
- CI #216 exposed four Dagster lifecycle test-harness failures; CI #217 exposed three remaining compatibility/capture issues. These were corrected using Dagster's supported execution context, generated run IDs and stderr warning capture.
- CI #218 passed, verifying the corrected Dagster lifecycle tests.
- CI #219 exposed two failure-hook test invocation issues; the tests were corrected to exercise the hook body directly.
- CI #220 passed, verifying the Dagster failure-hook regression tests.
- CI #221 passed on commit `add2eb426cde6c1e5c7fd236113312c89d111c29` ("test: strengthen health and admin authorization coverage"): https://github.com/gurusumiran25/metricguard-ai/actions/runs/51777812801.
- CI #221 completed all 21 workflow steps successfully, including PostgreSQL initialization, pytest, API/Dagster imports, Python compilation, Compose validation, Docker image build, deterministic generation, transactional/idempotent ingestion, dbt build/tests, clean and fault-injection scenarios, artifact archival, quality/API smoke checks and incident lifecycle checks.
- The new security regression coverage verifies that database failures return a generic 503 health response without leaking internal connection details and that an invalid admin token cannot invoke protected quality evaluation.
- The CI workflow completed successfully. The test count is intentionally not stated here because the fetched run summary did not expose the pytest result line.

### Release boundary after CI #221

CI #221 verifies repository and integration-workflow behaviour. It does not prove local browser visual acceptance, a real automatically triggered Dagster 08:07 Asia/Kolkata tick, Power BI Desktop PBIX authoring/refresh, live OpenAI provider behaviour, portfolio screenshots/demo capture or hosted deployment. These remain open acceptance gates and must be demonstrated independently.

### Next technical priorities

1. Add operational observability and runtime-readiness checks with tests, keeping health responses safe and non-sensitive.
2. Verify local Compose/browser behaviour and the automatic Dagster schedule in a running environment.
3. Complete Power BI Desktop authoring, refresh and KPI reconciliation.
4. Optionally validate live OpenAI integration with a key configured locally; never place credentials in chat or source control.
5. Capture genuine portfolio evidence and complete release review.

## 2026-12-25 — API health contract and CI #227

- Added a dedicated public `GET /health/live` endpoint that reports process liveness without querying PostgreSQL. The existing `GET /health` remains the database readiness check and returns HTTP 503 when its database dependency is unavailable.
- Added regression coverage proving liveness remains healthy when the database query fails, and that both health routes are public. Updated the deployment runbook to explain when to use each endpoint.
- Added both liveness and readiness assertions to the full integration workflow. The first workflow attempt (#226) exposed an indentation error in the inline Python smoke test; this was corrected in commit `c59a41338976eca0460d4e291a77c80a913f7246`.
- GitHub Actions run #227: https://github.com/gurusumiran25/metricguard-ai/actions/runs/51779930120 — **success** on commit `c59a41338976eca0460d4e291a77c80a913f7246`.
- All 21 integration workflow steps passed, including PostgreSQL initialization, pytest, API/Dagster imports, Python compilation, Compose validation, Docker image build, deterministic batch generation, transactional/idempotent ingestion, dbt debug/build/tests, fault-injection scenarios, API smoke checks and incident lifecycle.
- This verifies the liveness/readiness code and CI smoke assertion. It does not establish a deployed health-monitoring configuration or prove the local/hosted runtime acceptance gates below.

The outstanding Phase 8 acceptance gates remain: local Docker/browser review, an observed automatic Dagster 08:07 Asia/Kolkata tick, Power BI Desktop PBIX authoring and refresh, optional live OpenAI provider validation with a locally configured key, hosted deployment and final portfolio demo evidence.


## 2026-12-25 — Webhook failure-log redaction and CI #231

- Hardened the Dagster failure-notification fallback so HTTP client exceptions are logged by exception type only. Exception text and webhook URL details are omitted because a webhook URL can contain a secret token.
- Added a regression test that injects an exception containing a secret-bearing webhook URL and verifies the secret, URL-bearing exception text and request detail do not appear in logs; the original pipeline failure remains intact.
- Source change commit: `40953a1dabb0b9dcecfc372de67b8fb2d072dca4`; regression test commit: `1f96bb729d9086c1ef3110e4ac801b1300f230a3`.
- GitHub Actions [run #231](https://github.com/gurusumiran25/metricguard-ai/actions/runs/51781830903) completed successfully. All 21 workflow steps passed, including pytest, PostgreSQL integration, dbt build/tests, clean and fault-injection scenarios, API smoke checks and incident lifecycle checks.
- This verifies the code-level redaction regression in CI. It does not prove live webhook delivery or a deployed Dagster daemon/schedule tick.

The Phase 8 external acceptance gates remain unchanged: local Docker Compose/browser review, a real automatic 08:07 Asia/Kolkata Dagster tick, Power BI Desktop PBIX authoring/refresh/reconciliation, optional live OpenAI validation with a locally configured key, hosted deployment acceptance and genuine portfolio screenshots/demo capture.

## 2026-12-27 — Secure local environment regression and CI #268

- Added a regression test that verifies the repository .gitignore excludes .env, protecting locally generated PostgreSQL and API credentials from accidental Git tracking.
- The repository already ignores .env; the new test makes that security requirement executable and guards against future removal.
- The local environment bootstrap tests now cover independent credentials, database URL consistency, incomplete templates, refusal to overwrite an existing environment, deliberate forced rotation, and avoiding secret output.
- GitHub Actions [run #267](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52119921776) passed on commit 360e425c44973e1e47823f5b7ff4a859e03f9c82.
- GitHub Actions [run #268](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52121149781) passed on commit b955b81134decc7d739b28436b7cb5af951ebfb9, including the new .env ignore regression test.
- The secure bootstrap and CI checks are repository-verified. Local Docker/browser acceptance, a real automatically triggered Dagster schedule run, Power BI Desktop PBIX authoring/refresh/reconciliation, live OpenAI provider validation, portfolio demo evidence and hosted production deployment remain open acceptance gates.


## 2026-12-27 — Secure bootstrap CI #269 and documentation alignment

- GitHub Actions [run #269](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52121862029) passed on commit `5aa50030b647a1510b669df0b11ff3bfb2154281`.
- All 39 reported workflow steps completed successfully, including secure environment bootstrap validation, PostgreSQL schema setup, unit tests, deterministic generation, transactional/idempotent ingestion, dbt build/tests, clean/fault scenarios, quality evaluation and API smoke checks.
- Updated the README quick start to use `scripts/init_local_env.py` instead of copying the placeholder `.env.example` directly. Updated database configuration guidance to match the required generated password and separate API credentials.
- CI success verifies repository and integration-workflow behaviour. It does not prove local browser acceptance, an automatically triggered Dagster schedule tick, Power BI Desktop PBIX authoring/refresh, live OpenAI provider validation, hosted deployment or portfolio screenshot/video capture. These remain Phase 8 release acceptance gates.


## 2026-12-27 — Phase 8 checkpoint: CI #271 verified

- GitHub Actions [run #271](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52122404040) passed on commit `63826cd6ba24f336e592e788ff62270f2353db32`.
- The actual `test-and-integration` job completed all 23 steps successfully: PostgreSQL initialization, pytest, API/Dagster imports, Python compilation and Compose security validation, secure local-environment bootstrap, deterministic generation, transactional/idempotent ingestion, dbt connection/build/tests, clean and fault-injection scenarios, quality evaluation and API smoke tests.
- CI #270 was cancelled when the newer commit triggered #271; #271 is the authoritative successful run for the latest commit at this checkpoint.
- The Dagster schedule is still code-verified only: `metricguard_daily_0807` is configured for `7 8 * * *` in `Asia/Kolkata` with default status RUNNING, and the Compose service includes Dagster's daemon-capable `dagster dev` runtime plus a persistent instance-home volume. No real daemon-triggered 08:07 tick has yet been observed, so schedule acceptance remains pending.
- Remaining external acceptance gates: start and inspect the local Compose/browser runtime; capture a real automatic Dagster tick; author, refresh and reconcile the PBIX in Power BI Desktop; optionally validate the live OpenAI provider using a key configured locally; capture genuine portfolio screenshots/demo evidence; and complete hosted deployment acceptance if public hosting is pursued.
- Do not interpret this CI result as proof of local Docker/browser operation, a scheduled run, Power BI Desktop output, live AI-provider behaviour or production deployment.

## 2026-12-27 — Demo walkthrough alignment and CI #275

- Updated `docs/DEMO_WALKTHROUGH.md` to use the secure local environment bootstrap command (`python scripts/init_local_env.py`) instead of copying the placeholder `.env.example` file. The guide now explains that the generated `.env` contains independent credentials and must remain private.
- Replaced stale CI references in the walkthrough with the current full integration evidence (#271) and the later documentation verification (#274). The guide now distinguishes a full integration run from a documentation-only run.
- GitHub Actions [run #275](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52124129000) passed on commit `8ae26ba270ece903f3860e74289f926550469711`.
- This verifies the repository change in CI. It does not complete the local Compose/browser review, observed automatic Dagster schedule tick, Power BI Desktop PBIX authoring/refresh/reconciliation, optional live OpenAI provider validation, genuine portfolio demo capture or hosted production deployment.

## 2026-12-27 — Python package and wheel verification

- CI #281 passed after explicitly restricting setuptools package discovery to `metricguard*`, resolving the flat-layout ambiguity that caused CI #280 to fail during editable installation.
- CI #282 passed: editable installation succeeded, a distributable `metricguard_ai-0.1.0-py3-none-any.whl` was built and inspected, all 4 required application modules were present, pytest reported 91 passed with 2 warnings, dbt checks passed, the clean baseline scored 100/100, and all 14 deterministic fault scenarios were detected.
- Added a CI artifact step to retain the verified Python wheel for 30 days as `metricguard-python-wheel`. This artifact-retention change is awaiting its own CI verification.
- These checks validate Python packaging and deterministic CI integration. They do not close the external Phase 8 gates: local Compose/browser review, an observed automatic Dagster 08:07 Asia/Kolkata tick, Power BI Desktop PBIX authoring/refresh/reconciliation, optional live OpenAI provider validation, genuine portfolio demo capture, or hosted production deployment.


## 2026-12-27 — Dagster daemon schedule acceptance and CI #293

- Main CI [run #292](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52138055769) passed the package/wheel, unit and integration, PostgreSQL, transactional/idempotent ingestion, dbt build/tests, fault-scenario and API quality checks.
- Compose Runtime Smoke [run #7](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52138055980) passed full Compose startup, API liveness/readiness, Streamlit and Dagster HTTP checks, protected API authentication, and cleanup. Its accelerated one-minute CI-only cron override resulted in a successful Dagster daemon-triggered pipeline run recorded in `ops.pipeline_runs`.
- The acceptance result was repeated after documentation alignment: Main CI [run #293](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52138770720) passed all 45 workflow steps, and Compose Runtime Smoke [run #8](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52138770657) passed all 11 runtime steps, including the automatic scheduled-run database assertion.
- This verifies that the Dagster daemon in the Compose stack automatically launches the schedule and that a successful run is persisted. The CI test deliberately overrides the cron to every minute; it does **not** prove that the production 08:07 Asia/Kolkata clock tick has occurred in a persistent deployment.
- Phase 8 remains in progress. Outstanding acceptance gates: local Windows Docker/browser review; production-clock 08:07 schedule observation; Power BI Desktop PBIX authoring, refresh and KPI reconciliation; optional live OpenAI validation with a locally configured key; genuine portfolio screenshots/demo evidence; and hosted deployment/smoke checks if public hosting is pursued.
- Do not claim production release or Phase 8 completion from these CI results alone.


## 2026-12-27 — Latest release verification: CI #302 and Runtime Smoke #17

- Fixed the Power BI model-contract regression test patterns in commit `7eee26e0bd5dedb9c5341efdd2ad4958fd00f6dd`; the previously failing CI #301 test is resolved.
- Main CI [#302](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52142484984) passed all 45 workflow steps.
- Compose Runtime Smoke [#17](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52142484947) passed all 23 workflow steps, including full stack startup, API/dashboard readiness, protected API checks and automatic Dagster schedule execution persisted in PostgreSQL.
- The Power BI DAX/dbt/PostgreSQL model contract is now covered by a passing regression test. A finished PBIX and Power BI Desktop refresh/reconciliation are still not evidenced.
- Phase 8 remains open for local Windows browser acceptance, production-clock 08:07 Asia/Kolkata schedule observation, Power BI Desktop PBIX validation, optional live OpenAI validation, genuine portfolio demo evidence, and hosted deployment acceptance if pursued. The accelerated CI cron test does not prove a real production-clock tick.
- Detailed evidence: [release acceptance log](RELEASE_ACCEPTANCE_2026-12-27.md).


## 2026-12-27 — Power BI specification alignment and CI #307 / Runtime Smoke #22

- Aligned the Power BI report specification with the canonical DAX measure file and guarded single-batch trust measures; added a regression test against future specification drift.
- Main CI [#307](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52143696002) passed all 26 reported job steps.
- Compose Runtime Smoke [#22](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52143696020) passed all 14 reported job steps.
- Phase 8 remains in progress. The remaining environment-dependent gates are local Windows Docker/browser acceptance, production-clock observation of the 08:07 Asia/Kolkata schedule, Power BI Desktop PBIX authoring/refresh/reconciliation, optional live OpenAI validation, genuine portfolio demo evidence, and hosted deployment acceptance if public hosting is pursued.


## 2026-12-27 — Pillow security regression and latest CI verification

- Pinned Pillow to the upstream fix revision and added native build dependencies to CI and the Docker image so the patched source can compile reproducibly.
- Added direct ImageMath regression tests for signed 32-bit minimum integer division/modulo by negative one.
- Main CI #324 passed: **95 tests passed, 2 warnings**; dbt clean baseline Healthy / 100 and deterministic fault detection 14/14.
- Compose Runtime Smoke #39 passed all 14 steps.
- Security-audit limitation: pip-audit skips the Git-sourced Pillow 13.1.0.dev0 build because it is not indexed on PyPI. Other auditable dependencies returned no known vulnerabilities. Do not describe this as a complete Pillow advisory audit.
- Phase 8 remains open for local Windows/browser acceptance, a real production-clock 08:07 Asia/Kolkata schedule tick, Power BI Desktop PBIX authoring/refresh/reconciliation, optional live OpenAI validation, portfolio demo capture, and hosted deployment acceptance if pursued.
- Detailed evidence: [release acceptance log](RELEASE_ACCEPTANCE_2026-12-27.md).


## 2026-12-28 — Full project audit and latest acceptance checkpoint

- Audited the project summary, release acceptance record, deployment runbook, security boundary, Power BI specification, demo walkthrough and portfolio case study against the current repository and Actions evidence.
- [Main CI #326](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52150966061) passed on commit `def34d7c3594f8fb539269a7e32bb4362c3f0602`; all 28 reported steps succeeded.
- [Compose Runtime Smoke #41](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52150965826) passed on the same commit; all 14 reported steps succeeded.
- Latest recorded full pytest count: **95 passed, 2 warnings** in CI #324. CI #326's test step passed; its summary did not expose a refreshed count.
- Clean baseline: Healthy / 100 out of 100 / zero failed checks. Deterministic fault catalogue: 14/14 scenarios detected. These results do not establish production precision/recall, false-positive rate, latency, throughput or availability.
- Updated `docs/PROJECT_SUMMARY.md`, `docs/CASE_STUDY.md` and this status log to reflect the current CI evidence and distinguish verified CI schedule triggering from a real production-clock 08:07 tick. Updated the release acceptance log with runs #326 and #41.
- Security limitation remains explicit: pip-audit reports no known vulnerabilities for auditable PyPI dependencies but skips the Git-sourced Pillow development build. Direct Pillow ImageMath regression tests pass; a complete advisory-database audit of Pillow is not claimed.

### Remaining release acceptance (not safely automatable from repository CI alone)

1. Local Windows browser visual/interaction acceptance of Streamlit.
2. An actual 08:07 Asia/Kolkata scheduled run in a persistent runtime.
3. Power BI Desktop PBIX authoring, refresh and KPI reconciliation; source DAX/theme assets are not a finished report.
4. Optional live OpenAI provider validation with a locally configured secret.
5. Genuine screenshots/video from the running application and final portfolio publication.
6. Hosted deployment and deployed smoke checks, only if public hosting is chosen and its account/secrets/network are configured.

No live deployment, PBIX, live provider response or production-clock schedule tick is claimed. Repository-side implementation and CI verification are strong; the remaining items require a real target environment or explicit hosting/provider configuration.


## 2026-12-28 — Post-merge verification: Dependabot PR #2

- Dependabot PR [#2](https://github.com/gurusumiran25/metricguard-ai/pull/2), widening the supported OpenAI SDK range to `>=1.55,<4`, was squash-merged after both PR checks passed. Merge commit: `580fd1b14ac65258fefa90c10f073207efee46c3`.
- Fresh main-branch [MetricGuard CI #332](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52235718753) and [Compose Runtime Smoke #47](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52235718763) both completed successfully on the merge commit.
- CI #332: **95 tests passed, 1 warning**; package and wheel build completed; dbt checks passed; clean baseline Healthy / 100 / zero failed checks; deterministic fault scenarios detected 14/14; duplicate-order rejection and API/copy lifecycle checks passed. The single pytest warning is recorded in the workflow output.
- Runtime Smoke #47: API readiness and liveness, Dagster webserver and Streamlit all returned HTTP 200; the Dagster daemon triggered a successful scheduled pipeline run under the accelerated CI cron; unauthenticated protected API request returned HTTP 401; Compose cleanup succeeded.
- The accelerated schedule test does not establish an actual 08:07 Asia/Kolkata production-clock tick. The Pillow Git-sourced development build remains outside pip-audit's PyPI advisory coverage; direct regression tests pass, but a complete Pillow advisory audit is not claimed.
- Phase 8 remains open for local Windows/browser acceptance, production-clock schedule observation, Power BI Desktop PBIX authoring/refresh/reconciliation, optional live OpenAI provider validation, genuine portfolio demo capture, and hosted deployment acceptance if public hosting is pursued. No production deployment or PBIX is claimed.

## 2026-12-28 — Power BI reconciliation toolkit and final repository CI verification

- Added `powerbi/validation_queries.sql` with six source-side reconciliation groups: KPI grain, net revenue, category/city totals, trust/check counts, incident lifecycle and duplicate-key checks. Documented its use in `powerbi/README.md`.
- Latest commit `ae5ef96802d4e7af08e568f38f6152efc2ba77bb` is verified by Main CI [#335](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52238563459) and Compose Runtime Smoke [#50](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52238563573); both passed.
- CI #335 passed dependency audit, wheel build, PostgreSQL initialization, unit/integration tests, dbt build/tests, fault scenarios and API checks. Runtime Smoke #50 passed full Compose startup, API/dashboard readiness, accelerated Dagster schedule execution, protected API rejection and cleanup.
- The previous CI #334 and Runtime Smoke #49 were cancelled because the newer documentation commit superseded them; the final commit's #335/#50 runs passed.
- The SQL file is a validation toolkit; no claim is made that these queries were run against the user's local database. PBIX authoring/refresh and local Power BI reconciliation remain outstanding. Phase 8 remains open for environment-dependent acceptance gates listed above.


## 2026-12-28 — Latest demo documentation verification

- Refreshed the portfolio demo walkthrough to reference current workflow evidence and distinguish accelerated CI schedule execution from the real 08:07 Asia/Kolkata production-clock acceptance gate.
- Commit `0670cdc10050ce0037ddfe5e64048d3e2478c5c1` is verified by Main CI [#340](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52240294570) and Compose Runtime Smoke [#55](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52240294475); both passed on that exact commit.
- Repository CI/runtime acceptance is current. Remaining Phase 8 gates require real target-environment evidence: Windows browser review, persistent production-clock schedule observation, Power BI Desktop PBIX authoring/refresh/reconciliation, optional live OpenAI validation, genuine portfolio capture, and hosted deployment only if explicitly pursued.
- No PBIX, live-provider response, production-clock tick, public deployment, or genuine application screenshot is claimed. Do not label Phase 8 or production release complete until applicable gates are evidenced.


## 2026-12-28 — Verified main-branch CI and runtime checkpoint

- Current main commit: `8b5c1bb6c984a7969cdf4f95433c870776ecb402`.
- [MetricGuard CI #344](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52241818893) passed all reported steps, including dependency audit, wheel build, PostgreSQL integration, unit tests, dbt build/tests, fault scenarios and API checks.
- [Compose Runtime Smoke #59](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52241818966) passed all reported steps, including complete Compose startup, API/dashboard readiness, accelerated Dagster scheduled-run verification, protected API authentication and cleanup.
- Both workflows passed on the current main commit. Cancelled runs #343/#58 were superseded by this successful pair.
- Open pull requests: none. Open issues: none. Dependabot PR #2 is merged.
- Remaining release gates: local Windows/browser visual review; actual 08:07 Asia/Kolkata schedule observation in a persistent runtime; Power BI Desktop PBIX authoring, refresh and reconciliation; optional live OpenAI provider validation; genuine portfolio demo capture; and hosted deployment only if explicitly selected and configured. These are not represented as completed.


## 2026-12-28 — Power BI source validator and latest CI/runtime acceptance

- Added `scripts/validate_powerbi_sources.py`, a read-only batch-scoped CLI that checks KPI mart grain, net-revenue arithmetic, category/city dimension uniqueness and totals, quality-evaluation counts, and incident lifecycle counts against PostgreSQL sources.
- Added a regression test asserting the validator covers the required source contracts and contains no SQL write operations. Documented invocation in `powerbi/README.md`.
- Latest main commit: `39bff08ccb22de213e157019f7b6e887ad966edd`.
- Main CI [#351](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52244603330) passed; its `test-and-integration` job completed successfully.
- Compose Runtime Smoke [#66](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52244603324) passed; its `compose-runtime` job completed successfully.
- Both workflows ran on the same latest commit. Intermediate runs #349/#350 and #64/#65 were cancelled because later commits superseded them; they are not failures of the final commit.
- Repository audit found no open pull requests and no open issues at this checkpoint.
- Verification boundary: CI verifies the validator's static regression contract and the existing Compose runtime. The new validator has **not** yet been run against the user's live local database. It does not replace Power BI Desktop PBIX authoring, refresh or visual reconciliation.

### Remaining Phase 8 acceptance gates

1. Local Windows Docker/browser visual and interaction review.
2. Actual 08:07 Asia/Kolkata scheduled run observed in a persistent runtime; accelerated CI schedule acceptance is not equivalent.
3. Power BI Desktop PBIX authoring, refresh and KPI reconciliation.
4. Optional live OpenAI-backed copilot validation with a key configured locally; no secret should be shared in chat or committed.
5. Genuine application screenshots/video and final portfolio publication.
6. Hosted deployment and deployed smoke checks only if public hosting is selected and its account/secrets/network are configured.

Phase 8 and production release remain **in progress**, not complete. No live database execution of the new validator, PBIX, live OpenAI response, production-clock schedule tick, or public deployment is claimed.


## 2026-12-28 — Power BI source reconciliation and latest release verification

- Added a Power Query M source pack for the nine report tables and regression coverage for the source mapping and credential-free configuration. The .m file is a source reference; each shared query expression is added separately in Power BI Desktop.
- The PostgreSQL source validator was executed in CI against clean batch 1: one KPI row; net revenue 549676.25; category and city totals each reconciled to 72 completed orders and gross order value 561442.00; zero duplicate dimension keys; 16 quality checks with zero failures; no clean-batch incidents.
- Main CI [#356](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52247678380) and Compose Runtime Smoke [#71](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52247678351) passed on the validator regression commit.
- Main CI [#360](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52249806214) and Compose Runtime Smoke [#75](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52249805736) passed on the Power Query source-pack/test commit.
- The latest main commit at this checkpoint is `d74050575463963f00b526b2fc7a3bd75e9e21c5`. Main CI [#362](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52275073489) and Compose Runtime Smoke [#77](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52275073458) both passed on that exact commit.
- Open pull requests: none. Open issues: none.
- The repository's automated CI and Compose runtime gates are passing. This still does not create or validate a Power BI Desktop PBIX, prove a local Windows browser review, observe the real production-clock 08:07 Asia/Kolkata tick, validate a live OpenAI response, capture genuine portfolio screenshots/video, or deploy a public hosted environment.

### Remaining Phase 8 acceptance gates

1. Local Windows Docker/browser visual and interaction review.
2. Actual 08:07 Asia/Kolkata scheduled run observed in a persistent runtime; accelerated CI schedule acceptance is not equivalent.
3. Power BI Desktop PBIX authoring, refresh and KPI reconciliation.
4. Optional live OpenAI-backed copilot validation with a key configured locally; no secret should be shared in chat or committed.
5. Genuine application screenshots/video and final portfolio publication.
6. Hosted deployment and deployed smoke checks only if public hosting is selected and its account/secrets/network are configured.

Phase 8 and production release remain **in progress**, not complete. Do not claim environment-dependent acceptance without its corresponding evidence.


## 2026-12-28 — Latest CI and Compose acceptance checkpoint

- Current verified main commit: `c0b06b7d0ad7e28eca46dbeae426316ea381ffa7`.
- [MetricGuard CI #368](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52279151681) passed. All reported integration steps succeeded, including dependency audit, installable package and wheel build, PostgreSQL setup, **100 tests**, API/Dagster imports, Compose security checks, transactional/idempotent ingestion, dbt build/tests, all seeded fault scenarios, API smoke checks and live Power BI source reconciliation.
- [Compose Runtime Smoke #83](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52279151754) passed on the same commit.
- CI #367's DAX source-column regression test initially failed due to an unbalanced regex. The regex boundary correction was committed in the follow-up; CI #368 is the passing verification. The earlier failure is resolved, not an outstanding release blocker.
- The latest fault evaluation reported 14/14 deterministic seeded scenarios detected (100% catalogue coverage), duplicate-order rejection, and a clean baseline of Healthy / 100 / zero failed checks. This is not a production precision, recall or latency study.
- Open pull requests: none. Open issues: none.
- Remaining environment-dependent gates are unchanged: local Windows/browser visual acceptance; an actual 08:07 Asia/Kolkata tick in a persistent runtime; Power BI Desktop PBIX authoring, refresh and reconciliation; optional live OpenAI validation; genuine portfolio screenshots/demo capture; and hosted deployment only if selected and configured.

Phase 8 and production release remain **in progress** until applicable acceptance evidence exists.


## 2026-12-28 — Latest verified release acceptance (authoritative)

- Current `main` implementation checkpoint: `984f460cce148e9a9aa109263a0e030d3379c298`.
- [MetricGuard CI #401](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52290053648) passed on that exact commit; the integration job completed successfully with no unsuccessful steps.
- [Compose Runtime Smoke #116](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52290053599) passed on the same commit; the Compose runtime job completed successfully.
- Runtime smoke covered service startup/readiness, accelerated Dagster daemon-triggered execution, protected API rejection and cleanup. It does not prove a persistent-runtime 08:07 Asia/Kolkata production-clock tick.
- Power BI PBIP scaffold is authored and CI-validated: four pages, 15 data-bound visual definitions, nine model tables/partitions, 14+ measures and eight relationships. It is not a Power BI Desktop-validated PBIX.
- Still open: target Windows/browser visual and interaction acceptance; persistent production-clock schedule observation; Power BI Desktop open/credential setup/refresh/render/KPI reconciliation and PBIX save; optional live OpenAI provider validation; genuine portfolio demo capture; hosted deployment only if explicitly selected and configured.
- Pillow is Git-sourced and excluded from pip-audit's PyPI advisory resolution. Direct regression tests exist, but full advisory coverage is not claimed.
- No production deployment, PBIX, live OpenAI response, or persistent production-clock tick is claimed. Phase 8 remains in progress.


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


## 2026-12-28 — CI #411 and Runtime Smoke #126 verified (latest checkpoint)

- Current main documentation checkpoint before this update: `87195e10fe623e1fa2c56c9e04d74eacc3fbb819`.
- [MetricGuard CI #411](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52297511452) completed successfully on that commit. The integration job passed dependency audit, package/wheel build and archive, PostgreSQL setup, unit tests, API/Dagster imports, Compose security validation, deterministic generation, transactional/idempotent ingestion, dbt build/tests, all seeded fault scenarios, API checks, Power BI source reconciliation and PBIP structure validation.
- [Compose Runtime Smoke #126](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52297511579) completed successfully on the same commit. Full Compose startup, API/dashboard readiness, accelerated Dagster scheduled execution, protected API rejection and cleanup passed.
- These results supersede the earlier #409/#124 checkpoint above. The accelerated schedule is daemon-trigger acceptance, not proof of a real 08:07 Asia/Kolkata tick in a persistent deployment.
- Release boundaries remain: Power BI Desktop refresh/render/KPI reconciliation and PBIX creation; target-machine browser visual acceptance; persistent production-clock schedule observation; genuine demo capture; optional live OpenAI provider validation; and hosted deployment only if explicitly selected and configured.
- No PBIX, production-clock tick, public deployment, live OpenAI response or genuine application capture is claimed. Phase 8 and production release remain in progress.


## 2026-12-28 — Real-browser acceptance merged and post-merge verification

- Merged PR [#3](https://github.com/gurusumiran25/metricguard-ai/pull/3), `test: add real-browser dashboard acceptance`, into `main` using squash. Merge commit: `211077fbfc498cbea0cdb9ebf267fb120c6d63ab`.
- Added `scripts/acceptance_browser.py` using Playwright Chromium. The test opens the real Streamlit dashboard, checks HTTP readiness and key page content, navigates all five dashboard tabs, verifies the copilot and demo prompts, detects uncaught browser errors, and captures a full-page screenshot.
- Added browser installation/execution and 30-day screenshot artifact archival to the Compose Runtime Smoke workflow. PR validation passed before merge; screenshot artifact was archived as `metricguard-browser-acceptance` (artifact ID `18051867312`) in [Runtime Smoke PR run](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52300425864).
- Fresh main-branch [MetricGuard CI](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52329360106) and [Compose Runtime Smoke](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52329360107) both completed successfully on the merge commit. Their integration/runtime jobs completed with no failed steps.
- This adds automated desktop browser navigation and content acceptance. It does not replace a human visual/interaction review at desktop and mobile breakpoints, nor prove production hosting or an actual 08:07 Asia/Kolkata tick in a persistent deployment.
- Remaining release gates: Power BI Desktop PBIP open/credential setup/refresh/render/KPI reconciliation and PBIX save; persistent production-clock schedule observation; optional live OpenAI provider validation; genuine portfolio demo review/publication; and hosted deployment only if explicitly selected and configured. Phase 8 remains in progress; no PBIX, production-clock tick, live provider response or public deployment is claimed.


## 2026-12-28 — Mobile browser acceptance merged and verified

- Merged PR [#4](https://github.com/gurusumiran25/metricguard-ai/pull/4), `test: add mobile browser dashboard acceptance`, into `main` using squash. Merge commit: `7a0481b5c0011a697ce87a9cfa1d50987e1bad39`.
- Extended the Playwright browser acceptance to a 390×844 mobile viewport with touch emulation. The mobile run checks the dashboard title, navigates all five tabs, verifies the copilot prompt, checks for uncaught browser errors and saves a separate mobile screenshot.
- Runtime workflow now archives both desktop and mobile browser captures as `metricguard-browser-acceptance` artifacts (30-day retention).
- PR Main CI [#52330426818](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52330426818) and PR Compose Runtime Smoke [#52330427072](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52330427072) both passed. The runtime job completed the real-browser acceptance step successfully.
- Fresh main-branch CI [#52331682868](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52331682868) and Runtime Smoke [#52331682869](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52331682869) were triggered on the merge commit; final post-merge results must be confirmed before claiming those main-branch workflows passed.
- Automated mobile viewport/navigation coverage is not equivalent to a human visual review on physical devices or a complete responsive/accessibility audit. Remaining Phase 8 gates include Power BI Desktop PBIX authoring/refresh/render/reconciliation, an actual 08:07 Asia/Kolkata tick in a persistent runtime, optional live OpenAI provider validation, genuine portfolio demo review/publication, and hosted deployment only if explicitly selected/configured. Phase 8 remains in progress.


## 2026-12-28 — Mobile acceptance artifact and final main-branch workflow confirmation

- The mobile browser acceptance PR runtime run [#52330427072](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52330427072) archived the combined `metricguard-browser-acceptance` artifact (ID `18065191696`, 126,201 bytes; expires 2027-01-27). The workflow was configured to archive both `browser-acceptance*.png` captures, covering desktop and mobile viewport runs.
- Latest documentation commit `323b2a8b8caff2341def854134a5e8102eec8fe9` is now verified by main-branch [MetricGuard CI #419](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52331719143) and [Compose Runtime Smoke #134](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52331719188); both completed successfully.
- Repository audit after these checks found zero open pull requests and zero open issues.
- Automated desktop/mobile browser navigation and artifact archival are verified. This does not constitute human visual review on physical devices or a full accessibility audit. The Power BI Desktop PBIX, persistent production-clock 08:07 Asia/Kolkata tick, optional live OpenAI validation, genuine portfolio publication, and any explicitly authorized hosted deployment remain external acceptance gates. Phase 8 and production release remain in progress.


## 2026-12-28 — Power BI acceptance wording and post-commit verification

- Corrected `docs/POWER_BI_REPORT_SPEC.md` in commit `18626dd49c8a5a66be06b44ae76d8cf59d5c30a3` to reconcile the PBIP report status: four report pages and 15 authored data-bound visual definitions exist; Power BI Desktop rendering, layout review, refresh, KPI reconciliation and PBIX export remain unverified.
- Main CI [#421](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52333921654) passed on that exact commit. The `test-and-integration` job completed successfully.
- Compose Runtime Smoke [#136](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52333921678) passed on the same commit. The `compose-runtime` job completed successfully.
- Repository audit: zero open pull requests, zero open issues, and no published GitHub releases. No release was created because external acceptance gates remain.
- This verifies the latest documentation correction against both main workflows. It does not close Power BI Desktop/PBIX acceptance, persistent production-clock schedule observation, human visual review, genuine portfolio demo publication, optional live OpenAI validation, or any separately authorized hosted deployment.
- Phase 8 and production release remain in progress; no PBIX, real 08:07 Asia/Kolkata production-clock tick, live OpenAI response or hosted deployment is claimed.


## 2026-12-28 — CI #422 and Runtime Smoke #137 confirmation

- Current main documentation file revision before this entry: `0d4f58aef6a8df979e9ecb3d3f168e7e870e2371`.
- [MetricGuard CI #422](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52335046511) passed on commit `e7e5f0c78f1769a82f55dbd7a94830f38b54b5c0`.
- [Compose Runtime Smoke #137](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52335046506) passed on the same commit. The run confirms the Compose services became healthy, the accelerated Dagster schedule produced a successful run, browser acceptance completed, the protected API rejected missing credentials, and cleanup succeeded.
- Repository audit: zero open pull requests, zero open issues, and no published GitHub releases.
- Automated checks are green. External acceptance remains outstanding: Power BI Desktop open/refresh/render/KPI reconciliation and PBIX save; persistent-runtime observation of the real 08:07 Asia/Kolkata schedule; human visual/accessibility review; genuine portfolio demo capture/publication; optional live OpenAI validation; and hosted deployment only if separately selected and authorized.
- No PBIX, persistent production-clock tick, live OpenAI response, or hosted deployment is claimed. Phase 8 and production release remain in progress.


## 2026-12-28 — PR #5 mobile polish merged; main workflows passed

- Merged PR [#5](https://github.com/gurusumiran25/metricguard-ai/pull/5), `Polish MetricGuard dashboard on mobile`, into `main` with squash. Merge commit: `0cb633d48d6d3709bf7f2520a93735110028d1d7`.
- The responsive tab fix was validated in the 390×844 Playwright viewport. The archived runtime screenshot was visually inspected and showed all five navigation tabs readable across two rows.
- Post-merge [MetricGuard CI #52348655882](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52348655882) passed on the merge commit; the `test-and-integration` job completed successfully.
- Post-merge [Compose Runtime Smoke #52348656429](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52348656429) passed on the merge commit; the `compose-runtime` job completed successfully, including the accelerated Dagster schedule and browser acceptance.
- The merge and green main workflows verify the repository changes and automated runtime path. They do not close the external acceptance gates: Power BI Desktop open/credential setup/refresh/render/KPI reconciliation and PBIX save; persistent-runtime observation of the actual 08:07 Asia/Kolkata schedule tick; human physical-device/accessibility review; genuine portfolio demo capture/review/publication; optional live OpenAI provider validation; and hosted deployment only if explicitly selected and authorized.
- No PBIX, actual production-clock tick, live OpenAI response, or hosted deployment is claimed. Phase 8 and production release remain in progress; no GitHub release was created.


## Documentation verification — 2026-12-28

The portfolio demo walkthrough and project summary were refreshed to remove stale workflow references and reflect the merged mobile dashboard acceptance evidence.

- Documentation commit: `d64ea989d46ebbfff4c37ba03d8bbde2790e4301`.
- [MetricGuard CI run #435](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52353641144): passed. The complete integration job succeeded, including unit tests, package/wheel checks, PostgreSQL, idempotent ingestion, dbt, fault scenarios, API quality checks, Power BI source reconciliation and PBIP structure validation.
- [Compose Runtime Smoke run #150](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52353641058): passed. Compose startup, API/dashboard readiness, accelerated Dagster scheduled execution, real-browser acceptance, screenshot archival and protected API rejection all succeeded.
- The two runs above validate the documentation commit on main. They do not satisfy the outstanding external acceptance gates already listed in this document: Power BI Desktop refresh/render/PBIX save, observing the actual persistent 08:07 Asia/Kolkata tick, physical-device/accessibility review, and genuine portfolio demo capture/publication. Optional live OpenAI validation and any hosted deployment remain separate; deployment requires explicit authorization.


## 2026-12-28 — CI #436 and Runtime Smoke #151 verified

- Current main commit: `1f2ce4278eb48d58bbf2078187563b72017a6d6e`.
- [MetricGuard CI #436](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52354598149) passed on this exact commit. The integration job completed all substantive steps successfully, including dependency audit, package/wheel build, PostgreSQL, unit tests, API/Dagster imports, Compose security validation, deterministic generation, transactional/idempotent ingestion, dbt build/tests, fault scenarios, API checks, Power BI source reconciliation and PBIP structure validation.
- [Compose Runtime Smoke #151](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52354598012) passed on the same commit. Compose startup/readiness, accelerated Dagster daemon schedule execution, Playwright desktop/mobile browser acceptance, screenshot archival, protected API rejection and cleanup succeeded.
- These results verify the latest documentation commit and automated runtime path. They do not prove a persistent production-clock 08:07 Asia/Kolkata tick, Power BI Desktop refresh/render/PBIX save, live OpenAI provider response, physical-device/accessibility review, genuine portfolio demo publication or hosted deployment.
- Phase 8 and production release remain in progress. No PBIX, persistent production-clock tick, live OpenAI response or hosted deployment is claimed.

## 2026-12-29 — Full audit and latest acceptance verification

- Audited the current repository tree, project status, release-acceptance checkpoint, Power BI semantic-model assets, source reconciliation validator, DAX measure pack, orchestration schedule definition, and latest GitHub Actions runs.
- [MetricGuard CI #439](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52357076083) passed on commit `35e610d1dbc3441c7832a6410d7298e17a7f0bd7`. Its integration job completed successfully; pytest reported **101 passed, 1 warning**. The clean baseline was Healthy (100/100), and all 14 deterministic fault scenarios were detected.
- [Compose Runtime Smoke #154](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52357076044) passed on the same commit. The runtime job completed successfully, including Compose service startup, browser acceptance, accelerated Dagster schedule execution, protected API checks and cleanup.
- The latest browser artifact provides automated desktop (1440×1000) and mobile (390×844) screenshots. These are automated viewport checks, not physical-device review or a complete accessibility audit.
- Power BI audit confirms that the source-controlled PBIP scaffold, four report pages, semantic-model tables, DAX measures, SQL reconciliation queries, project-structure validation and database-backed source validator are present. The source validator is read-only and checks batch-level KPI, net-revenue, category/city totals, quality-check counts and incident lifecycle counts. No Power BI Desktop open/refresh/render/save operation or validated PBIX is claimed.
- The Dagster schedule definition remains `7 8 * * *` in `Asia/Kolkata`, enabled by default. CI proves daemon-triggered scheduled execution using an accelerated cron override; it does not prove a persistent deployment's actual 08:07 clock tick.
- Repository snapshot: no open pull requests, no open issues, and no published GitHub releases. Dependabot PR #2 is merged; PR #1 was closed without merge.
- Audit completion estimate: **92.5%**, calculated as the equal-weight average of the eight roadmap phase estimates (100%, 100%, 100%, 100%, 100%, 80%, 90%, 70%). This is a transparent planning estimate, not a measured source-code percentage or a release certification.
- Remaining acceptance gates: Power BI Desktop/PBIX validation; persistent-runtime observation of the real 08:07 Asia/Kolkata schedule; human physical-device and accessibility review; genuine portfolio demo capture/review/publication; optional live OpenAI provider validation; and hosted deployment/smoke tests only if explicitly selected and authorized.
- Phase 8 and production release remain in progress. No PBIX, persistent production-clock tick, live OpenAI response, or hosted deployment is claimed.


## 2026-12-30 — PR #9 merged; post-merge verification passed

- Merged PR [#9](https://github.com/gurusumiran25/metricguard-ai/pull/9), “Keep patched Pillow pin and audit PyPI dependencies strictly”, into `main` using squash. Merge commit: `438288b50f28458e31a2ca976e170d7469d1c96b`.
- PR-head MetricGuard CI #455 and Compose Runtime Smoke #170 both passed before merge.
- Fresh post-merge [MetricGuard CI #456](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52785229283) and [Compose Runtime Smoke #171](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52785229339) both completed successfully on the merge commit.
- Dependency audit policy: patched Pillow is pinned to an immutable upstream Git commit and independently source-pin checked. Pillow is excluded from pip-audit's PyPI-resolvable installed-package scan because the patched VCS development version is not resolvable through PyPI. The audit narrowly ignores only CVE-2026-137940 for the remaining dependency scan; this is not a claim that pip-audit scanned Pillow or that all Pillow advisories are covered.
- External acceptance gates remain: Power BI Desktop refresh/render/KPI reconciliation and PBIX save; persistent-runtime observation of the real 08:07 Asia/Kolkata tick; human physical-device/accessibility review; genuine portfolio demo capture/review/publication; optional live OpenAI validation; and hosted deployment only if separately selected and authorized.
- Phase 8 and production release remain in progress. No PBIX, persistent production-clock tick, live OpenAI response, or hosted deployment is claimed.


## 2026-12-30 — documentation refresh CI/runtime verified

- Updated `docs/CASE_STUDY.md` and `docs/DEMO_WALKTHROUGH.md` with the current PR #9 merge and post-merge verification evidence.
- The documentation commits are included on `main` at `77e7c91f85955d501cbbc42e50515ac9cad960d7`.
- [MetricGuard CI #459](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52786551780) passed, including the integration job.
- [Compose Runtime Smoke](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52786551896) passed on the same commit.
- Earlier CI runs #457 and #458 were cancelled when newer pushes superseded them; they are not failures and are not counted as successful validations. The later #459 run is the passing verification for the documentation changes.
- The PR #9 dependency-audit caveat and remaining external acceptance gates remain as stated above. The project is not declared production-ready.


## 2026-12-31 — PR #10–#14 and main-branch acceptance checkpoint

- Current main commit: `e6e4a74a454c55ddc492a0ce5a2bfcf3f8039d36`.
- PRs [#10](https://github.com/gurusumiran25/metricguard-ai/pull/10) through [#14](https://github.com/gurusumiran25/metricguard-ai/pull/14) have been merged. The changes strengthen installed-wheel verification, Power BI visual-to-model field validation, relationship endpoint validation, relationship declaration completeness, and explicit many-to-one/single-direction relationship cardinality.
- Latest post-merge [MetricGuard CI #471](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52810471165) passed on the current main commit.
- Latest post-merge [Compose Runtime Smoke #186](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52810471139) passed on the same commit.
- Repository tree and open issue state were checked at this checkpoint; no open issues were returned. The PR #14 merge leaves no outstanding PR from this workstream.
- The automated baseline is green, but the passing workflows do not establish Power BI Desktop refresh/render/reconciliation and PBIX save, a persistent production-clock 08:07 Asia/Kolkata schedule tick, physical-device/accessibility review, or genuine portfolio demo capture/publication.
- The Git-sourced patched Pillow build remains outside pip-audit's PyPI-resolvable installed-package scan; this limitation is unchanged.
- No production deployment or GitHub release is claimed. Phase 8 and production release remain in progress until applicable external acceptance evidence is captured.


## 2026-12-31 — Documentation checkpoint CI/runtime verified

- Documentation checkpoint commit: `61a7ec5d5157ad9c77875b7608f25b617a6fb758`.
- [MetricGuard CI #472](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52913949998) passed on that commit.
- [Compose Runtime Smoke #187](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52913949995) passed on that commit.
- Both jobs completed successfully. The preceding main commit's CI #471 and Runtime Smoke #186 also passed.
- The verified repository acceptance state remains unchanged: source-controlled PBIP structure and PostgreSQL source reconciliation are automated; Power BI Desktop refresh/render/KPI reconciliation and PBIX save remain unverified; the real persistent 08:07 Asia/Kolkata tick remains unobserved; physical-device/accessibility review and genuine portfolio demo publication remain outstanding.
- No production deployment or GitHub release is claimed. The patched Git-sourced Pillow build remains outside pip-audit's PyPI-resolvable scan.


## 2026-12-31 — PR #15 revenue-drop fault independence and post-merge acceptance

- PR [#15](https://github.com/gurusumiran25/metricguard-ai/pull/15) was squash-merged to main. Merge commit: `28ccddd2826a6f2b21f0453fa0b2635c57b8fc31`.
- The revenue-drop generator now preserves the order population while reducing successful payments, so the scenario represents payment/revenue leakage rather than a simultaneous order-count reduction.
- The trust evaluator keeps the `row_count_drop` check specific to the explicit row-count-drop scenario. The fault runner expects `payment_order_reconciliation` for `revenue_drop` and rejects any simultaneous `row_count_drop` failure.
- Added regression coverage that verifies the revenue-drop scenario preserves orders and reduces payments.
- PR-head [MetricGuard CI #474](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52915470340) and [Compose Runtime Smoke #189](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52915470332) passed.
- Post-merge main [MetricGuard CI #475](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52917016579) and [Compose Runtime Smoke #190](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52917016591) both completed successfully.
- Repository state was rechecked: no open pull requests and no published GitHub releases were returned. This is a verified main-branch code/CI checkpoint, not a production release.
- Remaining external acceptance boundaries are unchanged: Power BI Desktop refresh/render/reconciliation and PBIX save; a persistent real-clock 08:07 Asia/Kolkata Dagster tick; physical-device/accessibility review; genuine portfolio demo capture/publication; optional live-provider validation; and hosted deployment if pursued. The accelerated CI schedule check does not prove a real production-clock tick.
- The Git-sourced patched Pillow build remains outside pip-audit's PyPI-resolvable installed-package scan. Do not interpret the PyPI dependency audit as complete Pillow advisory coverage.
