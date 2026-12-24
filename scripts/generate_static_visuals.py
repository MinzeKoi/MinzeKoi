#!/usr/bin/env python3
"""Generate stylized Niri Rice mockup SVG and 1280x640 Social Preview cover SVG."""

from __future__ import annotations

import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"

FONT_STACK = (
    "'JetBrains Mono', 'Fira Code', 'DejaVu Sans Mono', 'Liberation Mono', "
    "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"
)


def build_niri_rice_svg() -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="410" viewBox="0 0 880 410" role="img" aria-label="Niri scrollable-tiling desktop preview mockup">
  <defs>
    <clipPath id="desk-clip">
      <rect x="2" y="2" width="876" height="406" rx="12" ry="12" />
    </clipPath>
    <linearGradient id="wall-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0B111C" />
      <stop offset="50%" stop-color="#111C2E" />
      <stop offset="100%" stop-color="#0D1524" />
    </linearGradient>
    <radialGradient id="glow-a" cx="25%" cy="30%" r="48%">
      <stop offset="0%" stop-color="#5277C3" stop-opacity="0.34" />
      <stop offset="100%" stop-color="#5277C3" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="glow-b" cx="80%" cy="72%" r="42%">
      <stop offset="0%" stop-color="#7EBAE4" stop-opacity="0.22" />
      <stop offset="100%" stop-color="#7EBAE4" stop-opacity="0" />
    </radialGradient>
  </defs>
  <style>
    .mono {{ font-family: {FONT_STACK}; }}
    .wb {{ font-size: 11px; fill: #CBD5E1; }}
    .wb-act {{ font-size: 11px; font-weight: 700; fill: #0D1117; }}
    .wb-nix {{ font-size: 11px; font-weight: 700; fill: #7EBAE4; }}
    .win-title {{ font-size: 11px; fill: #8B949E; }}
    .win-title-act {{ font-size: 11px; font-weight: 700; fill: #7EBAE4; }}
    .code {{ font-size: 11px; fill: #E6EDF3; }}
    .kw {{ fill: #7EBAE4; font-weight: 700; }}
    .st {{ fill: #73DACA; }}
    .cm {{ fill: #6E7681; }}
    .num {{ fill: #E0AF68; }}
    .pur {{ fill: #BB9AF7; }}
    .ok {{ fill: #56D364; }}
    .cap {{ font-size: 11px; fill: #8B949E; }}
  </style>

  <!-- Outer Frame -->
  <rect x="2" y="2" width="876" height="406" rx="12" ry="12" fill="url(#wall-bg)" stroke="#30363D" stroke-width="1.5" />

  <g clip-path="url(#desk-clip)">
    <!-- Ambient Wallpaper Glows -->
    <rect x="2" y="2" width="876" height="406" fill="url(#glow-a)" />
    <rect x="2" y="2" width="876" height="406" fill="url(#glow-b)" />

    <!-- Waybar Top Panel -->
    <rect x="14" y="12" width="852" height="30" rx="8" fill="#161B22" fill-opacity="0.88" stroke="#30363D" stroke-width="1" />
    <rect x="22" y="17" width="66" height="20" rx="5" fill="#1F2A3C" stroke="#5277C3" stroke-width="0.9" />
    <text x="55" y="31" text-anchor="middle" class="mono wb-nix">* NixOS</text>
    <!-- Workspaces -->
    <rect x="98" y="17" width="22" height="20" rx="5" fill="#7EBAE4" />
    <text x="109" y="31" text-anchor="middle" class="mono wb-act">1</text>
    <rect x="124" y="17" width="22" height="20" rx="5" fill="#21262D" />
    <text x="135" y="31" text-anchor="middle" class="mono wb">2</text>
    <rect x="150" y="17" width="22" height="20" rx="5" fill="#21262D" />
    <text x="161" y="31" text-anchor="middle" class="mono wb">3</text>
    <text x="440" y="31" text-anchor="middle" class="mono wb">niri :: scrollable-tiling · column 2/3</text>
    <text x="854" y="31" text-anchor="end" class="mono wb">CPU 8% · MEM 4.2G · 15:55</text>

    <!-- Left Window (partially scrolled off left edge, authentic Niri feel) -->
    <g transform="translate(-38, 56)">
      <rect x="0" y="0" width="256" height="306" rx="10" fill="#0D1117" fill-opacity="0.94" stroke="#30363D" stroke-width="1.2" />
      <rect x="0" y="0" width="256" height="28" rx="10" fill="#161B22" />
      <line x1="0" y1="28" x2="256" y2="28" stroke="#30363D" stroke-width="1" />
      <text x="52" y="18" class="mono win-title">nvim flake.nix</text>
      <text x="52" y="54" class="mono code"><tspan class="cm">1</tspan>  {{</text>
      <text x="52" y="74" class="mono code"><tspan class="cm">2</tspan>    <tspan class="kw">inputs</tspan>.nixpkgs = {{</text>
      <text x="52" y="94" class="mono code"><tspan class="cm">3</tspan>      url = <tspan class="st">"nixos-unstable"</tspan>;</text>
      <text x="52" y="114" class="mono code"><tspan class="cm">4</tspan>    }};</text>
      <text x="52" y="134" class="mono code"><tspan class="cm">5</tspan>    <tspan class="kw">inputs</tspan>.niri.url =</text>
      <text x="52" y="154" class="mono code"><tspan class="cm">6</tspan>      <tspan class="st">"sodiboo/niri-flake"</tspan>;</text>
      <text x="52" y="174" class="mono code"><tspan class="cm">7</tspan>    <tspan class="kw">outputs</tspan> = {{ ... }}:</text>
      <text x="52" y="194" class="mono code"><tspan class="cm">8</tspan>      <tspan class="pur">nixosConfigurations</tspan></text>
      <text x="52" y="214" class="mono code"><tspan class="cm">9</tspan>        .minzekoi;</text>
      <text x="52" y="234" class="mono code"><tspan class="cm">10</tspan> }}</text>
      <rect x="44" y="276" width="204" height="22" rx="4" fill="#1F2A3C" />
      <text x="54" y="291" class="mono wb-nix">NORMAL  flake.nix  [nix]</text>
    </g>

    <!-- Center Focused Window (Niri #7EBAE4 Focus Ring) -->
    <g transform="translate(234, 56)">
      <rect x="0" y="0" width="412" height="306" rx="10" fill="#0D1117" fill-opacity="0.96" stroke="#7EBAE4" stroke-width="2.2" />
      <rect x="1" y="1" width="410" height="28" rx="9" fill="#161B22" />
      <line x1="1" y1="29" x2="411" y2="29" stroke="#30363D" stroke-width="1" />
      <circle cx="16" cy="15" r="4" fill="#7EBAE4" />
      <text x="28" y="19" class="mono win-title-act">alacritty — fastfetch (focused)</text>
      <text x="18" y="56" class="mono code"><tspan class="kw">minzekoi</tspan>@<tspan class="ok">nixos</tspan> ~ $ fastfetch</text>
      <line x1="18" y1="68" x2="394" y2="68" stroke="#30363D" stroke-width="1" />
      <!-- Mini Nix Icon -->
      <g transform="translate(64, 148)" stroke-width="6" stroke-linecap="round">
        <line x1="-26" y1="-15" x2="26" y2="15" stroke="#5277C3" />
        <line x1="-26" y1="15" x2="26" y2="-15" stroke="#7EBAE4" />
        <line x1="0" y1="-30" x2="0" y2="30" stroke="#7EBAE4" />
        <circle cx="0" cy="0" r="10" fill="#0D1117" stroke="#5277C3" stroke-width="3" />
      </g>
      <text x="132" y="100" class="mono code"><tspan class="kw">OS</tspan>     NixOS (Unstable)</text>
      <text x="132" y="122" class="mono code"><tspan class="kw">WM</tspan>     Niri (Wayland)</text>
      <text x="132" y="144" class="mono code"><tspan class="kw">Host</tspan>   SCUT · Energy</text>
      <text x="132" y="166" class="mono code"><tspan class="kw">Main</tspan>   VibeCoding</text>
      <text x="132" y="188" class="mono code"><tspan class="kw">Theme</tspan>  Nix Ice (#7EBAE4)</text>
      <!-- Palette dots -->
      <rect x="132" y="206" width="18" height="10" rx="2" fill="#5277C3" />
      <rect x="155" y="206" width="18" height="10" rx="2" fill="#7EBAE4" />
      <rect x="178" y="206" width="18" height="10" rx="2" fill="#73DACA" />
      <rect x="201" y="206" width="18" height="10" rx="2" fill="#56D364" />
      <rect x="224" y="206" width="18" height="10" rx="2" fill="#E0AF68" />
      <rect x="247" y="206" width="18" height="10" rx="2" fill="#BB9AF7" />
      <text x="18" y="256" class="mono code"><tspan class="ok">[ok]</tspan> switch succeeded in 4.2s</text>
      <text x="18" y="280" class="mono code"><tspan class="kw">minzekoi</tspan>@nixos ~ $ <tspan class="kw">_</tspan></text>
    </g>

    <!-- Right Window (partially scrolled off right edge) -->
    <g transform="translate(662, 56)">
      <rect x="0" y="0" width="256" height="306" rx="10" fill="#0D1117" fill-opacity="0.94" stroke="#30363D" stroke-width="1.2" />
      <rect x="0" y="0" width="256" height="28" rx="10" fill="#161B22" />
      <line x1="0" y1="28" x2="256" y2="28" stroke="#30363D" stroke-width="1" />
      <text x="16" y="18" class="mono win-title">gemini-cli — VibeCoding</text>
      <text x="16" y="58" class="mono code"><tspan class="pur">&gt;</tspan> tune my niri border</text>
      <text x="16" y="84" class="mono code"><tspan class="kw">Gemini:</tspan> Setting active</text>
      <text x="16" y="104" class="mono code">focus-ring to <tspan class="st">#7EBAE4</tspan></text>
      <text x="16" y="124" class="mono code">width <tspan class="num">2.0</tspan>, gaps <tspan class="num">12</tspan>px.</text>
      <text x="16" y="160" class="mono code"><tspan class="ok">✓</tspan> home-manager synced</text>
      <text x="16" y="182" class="mono code"><tspan class="ok">✓</tspan> niri msg validate</text>
      <text x="16" y="204" class="mono code"><tspan class="cm">Ready for next prompt.</tspan></text>
    </g>

    <!-- Bottom Caption Strip -->
    <rect x="2" y="376" width="876" height="32" fill="#0D1117" fill-opacity="0.88" />
    <line x1="2" y1="376" x2="878" y2="376" stroke="#30363D" stroke-width="1" />
    <text x="440" y="396" text-anchor="middle" class="mono cap">Preview mockup · Save your real desktop screenshot to assets/niri-rice.png to replace</text>
  </g>
</svg>
"""


def build_nix_snowflake_paths() -> str:
    """Build a crisp geometric 6-arm NixOS-inspired lambda ring emblem centered at (0,0)."""
    arms = []
    for i in range(6):
        angle = i * 60
        color = "#7EBAE4" if i % 2 == 0 else "#5277C3"
        arms.append(
            f'      <g transform="rotate({angle})">\n'
            f'        <polygon points="-14,-96 12,-96 50,-30 100,-30 88,-8 36,-8 -2,-70 -14,-70" fill="{color}" />\n'
            f'      </g>'
        )
    return "\n".join(arms)


def build_social_preview_svg() -> str:
    # Subtle dot matrix points
    dots = []
    for gx in range(48, 1260, 48):
        for gy in range(40, 620, 48):
            dist = math.hypot(gx - 280, gy - 320)
            opacity = 0.08 if dist < 420 else 0.14
            dots.append(f'    <circle cx="{gx}" cy="{gy}" r="1.4" fill="#5277C3" opacity="{opacity}" />')
    dots_svg = "\n".join(dots)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="640" viewBox="0 0 1280 640" role="img" aria-label="MinzeKoi/NixOS-Configuration-Public Social Preview">
  <defs>
    <radialGradient id="sp-glow-1" cx="22%" cy="48%" r="44%">
      <stop offset="0%" stop-color="#5277C3" stop-opacity="0.32" />
      <stop offset="100%" stop-color="#0D1117" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="sp-glow-2" cx="85%" cy="18%" r="36%">
      <stop offset="0%" stop-color="#7EBAE4" stop-opacity="0.18" />
      <stop offset="100%" stop-color="#0D1117" stop-opacity="0" />
    </radialGradient>
    <linearGradient id="sp-border" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#7EBAE4" />
      <stop offset="50%" stop-color="#5277C3" />
      <stop offset="100%" stop-color="#30363D" />
    </linearGradient>
    <clipPath id="sp-clip">
      <rect x="0" y="0" width="1280" height="640" />
    </clipPath>
  </defs>
  <style>
    .mono {{ font-family: {FONT_STACK}; }}
    .sans {{ font-family: 'Inter', 'DejaVu Sans', 'Liberation Sans', ui-sans-serif, system-ui, sans-serif; }}
    .owner {{ font-size: 28px; font-weight: 500; fill: #8B949E; }}
    .title {{ font-size: 46px; font-weight: 800; fill: #E6EDF3; letter-spacing: -0.5px; }}
    .title-accent {{ font-size: 46px; font-weight: 800; fill: #7EBAE4; letter-spacing: -0.5px; }}
    .sub {{ font-size: 21px; font-weight: 400; fill: #9DB2CE; }}
    .pill {{ font-size: 16px; font-weight: 600; fill: #7EBAE4; }}
    .cmd {{ font-size: 19px; fill: #E6EDF3; }}
  </style>

  <g clip-path="url(#sp-clip)">
    <!-- Canvas -->
    <rect x="0" y="0" width="1280" height="640" fill="#0D1117" />
    <rect x="0" y="0" width="1280" height="640" fill="url(#sp-glow-1)" />
    <rect x="0" y="0" width="1280" height="640" fill="url(#sp-glow-2)" />

    <!-- Dot Matrix -->
{dots_svg}

    <!-- Subtle Frame -->
    <rect x="28" y="28" width="1224" height="584" rx="22" fill="none" stroke="url(#sp-border)" stroke-width="2" opacity="0.65" />

    <!-- Left Glass Emblem Card -->
    <rect x="78" y="138" width="320" height="320" rx="28" fill="#161B22" fill-opacity="0.82" stroke="#5277C3" stroke-width="1.8" />
    <g transform="translate(238, 298) scale(1.0)">
{build_nix_snowflake_paths()}
    </g>

    <!-- Right Typography -->
    <text x="454" y="206" class="mono owner">MinzeKoi /</text>
    <text x="454" y="266" class="sans title">NixOS-Configuration</text>
    <text x="454" y="320" class="sans title-accent">-Public</text>

    <text x="454" y="378" class="sans sub">Declarative NixOS Flakes × Niri Scrollable-Tiling Wayland</text>

    <!-- 4 Pill Tags -->
    <g class="mono">
      <rect x="454" y="416" width="154" height="40" rx="20" fill="#1F2A3C" stroke="#5277C3" stroke-width="1.4" />
      <text x="531" y="442" text-anchor="middle" class="pill">NixOS Flakes</text>

      <rect x="622" y="416" width="112" height="40" rx="20" fill="#1F2A3C" stroke="#5277C3" stroke-width="1.4" />
      <text x="678" y="442" text-anchor="middle" class="pill">Niri WM</text>

      <rect x="748" y="416" width="118" height="40" rx="20" fill="#1F2A3C" stroke="#5277C3" stroke-width="1.4" />
      <text x="807" y="442" text-anchor="middle" class="pill">Wayland</text>

      <rect x="880" y="416" width="144" height="40" rx="20" fill="#1F2A3C" stroke="#7EBAE4" stroke-width="1.4" />
      <text x="952" y="442" text-anchor="middle" class="pill">VibeCoding</text>
    </g>

    <!-- Bottom Terminal Command Bar -->
    <rect x="78" y="512" width="1124" height="58" rx="14" fill="#161B22" stroke="#30363D" stroke-width="1.5" />
    <circle cx="108" cy="541" r="6" fill="#56D364" />
    <text x="130" y="548" class="mono cmd" xml:space="preserve"><tspan fill="#7EBAE4" font-weight="700">minzekoi@nixos</tspan><tspan fill="#8B949E">:</tspan><tspan fill="#5277C3" font-weight="700">~</tspan><tspan fill="#56D364" font-weight="700">$ </tspan>sudo nixos-rebuild switch --flake .#nixos<tspan fill="#7EBAE4"> █</tspan></text>
    <text x="1174" y="548" text-anchor="end" class="mono owner" style="font-size:15px;">SCUT · Energy &amp; Power</text>
  </g>
</svg>
"""


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    rice_path = ASSETS_DIR / "niri-rice-preview.svg"
    rice_path.write_text(build_niri_rice_svg(), encoding="utf-8")
    print(f"Wrote {rice_path}")

    cover_path = ASSETS_DIR / "social-preview-nixos-config.svg"
    cover_path.write_text(build_social_preview_svg(), encoding="utf-8")
    print(f"Wrote {cover_path}")


if __name__ == "__main__":
    main()
