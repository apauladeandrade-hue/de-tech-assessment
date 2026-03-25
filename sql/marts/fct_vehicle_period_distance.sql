-- Fact table for distance by vehicle and operating period.
SELECT
    organization_id,
    vehicle_id,
    operating_period_id,
    distance_km
FROM fct_vehicle_period_distance;
