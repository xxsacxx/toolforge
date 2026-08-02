-- Seeded incident for Week 1 Friday demo.

INSERT INTO job_failures (
    job_name,
    step,
    environment,
    status,
    error_code,
    error_message,
    log_uri,
    touched_tables,
    failed_at
) VALUES (
    'etl_payments_daily',
    'load',
    'local',
    'failed',
    'NULL_SPIKE',
    'Load aborted: null rate on payments.amount exceeded threshold (12.4% > 1.0%) after vendor schema change',
    'seed://logs/etl_payments_daily_20260729.log',
    ARRAY['stg_payments', 'fct_payments'],
    TIMESTAMPTZ '2026-07-29 18:42:11+00'
);
