"""Draw the README figures in docs/images as light and dark SVGs.

The figures are self-contained: text is outlined from the brand's Manrope font
(and a monospace font for file references), so GitHub and PyPI show the same
lettering without loading fonts. Run with any Python that has fontTools:

    python tools/readme_figures.py
    python tools/readme_figures.py --manrope PATH/Manrope[wght].ttf --mono PATH/DejaVuSansMono.ttf

By default Manrope comes from the sibling specspec-branding workspace's final
brand kit. Colors follow the selected Spectrum flow identity; node shapes follow
the graph editor (circle manifesto, rounded requirement, square implementation).
The pictogram of the opening figure is also drawn by tools/social_preview.py.
"""

from __future__ import annotations

import argparse
import html
import math
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parents[1]
MANROPE = ROOT.parent / "specspec-branding" / "final" / "fonts" / "Manrope[wght].ttf"
MONO_CANDIDATES = [
    Path("C:/Windows/Fonts/DejaVuSansMono.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"),
    Path("/usr/share/fonts/TTF/DejaVuSansMono.ttf"),
    Path("/Library/Fonts/DejaVuSansMono.ttf"),
]

THEMES = {
    "light": dict(
        bg="#F3F5F5",
        ink="#29354D",
        muted="#596575",
        faint="#8A95A5",
        node="#FFFFFF",
        line="#C3CCD7",
        shade="#E6EAF0",
        deep="#D6DCE6",
        shade_line="#AEB8C5",
        stops=[
            (0, "#8C4FC2"),
            (0.24, "#3C78D6"),
            (0.45, "#18A6AC"),
            (0.64, "#6BAA3D"),
            (0.83, "#D59624"),
            (1, "#D9564E"),
        ],
        added="#1E8A66",
        deleted="#C2474A",
    ),
    "dark": dict(
        bg="#18202B",
        ink="#ECF1FA",
        muted="#B8C4D4",
        faint="#7D8A9C",
        node="#2A3649",
        line="#465568",
        shade="#1C2532",
        deep="#232E3E",
        shade_line="#5A6A80",
        stops=[
            (0, "#AE89E2"),
            (0.24, "#7BA4EF"),
            (0.45, "#5ECBD2"),
            (0.64, "#98C86F"),
            (0.83, "#E5BA58"),
            (1, "#F28F82"),
        ],
        added="#5CCB9F",
        deleted="#EE8A8A",
    ),
}


# outlined text ----------------------------------------------------------------


def num(value: float) -> str:
    text = f"{value:.1f}".rstrip("0").rstrip(".")
    return "0" if text in {"-0", ""} else text


def short(value: float) -> str:
    text = num(value)
    if text.startswith("0."):
        return text[1:]
    if text.startswith("-0."):
        return "-" + text[2:]
    return text


class RelativePathPen(BasePen):
    """Compact path data: relative commands on a 0.1 px grid without rounding drift."""

    def __init__(self, glyphs=None):
        super().__init__(glyphs)
        self.commands: list[str] = []
        self.current = (0.0, 0.0)
        self.start = (0.0, 0.0)

    def _relative(self, point):
        x, y = round(point[0], 1), round(point[1], 1)
        return (x, y), (x - self.current[0], y - self.current[1])

    def _emit(self, command, *deltas):
        self.commands.append(command + " ".join(map(short, deltas)).replace(" -", "-"))

    def _moveTo(self, pt):
        end, delta = self._relative(pt)
        self._emit("m", *delta)
        self.current = self.start = end

    def _lineTo(self, pt):
        end, delta = self._relative(pt)
        self._emit("l", *delta)
        self.current = end

    def _qCurveToOne(self, pt1, pt2):
        _, control = self._relative(pt1)
        end, delta = self._relative(pt2)
        self._emit("q", *control, *delta)
        self.current = end

    def _curveToOne(self, pt1, pt2, pt3):
        _, first = self._relative(pt1)
        _, second = self._relative(pt2)
        end, delta = self._relative(pt3)
        self._emit("c", *first, *second, *delta)
        self.current = end

    def _closePath(self):
        self.commands.append("z")
        self.current = self.start


