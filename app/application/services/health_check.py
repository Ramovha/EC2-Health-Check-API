"""Health check service - orchestrates domain and infrastructure."""

from __future__ import annotations

from typing import TYPE_CHECKING

from app.domain import HealthCheckResult
from app.domain.exceptions import HealthCheckFailed, InstanceNotFound
from app.infrastructure.aws import Ec2Client

if TYPE_CHECKING:
    from app.infrastructure.logging import Logger


class HealthCheckService:
    """Service for performing EC2 health checks.

    Coordinates between infrastructure layer (EC2 client) and domain
    entities to determine instance health status.
    """

    def __init__(self, ec2_client: Ec2Client, logger: Logger):
        """Initialize the health check service.

        Args:
            ec2_client: AWS EC2 client for querying instance state.
            logger: Logger for recording operations.
        """
        self.ec2_client = ec2_client
        self.logger = logger

    def check_instance_health(
        self,
        instance_id: str,
    ) -> HealthCheckResult:
        """Check the health status of an EC2 instance.

        Args:
            instance_id: EC2 instance ID to check.

        Returns:
            HealthCheckResult with current instance health status.

        Raises:
            InstanceNotFound: When the instance does not exist.
            HealthCheckFailed: When the health check operation fails.
        """
        try:
            health_data = self.ec2_client.get_instance_health(instance_id)
        except InstanceNotFound as e:
            raise
        except HealthCheckFailed as e:
            raise
        except Exception as exc:
            self.logger.error(f"Health check failed for {instance_id}: {exc}")
            raise HealthCheckFailed(
                f"Failed to check health for {instance_id}"
            ) from exc

        result = HealthCheckResult(
            instance_id=instance_id,
            state=health_data["state"],
            status_checks=health_data["status_checks"],
            health=health_data["health"],
        )
        return result
