"""API layer - HTTP request handling and routing."""

from app.api.routes import register_health_routes

__all__ = ["register_health_routes"]