class Face:
    """One font instance with advance widths and GPOS pair kerning."""

    def __init__(self, path: Path, weight: float | None = None):
        font = TTFont(path)
        if weight is not None and "fvar" in font:
            font = instantiateVariableFont(font, {"wght": weight})
        self.glyphs = font.getGlyphSet()
        self.cmap = font.getBestCmap()
        self.upm = font["head"].unitsPerEm
        self.pairs: dict[tuple[str, str], int] = {}
        self.classes: list[tuple[set[str], dict, dict, list]] = []
        if "GPOS" in font:
            self._read_kerning(font["GPOS"].table)

    def _read_kerning(self, table) -> None:
        indices = [
            index
            for record in table.FeatureList.FeatureRecord
            if record.FeatureTag == "kern"
            for index in record.Feature.LookupListIndex
        ]
        for index in dict.fromkeys(indices):
            lookup = table.LookupList.Lookup[index]
            for sub in lookup.SubTable:
                if lookup.LookupType == 9:
                    if sub.ExtensionLookupType != 2:
                        continue
                    sub = sub.ExtSubTable
                elif lookup.LookupType != 2:
                    continue
                if sub.Format == 1:
                    for first, pair_set in zip(sub.Coverage.glyphs, sub.PairSet, strict=True):
                        for record in pair_set.PairValueRecord:
                            value = getattr(record.Value1, "XAdvance", 0) if record.Value1 else 0
                            self.pairs.setdefault((first, record.SecondGlyph), value)
                elif sub.Format == 2:
                    self.classes.append(
                        (
                            set(sub.Coverage.glyphs),
                            sub.ClassDef1.classDefs if sub.ClassDef1 else {},
                            sub.ClassDef2.classDefs if sub.ClassDef2 else {},
                            sub.Class1Record,
                        )
                    )

    def glyph(self, char: str) -> str:
        name = self.cmap.get(ord(char))
        if name is None:
            raise ValueError(f"missing glyph for {char!r}")
        return name

    def kern(self, left: str, right: str) -> int:
        if (left, right) in self.pairs:
            return self.pairs[(left, right)]
        for coverage, first, second, records in self.classes:
            if left in coverage:
                value = records[first.get(left, 0)].Class2Record[second.get(right, 0)].Value1
                return getattr(value, "XAdvance", 0) if value else 0
        return 0

    def _advances(self, text: str, size: float):
        scale = size / self.upm
        x, previous = 0.0, None
        for char in text:
            name = self.glyph(char)
            if previous is not None:
                x += self.kern(previous, name) * scale
            yield name, x
            x += self.glyphs[name].width * scale
            previous = name
        yield None, x

    def width(self, text: str, size: float) -> float:
        return list(self._advances(text, size))[-1][1]

    def path(self, text: str, x: float, baseline: float, size: float, slant: float = 0.0) -> str:
        """Outlined text; a slant leans the glyphs to the right around the baseline."""
        scale = size / self.upm
        pen = RelativePathPen(self.glyphs)
        for name, offset in self._advances(text, size):
            if name is not None:
                transform = (scale, 0, scale * slant, -scale, x + offset, baseline)
                self.glyphs[name].draw(TransformPen(pen, transform))
        return "".join(pen.commands)

    def ink(self, text: str, size: float, slant: float = 0.0) -> tuple[float, float]:
        """The left and right edge of the outlines that path() draws for text at x = 0."""
        scale = size / self.upm
        pen = BoundsPen(self.glyphs)
        for name, offset in self._advances(text, size):
            if name is not None:
                transform = (scale, 0, scale * slant, -scale, offset, 0)
                self.glyphs[name].draw(TransformPen(pen, transform))
        left, _, right, _ = pen.bounds
        return left, right

    def _greedy(self, text: str, size: float, width: float) -> list[str]:
        lines: list[str] = []
        current = ""
        for word in text.split():
            candidate = f"{current} {word}".strip()
            if current and self.width(candidate, size) > width:
                lines.append(current)
                current = word
            else:
                current = candidate
        return lines + [current] if current else lines

    def wrap(self, text: str, size: float, width: float) -> list[str]:
        """Keep the greedy line count, but balance the lines."""
        lines = self._greedy(text, size, width)
        low, high, best = 0.0, width, lines
        while len(lines) > 1 and high - low > 0.5:
            middle = (low + high) / 2
            candidate = self._greedy(text, size, middle)
            if len(candidate) <= len(lines) and all(
                self.width(line, size) <= middle for line in candidate
            ):
                best, high = candidate, middle
            else:
                low = middle
        return best


@lru_cache(maxsize=8)
def face(path: str, weight: float | None = None) -> Face:
    return Face(Path(path), weight)


# drawing ------------------------------------------------------------------------


