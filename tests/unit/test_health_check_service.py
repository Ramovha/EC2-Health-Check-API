"""Unit tests for health check service and domain logic."""

from __future__ import annotations

import pytest

from app.application.services import HealthCheckService
from app.domain import HealthCheckResult
from app.domain.exceptions import HealthCheckFailed, InstanceNotFound
from app.infrastructure.logging import Logger
from conftest import MockEc2Client


@pytest.fixture()
def logger(tmp_path):
    """Provide a logger instance for testing.

    Args:
        tmp_path: pytest temporary directory.

    Returns:
        Logger instance.
    """
    return Logger(str(tmp_path / "test.log"))


@pytest.fixture()
def service(logger):
    """Provide a health check service with mock EC2 client.

    Args:
        logger: Logger fixture.

    Returns:
        HealthCheckService with mock EC2 client.
    """
    ec2_client = MockEc2Client()
    return HealthCheckService(ec2_client, logger)


def test_healthy_instance_returns_healthy(service):
    """Running instance with ok status should return healthy."""
    result = service.check_instance_health("i-012345")

    assert isinstance(result, HealthCheckResult)
    assert result.instance_id == "i-012345"
    assert result.state == "running"
    assert result.status_checks == "ok"
    assert result.health == "healthy"


def test_stopped_instance_returns_stopped(logger):
    """Stopped instance should return stopped status."""
    ec2_client = MockEc2Client(instance_state="stopped")
    service = HealthCheckService(ec2_client, logger)

    result = service.check_instance_health("i-012345")

    assert result.state == "stopped"
    assert result.health == "stopped"


def test_terminated_instance_returns_terminated(logger):
    """Terminated instance should return terminated status."""
    ec2_client = MockEc2Client(instance_state="terminated")
    service = HealthCheckService(ec2_client, logger)

    result = service.check_instance_health("i-012345")

    assert result.state == "terminated"
    assert result.health == "terminated"


def test_initializing_instance_returns_initializing(logger):
    """Running instance with insufficient-data should return initializing."""
    ec2_client = MockEc2Client(
        instance_state="running",
        status_checks="insufficient-data",
    )
    service = HealthCheckService(ec2_client, logger)

    result = service.check_instance_health("i-012345")

    assert result.health == "initializing"


def test_unhealthy_instance_returns_unhealthy(logger):
    """Running instance with failed checks should return unhealthy."""
    ec2_client = MockEc2Client(
        instance_state="running",
        status_checks="failed",
    )
    service = HealthCheckService(ec2_client, logger)

    result = service.check_instance_health("i-012345")

    assert result.health == "unhealthy"


def test_missing_instance_raises_not_found(logger):
    """Missing instance should raise InstanceNotFound."""
    ec2_client = MockEc2Client(instance_exists=False)
    service = HealthCheckService(ec2_client, logger)

    with pytest.raises(InstanceNotFound):
        service.check_instance_health("i-missing")
