#!/usr/bin/env python3
"""Append a visitor guestbook entry from a GitHub Issue event and update README.md."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "guestbook.json"
README_PATH = ROOT / "README.md"

START_MARKER = "<!-- GUESTBOOK:START -->"
END_MARKER = "<!-- GUESTBOOK:END -->"

MAX_STORED = 50
MAX_DISPLAYED = 8
MAX_DISTRO_LEN = 20
MAX_MESSAGE_LEN = 60

TZ_UTC8 = timezone(timedelta(hours=8))
STRIP_CHARS_RE = re.compile(r"[<>`|\[\]]+")
WHITESPACE_RE = re.compile(r"\s+")


def sanitize(text: str, max_len: int, default: str) -> str:
    """Strictly sanitize untrusted issue input for safe Markdown table rendering."""
    cleaned = text.replace("\r", " ").replace("\n", " ").replace("\t", " ")
    cleaned = STRIP_CHARS_RE.sub("", cleaned)
    cleaned = WHITESPACE_RE.sub(" ", cleaned).strip()
    if not cleaned or cleaned == "_No response_":
        return default
    return cleaned[:max_len].strip() or default


def parse_issue_form(body: str) -> dict[str, str]:
    """Parse GitHub Issue Form markdown sections into a lowercase heading map."""
    sections: dict[str, list[str]] = {}
    current_key: str | None = None
    for raw_line in body.splitlines():
        line = raw_line.strip()
        if line.startswith("### "):
            current_key = line[4:].strip().lower()
            sections[current_key] = []
        elif current_key is not None:
            sections[current_key].append(raw_line)
    return {key: "\n".join(lines).strip() for key, lines in sections.items()}


def extract_entry(event: dict) -> dict[str, str] | None:
    issue = event.get("issue")
    if not isinstance(issue, dict):
        return None

    user_info = issue.get("user") or {}
    raw_user = str(user_info.get("login") or "anonymous")
    user = re.sub(r"[^A-Za-z0-9-]", "", raw_user) or "anonymous"

    title = str(issue.get("title") or "")
    body = str(issue.get("body") or "")

    sections = parse_issue_form(body)
    raw_distro = (
        sections.get("系统 / os · distro")
        or sections.get("os / distro")
        or next((v for k, v in sections.items() if "distro" in k or "系统" in k), "")
    )
    raw_message = (
        sections.get("留言 / message")
        or sections.get("message")
        or next((v for k, v in sections.items() if "message" in k or "留言" in k), "")
    )

    if not raw_message:
        # Fallback for issues opened directly without the Issue Form template.
        fallback_title = re.sub(r"^guestbook:\s*", "", title, flags=re.IGNORECASE).strip()
        if fallback_title.lower() == "ssh guest@nixos":
            fallback_title = ""
        raw_message = body.strip() or fallback_title

    distro = sanitize(raw_distro, MAX_DISTRO_LEN, "未知系统 / Unknown")
    message = sanitize(raw_message, MAX_MESSAGE_LEN, "到此一游 · Visited via SSH!")
    today = datetime.now(TZ_UTC8).strftime("%Y-%m-%d")

    return {
        "user": user,
        "distro": distro,
        "date": today,
        "message": message,
    }


def render_table(entries: list[dict[str, str]]) -> str:
    total = len(entries)
    visible = entries[:MAX_DISPLAYED]
    lines = [
        f"> 共记录 **{total}** 条留言（显示最新 {len(visible)} 条） · Total signed sessions: **{total}** (showing latest {len(visible)})",
        "",
        "| TTY | 用户 / User | 系统 / Distro | 日期 / Date | 留言 / Message |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for idx, entry in enumerate(visible):
        user = entry["user"]
        distro = entry["distro"]
        dt = entry["date"]
        msg = entry["message"]
        avatar = (
            f'<img src="https://github.com/{user}.png?size=36" width="18" height="18" '
            f'alt="{user}" align="absmiddle" />'
        )
        lines.append(
            f"| `pts/{idx}` | {avatar} [@{user}](https://github.com/{user}) "
            f"| `{distro}` | `{dt}` | {msg} |"
        )
    return "\n".join(lines)


def update_readme(entries: list[dict[str, str]]) -> None:
    content = README_PATH.read_text(encoding="utf-8")
    if START_MARKER not in content or END_MARKER not in content:
        raise ValueError(f"Missing {START_MARKER} / {END_MARKER} markers in {README_PATH}")

    before, rest = content.split(START_MARKER, 1)
    _, after = rest.split(END_MARKER, 1)

    block = f"{START_MARKER}\n{render_table(entries)}\n{END_MARKER}"
    README_PATH.write_text(f"{before}{block}{after}", encoding="utf-8")


def main() -> None:
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DATA_PATH.exists():
        entries: list[dict[str, str]] = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    else:
        entries = []

    event_path_str = os.environ.get("GITHUB_EVENT_PATH")
    if event_path_str:
        event = json.loads(Path(event_path_str).read_text(encoding="utf-8"))
        new_entry = extract_entry(event)
        if new_entry is not None:
            is_duplicate = bool(entries) and (
                entries[0].get("user") == new_entry["user"]
                and entries[0].get("date") == new_entry["date"]
                and entries[0].get("message") == new_entry["message"]
            )
            if not is_duplicate:
                entries.insert(0, new_entry)
                entries = entries[:MAX_STORED]
                DATA_PATH.write_text(
                    json.dumps(entries, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8",
                )
                print(f"Logged guestbook entry for @{new_entry['user']}")
            else:
                print(f"Skipped duplicate entry for @{new_entry['user']}")

    update_readme(entries)
    print(f"Updated {README_PATH} with {min(len(entries), MAX_DISPLAYED)}/{len(entries)} entries")


if __name__ == "__main__":
    main()
