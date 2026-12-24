#!/usr/bin/env python3
"""Update README.md WakaTime ASCII progress bar section when WAKATIME_API_KEY is configured."""

from __future__ import annotations

import base64
import json
import os
from pathlib import Path
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
README_PATH = ROOT / "README.md"

START_MARKER = "<!-- WAKATIME:START -->"
END_MARKER = "<!-- WAKATIME:END -->"
BAR_WIDTH = 20


def make_bar(pct: float) -> str:
    filled = int(round(max(0.0, min(100.0, pct)) / 100.0 * BAR_WIDTH))
    return "█" * filled + "░" * (BAR_WIDTH - filled)


def main() -> None:
    api_key = os.environ.get("WAKATIME_API_KEY", "").strip()
    if not api_key:
        print("WAKATIME_API_KEY not configured; keeping existing WakaTime block.")
        return

    token = base64.b64encode(api_key.encode("utf-8")).decode("ascii")
    req = urllib.request.Request(
        "https://wakatime.com/api/v1/users/current/stats/last_7_days",
        headers={"Authorization": f"Basic {token}", "User-Agent": "MinzeKoi-WakaTime"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"[warn] WakaTime fetch failed: {exc}")
        return

    languages = (payload.get("data") or {}).get("languages") or []
    if not languages:
        print("No WakaTime language stats returned.")
        return

    lines = []
    for item in languages[:5]:
        name = str(item.get("name") or "Other")[:12]
        pct = float(item.get("percent") or 0.0)
        text = str(item.get("text") or "0 mins")
        lines.append(f"{name:<12} {make_bar(pct)}   {pct:5.1f}%  ({text})")

    block = f"{START_MARKER}\n```text\n" + "\n".join(lines) + f"\n```\n{END_MARKER}"
    content = README_PATH.read_text(encoding="utf-8")
    if START_MARKER not in content or END_MARKER not in content:
        raise ValueError("Missing WAKATIME markers in README.md")
    before, rest = content.split(START_MARKER, 1)
    _, after = rest.split(END_MARKER, 1)
    README_PATH.write_text(f"{before}{block}{after}", encoding="utf-8")
    print(f"Updated WakaTime block in {README_PATH}")


if __name__ == "__main__":
    main()
