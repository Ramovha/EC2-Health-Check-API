"""Domain layer exceptions."""

from __future__ import annotations


class DomainException(Exception):
    """Base exception for domain layer errors."""


class InstanceNotFound(DomainException):
    """Raised when an EC2 instance cannot be found."""


class HealthCheckFailed(DomainException):
    """Raised when a health check operation fails."""
