"""Flask application factory and entry point."""

from __future__ import annotations

from flask import Flask

from app.api import register_health_routes
from app.application.services import HealthCheckService
from app.config import Config
from app.infrastructure.aws import Ec2Client
from app.infrastructure.logging import Logger


class AuthService:
    """Simple API key authentication service.

    Validates incoming X-API-Key headers against configured valid keys.
    """

    def __init__(self, valid_keys: list[str]):
        """Initialize auth service.

        Args:
            valid_keys: List of valid API keys.
        """
        self.valid_keys = set(valid_keys)

    def validate_api_key(self, api_key: str | None) -> bool:
        """Check if API key is valid.

        Args:
            api_key: API key from request header.

        Returns:
            True if key is valid; False otherwise.
        """
        if not api_key:
            return False
        return api_key in self.valid_keys

    @staticmethod
    def get_key_prefix(api_key: str | None, length: int = 10) -> str:
        """Get truncated API key for logging.

        Args:
            api_key: API key or None.
            length: Prefix length.

        Returns:
            Truncated key or "none" if missing.
        """
        if not api_key:
            return "none"
        return api_key[:length]


def create_app() -> Flask:
    """Create and configure Flask application.

    Initializes all layers: infrastructure, application, and API.

    Returns:
        Configured Flask application ready to handle requests.
    """
    config = Config.from_env()

    app = Flask(__name__)

    logger = Logger(config.log_file)
    ec2_client = Ec2Client(config.aws_region)
    health_service = HealthCheckService(ec2_client, logger)
    auth_service = AuthService(config.valid_api_keys)

    register_health_routes(
        app=app,
        health_service=health_service,
        auth_service=auth_service,
        logger=logger,
    )

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(host="0.0.0.0", port=5000, debug=False)
