#!/usr/bin/env python3
"""Regenerate dark and light NixOS x Niri terminal profile SVGs."""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
import html
import json
from pathlib import Path

BIRTHDAY = date(2006, 10, 28)
TZ_UTC8 = timezone(timedelta(hours=8))

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
STATE_PATH = ROOT / "data" / "terminal_state.json"

FONT_STACK = (
    "'JetBrains Mono', 'Fira Code', 'DejaVu Sans Mono', 'Liberation Mono', "
    "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"
)

# Two-tone NixOS ASCII snowflake logo (every row exactly 28 chars).
# Strictly XML-safe ASCII: \, /, =, _, :, ., ', spaces.
LOGO_LINES: list[list[tuple[str, str]]] = [
    [("light", "        \\\\  \\\\   "), ("dark", "//         ")],
    [("light", "       ==\\\\  \\\\ "), ("dark", "//          ")],
    [("light", "      ====\\\\  "), ("dark", "//     ===    ")],
    [("light", "  =========\\\\"), ("dark", "//   ===//     ")],
    [("dark", "  =========// "), ("light", "\\\\===  //     ")],
    [("dark", "       ===//   "), ("light", "\\\\   //===   ")],
    [("dark", "    __// //"), ("light", "  ..  "), ("dark", "\\\\ \\\\__    ")],
    [("dark", "    \\// //"), ("light", "  '::'  "), ("dark", "\\\\ \\\\/    ")],
    [("dark", "   ===//   "), ("light", "//   //===       ")],
    [("dark", "     //  ===\\\\"), ("light", " //=========  ")],
    [("dark", "    //===   //"), ("light", " \\\\=========  ")],
    [("light", "   ===     //   "), ("dark", "\\\\====      ")],
    [("light", "          // "), ("dark", "\\\\  \\\\==       ")],
    [("light", "         //   "), ("dark", "\\\\  \\\\        ")],
]

ACCENTS: dict[str, dict[str, dict[str, str]]] = {
    "nix": {
        "dark": {"light": "#7EBAE4", "dark": "#5277C3", "pill_bg": "#1F2A3C"},
        "light": {"light": "#5277C3", "dark": "#3A5BA0", "pill_bg": "#E8F1FA"},
    },
    "niri": {
        "dark": {"light": "#73DACA", "dark": "#3B9E8C", "pill_bg": "#172E2C"},
        "light": {"light": "#2A8575", "dark": "#1D6357", "pill_bg": "#E4F5F2"},
    },
    "thermal": {
        "dark": {"light": "#E0AF68", "dark": "#C48332", "pill_bg": "#2E2518"},
        "light": {"light": "#B36B16", "dark": "#8A4F0B", "pill_bg": "#FAF1E4"},
    },
    "gemini": {
        "dark": {"light": "#BB9AF7", "dark": "#7C5CBF", "pill_bg": "#27203B"},
        "light": {"light": "#6E48B5", "dark": "#4E2F8C", "pill_bg": "#F1ECFA"},
    },
}

BASE_THEMES: dict[str, dict[str, str]] = {
    "dark": {
        "bg": "#0D1117",
        "header_bg": "#161B22",
        "footer_bg": "#161B22",
        "divider": "#30363D",
        "text": "#E6EDF3",
        "muted": "#8B949E",
        "online": "#56D364",
        "swatches": "#161B22,#5277C3,#7EBAE4,#73DACA,#56D364,#E0AF68,#BB9AF7,#E6EDF3",
        "swatch_border": "#30363D",
    },
    "light": {
        "bg": "#FFFFFF",
        "header_bg": "#F6F8FA",
        "footer_bg": "#F6F8FA",
        "divider": "#D0D7DE",
        "text": "#1F2328",
        "muted": "#57606A",
        "online": "#1A7F37",
        "swatches": "#1F2328,#3A5BA0,#5277C3,#7EBAE4,#1A7F37,#9A6700,#8250DF,#D0D7DE",
        "swatch_border": "#D0D7DE",
    },
}

DEFAULT_STATE = {
    "accent": "nix",
    "quote": "Everything is declarative — even entropy.",
    "switched_by": "MinzeKoi",
}


