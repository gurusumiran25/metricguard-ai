ALTER TABLE ops.ingestion_batches ADD COLUMN IF NOT EXISTS metadata JSONB NOT NULL DEFAULT '{}'::jsonb;
CREATE SCHEMA IF NOT EXISTS quality;
CREATE SCHEMA IF NOT EXISTS incidents;
CREATE TABLE IF NOT EXISTS quality.evaluation_runs (
 evaluation_id BIGSERIAL PRIMARY KEY, batch_id BIGINT NOT NULL REFERENCES ops.ingestion_batches(batch_id) ON DELETE CASCADE,
 trust_score NUMERIC(5,2) NOT NULL CHECK(trust_score BETWEEN 0 AND 100),
 trust_state TEXT NOT NULL CHECK(trust_state IN ('Healthy','At Risk','Untrusted')),
 check_count INTEGER NOT NULL, failed_count INTEGER NOT NULL, evaluated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), UNIQUE(batch_id));
CREATE TABLE IF NOT EXISTS quality.check_results (
 check_id BIGSERIAL PRIMARY KEY, evaluation_id BIGINT NOT NULL REFERENCES quality.evaluation_runs(evaluation_id) ON DELETE CASCADE,
 check_key TEXT NOT NULL, severity TEXT NOT NULL CHECK(severity IN ('info','warning','critical')),
 passed BOOLEAN NOT NULL, observed_value JSONB NOT NULL DEFAULT '{}'::jsonb, message TEXT NOT NULL,
 created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), UNIQUE(evaluation_id,check_key));
CREATE TABLE IF NOT EXISTS incidents.incident_records (
 incident_id BIGSERIAL PRIMARY KEY, batch_id BIGINT NOT NULL REFERENCES ops.ingestion_batches(batch_id) ON DELETE CASCADE,
 check_key TEXT NOT NULL, title TEXT NOT NULL, severity TEXT NOT NULL CHECK(severity IN ('low','medium','high','critical')),
 status TEXT NOT NULL DEFAULT 'open' CHECK(status IN ('open','acknowledged','resolved')),
 affected_assets JSONB NOT NULL DEFAULT '[]'::jsonb, evidence JSONB NOT NULL DEFAULT '{}'::jsonb,
 first_seen_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), last_seen_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
 resolved_at TIMESTAMPTZ, UNIQUE(batch_id,check_key));
