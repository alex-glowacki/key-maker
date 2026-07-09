"""Tests for key_maker.theme.

Colors are decided freshly on every call (see theme._supports_color), so
these tests just toggle environment variables per-case rather than
needing to reimport the module.
"""
from __future__ import annotations

from key_maker import theme


def test_colors_disabled_by_default_under_pytest(monkeypatch) -> None:
    # pytest's captured stdout is not a tty, so colors should be off
    # unless explicitly forced.
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.delenv("FORCE_COLOR", raising=False)
    assert theme.success("ok") == "ok"
    assert theme.error("bad") == "bad"


def test_force_color_enables_ansi_codes(monkeypatch) -> None:
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.setenv("FORCE_COLOR", "1")
    result = theme.success("ok")
    assert result != "ok"
    assert result.startswith("\033[")
    assert result.endswith(theme.RESET)


def test_no_color_overrides_force_color(monkeypatch) -> None:
    monkeypatch.setenv("FORCE_COLOR", "1")
    monkeypatch.setenv("NO_COLOR", "1")
    assert theme.error("bad") == "bad"


def test_header_and_success_use_bold(monkeypatch) -> None:
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.setenv("FORCE_COLOR", "1")
    assert theme.BOLD in theme.header("x")
    assert theme.BOLD in theme.success("x")


def test_prompt_and_muted_are_not_bold(monkeypatch) -> None:
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.setenv("FORCE_COLOR", "1")
    assert theme.BOLD not in theme.prompt("x")
    assert theme.BOLD not in theme.muted("x")