def load_state() -> dict[str, str]:
    if not STATE_PATH.exists():
        return dict(DEFAULT_STATE)
    try:
        data = json.loads(STATE_PATH.read_text(encoding="utf-8"))
        accent = str(data.get("accent") or "nix").lower()
        if accent not in ACCENTS:
            accent = "nix"
        quote = str(data.get("quote") or DEFAULT_STATE["quote"]).strip()
        if len(quote) > 54:
            quote = quote[:51].rstrip() + "..."
        switched_by = str(data.get("switched_by") or "MinzeKoi")
        return {"accent": accent, "quote": quote, "switched_by": switched_by}
    except (OSError, json.JSONDecodeError):
        return dict(DEFAULT_STATE)


def compute_age(today: date, birthday: date = BIRTHDAY) -> str:
    """Return human-readable age as 'X years, Y days'."""
    years = today.year - birthday.year
    if (today.month, today.day) < (birthday.month, birthday.day):
        years -= 1

    last_bday_year = birthday.year + years
    try:
        last_birthday = date(last_bday_year, birthday.month, birthday.day)
    except ValueError:
        last_birthday = date(last_bday_year, birthday.month, 28)

    days = (today - last_birthday).days
    year_unit = "year" if years == 1 else "years"
    day_unit = "day" if days == 1 else "days"
    return f"{years} {year_unit}, {days} {day_unit}"


def render_logo(nix_light: str, nix_dark: str) -> str:
    """Render a razor-sharp two-tone geometric NixOS 6-arm snowflake emblem."""
    arms = []
    for i in range(6):
        angle = i * 60
        color = nix_light if i % 2 == 0 else nix_dark
        arms.append(
            f'      <g transform="rotate({angle})">\n'
            f'        <polygon points="-14,-96 12,-96 50,-30 100,-30 88,-8 36,-8 -2,-70 -14,-70" fill="{color}" />\n'
            f'      </g>'
        )
    return (
        '    <g transform="translate(148, 174) scale(0.86)">\n'
        + "\n".join(arms)
        + "\n    </g>"
    )


def render_swatches(swatches_csv: str, border: str) -> str:
    colors = swatches_csv.split(",")
    rects = []
    x = 300
    for color in colors:
        rects.append(
            f'    <rect x="{x}" y="259" width="22" height="14" rx="3" '
            f'fill="{color}" stroke="{border}" stroke-width="0.75" />'
        )
        x += 28
    return "\n".join(rects)


