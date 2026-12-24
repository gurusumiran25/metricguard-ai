CREATE TABLE IF NOT EXISTS ops.pipeline_runs (
    run_id TEXT PRIMARY KEY,
    job_name TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('running','succeeded','failed')),
    started_at TIMESTAMPTZ,
    finished_at TIMESTAMPTZ,
    failed_step TEXT,
    error TEXT,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CHECK (finished_at IS NULL OR started_at IS NULL OR finished_at >= started_at)
);
CREATE INDEX IF NOT EXISTS ix_pipeline_runs_started_at ON ops.pipeline_runs(started_at DESC);
CREATE INDEX IF NOT EXISTS ix_pipeline_runs_status ON ops.pipeline_runs(status);
