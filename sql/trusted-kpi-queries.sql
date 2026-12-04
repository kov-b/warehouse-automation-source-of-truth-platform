-- Trusted KPI query logic for consumer analytics
-- Source table assumption: silver.events_clean

-- KPI 1: Total throughput units
SELECT
  SUM(units) AS total_throughput_units
FROM silver.events_clean;

-- KPI 2: Defect rate
SELECT
  ROUND(
    SUM(CASE WHEN event_type = 'defect_event' THEN 1 ELSE 0 END)::decimal
    / NULLIF(COUNT(*), 0),
    4
  ) AS defect_rate
FROM silver.events_clean;

-- KPI 3: Downtime event rate
SELECT
  ROUND(
    SUM(CASE WHEN event_type IN ('downtime_start', 'downtime_end') THEN 1 ELSE 0 END)::decimal
    / NULLIF(COUNT(*), 0),
    4
  ) AS downtime_event_rate
FROM silver.events_clean;

-- Daily line KPI mart (consumer-ready aggregate)
SELECT
  event_date,
  facility_id,
  line_id,
  SUM(units) AS throughput_units,
  SUM(CASE WHEN event_type = 'defect_event' THEN 1 ELSE 0 END) AS defect_events,
  SUM(CASE WHEN event_type IN ('downtime_start', 'downtime_end') THEN 1 ELSE 0 END) AS downtime_events,
  COUNT(*) AS total_events,
  ROUND(
    SUM(CASE WHEN event_type = 'defect_event' THEN 1 ELSE 0 END)::decimal
    / NULLIF(COUNT(*), 0),
    4
  ) AS defect_rate
FROM silver.events_clean
GROUP BY 1, 2, 3
ORDER BY 1, 2, 3;
