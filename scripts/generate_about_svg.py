#!/usr/bin/env python3
"""Generate assets/about-v8.svg from about.txt.

Edit about.txt, then run:
    python3 scripts/generate_about_svg.py
"""

from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
INPUT_PATH = ROOT / "about.txt"
OUTPUT_PATH = ROOT / "assets" / "about-v8.svg"

TITLE = "about — zsh"
MIN_WIDTH = 600
FONT_SIZE = 24
CHAR_WIDTH = 14.5  # approx width per monospace char at 24px

# Custom vector icons (reference baseline y -> SVG markup)
ICONS: dict[str, tuple[int, str]] = {
    "🐧": (
        272,
        """      <ellipse cx="44" cy="264" rx="9" ry="11" fill="#1f2937" stroke="#e6edf3" stroke-width="1.5"/>
      <ellipse cx="44" cy="267" rx="5.5" ry="7.5" fill="#e6edf3"/>
      <circle cx="41" cy="258" r="1.6" fill="#0d1117"/>
      <circle cx="47" cy="258" r="1.6" fill="#0d1117"/>
      <path d="M40 267 L48 267 L44 272 Z" fill="#ffbd2e"/>""",
    ),
    "☁️": (
        306,
        """      <g fill="#4cc9f0">
        <circle cx="40" cy="300" r="6"/>
        <circle cx="48" cy="296" r="8"/>
        <circle cx="56" cy="301" r="6"/>
        <rect x="40" y="300" width="16" height="7" rx="3"/>
      </g>""",
    ),
    "☁": (
        306,
        """      <g fill="#4cc9f0">
        <circle cx="40" cy="300" r="6"/>
        <circle cx="48" cy="296" r="8"/>
        <circle cx="56" cy="301" r="6"/>
        <rect x="40" y="300" width="16" height="7" rx="3"/>
      </g>""",
    ),
    "🤖": (
        340,
        """      <line x1="44" y1="326" x2="44" y2="321" stroke="#ff8fb1" stroke-width="2"/>
      <circle cx="44" cy="320" r="2" fill="#ff8fb1"/>
      <rect x="36" y="326" width="16" height="13" rx="3" fill="#ff8fb1"/>
      <circle cx="41" cy="332" r="1.8" fill="#0d1117"/>
      <circle cx="47" cy="332" r="1.8" fill="#0d1117"/>""",
    ),
    "🌱": (
        434,
        """      <g fill="#00FFA3">
        <line x1="44" y1="438" x2="44" y2="422" stroke="#00FFA3" stroke-width="2"/>
        <path d="M44 425 C 36 425 35 416 40 413 C 44 417 44 422 44 425 Z"/>
        <path d="M44 421 C 46 411 54 409 57 412 C 55 420 50 424 44 421 Z"/>
      </g>""",
    ),
    "📍": (
        468,
        """      <path d="M44 476 C 38 468 36 463 36 458 A 8 8 0 1 1 52 458 C 52 463 50 468 44 476 Z" fill="#c084fc"/>
      <circle cx="44" cy="457" r="3" fill="#0d1117"/>""",
    ),
}


def split_icon(line: str) -> tuple[str | None, str]:
    """If line starts with a supported custom icon, return (icon, rest_of_text)."""
    for icon in ICONS:
        if line.startswith(icon):
            return icon, line[len(icon) :].lstrip()
    return None, line


def render_svg(text: str) -> str:
    raw_lines = text.strip("\n").splitlines()
    elements: list[str] = []

    y = 98
    prev_kind: str | None = None  # "cmd", "text", "icon", or None
    pending_gap = False
    max_x = MIN_WIDTH

    for raw in raw_lines:
        line = raw.rstrip()
        if not line:
            if prev_kind is not None:
                pending_gap = True
            continue

        if prev_kind is not None:
            if pending_gap:
                y += 58 if prev_kind == "icon" else 48
                pending_gap = False
            elif prev_kind == "cmd":
                y += 36
            elif prev_kind == "icon":
                y += 34
            else:
                y += 30

        if line.startswith("$ "):
            cmd = escape(line[2:])
            elements.append(
                f'    <text x="32" y="{y}"><tspan fill="#8b949e">$ </tspan>{cmd}</text>'
            )
            max_x = max(max_x, int(32 + len(line) * CHAR_WIDTH + 32))
            prev_kind = "cmd"
        else:
            icon, rest = split_icon(line)
            if icon is not None:
                ref_y, icon_svg = ICONS[icon]
                dy = y - ref_y
                elements.append(f'    <g transform="translate(0,{dy})">')
                elements.append(icon_svg)
                elements.append("    </g>")
                elements.append(
                    f'    <text x="68" y="{y}" fill="#e6edf3">{escape(rest)}</text>'
                )
                max_x = max(max_x, int(68 + len(rest) * CHAR_WIDTH + 32))
                prev_kind = "icon"
            else:
                elements.append(
                    f'    <text x="32" y="{y}" fill="#e6edf3">{escape(line)}</text>'
                )
                max_x = max(max_x, int(32 + len(line) * CHAR_WIDTH + 32))
                prev_kind = "text"

    # Trailing shell prompt
    if prev_kind is not None:
        y += 58 if prev_kind == "icon" else 48
    elements.append(
        f'    <text x="32" y="{y}"><tspan fill="#8b949e">$ </tspan><tspan>_</tspan></text>'
    )

    width = max_x
    height = y + 14
    title_x = width // 2
    body = "\n".join(elements)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">
  <style>
    @media (prefers-color-scheme: light) {{
      rect[fill="#0d1117"] {{ fill: #ffffff; }}
      rect[fill="#161b22"] {{ fill: #f6f8fa; }}
      text[fill="#e6edf3"] {{ fill: #24292f; }}
      text[fill="#8b949e"] {{ fill: #57606a; }}
      text[fill="#00FFA3"] {{ fill: #1a7f37; }}
      ellipse[stroke="#e6edf3"] {{ stroke: #24292f; }}
      ellipse[fill="#e6edf3"] {{ fill: #24292f; }}
      circle[fill="#0d1117"] {{ fill: #ffffff; }}
      line[stroke="#00FFA3"] {{ stroke: #1a7f37; }}
      path[fill="#00FFA3"] {{ fill: #1a7f37; }}
    }}
  </style>
  <rect width="{width}" height="{height}" rx="14" fill="#0d1117"/>
  <rect width="{width}" height="44" rx="14" fill="#161b22"/>
  <rect y="30" width="{width}" height="14" fill="#161b22"/>
  <circle cx="26" cy="22" r="7" fill="#ff5f56"/>
  <circle cx="50" cy="22" r="7" fill="#ffbd2e"/>
  <circle cx="74" cy="22" r="7" fill="#27c93f"/>
  <text x="{title_x}" y="28" text-anchor="middle" font-family="monospace" font-size="16" fill="#8b949e">{escape(TITLE)}</text>

  <g font-family="monospace" font-size="{FONT_SIZE}" fill="#00FFA3">
{body}
  </g>
</svg>
"""


def main() -> None:
    text = INPUT_PATH.read_text(encoding="utf-8")
    svg = render_svg(text)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(svg, encoding="utf-8")
    print(f"Generated {OUTPUT_PATH.relative_to(ROOT)} from {INPUT_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
