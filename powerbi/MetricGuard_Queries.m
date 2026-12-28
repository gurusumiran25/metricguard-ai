// MetricGuard AI — Power Query M source pack
// Source reference only: create each shared query below as a separate blank query in Power BI Desktop.
// Configure PostgreSQL credentials in Power BI's credential manager; no secrets belong here.
section MetricGuard;

shared KPI =
    PostgreSQL.Database("localhost:5432", "metricguard"){[Schema="analytics_gold", Item="mart_daily_kpis"]}[Data];

shared Category_Sales =
    PostgreSQL.Database("localhost:5432", "metricguard"){[Schema="analytics_gold", Item="mart_sales_by_category"]}[Data];

shared City_Sales =
    PostgreSQL.Database("localhost:5432", "metricguard"){[Schema="analytics_gold", Item="mart_sales_by_city"]}[Data];

shared Orders =
    PostgreSQL.Database("localhost:5432", "metricguard"){[Schema="analytics_gold", Item="fct_orders"]}[Data];

shared Payments =
    PostgreSQL.Database("localhost:5432", "metricguard"){[Schema="analytics_gold", Item="fct_payments"]}[Data];

shared Refunds =
    PostgreSQL.Database("localhost:5432", "metricguard"){[Schema="analytics_gold", Item="fct_refunds"]}[Data];

shared Evaluations =
    PostgreSQL.Database("localhost:5432", "metricguard"){[Schema="quality", Item="evaluation_runs"]}[Data];

shared Checks =
    PostgreSQL.Database("localhost:5432", "metricguard"){[Schema="quality", Item="check_results"]}[Data];

shared Incidents =
    PostgreSQL.Database("localhost:5432", "metricguard"){[Schema="incidents", Item="incident_records"]}[Data];
