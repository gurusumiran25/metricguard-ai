CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS ops;

CREATE TABLE IF NOT EXISTS ops.ingestion_batches (
    batch_id BIGSERIAL PRIMARY KEY,
    business_date DATE NOT NULL,
    scenario TEXT NOT NULL,
    seed INTEGER NOT NULL CHECK (seed >= 0),
    content_sha256 CHAR(64) NOT NULL,
    synthetic BOOLEAN NOT NULL DEFAULT TRUE,
    status TEXT NOT NULL CHECK (status IN ('loaded', 'replaced')),
    row_counts JSONB NOT NULL DEFAULT '{}'::jsonb,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    loaded_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (business_date, scenario, seed)
);

CREATE TABLE IF NOT EXISTS raw.source_records (
    batch_id BIGINT NOT NULL REFERENCES ops.ingestion_batches(batch_id) ON DELETE CASCADE,
    domain TEXT NOT NULL CHECK (domain IN ('products','customers','orders','payments','refunds','web_events')),
    record_id TEXT NOT NULL,
    payload JSONB NOT NULL,
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (batch_id, domain, record_id)
);

CREATE INDEX IF NOT EXISTS ix_source_records_domain ON raw.source_records(domain);
CREATE INDEX IF NOT EXISTS ix_ingestion_batches_date ON ops.ingestion_batches(business_date);
