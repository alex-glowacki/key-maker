"""
key_maker.state
----------------
A tiny persistent marker (pure stdlib, no new dependency) that remembers
whether key-maker has been run before on this machine for this user, so
the welcome banner can say "Welcome to key-maker!" the first time and
"Welcome back, <user>!" after that.

Deliberately minimal: one JSON file under the user's home directory.
Failure to read/write it is never fatal -- worst case, the first-time
message shows up more than once.
"""
from __future__ import annotations

import json
from pathlib import Path

STATE_DIR = Path.home() / ".key_maker"
STATE_FILE = STATE_DIR / "state.json"


def mark_seen_and_check_first_run() -> bool:
    """Returns True the first time this is ever called on this machine
    for this user, False every time after. Records that the welcome
    message has been seen so the next run returns False."""
    is_first_run = not STATE_FILE.exists()
    try:
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        STATE_FILE.write_text(json.dumps({"seen_welcome": True}))
    except OSError:
        pass  # non-fatal: worst case we just re-show the welcome message
    return is_first_run