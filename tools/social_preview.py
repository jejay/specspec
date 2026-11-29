"""Draw the repository's GitHub social preview as branding/social-preview.svg and .png.

The card has GitHub's recommended size of 1280 x 640. Its text is outlined from the
brand's Manrope font with the helpers of tools/readme_figures.py, and the logo is
branding/specspec-logo-dark.svg, so the SVG needs no fonts. With resvg on PATH the
script also renders the PNG, which is uploaded under Settings > General > Social
preview. Run it with any Python that has fontTools:

    python tools/social_preview.py

The pictogram is the one that opens the README, drawn by tools/readme_figures.py: the
graph editor's node shapes without text, colored by their depth from why to how, with
one implementation node and all its ancestors on heavier lines.
"""

from __future__ import annotations

import argparse
import html
import re
import shutil
import subprocess
from pathlib import Path

from readme_figures import MANROPE, SLANT, THEMES, face, num, pictogram

ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = 1280, 640
THEME = THEMES["dark"]
BG, INK, MUTED, FAINT, STOPS = (THEME[key] for key in ("bg", "ink", "muted", "faint", "stops"))
EDGE = "#435369"  # the pictogram's thin links on this surface
LEFT = 84
BASELINE = 568  # the footer and the why/how labels
GRAPH = dict(x=(820, 1170), y=(132, 468), node=40, ring=9, thin=2.75, heavy=6.5)

# GitHub's mark-github Octicon (16 x 16, MIT License).
GITHUB_MARK = (
    "M8 0c4.42 0 8 3.58 8 8a8.013 8.013 0 0 1-5.45 7.59c-.4.08-.55-.17-.55-.38 0-.27.01-1.13.01"
    "-2.2 0-.75-.25-1.23-.54-1.48 1.78-.2 3.65-.88 3.65-3.95 0-.88-.31-1.59-.82-2.15.08-.2.36"
    "-1.02-.08-2.12 0 0-.67-.22-2.2.82-.64-.18-1.32-.27-2-.27-.68 0-1.36.09-2 .27-1.53-1.03-2.2"
    "-.82-2.2-.82-.44 1.1-.16 1.92-.08 2.12-.51.56-.82 1.28-.82 2.15 0 3.06 1.86 3.75 3.64 3.95"
    "-.23.2-.44.55-.51 1.07-.46.21-1.61.55-2.33-.66-.15-.24-.6-.83-1.23-.82-.67.01-.27.38.01.53"
    ".34.19.73.9.82 1.13.16.45.68 1.31 2.69.94 0 .67.01 1.3.01 1.49 0 .21-.15.45-.55.38A7.995"
    " 7.995 0 0 1 0 8c0-4.42 3.58-8 8-8Z"
)


def gradient(gid: str, x1: float, x2: float) -> str:
    stops = "".join(f'<stop offset="{num(o)}" stop-color="{c}"/>' for o, c in STOPS)
    return (
        f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{num(x1)}" y1="0" '
        f'x2="{num(x2)}" y2="0">{stops}</linearGradient>'
    )


def text(
    weight: float,
    value: str,
    x: float,
    baseline: float,
    size: float,
    fill: str,
    slant: float = 0.0,
    anchor: str = "start",
) -> tuple[str, float]:
    """Outlined Manrope text and its width; Why and the labels are slanted for italics."""
    font = face(str(MANROPE), weight)
    width = font.width(value, size)
    x -= width if anchor == "end" else 0
    return f'<path fill="{fill}" d="{font.path(value, x, baseline, size, slant)}"/>', width


def logo(left: float, top: float, height: float) -> str:
    """The dark logo, placed by its visible artwork (x 66-872, y 33-231 of 960 x 256)."""
    scale = height / 198
    source = (ROOT / "branding" / "specspec-logo-dark.svg").read_text(encoding="utf8")
    body = re.sub(r"<(title|desc)[^>]*>.*?</\1>\s*", "", source, flags=re.S)
    return re.sub(
        r"<svg[^>]*>",
        f'<svg x="{num(left - 66 * scale)}" y="{num(top - 33 * scale)}" '
        f'width="{num(960 * scale)}" height="{num(256 * scale)}" viewBox="0 0 960 256">',
        body.strip(),
        count=1,
    )


def card() -> str:
    parts = [logo(LEFT, 68, 88)]
    lead, width = text(700, "The Missing ", LEFT, 318, 64, INK)
    why, _ = text(700, "Why", LEFT + width, 318, 64, STOPS[0][1], SLANT)
    rest, _ = text(700, "in Your Specification", LEFT, 394.8, 64, INK)
    parts += [lead, why, rest]
    parts += pictogram(THEME, EDGE, **GRAPH, gradient="chain")

    # The spectrum under the graph runs from why to how.
    first, last = GRAPH["x"]
    x0, x1 = first - 30, last + 22
    parts.append(
        f'<rect x="{num(x0)}" y="{BASELINE - 43}" width="{num(x1 - x0)}" height="6" rx="3" '
        'fill="url(#axis)"/>'
    )
    parts.append(text(650, "why", x0, BASELINE, 24, STOPS[0][1], SLANT)[0])
    parts.append(text(650, "how", x1, BASELINE, 24, STOPS[-1][1], SLANT, "end")[0])

    # The repository on GitHub and its license.
    mark = 30
    parts.append(
        f'<path fill="{INK}" transform="translate({LEFT} {num(BASELINE - mark * 0.82)}) '
        f'scale({num(mark / 16)})" d="{GITHUB_MARK}"/>'
    )
    repo, width = text(650, "jejay/specspec", LEFT + mark + 14, BASELINE, 24, INK)
    pill_x = LEFT + mark + 14 + width + 28
    label, label_width = text(650, "MIT License", pill_x + 16, BASELINE, 24, MUTED)
    parts += [
        repo,
        f'<rect x="{num(pill_x)}" y="{num(BASELINE - 24.5)}" width="{num(label_width + 32)}" '
        f'height="34.8" rx="17.4" fill="none" stroke="{FAINT}" stroke-width="2"/>',
        label,
    ]

    title = "specspec: The Missing Why in Your Specification"
    desc = (
        "The specspec logo above the headline The Missing Why in Your Specification, with "
        "Why in italics. Beside it, a small graph without text runs from a circle on the "
        "left, labeled why, through rounded cards to squares on the right, labeled how; "
        "heavier lines trace one square back through its cards to the circle. At the "
        "bottom: the GitHub mark, jejay/specspec and MIT License."
    )
    defs = gradient("chain", first - 24, last + 20) + gradient("axis", x0, x1)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
        f'viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title desc">\n'
        f'<title id="title">{html.escape(title)}</title>\n'
        f'<desc id="desc">{html.escape(desc)}</desc>\n'
        "<!-- Generated by tools/social_preview.py; edit the script, not this file. -->\n"
        f"<defs>{defs}</defs>\n"
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{BG}"/>\n' + "\n".join(parts) + "\n</svg>\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=ROOT / "branding")
    args = parser.parse_args()
    if not MANROPE.exists():
        parser.error(f"Manrope not found at {MANROPE}")
    args.out.mkdir(parents=True, exist_ok=True)
    svg = args.out / "social-preview.svg"
    svg.write_text(card(), encoding="utf-8", newline="\n")
    print(svg)
    resvg = shutil.which("resvg")
    if resvg is None:
        print("resvg is not on PATH; render the PNG with: resvg --skip-system-fonts SVG PNG")
        return
    png = svg.with_suffix(".png")
    subprocess.run([resvg, "--skip-system-fonts", str(svg), str(png)], check=True)
    print(png)


if __name__ == "__main__":
    main()
