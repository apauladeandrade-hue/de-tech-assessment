-- Stage raw operating period records.
-- Expected fields from metadata:
-- event, on, at, organization_id, data.id, data.start, data.finish
SELECT *
FROM dim_operating_period;
