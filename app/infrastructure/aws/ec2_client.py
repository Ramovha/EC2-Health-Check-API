"""EC2 client adapter for AWS instance queries."""

from __future__ import annotations

from typing import Any, Dict

import boto3
from botocore.exceptions import ClientError

from app.domain.exceptions import HealthCheckFailed, InstanceNotFound


class Ec2Client:
    """Adapter for AWS EC2 API calls.

    Encapsulates boto3 EC2 client and provides methods for querying
    instance state and health status.
    """

    def __init__(self, region: str):
        """Initialize the EC2 client.

        Args:
            region: AWS region name.
        """
        self.region = region
        self._client = boto3.client("ec2", region_name=region)

    def get_instance_health(self, instance_id: str) -> Dict[str, str]:
        """Query instance state and derive health status.

        Args:
            instance_id: EC2 instance ID to query.

        Returns:
            Dictionary with keys: state, status_checks, health.

        Raises:
            InstanceNotFound: When the instance does not exist.
            HealthCheckFailed: When AWS API errors occur.
        """
        try:
            instances = self._client.describe_instances(InstanceIds=[instance_id])
        except ClientError as exc:
            error_code = exc.response.get("Error", {}).get("Code")
            if error_code == "InvalidInstanceID.NotFound":
                raise InstanceNotFound("Instance not found") from exc
            raise HealthCheckFailed("AWS API failure") from exc

        reservations = instances.get("Reservations", [])
        if not reservations or not reservations[0].get("Instances"):
            raise InstanceNotFound("Instance not found")

        instance = reservations[0]["Instances"][0]
        state = instance.get("State", {}).get("Name", "unknown")

        status_checks = "insufficient-data"
        if state == "running":
            status_checks = self._get_status_checks(instance_id)

        health = self._derive_health(state, status_checks)

        return {
            "state": state,
            "status_checks": status_checks,
            "health": health,
        }

    def _get_status_checks(self, instance_id: str) -> str:
        """Query instance status checks.

        Args:
            instance_id: EC2 instance ID to query.

        Returns:
            Status checks state: ok, failed, or insufficient-data.
        """
        try:
            response = self._client.describe_instance_status(
                InstanceIds=[instance_id],
                IncludeAllInstances=True,
            )
            statuses = response.get("InstanceStatuses", [])
            if statuses:
                return self._parse_status_checks(statuses[0])
        except ClientError as exc:
            raise HealthCheckFailed("AWS API failure") from exc

        return "insufficient-data"

    @staticmethod
    def _parse_status_checks(status_entry: Dict[str, Any]) -> str:
        """Parse EC2 status checks response.

        Args:
            status_entry: Single entry from InstanceStatuses.

        Returns:
            Combined status checks state.
        """
        instance_status = (
            status_entry.get("InstanceStatus", {}).get("Status")
        )
        system_status = status_entry.get("SystemStatus", {}).get("Status")

        if instance_status == "ok" and system_status == "ok":
            return "ok"
        if instance_status == "failed" or system_status == "failed":
            return "failed"
        if instance_status in {"initializing", "insufficient-data"}:
            return "insufficient-data"
        if system_status in {"initializing", "insufficient-data"}:
            return "insufficient-data"

        return "insufficient-data"

    @staticmethod
    def _derive_health(state: str, status_checks: str) -> str:
        """Derive human-readable health label.

        Args:
            state: EC2 instance state.
            status_checks: Combined status checks state.

        Returns:
            Human-readable health label.
        """
        if state == "running" and status_checks == "ok":
            return "healthy"
        if state == "running" and status_checks == "insufficient-data":
            return "initializing"
        if state == "running" and status_checks == "failed":
            return "unhealthy"
        if state == "stopped":
            return "stopped"
        if state == "terminated":
            return "terminated"

        return state
