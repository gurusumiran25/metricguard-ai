# MetricGuard AI — Release acceptance checkpoint (2026-12-27)

## Verified repository evidence

- GitHub Actions [run #284](https://github.com/gurusumiran25/metricguard-ai/actions/runs/52134746666) completed successfully on commit `bf44cbec6038682bf23ce8f83a77ecd7859de3c1`.
- The `test-and-integration` job completed all 45 steps successfully.
- The workflow verified editable package installation, built and inspected the distributable Python wheel, initialized PostgreSQL, ran unit tests, imported API and Dagster definitions, validated Compose security, bootstrapped the local environment, generated a deterministic batch, verified transactional/idempotent ingestion, built and tested dbt models, exercised clean and fault-injection scenarios, and smoke-tested API quality endpoints.
- The `metricguard-python-wheel` artifact was uploaded successfully (artifact ID `17986221664`; SHA-256 `865da1b7c545e4d49b34d2392f46cb1c3eb33fb2867a5398a9af77e9ae70277d`).
- The `metricguard-fault-evaluation` artifact was uploaded successfully (artifact ID `17986011918`).
- Both artifacts were unexpired when checked and have a stated retention expiry of 2027-01-26 UTC.
- CI #283 was cancelled because the newer #284 run superseded it; #284 is the successful verification for the latest `main` commit at this checkpoint.

## Acceptance boundary

CI #284 verifies repository automation and the recorded build/test steps. It does not prove a local Windows Docker/browser session, a daemon-triggered automatic 08:07 Asia/Kolkata Dagster tick, a Power BI Desktop PBIX, live OpenAI provider behaviour, public hosting, or genuine portfolio screenshots/video.

## Remaining Phase 8 acceptance gates

1. Local Docker Compose startup and browser-level dashboard review.
2. Evidence of a genuinely automatic Dagster 08:07 Asia/Kolkata schedule tick.
3. Power BI Desktop report authoring, refresh and KPI reconciliation; the repository starter kit is not a PBIX.
4. Optional live OpenAI copilot validation with a key configured locally; never commit or share the key.
5. Genuine portfolio screenshots/demo capture and final case-study evidence.
6. Hosted deployment and deployed smoke checks, if public production hosting is pursued.

Do not mark Phase 8 or production release complete until the applicable evidence exists. The next CI run will verify this checkpoint document, not the external runtime gates.
