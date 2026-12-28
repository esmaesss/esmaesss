"""Shared pieces for the animated SVGs: type as outlines, palette, polar helpers.
GitHub shows SVGs as plain images, so there is no script here, only CSS keyframes."""
import math
import os

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = os.path.dirname(os.path.abspath(__file__))
TAU = math.tau
BG, INK, SOFT, LINE = "#070b18", "#f3f5fb", "#9aa6c4", "#22305a"
# cobalt, turquoise, coral, amber, violet: the glaze colours of Iznik tiles, lit from behind
HUES = ["#4f7dff", "#2fd9cb", "#ff6b57", "#ffc34d", "#b18cff", "#6d7a9c"]
_fonts = {}


def _font(weight):
    if weight not in _fonts:
        f = TTFont(os.path.join(HERE, "fonts", "SchibstedGrotesk.ttf"))
        f = instantiateVariableFont(f, {"wght": weight})
        _fonts[weight] = (f, f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm)
    return _fonts[weight]


def width(s, size, weight=400, track=0):
    _, gs, cm, em = _font(weight)
    return sum(gs[cm[ord(c)]].width * size / em + track for c in s) - track


def text(s, x, y, size, fill=INK, weight=400, anchor="start", track=0, extra=""):
    f, gs, cm, em = _font(weight)
    k = size / em
    if anchor != "start":
        x -= width(s, size, weight, track) / (2 if anchor == "middle" else 1)
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for c in s:
        g = gs[cm[ord(c)]]
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += g.width * k + track
    return f'<path fill="{fill}" d="{pen.getCommands()}" {extra}/>'


def pt(cx, cy, r, a):
    """a in turns, clockwise from the top."""
    return cx + r * math.sin(a * TAU), cy - r * math.cos(a * TAU)


def arc(cx, cy, r, a0, a1):
    (x0, y0), (x1, y1) = pt(cx, cy, r, a0), pt(cx, cy, r, a1)
    return f"M{x0:.1f} {y0:.1f}A{r} {r} 0 {int(a1 - a0 > .5)} 1 {x1:.1f} {y1:.1f}"


def doc(w, h, body, css="", defs="", title=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
            f'<title>{title}</title><style>{css}@media(prefers-reduced-motion:reduce){{*{{animation-play-state:paused!important}}}}</style>'
            f'<defs><clipPath id="card"><rect width="{w}" height="{h}" rx="22"/></clipPath>{defs}</defs>'
            f'<g clip-path="url(#card)"><rect width="{w}" height="{h}" fill="{BG}"/>{body}</g></svg>')


def glow(i, color, o=.5):
    return f'<radialGradient id="{i}"><stop offset="0" stop-color="{color}" stop-opacity="{o}"/><stop offset=".5" stop-color="{color}" stop-opacity="{o * .28:.3f}"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>'
