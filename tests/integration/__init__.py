"""Integration tests for API endpoints."""

from __future__ import annotations

import pytest

from conftest import MockEc2Client


def test_health_endpoint_returns_200_with_valid_request(
    flask_client, monkeypatch
):
    """Valid request should return 200 with health data."""
    mock_client = MockEc2Client(
        instance_state="running",
        status_checks="ok",
    )
    monkeypatch.setattr(
        "app.application.services.Ec2Client",
        lambda *_args, **_kwargs: mock_client,
    )

    response = flask_client.get(
        "/api/health/i-012345",
        headers={"X-API-Key": "test-key-1"},
    )

    assert response.status_code == 200
    data = response.get_json()
    assert data["instance_id"] == "i-012345"
    assert data["state"] == "running"
    assert data["status_code"] == "ok"
    assert data["health"] == "healthy"
    assert "timestamp" in data


def test_health_endpoint_returns_401_without_api_key(flask_client):
    """Missing API key should return 401."""
    response = flask_client.get("/api/health/i-012345")

    assert response.status_code == 401
    assert response.get_json() == {"error": "Unauthorized"}


def test_health_endpoint_returns_401_with_invalid_api_key(flask_client):
    """Invalid API key should return 401."""
    response = flask_client.get(
        "/api/health/i-012345",
        headers={"X-API-Key": "invalid-key"},
    )

    assert response.status_code == 401
    assert response.get_json() == {"error": "Unauthorized"}


def test_health_endpoint_returns_404_for_missing_instance(
    flask_client, monkeypatch
):
    """Missing instance should return 404."""
    mock_client = MockEc2Client(instance_exists=False)
    monkeypatch.setattr(
        "app.application.services.Ec2Client",
        lambda *_args, **_kwargs: mock_client,
    )

    response = flask_client.get(
        "/api/health/i-missing",
        headers={"X-API-Key": "test-key-1"},
    )

    assert response.status_code == 404
    assert response.get_json() == {"error": "Instance not found"}


def test_health_endpoint_logs_successful_request(
    flask_client, monkeypatch, temp_env
):
    """Successful requests should be logged."""
    mock_client = MockEc2Client()
    monkeypatch.setattr(
        "app.application.services.Ec2Client",
        lambda *_args, **_kwargs: mock_client,
    )

    flask_client.get(
        "/api/health/i-012345",
        headers={"X-API-Key": "test-key-1"},
    )

    log_file = temp_env["log_file"]
    log_contents = log_file.read_text(encoding="utf-8")
    assert "Status: 200" in log_contents
    assert "Result: healthy" in log_contents


def test_health_endpoint_logs_failed_authentication(
    flask_client, temp_env
):
    """Failed authentication should be logged."""
    flask_client.get("/api/health/i-012345")

    log_file = temp_env["log_file"]
    log_contents = log_file.read_text(encoding="utf-8")
    assert "Status: 401" in log_contents
    assert "Error: Unauthorized" in log_contents


def test_health_endpoint_logs_missing_instance(
    flask_client, monkeypatch, temp_env
):
    """Missing instances should be logged."""
    mock_client = MockEc2Client(instance_exists=False)
    monkeypatch.setattr(
        "app.application.services.Ec2Client",
        lambda *_args, **_kwargs: mock_client,
    )

    flask_client.get(
        "/api/health/i-missing",
        headers={"X-API-Key": "test-key-1"},
    )

    log_file = temp_env["log_file"]
    log_contents = log_file.read_text(encoding="utf-8")
    assert "Status: 404" in log_contents
    assert "Error: Instance not found" in log_contents


def test_multiple_valid_api_keys_are_accepted(
    flask_client, monkeypatch
):
    """Multiple configured API keys should be accepted."""
    mock_client = MockEc2Client()
    monkeypatch.setattr(
        "app.application.services.Ec2Client",
        lambda *_args, **_kwargs: mock_client,
    )

    response1 = flask_client.get(
        "/api/health/i-012345",
        headers={"X-API-Key": "test-key-1"},
    )
    response2 = flask_client.get(
        "/api/health/i-012345",
        headers={"X-API-Key": "test-key-2"},
    )

    assert response1.status_code == 200
    assert response2.status_code == 200
