-- M02, read-only PostgreSQL definitions for an ISOLATED, migrated IntakeFlow database.
-- Review and apply manually after `alembic upgrade head`; do not use against customer data.
-- Time-storage contract: all TIMESTAMP WITHOUT TIME ZONE columns are UTC-naive.
-- Day-only deadlines use Asia/Kuala_Lumpur; stage durations use exact elapsed UTC seconds.

CREATE OR REPLACE VIEW v_case_stage_age AS
SELECT c.code AS case_code, s.name AS stage_name, c.stage_started_at AS entered_at_utc,
       CASE WHEN c.stage_started_at <= (now() AT TIME ZONE 'UTC')
            THEN floor(extract(epoch FROM ((now() AT TIME ZONE 'UTC') - c.stage_started_at)) / 86400)::integer
            ELSE NULL END AS elapsed_whole_days_in_stage
FROM cases c JOIN stages s ON s.id = c.stage_id;

CREATE OR REPLACE VIEW v_open_overdue_followups AS
SELECT c.code AS case_code, f.id AS task_id, f.due_date,
       ((now() AT TIME ZONE 'Asia/Kuala_Lumpur')::date - f.due_date) AS overdue_local_calendar_days
FROM followup_tasks f JOIN cases c ON c.id = f.case_id
WHERE f.completed_at IS NULL
  AND f.due_date < (now() AT TIME ZONE 'Asia/Kuala_Lumpur')::date;

CREATE OR REPLACE VIEW v_stage_exit_events AS
SELECT c.code AS case_code, e.id AS event_id, e.happened_at AS exited_at_utc,
       e.payload_json::jsonb ->> 'from_stage' AS previous_stage,
       e.payload_json::jsonb ->> 'to_stage' AS next_stage,
       COALESCE((e.payload_json::jsonb ->> 'elapsed_seconds')::numeric / 86400,
                (e.payload_json::jsonb ->> 'elapsed_days')::numeric) AS elapsed_days
FROM case_events e JOIN cases c ON c.id = e.case_id
WHERE e.event_type='stage_changed';

CREATE OR REPLACE VIEW v_stage_duration_distribution AS
SELECT previous_stage AS stage_name,
       count(elapsed_days)::integer AS observations,
       round(percentile_cont(0.5) WITHIN GROUP (ORDER BY elapsed_days)::numeric, 3) AS median_days,
       round(min(elapsed_days), 3) AS min_days,
       round(max(elapsed_days), 3) AS max_days
FROM v_stage_exit_events
WHERE elapsed_days >= 0
GROUP BY previous_stage;

CREATE OR REPLACE VIEW v_document_corrections AS
SELECT c.code AS case_code, e.happened_at AS occurred_at_utc,
       e.payload_json::jsonb ->> 'document' AS document_type,
       NULLIF(e.payload_json::jsonb ->> 'correction_reason', '') AS correction_reason
FROM case_events e JOIN cases c ON c.id = e.case_id
WHERE e.event_type='document_status_changed'
  AND e.payload_json::jsonb ->> 'new_status'='correction';

CREATE OR REPLACE VIEW v_current_document_status_frequency AS
SELECT label AS document_type, count(*)::integer AS requirements,
       count(*) FILTER (WHERE status='missing')::integer AS missing,
       count(*) FILTER (WHERE status='received')::integer AS received,
       count(*) FILTER (WHERE status='correction')::integer AS correction,
       count(*) FILTER (WHERE status='verified')::integer AS verified
FROM document_requirements GROUP BY label;

CREATE OR REPLACE VIEW v_staff_workload AS
SELECT st.id AS staff_id, st.display_name AS assigned_staff,
       count(c.id)::integer AS active_cases
FROM staff st LEFT JOIN cases c ON c.assigned_staff_id = st.id
  AND c.stage_id IN (SELECT id FROM stages WHERE name <> 'Completed')
GROUP BY st.id, st.display_name
UNION ALL
SELECT NULL::integer AS staff_id, 'Unassigned'::varchar AS assigned_staff,
       count(c.id)::integer AS active_cases
FROM cases c JOIN stages s ON s.id = c.stage_id
WHERE c.assigned_staff_id IS NULL AND s.name <> 'Completed'
HAVING count(c.id) > 0;

-- No partner ranking or causal delay labels: data discovery and sample review are pending.
-- Repeated stage exits after reopening are separate observations, not duplicate students.
