"""Tests for authentication and authorization."""

import pytest
from starlette.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_endpoint():
    """Test health endpoint returns 200."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_unauthorized_access_to_protected_endpoints():
    """Test that protected endpoints return 401 without auth."""
    # Test profile endpoint
    response = client.get("/api/profile")
    assert response.status_code == 401  # Missing auth header

    # Test health conditions endpoint
    response = client.get("/api/health/conditions")
    assert response.status_code == 401  # Missing auth header

    # Test foods endpoint
    response = client.get("/api/foods/search?q=apple")
    assert response.status_code == 401  # Missing auth header

    # Test meals endpoint
    response = client.get("/api/meals/today")
    assert response.status_code == 401  # Missing auth header

    # Test exercise endpoint
    response = client.get("/api/exercise/recommendations")
    assert response.status_code == 401  # Missing auth header


@pytest.mark.skip(reason="Requires mocking Supabase which is complex in test environment")
def test_invalid_token_returns_error():
    """Test that invalid token returns error - skipped due to requiring Supabase mock."""
    pass