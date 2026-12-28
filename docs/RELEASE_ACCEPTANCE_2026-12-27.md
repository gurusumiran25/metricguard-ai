# MetricGuard AI — Release acceptance checkpoint (2026-12-27)

## Verified repository evidence

- GitHub Actions [run #284](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52134746666) completed successfully on commit `bf44cbec6038682bf23ce8f83a77ecd7859de3c1`.
- The `test-and-integration` job completed all 45 steps successfully.
- The workflow verified editable package installation, built and inspected the distributable Python wheel, initialized PostgreSQL, ran unit tests, imported API and Dagster definitions, validated Compose security, bootstrapped the local environment, generated a deterministic batch, verified transactional/idempotent ingestion, built and tested dbt models, exercised clean and fault-injection scenarios, and smoke-tested API quality endpoints.
- The `metricguard-python-wheel` artifact was uploaded successfully (artifact ID `17986221664`; SHA-256 `865da1b7c545e4d49b34d2392f46cb1c3eb33fb2867a5398a9af77e9ae70277d`). The `metricguard-fault-evaluation` artifact was also uploaded (artifact ID `17986011918`); both were unexpired when checked, with stated retention expiry 2027-01-26 UTC.
- [Main CI #285](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52135356092) and [Main CI #286](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52135908114) passed.
- [Compose Runtime Smoke #1](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52135908122) passed full-stack startup, API liveness/readiness, Streamlit and Dagster HTTP checks, unauthenticated API rejection, and cleanup.
- [Main CI #287](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52136362535) passed all integration steps, including package/wheel verification, PostgreSQL, dbt, fault-injection scenarios, and API checks.
- [Compose Runtime Smoke #2](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52136362642) passed full-stack startup, API liveness/readiness, Streamlit and Dagster HTTP checks, unauthenticated API rejection, and cleanup.
- [Main CI #288](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52136798842) passed package/wheel verification, unit and integration tests, PostgreSQL schema and ingestion/idempotency checks, dbt build/tests, clean and fault-injection scenarios, API checks, and Dagster definition import.
- [Compose Runtime Smoke #3](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52136798881) passed full Compose startup, API readiness, Streamlit and Dagster HTTP checks, unauthenticated API rejection, and cleanup.
- [Main CI #289](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52137373953) and [Compose Runtime Smoke #4](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52137373960) passed.
- [Main CI #292](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52138055769) passed package installation and wheel build, unit/integration checks, PostgreSQL schema and idempotent ingestion, dbt build/tests, fault scenarios, and API quality checks.
- [Compose Runtime Smoke #7](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52138055980) passed full Compose startup, API liveness/readiness, Streamlit and Dagster HTTP checks, protected API authentication, and cleanup. Crucially, the accelerated CI-only cron override produced a successful scheduled pipeline run recorded in PostgreSQL, proving that the Dagster daemon automatically triggers the configured schedule.
- [Main CI #293](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52138770720) passed all 45 workflow steps, including package/wheel verification, PostgreSQL, idempotent ingestion, dbt, fault scenarios and API checks.
- [Compose Runtime Smoke #8](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52138770657) passed all runtime checks, including the daemon-triggered schedule assertion, successful run-history persistence, API/dashboard readiness, authentication and cleanup. This independently repeats the accelerated schedule acceptance test.

- [Main CI #296](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52139680563) passed all 45 workflow steps on the current release-evidence commit, repeating package/wheel, PostgreSQL, ingestion/idempotency, dbt, fault-scenario, and API verification.
- [Compose Runtime Smoke #11](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52139680614) passed all 23 workflow steps, including full Compose startup, API/dashboard readiness, protected API authentication, and a successful daemon-triggered scheduled pipeline run recorded in PostgreSQL.

- [Main CI #297](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52140183194) passed all 45 integration steps on commit `30ce7d0`, including package/wheel verification, PostgreSQL, idempotent ingestion, dbt, fault scenarios and API checks.
- [Compose Runtime Smoke #12](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52140183124) passed all 23 runtime steps on the same commit, including full-stack readiness, protected API authentication and daemon-triggered scheduled pipeline execution.
- [Main CI #298](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52140789584) passed all 45 workflow steps, repeating package/wheel verification, PostgreSQL, transactional/idempotent ingestion, dbt build/tests, fault-injection scenarios and API checks.
- [Compose Runtime Smoke #13](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52140789478) passed all 23 workflow steps, including complete Compose startup, API/dashboard readiness, protected API authentication, and successful automatic Dagster schedule execution recorded in PostgreSQL.

## Acceptance boundary

The CI and Compose runtime workflows verify repository automation and integrated container startup in GitHub Actions. Runtime Smoke #7 and #8 additionally prove automatic daemon-triggered execution using a one-minute CI-only schedule override; it does not prove that the production 08:07 Asia/Kolkata schedule has ticked on its real clock. These workflows also do not prove a local Windows browser session, a Power BI Desktop PBIX, live OpenAI provider behaviour, public hosting, or genuine portfolio screenshots/video.

## Remaining Phase 8 acceptance gates

1. Local Windows Docker/browser review and confirmation of dashboard usability with the user's local environment.
2. Evidence of the production Dagster 08:07 Asia/Kolkata schedule ticking on its real clock. The daemon auto-trigger mechanism is now CI-verified with an accelerated schedule.
3. Power BI Desktop report authoring, refresh and KPI reconciliation; the repository starter kit is not a PBIX.
4. Optional live OpenAI copilot validation with a key configured locally; never commit or share the key.
5. Genuine portfolio screenshots/demo capture and final case-study evidence.
6. Hosted deployment and deployed smoke checks, if public production hosting is pursued.

Do not mark Phase 8 or production release complete until the applicable evidence exists. The accelerated daemon acceptance test is complete; the next milestones are production-clock schedule evidence and the remaining environment-dependent release gates.


## 2026-12-27 — Power BI model contract regression and CI #302

- Corrected the Power BI model-contract test's regex word-boundary construction in commit `7eee26e0bd5dedb9c5341efdd2ad4958fd00f6dd` after CI #301 exposed an over-escaped pattern. The test now checks that the DAX KPI references align with dbt Gold model columns and that the trust/quality fields and net-revenue SQL contract are present.
- [Main CI #302](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52142484984) passed all 45 workflow steps, including package/wheel checks, PostgreSQL initialization, unit and integration tests, dbt build/tests, fault scenarios, and API checks.
- [Compose Runtime Smoke #17](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52142484947) passed all 23 workflow steps, including complete Compose startup, API/dashboard readiness, protected API authentication, successful Dagster daemon-triggered schedule execution persisted in PostgreSQL, and cleanup.
- CI #301's test failure is resolved. The model contract is now regression-tested in CI; this is not a substitute for authoring, opening, refreshing and reconciling a real PBIX in Power BI Desktop.

The acceptance boundary and remaining Phase 8 gates are unchanged: local Windows Docker/browser review; production-clock observation of the 08:07 Asia/Kolkata schedule; Power BI Desktop PBIX authoring/refresh/reconciliation; optional live OpenAI validation with a locally configured key; genuine portfolio screenshots/demo evidence; and hosted deployment/smoke checks if public hosting is pursued. The accelerated CI schedule test verifies daemon auto-trigger behaviour but does not prove a real production-clock tick. Do not mark Phase 8 or production release complete until applicable environment-dependent evidence exists.


## 2026-12-27 — Power BI specification alignment and latest release verification

- Updated the report specification to point to the canonical `powerbi/MetricGuard_Measures.dax` definitions and align the conversion KPI label and single-batch trust-measure behaviour.
- Added a regression test to prevent the report specification from drifting from the canonical DAX measures.
- [Main CI #307](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52143696002) passed: the `test-and-integration` job completed all 26 steps with no failed steps.
- [Compose Runtime Smoke #22](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52143696020) passed: the `compose-runtime` job completed all 14 steps with no failed steps.
- These results verify the latest repository changes and runtime-smoke workflow. They do not create or validate a PBIX in Power BI Desktop, prove a production-clock 08:07 tick, or close the local browser, live-provider, portfolio-capture or optional hosted-deployment gates.


## 2026-12-27 — Pillow advisory regression coverage and CI #324

- Pinned Pillow to the upstream source revision containing the fix for the reported ImageMath integer-overflow advisory. The dependency is built from source in CI and the Compose image; native build libraries are installed in both environments.
- Added `tests/test_pillow_security.py` to exercise signed 32-bit minimum integer division and modulo by negative one through Pillow ImageMath.
- Main CI [#324](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52150263058) passed all 28 reported job steps. Pytest: **95 passed, 2 warnings**. The dbt evaluation retained a Healthy 100/100 clean baseline and detected all 14 deterministic fault scenarios.
- Compose Runtime Smoke [#39](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52150262929) passed all 14 reported steps.
- Security audit qualification: `pip-audit` reported no known vulnerabilities for auditable PyPI dependencies but explicitly skipped Pillow 13.1.0.dev0 because it is Git-sourced and not found on PyPI. The direct Pillow regression tests pass, but this does not constitute a complete advisory-database audit of Pillow. Keep this limitation visible until an official audited release is available or an equivalent source-level advisory check is integrated.
- The environment-dependent Phase 8 gates remain unchanged: local Windows/browser review, a production-clock 08:07 Asia/Kolkata schedule observation, Power BI Desktop PBIX authoring/refresh/reconciliation, optional live OpenAI validation, genuine portfolio demo evidence, and hosted deployment acceptance if public hosting is pursued.


## 2026-12-28 — Latest repository acceptance: CI #326 and Runtime Smoke #41

- [Main CI #326](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52150966061) passed on commit `def34d7c3594f8fb539269a7e32bb4362c3f0602`; all 28 reported steps succeeded, including dependency installation/audit, wheel build, PostgreSQL schema, unit tests, dbt integration, clean/fault evaluation and API checks.
- [Compose Runtime Smoke #41](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52150965826) passed on the same commit; all 14 reported steps succeeded, including full stack startup, API/dashboard readiness, accelerated Dagster schedule execution, protected API checks and cleanup.
- The latest recorded test count remains 95 passed, 2 warnings from CI #324. CI #326's test step passed, but this run summary did not expose a new test count.
- The clean baseline remains Healthy 100/100 and all 14 deterministic seeded fault scenarios are detected. These are test-catalogue outcomes, not production detection accuracy metrics.
- Security qualification remains: pip-audit covers auditable PyPI dependencies but skips the Git-sourced Pillow development build. Its direct integer-overflow regression tests pass; full Pillow advisory-database coverage is not claimed.
- These passing runs close repository/CI acceptance for the latest documentation commit. They do not close local Windows visual acceptance, real production-clock 08:07 observation, PBIX authoring/refresh/reconciliation, optional live OpenAI validation, genuine portfolio capture or hosted deployment.

## 2026-12-28 — Power BI reconciliation toolkit and latest main-branch acceptance

- Added `powerbi/validation_queries.sql` with six source-side reconciliation groups: KPI grain, executive KPI/net revenue, category/city totals, trust/quality counts, incident lifecycle and duplicate-key checks. The Power BI README documents the file and intended validation sequence.
- [Main CI #335](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52238563459) passed on commit `ae5ef96802d4e7af08e568f38f6152efc2ba77bb`. Its job completed dependency audit, installable package and wheel checks, PostgreSQL schema setup, unit tests, dbt integration, fault evaluation and API checks.
- [Compose Runtime Smoke #50](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52238563573) passed on the same commit. Full Compose startup, API/dashboard readiness, accelerated Dagster daemon-triggered schedule execution, protected API authentication and cleanup succeeded.
- CI #334 and Runtime Smoke #49 were superseded and cancelled; the final commit's #335 and #50 both passed.
- The SQL validation queries are committed authoring assets. Their execution against a local target database and Power BI Desktop PBIX authoring/refresh/reconciliation are not claimed. The production-clock 08:07 schedule, local browser review, optional live provider check, portfolio capture and optional hosted deployment remain separate acceptance gates.


## 2026-12-28 — Demo walkthrough and repository verification checkpoint

- Updated the portfolio demo walkthrough to point at the current CI/runtime evidence and explain the CI-only accelerated schedule accurately.
- Documentation checkpoint commit: `0670cdc10050ce0037ddfe5e64048d3e2478c5c1`; Main CI [#340](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52240294570) and Compose Runtime Smoke [#55](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52240294475) both passed on that commit.
- The subsequent status-log-only commit is `afe27b823dac89d1649385577412d30208500b86`; it records the same evidence. Its own CI workflows are expected to verify the documentation-only change.
- Repository implementation and automated integration/runtime checks are in a passing state. Environment-dependent acceptance remains open: local Windows browser review; actual 08:07 Asia/Kolkata tick in a persistent runtime; Power BI Desktop PBIX authoring, refresh and KPI reconciliation; optional live OpenAI validation; genuine portfolio capture; and hosted deployment only if explicitly chosen and configured.
- Do not claim full production release. The Git-sourced Pillow development build remains outside pip-audit's PyPI advisory coverage; direct regression tests pass, but a complete Pillow advisory audit is not claimed.


## 2026-12-28 — Verified main-branch CI and runtime checkpoint

- Current main commit: `8b5c1bb6c984a7969cdf4f95433c870776ecb402`.
- [MetricGuard CI #344](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52241818893) passed all reported steps, including dependency audit, wheel build, PostgreSQL integration, unit tests, dbt build/tests, fault scenarios and API checks.
- [Compose Runtime Smoke #59](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52241818966) passed all reported steps, including complete Compose startup, API/dashboard readiness, accelerated Dagster scheduled-run verification, protected API authentication and cleanup.
- Both workflows passed on the current main commit. Cancelled runs #343/#58 were superseded by this successful pair.
- Open pull requests: none. Open issues: none. Dependabot PR #2 is merged.
- Remaining release gates: local Windows/browser visual review; actual 08:07 Asia/Kolkata schedule observation in a persistent runtime; Power BI Desktop PBIX authoring, refresh and reconciliation; optional live OpenAI provider validation; genuine portfolio demo capture; and hosted deployment only if explicitly selected and configured. These are not represented as completed.


## 2026-12-28 — Live Power BI source reconciliation verified

- Fixed decimal-safe JSON serialization in `scripts/validate_powerbi_sources.py` and added a regression assertion in `tests/test_powerbi_assets.py` (commits `3da277d` and `df33a74`).
- [MetricGuard CI #356](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52247678380) passed on commit `df33a7475279bdbb01f4fced25494f5029e7c79f`; its final database-backed reconciliation step completed successfully against live PostgreSQL batch 1.
- [Compose Runtime Smoke #71](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52247678351) also passed on the same commit.
- Observed validator output: one KPI row; net revenue 549676.25; category and city totals each reconciled to 72 completed orders and gross order value 561442.00; zero duplicate dimension keys; 16 quality checks with zero failures; zero incidents in each lifecycle state for the clean batch.
- The clean-batch API/quality check also reported Healthy, trust score 100, zero failed checks, evidence-fallback copilot, and a passing incident lifecycle smoke test.
- This verifies PostgreSQL source-side reconciliation in CI. It does not create or validate a Power BI Desktop PBIX, prove local Windows visual acceptance, or close the persistent production-clock schedule/deployment gates. The 08:07 Asia/Kolkata production schedule still requires observation in a persistent runtime.


## 2026-12-28 — Power BI source pack and automated verification

- Added `powerbi/MetricGuard_Queries.m`, a Power Query M section source pack covering the nine report sources: KPI, category sales, city sales, orders, payments, refunds, quality evaluations, quality checks and incidents.
- Added `tests/test_powerbi_queries.py` to enforce the source mapping contract and guard against embedding credentials. Updated `powerbi/README.md` to clarify that the .m file is a source reference: each shared query expression must be created as a separate query in Power BI Desktop; the section file is not directly imported as a PBIX.
- [MetricGuard CI #360](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52249806214) passed on commit `9e8ea584a4c350e7c15b47ef21c82561d43256f5`; all 51 reported job steps completed successfully, including package/wheel build, dependency audit, PostgreSQL setup, tests, dbt build, fault scenarios, API checks and live Power BI source reconciliation.
- [Compose Runtime Smoke #75](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52249805736) passed on the same commit.
- A follow-up documentation correction is committed as `34bc5a49f021b834f9dd8438e7a21b2a1139fe15`; its CI #361 and Runtime Smoke #76 were queued at the time of this update.
- This source pack and its CI contract reduce report setup and catch source mapping drift. They do not constitute a PBIX/PBIP, Desktop rendering, refresh, visual reconciliation or publication. Those gates remain open, along with local browser review and persistent production-clock Dagster schedule observation.


## 2026-12-28 — Latest release acceptance verification

- Verified main commit: `c0b06b7d0ad7e28eca46dbeae426316ea381ffa7`.
- [MetricGuard CI #368](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52279151681) passed with **100 tests passed** and all subsequent integration steps successful, including PostgreSQL, dbt build/tests, deterministic fault evaluation, API checks and live Power BI source reconciliation.
- [Compose Runtime Smoke #83](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52279151754) passed on the same commit.
- Fault evaluation detected all 14 deterministic seeded scenarios; clean baseline Healthy / trust score 100 / zero failed checks; duplicate-order rejection passed. The result is limited to the seeded catalogue and is not a production precision/recall or latency measurement.
- CI #367's regex failure in the DAX source-column regression test was corrected in the follow-up commit and superseded by passing CI #368.
- No open pull requests or issues were found at this checkpoint.

### Acceptance boundary remains

Passing CI and Compose smoke do not establish a local Windows browser review, a real production-clock 08:07 Asia/Kolkata schedule tick, a finished/refreshed Power BI Desktop PBIX, a live OpenAI provider response, genuine portfolio screenshots/video, or public hosting. Phase 8 and production release therefore remain **in progress** until applicable evidence is captured.


## 2026-12-28 — Latest verified release checkpoint (commit 401f0fd)

- Current main commit: `401f0fd2b503dea616cd99cecd3f1ae22efccaf6`.
- [MetricGuard CI #371](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52279895083) passed on this commit; the test suite reported 100 passing tests and the integration workflow completed successfully.
- [Compose Runtime Smoke #86](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52279895149) passed on the same commit, including full-stack startup/readiness, accelerated Dagster schedule execution, protected API rejection and cleanup.
- Superseded runs #369/#370 and Runtime Smoke #84/#85 were cancelled; the final #371/#86 pair is authoritative for this commit.
- Dependency-audit limitation remains: PyPI-indexed dependencies had no known reported vulnerabilities, but the Git-sourced Pillow development build is not covered by pip-audit. Direct Pillow regression tests pass; complete Pillow advisory coverage is not claimed.
- Phase 8 remains open for local Windows/browser review, a real 08:07 Asia/Kolkata tick in a persistent runtime, Power BI Desktop PBIX authoring/refresh/reconciliation, optional live OpenAI validation, genuine portfolio capture, and hosted deployment only if explicitly chosen.