def mix(a: str, b: str, t: float) -> str:
    ca = [int(a[i : i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i : i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(ca, cb, strict=True))


def spectrum_color(stops: list[tuple[float, str]], t: float) -> str:
    """The color at position t, from 0 to 1, of a list of spectrum stops."""
    for (o1, c1), (o2, c2) in zip(stops, stops[1:], strict=False):
        if t <= o2:
            return mix(c1, c2, (t - o1) / (o2 - o1))
    return stops[-1][1]


@dataclass
class Canvas:
    width: int
    height: int
    theme: dict
    title: str
    desc: str
    fonts: dict
    x0: float = 32
    x1: float = 934
    panel: bool = True  # the rounded surface behind the figure
    parts: list[str] = field(default_factory=list)

    def spectrum_at(self, x: float) -> str:
        """The brand spectrum color at horizontal position x."""
        t = min(1.0, max(0.0, (x - self.x0) / (self.x1 - self.x0)))
        return spectrum_color(self.theme["stops"], t)

    def add(self, svg: str) -> None:
        self.parts.append(svg)

    def text(self, value, x, y, size, fill, weight="body", anchor="start", slant=0.0) -> float:
        font = self.fonts[weight]
        width = font.width(value, size)
        x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
        self.add(f'<path fill="{fill}" d="{font.path(value, x, y, size, slant)}"/>')
        return width

    def wrap(self, value: str, size: float, width: float) -> list[str]:
        return self.fonts["title"].wrap(value, size, width)

    def svg(self) -> str:
        stops = "".join(
            f'<stop offset="{num(o)}" stop-color="{c}"/>' for o, c in self.theme["stops"]
        )
        panel = (
            f'<rect width="{self.width}" height="{self.height}" rx="18" '
            f'fill="{self.theme["bg"]}"/>\n'
            if self.panel
            else ""
        )
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" '
            f'height="{self.height}" viewBox="0 0 {self.width} {self.height}" role="img" '
            f'aria-labelledby="title desc">\n'
            f'<title id="title">{html.escape(self.title)}</title>\n'
            f'<desc id="desc">{html.escape(self.desc)}</desc>\n'
            "<!-- Generated by tools/readme_figures.py; edit the script, not this file. -->\n"
            f'<defs><linearGradient id="spectrum" gradientUnits="userSpaceOnUse" '
            f'x1="{num(self.x0)}" y1="0" x2="{num(self.x1)}" y2="0">{stops}'
            "</linearGradient></defs>\n" + panel + "\n".join(self.parts) + "\n</svg>\n"
        )


TITLE = 14.5
LEADING = 18.5
LABEL = 11.5
MONO = 11
PAD = 14


@dataclass
class Node:
    kind: str  # manifesto | requirement | implementation
    title: str
    x: float
    y: float  # vertical centre
    w: float = 0
    source: str = ""
    r: float = 0
    ghost: bool = False
    badge: str = ""  # A or D, as the graph editor marks Git changes
    size: float = TITLE
    rows: list[str] = field(default_factory=list)
    h: float = 0

    @property
    def top(self) -> float:
        return self.y - self.h / 2


def fit(c: Canvas, node: Node) -> Node:
    if node.kind != "manifesto":
        reserve = 24 if node.badge else 0
        node.rows = c.wrap(node.title, node.size, node.w - 2 * PAD - reserve)
        node.h = 57 + (len(node.rows) - 1) * LEADING
    return node


def draw(c: Canvas, node: Node) -> None:
    t = c.theme
    ink = t["faint"] if node.ghost else t["ink"]
    muted = t["faint"] if node.ghost else t["muted"]
    if node.kind == "manifesto":
        c.add(
            f'<circle cx="{num(node.x)}" cy="{num(node.y)}" r="{num(node.r - 2.5)}" '
            f'fill="{t["node"]}" stroke="{c.spectrum_at(node.x - node.r)}" stroke-width="5"/>'
        )
        leading = node.size * 1.3
        rows = c.wrap(node.title, node.size, node.r * 1.62)
        top = node.y - (len(rows) - 1) * leading / 2 - 4
        for index, row in enumerate(rows):
            c.text(row, node.x, top + index * leading, node.size, ink, "title", "middle")
        below = top + (len(rows) - 1) * leading + 21
        c.text("manifesto", node.x, below, LABEL, muted, "body", "middle")
        return
    stroke = t["line"] if node.ghost else c.spectrum_at(node.x + node.w / 2)
    dash = ' stroke-dasharray="6 5"' if node.ghost else ""
    c.add(
        f'<rect x="{num(node.x)}" y="{num(node.top)}" width="{num(node.w)}" '
        f'height="{num(node.h)}" rx="{12 if node.kind == "requirement" else 0}" '
        f'fill="{t["bg"] if node.ghost else t["node"]}" stroke="{stroke}" '
        f'stroke-width="1.6"{dash}/>'
    )
    baseline = node.top + 24.5
    for index, row in enumerate(node.rows):
        c.text(row, node.x + PAD, baseline + index * LEADING, node.size, ink, "title")
    below = baseline + (len(node.rows) - 1) * LEADING + 7
    if node.source:
        c.text(node.source, node.x + PAD, below + 12.5, MONO, muted, "mono")
    else:
        c.text(node.kind, node.x + PAD, below + 11.5, LABEL, muted)
    if node.badge:
        color = t["added"] if node.badge == "A" else t["deleted"]
        bx, by = node.x + node.w - 16, node.top + 16
        c.add(
            f'<circle cx="{num(bx)}" cy="{num(by)}" r="8.5" fill="none" '
            f'stroke="{color}" stroke-width="1.6"/>'
        )
        c.text(node.badge, bx, by + 3.9, 11, color, "bold", "middle")


def link(c: Canvas, a: Node, b: Node, ghost: bool = False) -> None:
    t = c.theme
    tx, ty = (b.x - b.r if b.kind == "manifesto" else b.x) - 7, b.y
    if a.kind == "manifesto":
        angle = max(-0.8, min(0.8, math.atan2(ty - a.y, tx - a.x)))
        sx, sy = a.x + a.r * math.cos(angle), a.y + a.r * math.sin(angle)
    else:
        sx, sy = a.x + a.w, a.y
    dx = max(13.0, (tx - sx) * 0.55)
    curve = (
        f"M{num(sx)} {num(sy)}C{num(sx + dx)} {num(sy)} {num(tx - dx)} {num(ty)} "
        f"{num(tx)} {num(ty)}"
    )
    dash = ' stroke-dasharray="6 5"' if ghost else ""
    c.add(
        f'<path d="{curve}" fill="none" stroke="{t["line"] if ghost else "url(#spectrum)"}" '
        f'stroke-width="2.2" stroke-linecap="round"{dash}/>'
    )
    c.add(
        f'<path d="M{num(tx - 1)} {num(ty - 5)}L{num(tx + 7)} {num(ty)}'
        f'L{num(tx - 1)} {num(ty + 5)}Z" '
        f'fill="{t["line"] if ghost else c.spectrum_at(tx)}"/>'
    )


def rounded_polygon(points: list[tuple[float, float]], radius: float) -> str:
    out = []
    for i, (cx, cy) in enumerate(points):
        px, py = points[i - 1]
        nx, ny = points[(i + 1) % len(points)]
        din, dout = math.hypot(cx - px, cy - py), math.hypot(nx - cx, ny - cy)
        r = min(radius, din / 2, dout / 2)
        ax, ay = cx - (cx - px) / din * r, cy - (cy - py) / din * r
        bx, by = cx + (nx - cx) / dout * r, cy + (ny - cy) / dout * r
        out.append(f"{'L' if out else 'M'}{num(ax)} {num(ay)}")
        out.append(f"Q{num(cx)} {num(cy)} {num(bx)} {num(by)}")
    return "".join(out) + "Z"


# the pictogram ------------------------------------------------------------------

SLANT = math.tan(math.radians(10))  # Manrope has no italic; italics are slanted outlines.

# Kind, depth and row of each node. Node d has two parents, and the ancestors of f1
# run as a diamond from the manifesto to d and straight on to f1.
PICTOGRAM_NODES = {
    "root": ("manifesto", 0, 2.4),
    "a": ("requirement", 1, 1.2),
    "b": ("requirement", 1, 3.6),
    "c": ("requirement", 2, 0),
    "d": ("requirement", 2, 1.8),
    "e": ("requirement", 2, 4.2),
    "c1": ("implementation", 3, 0),
    "f": ("requirement", 3, 1.8),
    "g": ("requirement", 3, 3.4),
    "e1": ("implementation", 3, 4.8),
    "f1": ("implementation", 4, 1.8),
    "g1": ("implementation", 4, 3.4),
}
PICTOGRAM_LINKS = [
    ("root", "a"),
    ("root", "b"),
    ("a", "c"),
    ("a", "d"),
    ("b", "d"),
    ("b", "e"),
    ("c", "c1"),
    ("d", "f"),
    ("e", "g"),
    ("e", "e1"),
    ("f", "f1"),
    ("g", "g1"),
]
PICTOGRAM_FOCUS = "f1"
# Clean spectrum stops per kind and depth instead of in-between mixtures.
PICTOGRAM_STOPS = {
    ("manifesto", 0): 0,
    ("requirement", 1): 0.24,
    ("requirement", 2): 0.45,
    ("requirement", 3): 0.64,
    ("implementation", 3): 0.83,
    ("implementation", 4): 1,
}


def pictogram(
    theme: dict,
    line: str,
    x: tuple[float, float],
    y: tuple[float, float],
    node: float,
    ring: float,
    thin: float,
    heavy: float,
    gradient: str = "spectrum",
    cutouts: bool = False,
) -> list[str]:
    """The idea without words: a graph of shapes that runs from why to how.

    A ring is the manifesto, rounded cards with two lines of text are requirements and
    squares are implementation, colored by depth. One implementation node is drawn with
    all its ancestors on heavier lines in the named gradient; the other links take the
    line color. x and y give the centres of the first and last column and of the top
    and bottom row. The README's opening figure and the social preview share it.

    The ring's centre and the cards' text lines are painted in the theme's surface
    color, or left open with cutouts for a figure on a transparent background.
    """
    stops, surface = theme["stops"], theme["bg"]
    depth = max(d for _, d, _ in PICTOGRAM_NODES.values())
    rows = max(r for _, _, r in PICTOGRAM_NODES.values())
    pos = {
        key: (x[0] + (x[1] - x[0]) * d / depth, y[0] + (y[1] - y[0]) * r / rows)
        for key, (_, d, r) in PICTOGRAM_NODES.items()
    }
    half, outer = node / 2, node / 2 + node / 10
    chain = {PICTOGRAM_FOCUS}
    for _ in PICTOGRAM_NODES:
        chain |= {p for p, q in PICTOGRAM_LINKS if q in chain}
    parts = []
    for on_chain in (False, True):
        stroke = f"url(#{gradient})" if on_chain else line
        for p, q in PICTOGRAM_LINKS:
            if (p in chain and q in chain) != on_chain:
                continue
            (px, py), (tx, ty) = pos[p], pos[q]
            tx -= half
            if PICTOGRAM_NODES[p][0] == "manifesto":
                angle = math.atan2(ty - py, tx - px) * 0.9
                sx, sy = px + outer * math.cos(angle), py + outer * math.sin(angle)
            else:
                sx, sy = px + half, py
            dx = (tx - sx) * 0.55
            parts.append(
                f'<path d="M{num(sx)} {num(sy)}C{num(sx + dx)} {num(sy)} {num(tx - dx)} '
                f'{num(ty)} {num(tx)} {num(ty)}" fill="none" stroke="{stroke}" '
                f'stroke-width="{num(heavy if on_chain else thin)}" stroke-linecap="round"/>'
            )
    for key, (kind, d, _) in PICTOGRAM_NODES.items():
        cx, cy = pos[key]
        color = spectrum_color(stops, PICTOGRAM_STOPS[(kind, d)])
        if kind == "manifesto":
            parts.append(
                f'<circle cx="{num(cx)}" cy="{num(cy)}" r="{num(outer - ring / 2)}" '
                f'fill="{"none" if cutouts else surface}" stroke="{color}" '
                f'stroke-width="{num(ring)}"/>'
            )
            continue
        lines = [
            (cx - half + node * 0.27, cy + dy * node, node * length, node * 0.1)
            for dy, length in ((-0.16, 0.44), (0.08, 0.31))  # as on the logo's cards
        ]
        if cutouts and kind == "requirement":
            r, x0, y0, x1, y1 = node * 0.24, cx - half, cy - half, cx + half, cy + half
            arc = f"A{num(r)} {num(r)} 0 0 1 "
            card = (
                f"M{num(x0 + r)} {num(y0)}H{num(x1 - r)}{arc}{num(x1)} {num(y0 + r)}"
                f"V{num(y1 - r)}{arc}{num(x1 - r)} {num(y1)}H{num(x0 + r)}"
                f"{arc}{num(x0)} {num(y1 - r)}V{num(y0 + r)}{arc}{num(x0 + r)} {num(y0)}Z"
            )
            holes = "".join(
                f"M{num(lx)} {num(ly)}h{num(lw)}v{num(lh)}h{num(-lw)}Z" for lx, ly, lw, lh in lines
            )
            parts.append(f'<path fill-rule="evenodd" fill="{color}" d="{card}{holes}"/>')
            continue
        parts.append(
            f'<rect x="{num(cx - half)}" y="{num(cy - half)}" width="{num(node)}" '
            f'height="{num(node)}" rx="{num(node * 0.24 if kind == "requirement" else 0)}" '
            f'fill="{color}"/>'
        )
        if kind == "requirement":
            for lx, ly, lw, lh in lines:
                parts.append(
                    f'<rect x="{num(lx)}" y="{num(ly)}" width="{num(lw)}" height="{num(lh)}" '
                    f'fill="{surface}"/>'
                )
    return parts


# the example planning graph ----------------------------------------------------

# Five levels: manifesto, what the team wants, conclusions from it, deeper ones or code, code.
COLUMNS = dict(
    manifesto=(104, 72),
    wanted=(208, 152),
    concluded=(394, 160),
    detail=(588, 160),
    code=(782, 152),
)
ROWS = (64, 176, 280, 382)


def planner(c: Canvas):
    mx, mr = COLUMNS["manifesto"]
    ix, iw = COLUMNS["wanted"]
    cx, cw = COLUMNS["concluded"]
    dx, dw = COLUMNS["detail"]
    xx, xw = COLUMNS["code"]
    r1, r2, r3, r4 = ROWS
    low = (r3 + r4) / 2
    timing_y, share_y = (r1 + r2) / 2, (r2 + low) / 2
    root = Node(
        "manifesto",
        "Help a small team agree on a plan",
        mx,
        (timing_y + share_y) / 2,
        r=mr,
        size=13.5,
    )
    n = {
        "timing": Node("requirement", "Make timing easy to read", ix, timing_y, iw),
        "share": Node("requirement", "Let anyone propose changes", ix, share_y, iw),
        "timeline": Node("requirement", "Show tasks on a weekday timeline", cx, r1, cw),
        "moved": Node("requirement", "Highlight what moved since the last version", cx, r2, cw),
        "json": Node("requirement", "Keep the plan as a JSON file in the repository", cx, low, cw),
        "draw": Node("implementation", "Draw the timeline", dx, r1, dw, "timeline.ts:12-80"),
        "mark": Node("implementation", "Mark moved dates", dx, r2, dw, "changes.ts:5-41"),
        "pulls": Node("requirement", "Propose changes as pull requests", dx, r3, dw),
        "schema": Node("requirement", "Check every change against a schema", dx, r4, dw),
        "ci": Node("implementation", "Check proposals", xx, r3, xw, "ci.yml:8-21"),
        "check": Node("implementation", "Validate plan files", xx, r4, xw, "plan.schema.json"),
    }
    for node in n.values():
        fit(c, node)
    links = [
        (root, n["timing"]),
        (root, n["share"]),
        (n["timing"], n["timeline"]),
        (n["timing"], n["moved"]),
        (n["share"], n["moved"]),
        (n["share"], n["json"]),
        (n["timeline"], n["draw"]),
        (n["moved"], n["mark"]),
        (n["json"], n["pulls"]),
        (n["json"], n["schema"]),
        (n["pulls"], n["ci"]),
        (n["schema"], n["check"]),
    ]
    return root, n, links


def draw_planner(c: Canvas, root, nodes, links) -> None:
    for a, b in links:
        link(c, a, b)
    draw(c, root)
    for node in nodes.values():
        draw(c, node)


# figures --------------------------------------------------------------------------

WHY_HOW = dict(y=(65, 211), node=32, ring=7.2, thin=2.3, heavy=5.2)


def why_how(theme: dict, fonts: dict) -> str:
    # The ring, the last squares, the band and both labels reach the canvas edges. The
    # README shows the figure 315 px wide, centred on one line with the logo: the blank
    # space above the top row puts the ring on the centre line of the wordmark's letters.
    width, bar, baseline, size = 560, 243, 281, 26
    node = WHY_HOW["node"]
    columns = (node / 2 + node / 10, width - node / 2)
    c = Canvas(
        width,
        295,
        theme,
        fonts=fonts,
        x0=0,
        x1=width,
        panel=False,  # the page shows through
        title="From why to how",
        desc="A graph without text runs from left to right: a ring for the manifesto, rounded "
        "cards for requirements and squares for implementation, colored along a spectrum "
        "from violet to coral. A band in the same colors beneath it is labeled why at its "
        "left end and how at its right end. Heavier lines trace one square on the right back "
        "through its cards, one of which has two parents, to the ring.",
    )
    for part in pictogram(theme, theme["line"], columns, **WHY_HOW, cutouts=True):
        c.add(part)
    c.add(f'<rect x="0" y="{bar}" width="{width}" height="6" rx="3" fill="url(#spectrum)"/>')
    font, stops = fonts["title"], theme["stops"]
    why = -font.ink("why", size, SLANT)[0]
    how = width - font.ink("how", size, SLANT)[1]
    c.text("why", why, baseline, size, stops[0][1], "title", slant=SLANT)
    c.text("how", how, baseline, size, stops[-1][1], "title", slant=SLANT)
    return c.svg()


def spectrum(theme: dict, fonts: dict) -> str:
    c = Canvas(
        960,
        512,
        theme,
        fonts=fonts,
        title="The specification spectrum",
        desc="A specspec graph for a small planning app, drawn from left to right in five "
        "levels. A circular manifesto states the goal: help a small team agree on a plan. Two "
        "requirements state what the team wants: make timing easy to read, and let anyone "
        "propose changes. Three requirements to their right are conclusions drawn from them; "
        "the middle one, highlight what moved since the last version, serves both. Two of "
        "the three lead straight to square implementation nodes that link to source lines. "
        "The third, keep the plan as a JSON file in the repository, is refined by two more "
        "requirements before its implementation nodes. A color band underneath runs from "
        "intention on the left to conclusion on the right.",
    )
    draw_planner(c, *planner(c))
    y = 458
    c.add(f'<rect x="32" y="{y}" width="902" height="6" rx="3" fill="url(#spectrum)"/>')
    w = c.text("intention", 32, y + 32, 14.5, theme["ink"], "title")
    c.text("what you want and why", 32 + w + 9, y + 32, 14.5, theme["muted"])
    tail = c.text("how it gets done", 934, y + 32, 14.5, theme["muted"], anchor="end")
    c.text("conclusion", 934 - tail - 9, y + 32, 14.5, theme["ink"], "title", "end")
    return c.svg()


def direct(theme: dict, fonts: dict) -> str:
    c = Canvas(
        960,
        498,
        theme,
        fonts=fonts,
        title="How deep you go in each part of the graph",
        desc="The same planning graph with two shaded areas. The darker area is where the "
        "owner started: the manifesto and the two things the team wants. The lighter area is "
        "where the owner went deeper since: the weekday timeline down to its code, and the "
        "node that highlights what moved. Everything else is left to the agent: the code that "
        "marks moved dates, and the whole branch below let anyone propose changes, with its "
        "JSON file, pull requests, schema check and code.",
    )
    root, nodes, links = planner(c)
    ix, iw = COLUMNS["wanted"]
    cx, cw = COLUMNS["concluded"]
    dx, dw = COLUMNS["detail"]
    xx, _ = COLUMNS["code"]
    after_wanted = (ix + iw + cx) / 2
    after_concluded = (cx + cw + dx) / 2
    after_detail = (dx + dw + xx) / 2
    timing, share = nodes["timing"], nodes["share"]
    top, bottom = timing.top - 24, share.top + share.h + 24
    roof = nodes["timeline"].top - 14
    below_timeline = (nodes["timeline"].top + nodes["timeline"].h + nodes["moved"].top) / 2
    below_moved = (nodes["moved"].top + nodes["moved"].h + nodes["json"].top) / 2
    start = [(16, top), (after_wanted, top), (after_wanted, bottom), (16, bottom)]
    later = [
        (16, top),
        (after_wanted, top),
        (after_wanted, roof),
        (after_detail, roof),
        (after_detail, below_timeline),
        (after_concluded, below_timeline),
        (after_concluded, below_moved),
        (after_wanted, below_moved),
        (after_wanted, bottom),
        (16, bottom),
    ]
    c.add(
        f'<path d="{rounded_polygon(later, 14)}" fill="{theme["shade"]}" '
        f'stroke="{theme["shade_line"]}" stroke-width="1.4" stroke-dasharray="7 6"/>'
    )
    c.add(f'<path d="{rounded_polygon(start, 14)}" fill="{theme["deep"]}"/>')
    draw_planner(c, root, nodes, links)
    y = 468
    x = 34.0
    for fill, dashed, label in (
        (theme["deep"], False, "where you started"),
        (theme["shade"], True, "where you went deeper since"),
        (theme["bg"], False, "left to your agent"),
    ):
        dash = ' stroke-dasharray="4 3"' if dashed else ""
        c.add(
            f'<rect x="{num(x)}" y="{y - 12}" width="22" height="15" rx="5" fill="{fill}" '
            f'stroke="{theme["shade_line"]}" stroke-width="1.2"{dash}/>'
        )
        x += 31 + c.text(label, x + 31, y, 13.5, theme["ink"], "title") + 30
    return c.svg()


def revise(theme: dict, fonts: dict) -> str:
    c = Canvas(
        960,
        398,
        theme,
        fonts=fonts,
        title="Replacing a conclusion",
        desc="The intention make timing easy to read stays unchanged. Its earlier conclusion, "
        "show tasks on a weekday timeline, and the implementation node below it are drawn "
        "dashed and marked D for deleted. A new conclusion, list milestones by date, and its "
        "implementation are marked A for added. A second conclusion of the same intention, "
        "highlight what moved since the last version, and its implementation stay as they "
        "are. Git keeps the deleted branch in its history.",
    )
    rows = (66, 170, 286)
    root = Node("manifesto", "Help a small team agree on a plan", 104, rows[1], r=72, size=13.5)
    timing = fit(c, Node("requirement", "Make timing easy to read", 228, rows[1], 172))
    old = fit(
        c,
        Node(
            "requirement",
            "Show tasks on a weekday timeline",
            468,
            rows[0],
            196,
            ghost=True,
            badge="D",
        ),
    )
    old_code = fit(
        c,
        Node(
            "implementation",
            "Draw the timeline",
            732,
            rows[0],
            196,
            "timeline.ts:12-80",
            ghost=True,
            badge="D",
        ),
    )
    new = fit(c, Node("requirement", "List milestones by date", 468, rows[1], 196, badge="A"))
    new_code = fit(
        c,
        Node(
            "implementation",
            "Draw the milestone list",
            732,
            rows[1],
            196,
            "milestones.ts:3-36",
            badge="A",
        ),
    )
    moved = fit(
        c, Node("requirement", "Highlight what moved since the last version", 468, rows[2], 196)
    )
    moved_code = fit(
        c, Node("implementation", "Mark moved dates", 732, rows[2], 196, "changes.ts:5-41")
    )
    link(c, root, timing)
    link(c, timing, old, ghost=True)
    link(c, old, old_code, ghost=True)
    link(c, timing, new)
    link(c, new, new_code)
    link(c, timing, moved)
    link(c, moved, moved_code)
    for node in (root, timing, old, old_code, new, new_code, moved, moved_code):
        draw(c, node)
    y = 368
    x = 228.0
    x += c.text("D", x, y, 12.5, theme["deleted"], "bold") + 6
    x += c.text("deleted, kept in Git history", x, y, 12.5, theme["muted"]) + 24
    x += c.text("A", x, y, 12.5, theme["added"], "bold") + 6
    x += c.text("added", x, y, 12.5, theme["muted"]) + 24
    c.text("everything else stays as it is", x, y, 12.5, theme["muted"])
    return c.svg()


FIGURES = {"why-how": why_how, "spectrum": spectrum, "revise": revise, "direct": direct}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--manrope", type=Path, default=MANROPE)
    parser.add_argument("--mono", type=Path, default=None)
    parser.add_argument("--out", type=Path, default=ROOT / "docs" / "images")
    args = parser.parse_args()
    mono = args.mono or next((path for path in MONO_CANDIDATES if path.exists()), None)
    if not args.manrope.exists() or mono is None:
        parser.error("pass --manrope and --mono font files")
    fonts = {
        "title": face(str(args.manrope), 650),
        "body": face(str(args.manrope), 500),
        "bold": face(str(args.manrope), 700),
        "mono": face(str(mono)),
    }
    args.out.mkdir(parents=True, exist_ok=True)
    for name, build in FIGURES.items():
        for theme_name, theme in THEMES.items():
            target = args.out / f"{name}-{theme_name}.svg"
            target.write_text(build(theme, fonts), encoding="utf-8", newline="\n")
            print(target.relative_to(ROOT) if target.is_relative_to(ROOT) else target)


if __name__ == "__main__":
    main()
