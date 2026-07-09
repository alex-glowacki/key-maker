"""Tests for key_maker.convert."""
from __future__ import annotations

from key_maker.convert import hex_to_ansi


def test_hex_to_ansi_with_hash_prefix() -> None:
    assert hex_to_ansi("#FFFFFF") == "\033[38;2;255;255;255m"


def test_hex_to_ansi_without_hash_prefix() -> None:
    assert hex_to_ansi("000000") == "\033[38;2;0;0;0m"


def test_hex_to_ansi_mixed_channel_values() -> None:
    assert hex_to_ansi("#5FD787") == "\033[38;2;95;215;135m"


def test_hex_to_ansi_is_case_insensitive() -> None:
    assert hex_to_ansi("#ff5f5f") == hex_to_ansi("#FF5F5F")