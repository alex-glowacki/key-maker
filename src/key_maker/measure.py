"""
key_maker.measure
------------------------
Textual TUI that walks the user through measuring a standard pin-tumbler
key with a caliper and turns their answers into a KeyProfile. Every
prompt tells you exactly where on the key to put the calipers.

Layout is inspired by Claude Code's terminal look (a welcome box up top,
a scrolling transcript of completed turns, a single persistent input box
at the bottom) but with its own accent palette, pulled straight from
key_maker.theme so the plain-print CLI summary and this TUI share one
color source of truth.

The question sequence itself lives in key_maker.wizard (no Textual
dependency, fully unit-testable). This module is only the rendering /
input-handling layer on top of it.
"""
from __future__ import annotations

import getpass
import platform
from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as _pkg_version
from pathlib import Path
from typing import Any, Optional

from rich.text import Text
from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.widgets import Input, Static

from .profile import KeyProfile
from .state import mark_seen_and_check_first_run
from .theme import COLOR_ERROR, COLOR_HEADER, COLOR_MUTED, COLOR_PROMPT, COLOR_SUCCESS
from .wizard import Step, build_profile_wizard

BACKGROUND = "#161616"
FOREGROUND = "#e6e6e6"

# Small blocky "key" sprite: round bow (ring) on the left, shaft
# extending right, teeth at the tip.
KEY_SPRITE = (
    "█████           \n"
    "█   █           \n"
    "█   ████████████\n"
    "█   █      █  █ \n"
    "█████      █    "
)


def _get_version() -> str:
    try:
        return _pkg_version("key-maker")
    except PackageNotFoundError:
        return "0.1.0"


