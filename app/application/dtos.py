"""Data Transfer Objects for the application layer."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone


@dataclass
class HealthCheckResponseDto:
    """DTO for health check API response.

    Attributes:
        instance_id: EC2 instance ID.
        state: EC2 instance state.
        status_code: Status checks result.
        health: Human-readable health status.
        timestamp: ISO 8601 formatted timestamp.
    """

    instance_id: str
    state: str
    status_code: str
    health: str
    timestamp: str

    @staticmethod
    def from_result(instance_id: str, state: str, status_code: str, health: str) -> HealthCheckResponseDto:
        """Create DTO from health check result components.

        Args:
            instance_id: EC2 instance ID.
            state: EC2 instance state.
            status_code: Status checks result.
            health: Human-readable health status.

        Returns:
            HealthCheckResponseDto with current timestamp.
        """
        return HealthCheckResponseDto(
            instance_id=instance_id,
            state=state,
            status_code=status_code,
            health=health,
            timestamp=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        )

    def to_dict(self) -> dict:
        """Convert DTO to dictionary for JSON serialization.

        Returns:
            Dictionary representation of the DTO.
        """
        return asdict(self)
