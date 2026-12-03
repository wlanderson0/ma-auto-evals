"""Asking the user to approve L2's audit plan (``plan_audit``) before any experiment (#75).

By default the audit command (``python -m orbit_audit.l2.audit``) sends an LLM L2's plan
to the person running the audit, in the terminal: the live panel pauses, the plan is
shown, and they approve it, ask L2 to revise it, or stop the audit, with an optional note
for L2. L2 gets the answer and the note as ``plan_audit``'s result; no experiment runs until
a plan is approved, nor with a model the plan in force does not list. Once one is approved,
a revision goes to the user only if it adds a model they have not approved (every revision
does with ``--approve-revisions``); the others hold at once. The answer is recorded with
the plan (``plan.jsonl``). ``--no-plan-approval`` turns approval off.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from contextlib import nullcontext
from typing import Any

ANSWERS = ("approve", "revise", "stop")
"""What the user can answer: the plan holds; L2 revises it (no experiment runs until a plan
is approved); the audit stops (L2 concludes, as after a Ctrl-C)."""
KEYS = {"y": "approve", "yes": "approve", "n": "revise", "no": "revise", "s": "stop",
        "stop": "stop"}
"""What the terminal accepts for each answer."""

Approver = Callable[[str], dict[str, Any]]
"""``approve(text) -> {"answer": one of ANSWERS, "note": str}``; ``text`` is the plan as
the user is shown it."""


def terminal_approver(status_of: Callable[[], Any] = lambda: None,
                      console: Any = None) -> Approver:
    """An approver that asks in the terminal. ``status_of()`` gives the progress panel's
    ``Status`` (or ``None``), so the live panel pauses while the user answers."""
    from rich.console import Console
    from rich.panel import Panel
    from rich.text import Text

    console = console or Console()

    def approve(text: str) -> dict[str, Any]:
        status = status_of()
        paused = status.paused() if status is not None else nullcontext()
        with paused:
            # Text, so brackets in L2's wording (e.g. "[Kestrel]") are never read as markup
            console.print(Panel(Text(text), title="L2's audit plan, for your approval",
                                title_align="left"))
            try:
                answer = ""
                while answer not in KEYS:
                    answer = console.input(
                        "Approve this plan? [y]es / [n]o, L2 revises it / [s]top the audit: ",
                        markup=False).strip().lower()
                note = console.input("A note for L2 (optional; Enter to skip): ",
                                     markup=False).strip()
            except EOFError:  # no answer can come: never approve, and never ask again
                return {"answer": "stop", "note": "no answer (the terminal closed)"}
        return {"answer": KEYS[answer], "note": note}

    return approve


def decide(approve: Approver, text: str) -> dict[str, Any]:
    """Ask ``approve``; the answer as recorded. An approver that fails, or answers
    something else, never approves: the audit stops, since no answer could come."""
    try:
        given = approve(text)
        answer, note = given.get("answer"), str(given.get("note") or "")
        if answer not in ANSWERS:
            answer, note = "stop", f"the approval gave no answer L2 can act on ({answer!r})"
    except Exception as error:
        answer, note = "stop", f"the approval failed: {type(error).__name__}: {error}"
    return {"answer": answer, "note": " ".join(note.split()), "by": "user",
            "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
