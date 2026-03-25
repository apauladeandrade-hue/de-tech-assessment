-- Basic quality checks for warehouse tables.

-- 1) Null key checks.
SELECT COUNT(*) AS null_organization_id
FROM fct_vehicle_period_distance
WHERE organization_id IS NULL;

SELECT COUNT(*) AS null_vehicle_id
FROM fct_vehicle_period_distance
WHERE vehicle_id IS NULL;

SELECT COUNT(*) AS null_operating_period_id
FROM fct_vehicle_period_distance
WHERE operating_period_id IS NULL;

-- 2) Distance should not be negative.
SELECT COUNT(*) AS negative_distance_rows
FROM fct_vehicle_period_distance
WHERE distance_km < 0;
