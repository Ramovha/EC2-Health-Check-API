"""Flask route handlers for health check API."""

from __future__ import annotations

from flask import jsonify, request

from app.application.dtos import HealthCheckResponseDto
from app.domain.exceptions import HealthCheckFailed, InstanceNotFound


def register_health_routes(
    app,
    health_service,
    auth_service,
    logger,
):
    """Register health check routes with the Flask app.

    Args:
        app: Flask application instance.
        health_service: HealthCheckService for business logic.
        auth_service: AuthService for API key validation.
        logger: Logger instance for audit trail.
    """

    @app.route("/api/health/<instance_id>", methods=["GET"])
    def check_health(instance_id: str):
        """Handle GET request for EC2 instance health check.

        Args:
            instance_id: EC2 instance ID from URL parameter.

        Returns:
            Flask response with health status or error.
        """
        api_key = request.headers.get("X-API-Key")
        key_prefix = auth_service.get_key_prefix(api_key)

        if not auth_service.validate_api_key(api_key):
            logger.log_request(
                method=request.method,
                path=request.path,
                key_prefix=key_prefix,
                status_code=401,
                error="Unauthorized",
            )
            return jsonify({"error": "Unauthorized"}), 401

        try:
            result = health_service.check_instance_health(instance_id)
            response_dto = HealthCheckResponseDto.from_result(
                instance_id=result.instance_id,
                state=result.state,
                status_code=result.status_checks,
                health=result.health,
            )
            logger.log_request(
                method=request.method,
                path=request.path,
                key_prefix=key_prefix,
                status_code=200,
                result=result.health,
            )
            return jsonify(response_dto.to_dict()), 200
        except InstanceNotFound:
            logger.log_request(
                method=request.method,
                path=request.path,
                key_prefix=key_prefix,
                status_code=404,
                error="Instance not found",
            )
            return jsonify({"error": "Instance not found"}), 404
        except HealthCheckFailed:
            logger.log_request(
                method=request.method,
                path=request.path,
                key_prefix=key_prefix,
                status_code=500,
                error="AWS API failure",
            )
            return jsonify({"error": "AWS API failure"}), 500
        except Exception:
            logger.log_request(
                method=request.method,
                path=request.path,
                key_prefix=key_prefix,
                status_code=500,
                error="Internal server error",
            )
            return jsonify({"error": "Internal server error"}), 500
