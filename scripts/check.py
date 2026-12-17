"""Validate generated SVGs: well-formed XML, accessible title/desc, no scripts,
no external references, sane size. Exits non-zero on any problem."""
from __future__ import annotations

import pathlib
import re
import sys
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
NS = "{http://www.w3.org/2000/svg}"
EXPECTED = {"hero", "impact", "timeline", "recognition", "skills", "activity", "now", "quote"}
FORBIDDEN = re.compile(r"<script|<foreignObject|javascript:|xlink:href=\"http|href=\"http|@import|url\(http", re.I)

problems = []
for theme in ("dark", "light"):
    folder = ROOT / "assets" / "svg" / theme
    names = {p.stem for p in folder.glob("*.svg")}
    for missing in EXPECTED - names:
        problems.append(f"{theme}/{missing}.svg missing")
    for p in sorted(folder.glob("*.svg")):
        raw = p.read_text()
        if len(raw) > 250_000:
            problems.append(f"{p.name} ({theme}) is {len(raw)//1000} KB — too large")
        if FORBIDDEN.search(raw):
            problems.append(f"{p.name} ({theme}) contains a script or external reference")
        try:
            root = ET.fromstring(raw)
        except ET.ParseError as e:
            problems.append(f"{p.name} ({theme}) is not valid XML: {e}")
            continue
        if root.find(f"{NS}title") is None or root.find(f"{NS}desc") is None:
            problems.append(f"{p.name} ({theme}) lacks <title>/<desc> for screen readers")

if problems:
    print("\n".join(f"::error::{m}" for m in problems))
    sys.exit(1)
print("all SVGs valid")
