-- Stage raw vehicle position records.
-- Expected fields from metadata:
-- event, on, at, organization_id, data.id, data.location.lat, data.location.lng, data.location.at
SELECT *
FROM dim_vehicle;
