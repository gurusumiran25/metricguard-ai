# MetricGuard AI Power BI project

Open `MetricGuard_AI.pbip` in Power BI Desktop. The Import-mode semantic model connects to PostgreSQL at `localhost:5432`, database `metricguard`. Configure credentials in Power BI credential manager; no secrets are stored here.

## Source-controlled report contents

The PBIP project includes:
- Nine semantic-model tables and nine PostgreSQL-backed M partitions.
- Four report pages: Executive Overview, Sales Performance, Data Trust, and Incident Operations.
- Fifteen authored, data-bound visual definitions across those pages, including KPI cards, a revenue trend, sales breakdowns, trust/quality views, and incident operations tables.
- Fourteen or more DAX measures and eight single-direction relationships.

The repository validator checks the PBIP/PBIR/TMDL structure, page and visual counts, visual schema references, and field projections. The CI workflow runs this validator.

## Acceptance boundary

This is a source-controlled PBIP project, **not a validated PBIX or a production-published Power BI report**. The JSON/TMDL definitions and their bindings pass repository-level structural checks, but Power BI Desktop has not yet opened and rendered the report in this environment. The following remain external acceptance checks:
1. Open `MetricGuard_AI.pbip` in Power BI Desktop and resolve any Desktop compatibility prompts.
2. Configure PostgreSQL credentials and refresh all nine model tables.
3. Confirm the four pages render and reconcile key measures (especially Net Revenue = successful payments minus successful refunds) against the API/dbt outputs.
4. Save a PBIX only after the refresh and reconciliation pass; do not commit credentials or local connection secrets.
