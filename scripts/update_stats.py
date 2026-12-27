#!/usr/bin/env python3
"""Generate native NixOS-styled GitHub stats & featured repo pin SVGs (zero external CDN)."""

from __future__ import annotations

import html
import json
import os
from pathlib import Path
import sys
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
CACHE_PATH = ROOT / "data" / "stats_cache.json"

USERNAME = "MinzeKoi"

FEATURED_REPOS: list[dict] = [
    {
        "name": "Swipe-Review",
        "asset_prefix": "repo-swipe-review",
        "pills": ["AI Study", "Cards", "Skill"],
        "default_desc": "AI-led swipeable card-stream study skill 把厚厚的 PDF 和长讲义，拆成一叠能左右滑的交互式 HTML 课程。",
        "bilingual_desc": [
            "把厚厚的 PDF 和长讲义，拆成一叠能左右滑的交互式 HTML 课程（AI 学习卡片 Skill）",
            "AI-led swipeable card-stream study skill turning PDFs & notes into interactive HTML.",
        ],
        "default_lang": "Python",
    },
    {
        "name": "NixOS-Configuration-Public",
        "asset_prefix": "nix-repo-card",
        "pills": ["Flakes", "Niri", "Wayland"],
        "default_desc": "Declarative NixOS Flakes + Niri scrollable-tiling Wayland configuration",
        "bilingual_desc": [
            "多主机 NixOS Flakes + Home Manager + Niri + Noctalia 声明式配置（脱敏公开版）",
            "Multi-host NixOS Flakes + Home Manager + Niri + Noctalia config (sanitized release).",
        ],
        "default_lang": "Nix",
    },
]

FONT_STACK = (
    "'JetBrains Mono', 'Fira Code', 'DejaVu Sans Mono', 'Noto Sans CJK SC', "
    "'WenQuanYi Micro Hei', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"
)

LANG_COLORS = {
    "Nix": "#7EBAE4",
    "Python": "#5277C3",
    "Shell": "#73DACA",
    "Markdown": "#56D364",
    "Lua": "#BB9AF7",
    "TypeScript": "#3178C6",
    "JavaScript": "#E0AF68",
    "Rust": "#DEA584",
    "C": "#8B949E",
    "C++": "#F34B7D",
    "HTML": "#E34C26",
    "CSS": "#563D7C",
}

THEMES = {
    "dark": {
        "bg": "#0D1117",
        "card_bg": "#161B22",
        "header_bg": "#161B22",
        "border": "#30363D",
        "accent": "#7EBAE4",
        "accent2": "#5277C3",
        "text": "#E6EDF3",
        "muted": "#8B949E",
        "track": "#21262D",
        "online": "#56D364",
        "pill_bg": "#1F2A3C",
    },
    "light": {
        "bg": "#FFFFFF",
        "card_bg": "#F6F8FA",
        "header_bg": "#F6F8FA",
        "border": "#D0D7DE",
        "accent": "#5277C3",
        "accent2": "#3A5BA0",
        "text": "#1F2328",
        "muted": "#57606A",
        "track": "#E1E6EC",
        "online": "#1A7F37",
        "pill_bg": "#E8F1FA",
    },
}


def char_width(ch: str) -> int:
    return 2 if ord(ch) > 0x2E7F else 1


def truncate_display(text: str, max_units: int = 94) -> str:
    """Truncate text by terminal display width, avoiding mid-ASCII-word breaks."""
    cleaned = " ".join(text.split())
    total = sum(char_width(c) for c in cleaned)
    if total <= max_units:
        return cleaned

    budget = max_units - 2
    acc = 0
    cut = 0
    for idx, ch in enumerate(cleaned):
        w = char_width(ch)
        if acc + w > budget:
            break
        acc += w
        cut = idx + 1

    # Avoid chopping an ASCII word in half when a nearby space exists.
    prefix = cleaned[:cut]
    if cut < len(cleaned) and cleaned[cut].isascii() and cleaned[cut].isalnum():
        last_space = prefix.rfind(" ")
        if last_space > len(prefix) // 2:
            prefix = prefix[:last_space]
    return prefix.rstrip(" ,;:-/(") + "…"


