"""Domain entities and value objects."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class HealthCheckResult:
    """Immutable value object representing EC2 health status.

    Attributes:
        instance_id: EC2 instance ID.
        state: EC2 instance state (running, stopped, terminated, etc.).
        status_checks: Combined status checks (ok, failed, insufficient-data).
        health: Human-readable health label (healthy, unhealthy, initializing, etc.).
    """

    instance_id: str
    state: str
    status_checks: str
    health: str
