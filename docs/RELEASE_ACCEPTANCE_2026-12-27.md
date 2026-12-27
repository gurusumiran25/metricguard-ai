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

## Acceptance boundary

The CI and Compose runtime workflows verify repository automation and integrated container startup in GitHub Actions. They do not prove a local Windows browser session, a daemon-triggered automatic 08:07 Asia/Kolkata Dagster tick, a Power BI Desktop PBIX, live OpenAI provider behaviour, public hosting, or genuine portfolio screenshots/video.

## Remaining Phase 8 acceptance gates

1. Local Windows Docker/browser review and confirmation of dashboard usability with the user's local environment.
2. Evidence of a genuinely automatic Dagster 08:07 Asia/Kolkata schedule tick (not merely the schedule definition or Dagster webserver responding).
3. Power BI Desktop report authoring, refresh and KPI reconciliation; the repository starter kit is not a PBIX.
4. Optional live OpenAI copilot validation with a key configured locally; never commit or share the key.
5. Genuine portfolio screenshots/demo capture and final case-study evidence.
6. Hosted deployment and deployed smoke checks, if public production hosting is pursued.

Do not mark Phase 8 or production release complete until the applicable evidence exists. The next automation milestone is to capture a real Dagster daemon schedule tick without misrepresenting an HTTP or unit-test check as a scheduled execution.
