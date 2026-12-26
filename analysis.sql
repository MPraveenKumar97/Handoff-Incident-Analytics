-- Rebuild incident grain. A reassignment counter is cumulative, so never sum it across updates.
CREATE TABLE incidents AS
WITH ranked AS (
  SELECT *,
    ROW_NUMBER() OVER (
      PARTITION BY number ORDER BY sys_mod_count DESC, sys_updated_at DESC, rowid DESC
    ) AS latest,
    COUNT(*) OVER (PARTITION BY number) AS updates
  FROM events
)
SELECT number, incident_state, updates, opened_at, resolved_at, closed_at,
       priority, COALESCE(category, 'Unknown') AS category, contact_type,
       reassignment_count AS moves, reopen_count AS reopens,
       CASE WHEN reassignment_count >= 3 THEN '3+' ELSE CAST(reassignment_count AS TEXT) END AS band,
       CAST((strftime('%s',resolved_at)-strftime('%s',opened_at))/60 AS INTEGER) AS resolution_min,
       CAST((strftime('%s',closed_at)-strftime('%s',opened_at))/60 AS INTEGER) AS closure_min
FROM ranked WHERE latest=1;
CREATE UNIQUE INDEX unique_ticket ON incidents(number);

-- Illustrative service target only. Missing durations stay out of its denominator.
CREATE VIEW handoffs AS
SELECT band, COUNT(*) AS tickets, COUNT(resolution_min) AS measured,
       COUNT(*)-COUNT(resolution_min) AS missing,
       SUM(CASE WHEN reopens>0 THEN 1 ELSE 0 END) AS reopened,
       SUM(resolution_min>1440) AS over_24h,
       ROUND(100.0*SUM(resolution_min>1440)/COUNT(resolution_min),1) AS over_24h_pct
FROM incidents GROUP BY band ORDER BY band;

-- Retrospective process rule. Flag at the first observed second reassignment.
-- Uses only the running counter to trigger, never the final duration.
CREATE VIEW review_queue AS
WITH triggers AS (
 SELECT number, sys_updated_at, priority, category, reassignment_count,
 ROW_NUMBER() OVER (PARTITION BY number ORDER BY sys_mod_count, sys_updated_at, rowid) AS seq
 FROM events WHERE reassignment_count>=2 AND incident_state IN ('New','Active','Awaiting Evidence','Awaiting Problem','Awaiting User Info','Awaiting Vendor')
 AND strftime('%s',sys_updated_at)-strftime('%s',opened_at) BETWEEN 0 AND 86399
)
SELECT number, sys_updated_at AS observed_at, priority, COALESCE(category,'Unknown') AS category,
       reassignment_count, 'Check ownership and document next step' AS action
FROM triggers WHERE seq=1;
