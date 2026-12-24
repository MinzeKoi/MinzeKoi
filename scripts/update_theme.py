#!/usr/bin/env python3
"""Update terminal accent theme or quote from a GitHub Issue event."""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import update_terminal  # noqa: E402

ROOT = SCRIPT_DIR.parent
STATE_PATH = ROOT / "data" / "terminal_state.json"

ALLOWED_ACCENTS = {"nix", "niri", "thermal", "gemini"}

CURATED_QUOTES = [
    "Everything is declarative — even entropy.",
    "It works on my machine — because it's pinned in flake.lock.",
    "First law: energy is conserved. So is my coffee budget.",
    "Scrollable tiling > stacking tabs > fighting windows.",
    "Carnot sets the limit; VibeCoding ships the commit.",
    "Have you tried `nixos-rebuild switch` today?",
]

STRIP_CHARS_RE = re.compile(r"[<>`|\[\]\r\n\t]+")
WS_RE = re.compile(r"\s+")


def clean_text(raw: str, max_len: int = 52) -> str:
    cleaned = STRIP_CHARS_RE.sub(" ", raw)
    cleaned = WS_RE.sub(" ", cleaned).strip()
    return cleaned[:max_len].strip()


def next_quote(current: str) -> str:
    if current in CURATED_QUOTES:
        idx = CURATED_QUOTES.index(current)
        return CURATED_QUOTES[(idx + 1) % len(CURATED_QUOTES)]
    return CURATED_QUOTES[0]


def apply_event(event: dict) -> str:
    state = update_terminal.load_state()
    issue = event.get("issue") or {}
    title = str(issue.get("title") or "").strip()
    user = re.sub(r"[^A-Za-z0-9-]", "", str((issue.get("user") or {}).get("login") or "guest")) or "guest"

    lower = title.lower()
    action_summary = "no-op"

    if lower.startswith("theme:"):
        requested = clean_text(title.split(":", 1)[1], 20).lower()
        if requested in ALLOWED_ACCENTS:
            state["accent"] = requested
            state["switched_by"] = user
            action_summary = f"accent switched to `{requested}`"
        else:
            action_summary = f"unknown accent `{requested}` (allowed: {', '.join(sorted(ALLOWED_ACCENTS))})"
    elif lower.startswith("quote:"):
        requested = title.split(":", 1)[1].strip()
        if not requested or requested.lower() == "random":
            state["quote"] = next_quote(state["quote"])
        else:
            sanitized = clean_text(requested, 52)
            state["quote"] = sanitized or next_quote(state["quote"])
        state["switched_by"] = user
        action_summary = f"quote updated to `{state['quote']}`"

    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    update_terminal.main()
    return action_summary


def main() -> None:
    event_path = os.environ.get("GITHUB_EVENT_PATH")
    if not event_path:
        print("No GITHUB_EVENT_PATH set; regenerating terminal SVG from current state.")
        update_terminal.main()
        return

    event = json.loads(Path(event_path).read_text(encoding="utf-8"))
    summary = apply_event(event)
    print(f"[ok] {summary}")


if __name__ == "__main__":
    main()