def render_svg(theme_name: str, age_text: str, state: dict[str, str]) -> str:
    base = BASE_THEMES[theme_name]
    accent_name = state["accent"]
    acc = ACCENTS[accent_name][theme_name]
    nix_light = acc["light"]
    nix_dark = acc["dark"]
    pill_bg = acc["pill_bg"]

    escaped_age = html.escape(age_text)
    escaped_quote = html.escape(state["quote"])
    escaped_accent = html.escape(accent_name)

    rows = [
        ("OS", "NixOS (Flakes)", 102),
        ("WM", "Niri (Wayland · Scrollable Tiling)", 123),
        ("Lang", "VibeCoding (Gemini)", 144),
        ("School", "South China University of Technology", 165),
        ("Major", "Energy and Power Engineering", 186),
        ("Uptime", escaped_age, 207),
        ("Power", "η = 1 - Tc/Th · caffeine → code (38%)", 228),
        ("Config", "MinzeKoi/NixOS-Configuration-Public", 249),
    ]
    info_rows_svg = "\n".join(
        f'    <text x="300" y="{y}" class="key">{html.escape(k)}</text>\n'
        f'    <text x="392" y="{y}" class="val">{v}</text>'
        for k, v, y in rows
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="375" viewBox="0 0 880 375" role="img" aria-label="MinzeKoi NixOS x Niri terminal profile">
  <defs>
    <clipPath id="window-clip-{theme_name}">
      <rect x="2" y="2" width="876" height="371" rx="12" ry="12" />
    </clipPath>
  </defs>
  <style>
    .mono {{
      font-family: {FONT_STACK};
    }}
    .bar-text {{
      font-size: 12px;
      fill: {base["muted"]};
    }}
    .pill-text {{
      font-size: 12px;
      font-weight: 600;
      fill: {nix_light};
    }}
    .online-text {{
      font-size: 12px;
      fill: {base["muted"]};
    }}
    .logo {{
      font-size: 12px;
      font-weight: 600;
    }}
    .host-user {{
      font-size: 14.5px;
      font-weight: 700;
      fill: {nix_light};
    }}
    .host-at {{
      font-size: 14.5px;
      fill: {base["muted"]};
    }}
    .host-name {{
      font-size: 14.5px;
      font-weight: 700;
      fill: {nix_dark};
    }}
    .key {{
      font-size: 13px;
      font-weight: 700;
      fill: {nix_light};
    }}
    .val {{
      font-size: 13px;
      fill: {base["text"]};
    }}
    .quote {{
      font-size: 11.5px;
      fill: {base["muted"]};
    }}
    .quote-tag {{
      font-size: 11px;
      fill: {nix_light};
    }}
    .prompt {{
      font-size: 13px;
    }}
    @keyframes blink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
    @keyframes pulse {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.45; }}
    }}
    .cursor {{
      animation: blink 1.1s steps(1, end) infinite;
    }}
    .pulse {{
      animation: pulse 2.4s ease-in-out infinite;
    }}
  </style>

  <!-- Window Frame -->
  <rect x="2" y="2" width="876" height="371" rx="12" ry="12" fill="{base["bg"]}" stroke="{nix_dark}" stroke-width="1.5" />

  <g clip-path="url(#window-clip-{theme_name})">
    <!-- Top Waybar-inspired Header -->
    <rect x="2" y="2" width="876" height="36" fill="{base["header_bg"]}" />
    <line x1="2" y1="38" x2="878" y2="38" stroke="{base["divider"]}" stroke-width="1" />
    <line x1="2" y1="2.75" x2="878" y2="2.75" stroke="{nix_light}" stroke-width="1.5" opacity="0.65" />

    <!-- Bottom Prompt Bar -->
    <rect x="2" y="320" width="876" height="53" fill="{base["footer_bg"]}" />
    <line x1="2" y1="320" x2="878" y2="320" stroke="{base["divider"]}" stroke-width="1" />
  </g>

  <!-- Header Left: NixOS Pill & Niri Title -->
  <rect x="16" y="9" width="84" height="22" rx="6" fill="{pill_bg}" stroke="{nix_dark}" stroke-width="1" />
  <text x="58" y="24" text-anchor="middle" class="mono pill-text">* NixOS</text>
  <text x="114" y="24" class="mono bar-text">niri :: scrollable-tiling</text>

  <!-- Header Right: Online Status -->
  <circle cx="642" cy="20" r="4.5" fill="{base["online"]}" class="pulse" />
  <text x="655" y="24" class="mono online-text">online · VibeCoding (Gemini)</text>

  <!-- Left Column: Two-Tone NixOS ASCII Snowflake -->
  <g class="mono logo">
{render_logo(nix_light, nix_dark)}
  </g>

  <!-- Subtle Vertical Separator -->
  <line x1="276" y1="56" x2="276" y2="300" stroke="{base["divider"]}" stroke-width="1" stroke-dasharray="3,4" />

  <!-- Right Column: Fastfetch Info -->
  <g class="mono">
    <text x="300" y="67"><tspan class="host-user">minzekoi</tspan><tspan class="host-at">@</tspan><tspan class="host-name">nixos</tspan></text>
    <line x1="300" y1="79" x2="852" y2="79" stroke="{base["divider"]}" stroke-width="1" />
{info_rows_svg}
  </g>

  <!-- Terminal Palette Swatches -->
  <g>
{render_swatches(base["swatches"], base["swatch_border"])}
  </g>

  <!-- Quote & Active Accent Tag -->
  <text x="300" y="298" class="mono quote"># &quot;{escaped_quote}&quot;</text>
  <text x="852" y="298" text-anchor="end" class="mono quote-tag">[accent: {escaped_accent}]</text>

  <!-- Bottom Interactive Prompt (inline blinking cursor) -->
  <text x="28" y="351" class="mono prompt" xml:space="preserve"><tspan fill="{nix_light}" font-weight="700">minzekoi@nixos</tspan><tspan fill="{base["muted"]}">:</tspan><tspan fill="{nix_dark}" font-weight="700">~</tspan><tspan fill="{base["online"]}" font-weight="700">$ </tspan><tspan fill="{base["text"]}">nixos-rebuild switch --flake .#life </tspan><tspan fill="{nix_light}" class="cursor">█</tspan></text>
</svg>
"""


def main() -> None:
    today = datetime.now(TZ_UTC8).date()
    age_text = compute_age(today)
    state = load_state()
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for theme in ("dark", "light"):
        output_path = ASSETS_DIR / f"nix-terminal-{theme}.svg"
        output_path.write_text(render_svg(theme, age_text, state), encoding="utf-8")
        print(f"Wrote {output_path} (uptime: {age_text}, accent: {state['accent']})")


if __name__ == "__main__":
    main()