def github_get(url: str) -> object:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "MinzeKoi-Profile-Stats",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_live_stats() -> dict | None:
    try:
        user = github_get(f"https://api.github.com/users/{USERNAME}")
        repos = github_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner")
        if not isinstance(user, dict) or not isinstance(repos, list):
            return None

        own_repos = [r for r in repos if isinstance(r, dict) and not r.get("fork")]
        total_stars = sum(int(r.get("stargazers_count") or 0) for r in own_repos)
        total_forks = sum(int(r.get("forks_count") or 0) for r in own_repos)

        # Aggregate language breakdown via repo language bytes (up to 15 repos).
        lang_bytes: dict[str, int] = {}
        for r in own_repos[:15]:
            lang_url = r.get("languages_url")
            if not lang_url:
                continue
            try:
                langs = github_get(str(lang_url))
                if isinstance(langs, dict):
                    for name, count in langs.items():
                        lang_bytes[name] = lang_bytes.get(name, 0) + int(count or 0)
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
                continue

        cached = load_cache()
        total_bytes = sum(lang_bytes.values())
        languages = []
        if total_bytes > 0:
            sorted_langs = sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)
            top = sorted_langs[:5]
            other_bytes = sum(v for _, v in sorted_langs[5:])
            for name, b in top:
                pct = round(b * 100.0 / total_bytes, 1)
                languages.append(
                    {"name": name, "pct": pct, "color": LANG_COLORS.get(name, "#8B949E")}
                )
            if other_bytes > 0:
                languages.append(
                    {
                        "name": "Other",
                        "pct": round(other_bytes * 100.0 / total_bytes, 1),
                        "color": "#8B949E",
                    }
                )

        repos_by_lower = {str(r.get("name") or "").lower(): r for r in repos if isinstance(r, dict)}
        cached_repos = cached.get("repos") or {}
        featured_data: dict[str, dict] = {}
        for spec in FEATURED_REPOS:
            target_name = spec["name"]
            info = repos_by_lower.get(target_name.lower())
            if info:
                raw_desc = str(info.get("description") or spec["default_desc"])
                featured_data[target_name] = {
                    "name": str(info.get("name") or target_name),
                    "description": truncate_display(raw_desc, 94),
                    "language": str(info.get("language") or spec["default_lang"]),
                    "stars": int(info.get("stargazers_count") or 0),
                    "forks": int(info.get("forks_count") or 0),
                    "updated": str(info.get("pushed_at") or "")[:10] or "2026-12-24",
                }
            elif target_name in cached_repos:
                featured_data[target_name] = cached_repos[target_name]
            else:
                featured_data[target_name] = {
                    "name": target_name,
                    "description": truncate_display(spec["default_desc"], 94),
                    "language": spec["default_lang"],
                    "stars": 0,
                    "forks": 0,
                    "updated": "2026-12-24",
                }

        return {
            "updated": str(user.get("updated_at") or "")[:10] or "2026-12-24",
            "followers": int(user.get("followers") or 0),
            "public_repos": int(user.get("public_repos") or len(own_repos)),
            "total_stars": total_stars,
            "total_forks": total_forks,
            "repos": featured_data,
            "languages": languages or cached.get("languages", []),
        }
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
        print(f"[warn] Live GitHub fetch failed ({exc}); using cached stats.")
        return None


def load_cache() -> dict:
    return json.loads(CACHE_PATH.read_text(encoding="utf-8"))


