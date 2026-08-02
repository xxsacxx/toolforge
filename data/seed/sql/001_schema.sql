-- Toolforge Week 1 schema: failures the agent can see via MCP.

CREATE TABLE IF NOT EXISTS job_failures (
    id              BIGSERIAL PRIMARY KEY,
    job_name        TEXT NOT NULL,
    step            TEXT NOT NULL,
    environment     TEXT NOT NULL DEFAULT 'local',
    status          TEXT NOT NULL DEFAULT 'failed',
    error_code      TEXT,
    error_message   TEXT NOT NULL,
    log_uri         TEXT,
    touched_tables  TEXT[] NOT NULL DEFAULT '{}',
    failed_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_job_failures_failed_at ON job_failures (failed_at DESC);
CREATE INDEX IF NOT EXISTS idx_job_failures_job_name ON job_failures (job_name);

-- Placeholders for later weeks (context pack / memory / approvals).
CREATE TABLE IF NOT EXISTS context_packs (
    id              BIGSERIAL PRIMARY KEY,
    failure_id      BIGINT REFERENCES job_failures (id),
    run_id          UUID NOT NULL UNIQUE,
    pack_json       JSONB NOT NULL DEFAULT '{}'::jsonb,
    status          TEXT NOT NULL DEFAULT 'pending',
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS tool_audit (
    id              BIGSERIAL PRIMARY KEY,
    run_id          TEXT,
    tool_name       TEXT NOT NULL,
    arguments       JSONB NOT NULL DEFAULT '{}'::jsonb,
    result_preview  TEXT,
    ok              BOOLEAN NOT NULL DEFAULT TRUE,
    latency_ms      INTEGER,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
