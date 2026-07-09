"""Tests for key_maker.state.

Patches STATE_DIR/STATE_FILE to a tmp_path so these tests never touch
the real user home directory.
"""
from __future__ import annotations

from key_maker import state


def test_first_call_reports_first_run(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(state, "STATE_DIR", tmp_path / ".key_maker")
    monkeypatch.setattr(state, "STATE_FILE", tmp_path / ".key_maker" / "state.json")

    assert state.mark_seen_and_check_first_run() is True


def test_second_call_reports_not_first_run(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(state, "STATE_DIR", tmp_path / ".key_maker")
    monkeypatch.setattr(state, "STATE_FILE", tmp_path / ".key_maker" / "state.json")

    assert state.mark_seen_and_check_first_run() is True
    assert state.mark_seen_and_check_first_run() is False


def test_missing_parent_directory_is_created(tmp_path, monkeypatch) -> None:
    nested = tmp_path / "nested" / "dir"
    monkeypatch.setattr(state, "STATE_DIR", nested)
    monkeypatch.setattr(state, "STATE_FILE", nested / "state.json")

    assert not nested.exists()
    state.mark_seen_and_check_first_run()
    assert nested.exists()
    assert (nested / "state.json").exists()