"""Unit tests for authentication and authorization."""

from __future__ import annotations

import pytest

from app.main import AuthService


def test_valid_api_key_is_accepted():
    """Valid API keys should authenticate successfully."""
    service = AuthService(["key1", "key2"])
    assert service.validate_api_key("key1") is True


def test_invalid_api_key_is_rejected():
    """Invalid API keys should fail authentication."""
    service = AuthService(["key1", "key2"])
    assert service.validate_api_key("bad-key") is False


def test_missing_api_key_is_rejected():
    """Missing API keys should fail authentication."""
    service = AuthService(["key1"])
    assert service.validate_api_key(None) is False


def test_empty_api_key_list():
    """Empty key list should reject all keys."""
    service = AuthService([])
    assert service.validate_api_key("any-key") is False


def test_key_prefix_returns_truncated_key():
    """API key prefixes should be truncated for logging."""
    prefix = AuthService.get_key_prefix("abcdefghijk")
    assert prefix == "abcdefghij"
    assert len(prefix) == 10


def test_key_prefix_for_short_key():
    """Short API keys should return as-is."""
    prefix = AuthService.get_key_prefix("short")
    assert prefix == "short"


def test_key_prefix_for_missing_key():
    """Missing API keys should return 'none'."""
    prefix = AuthService.get_key_prefix(None)
    assert prefix == "none"


def test_key_prefix_returns_string_for_empty_key():
    """Empty string API keys should return 'none'."""
    prefix = AuthService.get_key_prefix("")
    assert prefix == "none"
