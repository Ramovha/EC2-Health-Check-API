"""Application configuration from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import List


def _parse_valid_api_keys(raw_keys: str) -> List[str]:
    """Parse comma-separated API keys.

    Args:
        raw_keys: Comma-separated string of API keys.

    Returns:
        List of non-empty API keys.
    """
    if not raw_keys:
        return []
    return [key.strip() for key in raw_keys.split(",") if key.strip()]


@dataclass(frozen=True)
class Config:
    """Immutable application configuration.

    Attributes:
        valid_api_keys: List of authorized API keys.
        aws_region: AWS region for EC2 queries.
        log_file: Path to API audit log file.
    """

    valid_api_keys: List[str]
    aws_region: str
    log_file: str

    @staticmethod
    def from_env() -> Config:
        """Load configuration from environment variables.

        Returns:
            Config instance with values from environment.
        """
        valid_api_keys = _parse_valid_api_keys(
            os.getenv("VALID_API_KEYS", "")
        )
        aws_region = os.getenv("AWS_REGION", "us-east-1")
        log_file = os.getenv("LOG_FILE", "logs/api.log")

        return Config(
            valid_api_keys=valid_api_keys,
            aws_region=aws_region,
            log_file=log_file,
        )
