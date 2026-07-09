"""
key_maker.theme
----------------
Minimal ANSI color/theme helpers for the CLI, built on top of
key_maker.convert.hex_to_ansi. Keeps key-maker dependency-free.

Colors are skipped automatically when:
  - stdout isn't a terminal (e.g. output is piped or redirected), or
  - the NO_COLOR environment variable is set (https://no-color.org)
FORCE_COLOR can be set to force colors on even when not attached to a
terminal (useful for CI logs that render ANSI).

Change the hex values in the palette below to re-theme the whole CLI.
"""
from __future__ import annotations

import os
import sys

from .convert import hex_to_ansi

RESET = "\033[0m"
BOLD = "\033[1m"

# --- Palette -----------------------------------------------------------
COLOR_HEADER = "#5FAFFF"    # section headers / banners
COLOR_SUCCESS = "#5FD787"   # completed actions
COLOR_ERROR = "#FF5F5F"     # validation / input errors
COLOR_WARN = "#FFD75F"      # non-fatal warnings
COLOR_PROMPT = "#AF87FF"    # interactive prompts
COLOR_MUTED = "#808080"     # secondary/help text


def _supports_color() -> bool:
    """Re-checked on every call (not cached) so tests can toggle env vars
    freely and so behavior stays correct if output is redirected mid-run."""
    if os.environ.get("NO_COLOR") is not None:
        return False
    if os.environ.get("FORCE_COLOR") is not None:
        return True
    return sys.stdout.isatty()


def _wrap(text: str, hex_code: str, bold: bool = False) -> str:
    if not _supports_color():
        return text
    prefix = (BOLD if bold else "") + hex_to_ansi(hex_code)
    return f"{prefix}{text}{RESET}"


def header(text: str) -> str:
    return _wrap(text, COLOR_HEADER, bold=True)


def success(text: str) -> str:
    return _wrap(text, COLOR_SUCCESS, bold=True)


def error(text: str) -> str:
    return _wrap(text, COLOR_ERROR, bold=True)


def warn(text: str) -> str:
    return _wrap(text, COLOR_WARN)


def prompt(text: str) -> str:
    return _wrap(text, COLOR_PROMPT)


def muted(text: str) -> str:
    return _wrap(text, COLOR_MUTED)