class MeasureApp(App[KeyProfile]):
    """Full-screen measurement wizard. Run with MeasureApp().run(); the
    validated KeyProfile (or None on cancel/invalid) comes back as the
    return value of run()."""

    CSS = f"""
    Screen {{
        background: {BACKGROUND};
        color: {FOREGROUND};
    }}
    #welcome-box {{
        dock: top;
        margin: 1 2 0 2;
        border: round {COLOR_HEADER};
        padding: 0 2;
        height: auto;
    }}
    #welcome-box > Static {{
        text-align: center;
        width: 100%;
    }}
    #welcome-greeting {{
        color: {FOREGROUND};
        text-style: bold;
    }}
    #welcome-sprite {{
        color: {COLOR_PROMPT};
    }}
    #welcome-info, #welcome-cwd {{
        color: {COLOR_MUTED};
    }}
    #topbar {{
        dock: top;
        height: 1;
        padding: 0 2;
    }}
    #topbar-hint {{
        width: 1fr;
        text-align: right;
        color: {COLOR_MUTED};
    }}
    #transcript {{
        padding: 1 2 0 2;
        background: {BACKGROUND};
    }}
    #inputbar {{
        dock: bottom;
        height: auto;
        padding: 0 2 1 2;
        background: {BACKGROUND};
    }}
    #input-label {{
        color: {COLOR_MUTED};
        padding: 0 1;
    }}
    Input#active-input {{
        border: round {COLOR_PROMPT};
        background: {BACKGROUND};
        color: {FOREGROUND};
    }}
    Input#active-input:focus {{
        border: round {COLOR_HEADER};
    }}
    """

    BINDINGS = [("ctrl+c", "quit", "Cancel")]

    def __init__(self) -> None:
        super().__init__()
        self._gen = build_profile_wizard()
        self._current_step: Optional[Step] = None
        self._answered_count = 0
        self.error: Optional[str] = None

        self._version = _get_version()
        self._first_run = mark_seen_and_check_first_run()
        try:
            self._username = getpass.getuser()
        except Exception:
            self._username = "there"

    def compose(self) -> ComposeResult:
        welcome = Vertical(id="welcome-box")
        welcome.border_title = f"key-maker v{self._version}"
        with welcome:
            yield Static("")
            yield Static(self._greeting_text(), id="welcome-greeting")
            yield Static("")
            yield Static(KEY_SPRITE, id="welcome-sprite")
            yield Static("")
            yield Static(self._info_line(), id="welcome-info")
            yield Static(self._cwd_line(), id="welcome-cwd")
            yield Static("")
        with Horizontal(id="topbar"):
            yield Static(self._hint_text(), id="topbar-hint")
        yield VerticalScroll(id="transcript")
        with Vertical(id="inputbar"):
            yield Static("", id="input-label")
            yield Input(id="active-input")

    def _greeting_text(self) -> str:
        if self._first_run:
            return "Welcome to key-maker!"
        return f"Welcome back, {self._username}!"

    def _info_line(self) -> str:
        return f"Python {platform.python_version()}  \u00b7  key-maker v{self._version}"

    def _cwd_line(self) -> str:
        return str(Path.cwd())

    def _hint_text(self) -> str:
        return f"{self._answered_count} answered  ·  ctrl+c to cancel"

    async def on_mount(self) -> None:
        self.title = "Key Measurement Guide"
        transcript = self.query_one("#transcript", VerticalScroll)
        await transcript.mount(
            Static(self._muted("Grab a caliper (0.01mm/0.1mm resolution) and the key.")),
            Static(self._muted("All measurements are in millimeters.")),
        )
        try:
            step = self._gen.send(None)
        except StopIteration as done:
            self._finish(done.value)
            return
        await self._render_step(step)

    # --- styled line builders (rich.text.Text, not markup strings, so
    # free-typed answers like the key name can never break formatting) ---

    def _muted(self, text: str) -> Text:
        return Text(text, style=COLOR_MUTED)

    def _section_line(self, text: str) -> Text:
        return Text(f"\u25cf {text}", style=f"bold {COLOR_HEADER}")

    def _question_line(self, text: str) -> Text:
        line = Text()
        line.append("  \u276f ", style=f"bold {COLOR_PROMPT}")
        line.append(text, style=f"bold {FOREGROUND}")
        return line

    def _done_line(self, label: str, value: Any) -> Text:
        line = Text()
        line.append("    \u23fa ", style=COLOR_MUTED)
        line.append(f"{label}  ", style=COLOR_MUTED)
        line.append(str(value), style=f"bold {COLOR_SUCCESS}")
        return line

    def _error_line(self, text: str) -> Text:
        return Text(f"    \u2717 {text}", style=COLOR_ERROR)

    # --- wizard rendering ---

    async def _render_step(self, step: Step) -> None:
        self._current_step = step
        transcript = self.query_one("#transcript", VerticalScroll)
        if step.section:
            await transcript.mount(Static(self._section_line(step.section)))
            if step.help_text:
                for line in step.help_text:
                    await transcript.mount(Static(self._muted(f"    {line}")))
        await transcript.mount(Static(self._question_line(step.prompt)))
        transcript.scroll_end(animate=False)

        label = self.query_one("#input-label", Static)
        label.update(self._muted(f"{step.kind} value" if step.kind != "str" else "text value"))

        field = self.query_one("#active-input", Input)
        field.placeholder = step.default or ""
        field.value = ""
        field.focus()

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        step = self._current_step
        if step is None:
            return
        raw = event.value.strip()
        value: Any

        if step.kind == "str":
            value = raw or (step.default or "")
        elif step.kind == "float":
            try:
                value = float(raw)
            except ValueError:
                await self._show_field_error("Please enter a number (e.g. 24.6).")
                return
            if step.minimum is not None and value <= step.minimum:
                await self._show_field_error(f"Must be greater than {step.minimum}.")
                return
        elif step.kind == "int":
            try:
                value = int(raw)
            except ValueError:
                await self._show_field_error("Please enter a whole number.")
                return
            if step.minimum is not None and value < step.minimum:
                await self._show_field_error(f"Must be >= {step.minimum}.")
                return
        else:
            value = raw

        transcript = self.query_one("#transcript", VerticalScroll)
        label = step.prompt.split(":", 1)[0]
        await transcript.mount(Static(self._done_line(label, value)))
        transcript.scroll_end(animate=False)

        self._answered_count += 1
        self.query_one("#topbar-hint", Static).update(self._hint_text())

        try:
            next_step = self._gen.send(value)
        except StopIteration as done:
            self._finish(done.value)
            return
        await self._render_step(next_step)

    async def _show_field_error(self, message: str) -> None:
        transcript = self.query_one("#transcript", VerticalScroll)
        await transcript.mount(Static(self._error_line(message)))
        transcript.scroll_end(animate=False)
        self.query_one("#active-input", Input).value = ""

    def _finish(self, profile_kwargs: dict) -> None:
        try:
            profile = KeyProfile(**profile_kwargs)
            profile.validate()
        except ValueError as exc:
            self.error = str(exc)
            self.exit()
            return
        self.exit(profile)

    async def action_quit(self) -> None:
        self.error = "Measurement cancelled by user."
        self.exit()


def guide_user() -> KeyProfile:
    """Run the Textual measurement wizard and return a validated
    KeyProfile. Raises ValueError (same contract as before) if the user
    cancels or the final profile fails validation."""
    app = MeasureApp()
    result = app.run()
    if result is None:
        raise ValueError(app.error or "Measurement cancelled.")
    return result