"""Tests for distance math used in the fact builder."""

from src.transform.build_fact_trip_distance import haversine_km


def test_haversine_same_point_is_zero():
    """Same coordinates should produce zero distance."""
    assert haversine_km(52.52, 13.405, 52.52, 13.405) == 0.0


def test_haversine_returns_positive_for_different_points():
    """Different coordinates should produce a positive distance."""
    distance = haversine_km(52.52, 13.405, 48.8566, 2.3522)  # Berlin -> Paris
    assert distance > 0
