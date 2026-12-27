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