def render_stats_svg(theme_name: str, stats: dict) -> str:
    p = THEMES[theme_name]

    metric_cards = [
        ("TOTAL STARS", str(stats["total_stars"]), 28, 62),
        ("PUBLIC REPOS", str(stats["public_repos"]), 224, 62),
        ("FOLLOWERS", str(stats["followers"]), 28, 128),
        ("TOTAL FORKS", str(stats["total_forks"]), 224, 128),
    ]
    metrics_svg = "\n".join(
        f'  <rect x="{x}" y="{y}" width="182" height="54" rx="8" fill="{p["card_bg"]}" stroke="{p["border"]}" stroke-width="1" />\n'
        f'  <text x="{x + 14}" y="{y + 20}" class="mono m-label">{label}</text>\n'
        f'  <text x="{x + 14}" y="{y + 42}" class="mono m-val">{html.escape(val)}</text>'
        for label, val, x, y in metric_cards
    )

    lang_rows = []
    bar_x = 468
    bar_w = 382
    start_y = 84
    step_y = 28
    for idx, item in enumerate(stats["languages"][:6]):
        y = start_y + idx * step_y
        name = html.escape(str(item["name"]))
        pct = max(0.0, min(100.0, float(item["pct"])))
        color = str(item.get("color") or p["accent"])
        fill_w = max(4.0, (bar_w - 176) * (pct / 100.0))
        lang_rows.append(
            f'  <circle cx="{bar_x + 5}" cy="{y - 4}" r="4.5" fill="{color}" />\n'
            f'  <text x="{bar_x + 18}" y="{y}" class="mono l-name">{name}</text>\n'
            f'  <rect x="{bar_x + 114}" y="{y - 10}" width="{bar_w - 176}" height="10" rx="5" fill="{p["track"]}" />\n'
            f'  <rect x="{bar_x + 114}" y="{y - 10}" width="{fill_w:.1f}" height="10" rx="5" fill="{color}" />\n'
            f'  <text x="{bar_x + bar_w}" y="{y}" text-anchor="end" class="mono l-pct">{pct:4.1f}%</text>'
        )
    langs_svg = "\n".join(lang_rows)

    eff_pct = 38.0
    eff_track_w = 378
    eff_fill_w = eff_track_w * (eff_pct / 100.0)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="260" viewBox="0 0 880 260" role="img" aria-label="MinzeKoi NixOS GitHub Stats and Top Languages">
  <defs>
    <clipPath id="stats-clip-{theme_name}">
      <rect x="2" y="2" width="876" height="256" rx="12" ry="12" />
    </clipPath>
    <linearGradient id="thermal-grad-{theme_name}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{p["accent2"]}" />
      <stop offset="100%" stop-color="{p["accent"]}" />
    </linearGradient>
  </defs>
  <style>
    .mono {{ font-family: {FONT_STACK}; }}
    .hdr {{ font-size: 12px; fill: {p["muted"]}; }}
    .hdr-cmd {{ font-size: 12px; font-weight: 700; fill: {p["accent"]}; }}
    .m-label {{ font-size: 10.5px; font-weight: 600; fill: {p["muted"]}; letter-spacing: 0.6px; }}
    .m-val {{ font-size: 20px; font-weight: 700; fill: {p["text"]}; }}
    .sec {{ font-size: 11px; font-weight: 700; fill: {p["accent"]}; letter-spacing: 0.6px; }}
    .l-name {{ font-size: 12px; fill: {p["text"]}; }}
    .l-pct {{ font-size: 12px; fill: {p["muted"]}; }}
    .th-text {{ font-size: 11.5px; fill: {p["muted"]}; }}
    .th-val {{ font-size: 11.5px; font-weight: 700; fill: {p["online"]}; }}
  </style>

  <rect x="2" y="2" width="876" height="256" rx="12" ry="12" fill="{p["bg"]}" stroke="{p["border"]}" stroke-width="1.5" />
  <g clip-path="url(#stats-clip-{theme_name})">
    <rect x="2" y="2" width="876" height="36" fill="{p["header_bg"]}" />
    <line x1="2" y1="38" x2="878" y2="38" stroke="{p["border"]}" stroke-width="1" />
  </g>

  <text x="20" y="24" class="mono hdr-cmd">$ nix-stat --all --thermal</text>
  <text x="856" y="24" text-anchor="end" class="mono hdr">snapshot · {html.escape(str(stats["updated"]))} · zero-cdn svg</text>

  <!-- Left Half: Metric Grid -->
{metrics_svg}

  <!-- Thermal Efficiency Bar -->
  <rect x="28" y="194" width="378" height="46" rx="8" fill="{p["card_bg"]}" stroke="{p["border"]}" stroke-width="1" />
  <text x="42" y="213" class="mono th-text">CARNOT η = 1 - Tc/Th</text>
  <text x="392" y="213" text-anchor="end" class="mono th-val">38.0% nominal</text>
  <rect x="42" y="222" width="{eff_track_w - 28}" height="8" rx="4" fill="{p["track"]}" />
  <rect x="42" y="222" width="{eff_fill_w - 11:.1f}" height="8" rx="4" fill="url(#thermal-grad-{theme_name})" />

  <!-- Vertical Divider -->
  <line x1="436" y1="56" x2="436" y2="240" stroke="{p["border"]}" stroke-width="1" stroke-dasharray="3,4" />

  <!-- Right Half: Top Languages -->
  <text x="468" y="65" class="mono sec">TOP LANGUAGES</text>
  <text x="850" y="65" text-anchor="end" class="mono hdr">by repo bytes</text>
{langs_svg}
</svg>
"""


def render_pills(pills: list[str], p: dict[str, str]) -> str:
    """Place right-aligned rounded pills from x=858 leftward with dynamic widths."""
    elements = []
    right = 858
    for label in reversed(pills):
        w = max(52, int(len(label) * 7.2 + 24))
        x = right - w
        cx = x + w / 2.0
        elements.append(
            f'  <rect x="{x}" y="18" width="{w}" height="22" rx="11" '
            f'fill="{p["pill_bg"]}" stroke="{p["accent2"]}" stroke-width="0.9" />\n'
            f'  <text x="{cx:.1f}" y="33" text-anchor="middle" class="mono pill">{html.escape(label)}</text>'
        )
        right = x - 8
    return "\n".join(reversed(elements))


def render_repo_card_svg(
    theme_name: str,
    repo: dict,
    pills: list[str],
    bilingual_desc: list[str] | None = None,
) -> str:
    p = THEMES[theme_name]
    name = html.escape(str(repo["name"]))
    if bilingual_desc and len(bilingual_desc) == 2:
        desc_primary = html.escape(bilingual_desc[0])
        desc_secondary = html.escape(bilingual_desc[1])
        desc_svg = (
            f'  <text x="26" y="61" class="mono desc">{desc_primary}</text>\n'
            f'  <text x="26" y="83" class="mono desc-sub">{desc_secondary}</text>'
        )
    else:
        desc = html.escape(truncate_display(str(repo["description"]), 94))
        desc_svg = f'  <text x="26" y="68" class="mono desc">{desc}</text>'
    lang = html.escape(str(repo.get("language") or "Nix"))
    lang_color = LANG_COLORS.get(str(repo.get("language") or "Nix"), p["accent"])
    stars = int(repo.get("stars") or 0)
    forks = int(repo.get("forks") or 0)
    updated = html.escape(str(repo.get("updated") or "2026-12-24"))
    pills_svg = render_pills(pills, p)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="134" viewBox="0 0 880 134" role="img" aria-label="Pinned Repository: MinzeKoi/{name}">
  <style>
    .mono {{ font-family: {FONT_STACK}; }}
    .owner {{ font-size: 14px; fill: {p["muted"]}; }}
    .repo {{ font-size: 15.5px; font-weight: 700; fill: {p["accent"]}; }}
    .desc {{ font-size: 12.2px; fill: {p["text"]}; }}
    .desc-sub {{ font-size: 11.4px; fill: {p["muted"]}; }}
    .meta {{ font-size: 11.5px; fill: {p["muted"]}; }}
    .pill {{ font-size: 10.5px; font-weight: 600; fill: {p["accent"]}; }}
  </style>

  <rect x="2" y="2" width="876" height="130" rx="12" ry="12" fill="{p["card_bg"]}" stroke="{p["accent2"]}" stroke-width="1.4" />
  <rect x="2" y="18" width="4" height="98" rx="2" fill="{p["accent"]}" />

  <!-- Repo Icon -->
  <g transform="translate(24, 21)" fill="none" stroke="{p["accent"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
    <path d="M4 2h10a2 2 0 0 1 2 2v12H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2z" />
    <path d="M2 12h14" />
  </g>

  <text x="50" y="34" class="mono"><tspan class="owner">MinzeKoi / </tspan><tspan class="repo">{name}</tspan></text>

  <!-- Right Tag Pills -->
{pills_svg}

  <!-- Description -->
{desc_svg}

  <!-- Footer Metadata -->
  <circle cx="31" cy="109" r="5" fill="{lang_color}" />
  <text x="42" y="113" class="mono meta">{lang}</text>
  <text x="116" y="113" class="mono meta">★ {stars}</text>
  <text x="180" y="113" class="mono meta">⑂ {forks}</text>
  <text x="854" y="113" text-anchor="end" class="mono meta">updated · {updated}</text>
</svg>
"""


