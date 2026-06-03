"""Unit tests for the get_system_metrics helper."""
import pytest
from api.metrics import get_system_metrics


def test_metrics_keys():
    """Returned dict must contain all expected keys."""
    data = get_system_metrics()
    assert "cpu_percent" in data
    assert "memory_percent" in data
    assert "disk_percent" in data


def test_metrics_ranges():
    """All percentage values must be between 0 and 100."""
    data = get_system_metrics()
    assert 0 <= data["cpu_percent"] <= 100
    assert 0 <= data["memory_percent"] <= 100
    assert 0 <= data["disk_percent"] <= 100


def test_memory_gb_positive():
    """Memory usage in GB must be positive."""
    data = get_system_metrics()
    assert data["memory_used_gb"] >= 0
    assert data["memory_total_gb"] > 0
