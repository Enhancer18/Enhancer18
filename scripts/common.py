"""Shared helpers: themes, safe text, wrapping and SVG primitives.

Every string that reaches an SVG goes through esc(), because profile.toml
and GitHub API data are treated as untrusted input.
"""
from __future__ import annotations

import html
import pathlib
import re
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "svg"
WIDTH = 900

SANS = "'Inter','Segoe UI',-apple-system,BlinkMacSystemFont,'Helvetica Neue',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

THEMES = {
    "dark": {
        "card": "#11151C", "edge": "#222A36", "edge2": "#2E3846", "rule": "#1C232D",
        "text": "#E6E9EF", "soft": "#B7BFCC", "muted": "#8B95A5", "faint": "#6E7887",
        "teal": "#7EE7D6", "amber": "#F5B85A", "grey": "#C3CAD5",
        "chip_bg": "#1D2A2E", "chip_edge": "#2C5A54", "chip_text": "#D5F7F1",
        "inset": "#0E1218", "ring": "#1B2530",
        "heat": ["#1A212B", "#1F4A45", "#2C7A6E", "#4FB8A8", "#7EE7D6"],
        "lang": ["#7EE7D6", "#F5B85A", "#8EA4C8", "#C3CAD5", "#4A5361"],
    },
    "light": {
        "card": "#F6F8FA", "edge": "#D0D7DE", "edge2": "#C3CBD4", "rule": "#E3E8ED",
        "text": "#1F2328", "soft": "#3D444D", "muted": "#59636E", "faint": "#6E7781",
        "teal": "#0A7A6C", "amber": "#9A5B00", "grey": "#57606A",
        "chip_bg": "#E3F5F1", "chip_edge": "#9ED9CD", "chip_text": "#0B4F46",
        "inset": "#EAEEF2", "ring": "#E1E6EB",
        "heat": ["#EBEEF1", "#B5E6DC", "#6CCBB8", "#239E89", "#0A6E61"],
        "lang": ["#0A7A6C", "#B86E00", "#4F6A99", "#6E7781", "#A8B1BB"],
    },
}


def load_profile() -> dict:
    with open(ROOT / "profile.toml", "rb") as f:
        return tomllib.load(f)


_CTRL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def esc(value) -> str:
    """XML-escape and strip control characters from any untrusted value."""
    return html.escape(_CTRL.sub("", str(value)), quote=True)


def text_width(s: str, size: float, mono: bool = False) -> float:
    """Rough rendered width; deliberately generous so text never overflows."""
    if mono:
        return len(s) * size * 0.62
    w = 0.0
    for ch in s:
        if ch in "il.,:;'’|!·":
            w += 0.30
        elif ch in "mwMW—":
            w += 0.86
        elif ch.isupper() or ch.isdigit():
            w += 0.62
        elif ch == " ":
            w += 0.28
        else:
            w += 0.54
    return w * size


def wrap(s: str, max_px: float, size: float, mono: bool = False) -> list[str]:
    words, lines, cur = str(s).split(), [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if text_width(trial, size, mono) <= max_px or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def t(x, y, s, size, fill, weight=400, mono=False, anchor="start", spacing=None, opacity=None) -> str:
    fam = MONO if mono else SANS
    extra = f' letter-spacing="{spacing}"' if spacing is not None else ""
    extra += f' text-anchor="{anchor}"' if anchor != "start" else ""
    extra += f' opacity="{opacity}"' if opacity is not None else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}"{extra}>{esc(s)}</text>')


def lines(x, y, rows, size, fill, lh, **kw) -> str:
    return "".join(t(x, y + i * lh, r, size, fill, **kw) for i, r in enumerate(rows))


def card(x, y, w, h, th, r=14, fill=None, stroke=None) -> str:
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" '
            f'fill="{fill or th["card"]}" stroke="{stroke or th["edge"]}" stroke-width="1"/>')


def section(y, num, title, th) -> str:
    tw = text_width(title, 22) + 52
    return (t(4, y, num, 12, th["teal"], mono=True) + t(32, y, title, 22, th["text"], weight=600, spacing=-0.2) +
            f'<rect x="{tw + 16:.0f}" y="{y - 6}" width="{WIDTH - tw - 20:.0f}" height="1" fill="{th["edge"]}"/>')


def doc(height: int, body: str, title: str, desc: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
            f'viewBox="0 0 {WIDTH} {height}" role="img" aria-labelledby="t d">'
            f'<title id="t">{esc(title)}</title><desc id="d">{esc(desc)}</desc>{body}</svg>\n')


def write(name: str, theme: str, svg: str) -> pathlib.Path:
    path = OUT / theme / f"{name}.svg"
    path.parent.mkdir(parents=True, exist_ok=True)
    old = path.read_text() if path.exists() else None
    if old != svg:
        path.write_text(svg)
    return path
