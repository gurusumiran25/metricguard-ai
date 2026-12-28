# MetricGuard AI Power BI project

Open `MetricGuard_AI.pbip` in Power BI Desktop. The Import-mode semantic model connects to PostgreSQL at `localhost:5432`, database `metricguard`. Configure credentials in Power BI credential manager; no secrets are stored here.

The project contains nine governed model tables, batch-safe executive measures, single-direction batch relationships, and four page shells: Executive Overview, Sales Performance, Data Trust, and Incident Operations.

**Acceptance boundary:** This is a source-controlled PBIP scaffold, not a validated PBIX. Visuals, Desktop open/refresh, theme application, and reconciliation still require Power BI Desktop validation. JSON/TMDL source definitions have not yet been parsed by Power BI Desktop in this environment.
