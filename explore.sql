-- Run each SELECT in the included SQLite database.
SELECT COUNT(*) AS event_rows, COUNT(DISTINCT number) AS tickets FROM events;

SELECT * FROM handoffs ORDER BY band;

-- Repeat the comparison inside the largest priority group.
SELECT band, COUNT(*) AS tickets, COUNT(resolution_min) AS measured,
       ROUND(100.0 * SUM(resolution_min > 1440) / COUNT(resolution_min), 1) AS over_24h_pct
FROM incidents WHERE priority = '3 - Moderate' GROUP BY band ORDER BY band;

-- Use final resolution only to score the earlier decision.
WITH scored AS (
 SELECT i.number, CASE WHEN i.resolved_at IS NULL OR q.observed_at >= i.resolved_at
     THEN 'Unscored' WHEN i.resolution_min > 1440 THEN 'Over 24h'
     ELSE 'Within 24h' END AS outcome
 FROM review_queue q JOIN incidents i USING(number)
)
SELECT outcome, COUNT(*) AS cases FROM scored GROUP BY outcome;
