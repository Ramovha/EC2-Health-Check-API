"""Shared test utilities and fixtures."""

from __future__ import annotations

import os
import sys
from typing import Any, Dict
from unittest.mock import MagicMock, patch

import pytest

from app.domain.exceptions import InstanceNotFound


@pytest.fixture(scope="function")
def temp_env(tmp_path, monkeypatch):
    """Fixture that sets up temporary environment for testing.

    Args:
        tmp_path: pytest temporary directory.
        monkeypatch: pytest monkeypatch fixture.

    Returns:
        Dictionary with temporary paths and environment setup.
    """
    log_file = tmp_path / "test_api.log"

    monkeypatch.setenv("VALID_API_KEYS", "test-key-1,test-key-2")
    monkeypatch.setenv("AWS_REGION", "us-east-1")
    monkeypatch.setenv("LOG_FILE", str(log_file))

    return {
        "log_file": log_file,
        "log_dir": tmp_path,
    }


@pytest.fixture(scope="function")
def mock_ec2_client():
    """Fixture that provides a mock EC2 client.

    Returns:
        Mock Ec2Client instance.
    """
    mock = MagicMock()
    mock.get_instance_health.return_value = {
        "state": "running",
        "status_checks": "ok",
        "health": "healthy",
    }
    return mock


@pytest.fixture(scope="function")
def flask_app(temp_env, mock_ec2_client):
    """Fixture that creates a Flask test app with mocked EC2 client.

    Args:
        temp_env: Temporary environment fixture.
        mock_ec2_client: Mock EC2 client fixture.

    Returns:
        Flask application instance for testing.
    """
    # Remove cached app module to force fresh import
    for module in list(sys.modules.keys()):
        if module.startswith("app"):
            del sys.modules[module]

    with patch("app.infrastructure.aws.Ec2Client", return_value=mock_ec2_client):
        from app.main import create_app

        app = create_app()
        app.config["TESTING"] = True
    return app


@pytest.fixture(scope="function")
def flask_client(flask_app):
    """Fixture that creates a Flask test client.

    Args:
        flask_app: Flask application fixture.

    Returns:
        Test client for making requests to the app.
    """
    return flask_app.test_client()


class MockEc2Client:
    """Mock EC2 client for testing without AWS API calls."""

    def __init__(
        self,
        instance_state: str = "running",
        status_checks: str = "ok",
        instance_exists: bool = True,
    ):
        """Initialize mock EC2 client.

        Args:
            instance_state: Mock instance state.
            status_checks: Mock status checks result.
            instance_exists: Whether instance exists.
        """
        self.instance_state = instance_state
        self.status_checks = status_checks
        self.instance_exists = instance_exists

    def get_instance_health(self, instance_id: str) -> Dict[str, str]:
        """Mock get_instance_health method.

        Args:
            instance_id: Instance ID to check.

        Returns:
            Dictionary with health data.

        Raises:
            InstanceNotFound: When instance_exists is False.
        """
        from app.infrastructure.aws import Ec2Client

        if not self.instance_exists:
            raise InstanceNotFound("Instance not found")

        health = Ec2Client._derive_health(self.instance_state, self.status_checks)

        return {
            "state": self.instance_state,
            "status_checks": self.status_checks,
            "health": health,
        }