def main() -> None:
    offline = "--offline" in sys.argv
    stats = None if offline else fetch_live_stats()
    if stats is not None:
        CACHE_PATH.write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Fetched live stats and updated {CACHE_PATH}")
    else:
        stats = load_cache()
        print(f"Using cached stats from {CACHE_PATH}")

    repos_map = stats.get("repos") or {}
    if not repos_map and isinstance(stats.get("repo"), dict):
        repos_map = {stats["repo"]["name"]: stats["repo"]}

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for theme in ("dark", "light"):
        stats_path = ASSETS_DIR / f"nix-stats-{theme}.svg"
        stats_path.write_text(render_stats_svg(theme, stats), encoding="utf-8")
        print(f"Wrote {stats_path}")
        for spec in FEATURED_REPOS:
            repo_info = repos_map.get(spec["name"]) or {
                "name": spec["name"],
                "description": spec["default_desc"],
                "language": spec["default_lang"],
                "stars": 0,
                "forks": 0,
                "updated": stats.get("updated", "2026-12-24"),
            }
            repo_path = ASSETS_DIR / f"{spec['asset_prefix']}-{theme}.svg"
            repo_path.write_text(
                render_repo_card_svg(theme, repo_info, spec["pills"], spec.get("bilingual_desc")),
                encoding="utf-8",
            )
            print(f"Wrote {repo_path}")


if __name__ == "__main__":
    main()
