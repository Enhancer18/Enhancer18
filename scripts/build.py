"""Render the static profile panels (light + dark) from profile.toml.

Usage:  python3 scripts/build.py
Writes assets/svg/{dark,light}/*.svg. Only files whose content changed are rewritten.
"""
from __future__ import annotations

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))

import mascot  # noqa: E402
from common import (WIDTH, THEMES, card, doc, esc, lines, load_profile, section,  # noqa: E402
                    t, text_width, wrap, write)


def accent(th, name):
    return {"teal": th["teal"], "amber": th["amber"]}.get(name, th["grey"])


# ── hero ────────────────────────────────────────────────────────────────
def hero(p, th):
    idn = p["identity"]
    H = 310
    tag = wrap(idn["tagline"], 520, 19)
    b = card(0.5, 0.5, WIDTH - 1, H - 1, th, r=16)
    b += f'<clipPath id="hc"><rect x="1" y="1" width="{WIDTH-2}" height="{H-2}" rx="16"/></clipPath><g clip-path="url(#hc)">'
    for r in (80, 150, 220, 290):
        b += f'<circle cx="760" cy="150" r="{r}" fill="none" stroke="{th["ring"]}"/>'
    b += f'<path d="M520 290 L 610 230 L 690 180" stroke="{th["ring"]}" stroke-width="1.5" stroke-dasharray="4 5" fill="none"/></g>'
    b += f'<circle cx="44" cy="52" r="4" fill="{th["teal"]}"/>' + t(56, 56, idn["status"], 12, th["muted"], mono=True, spacing=0.4)
    b += t(40, 118, idn["name_line_1"], 50, th["text"], weight=600, spacing=-1.4)
    b += t(40, 170, idn["name_line_2"], 50, th["text"], weight=600, spacing=-1.4)
    b += lines(40, 210, tag, 19, th["soft"], 27)
    b += t(40, 210 + len(tag) * 27 + 10, idn["subline"], 12, th["muted"], mono=True, spacing=0.4)
    b += f'<circle cx="760" cy="150" r="108" fill="{th["inset"]}" stroke="{th["edge"]}"/>'
    b += mascot.svg("idle", 170, x=675, y=56)
    return doc(H, b, f'{idn["name_line_1"]} {idn["name_line_2"]}',
               f'{idn["tagline"]} {idn["subline"]}. Mascot Unit-18, a friendly cartoon robot, waves.')


# ── impact ──────────────────────────────────────────────────────────────
def impact(p, th):
    ms = p["metrics"]
    cols, gap, top = 3, 12, 30
    cw = (WIDTH - gap * (cols - 1)) / cols
    rows = [ms[i:i + cols] for i in range(0, len(ms), cols)]
    b = section(20, "01", "Signal — verified impact", th)
    y = top
    for row in rows:
        texts = [wrap(m["text"], cw - 40, 13) for m in row]
        ch = 112 + max(len(x) for x in texts) * 19
        for i, m in enumerate(row):
            x = i * (cw + gap)
            b += card(x + 0.5, y + 0.5, cw - 1, ch - 1, th)
            b += t(x + 20, y + 32, m["tag"], 11, accent(th, m.get("accent")), mono=True, spacing=0.4)
            b += t(x + 20, y + 80, m["value"], 38, th["text"], weight=600, spacing=-0.8)
            b += lines(x + 20, y + 110, texts[i], 13, th["soft"], 19)
        y += ch + gap
    desc = "; ".join(f'{m["value"]} — {m["text"]}' for m in ms)
    return doc(int(y), b, "Verified impact", desc)


# ── timeline ────────────────────────────────────────────────────────────
def timeline(p, th):
    items = p["timeline"]
    b = section(20, "02", "Trajectory", th)
    y0 = 34
    y = y0 + 34
    rows = ""
    xdate, xrail, xbody = 138, 160, 186
    notes_w = WIDTH - xbody - 32
    for i, it in enumerate(items):
        note = wrap(it["note"], notes_w, 13.5)
        color = {"work": th["teal"], "research": th["amber"], "edu": th["grey"]}.get(it["kind"], th["teal"])
        rows += t(xdate, y, it["date"], 12, th["muted"], mono=True, anchor="end")
        if it["kind"] == "next":
            rows += f'<circle cx="{xrail}" cy="{y-4}" r="6.5" fill="{th["card"]}" stroke="{th["teal"]}" stroke-width="2" stroke-dasharray="3 2.5"/>'
        else:
            rows += f'<circle cx="{xrail}" cy="{y-4}" r="7" fill="{color}"/>'
        rows += t(xbody, y, it["org"], 16, th["text"], weight=600)
        ow = text_width(it["org"], 16) * 1.07 + 10
        rows += t(xbody + ow, y, it["role"], 14, th["soft"])
        rows += t(xbody + ow + text_width(it["role"], 14) + 12, y, it["kind"].upper(), 10, th["faint"], mono=True, spacing=0.6)
        rows += lines(xbody, y + 24, note, 13.5, th["muted"], 20)
        y += 24 + len(note) * 20 + 28
    h = y - 14
    rail = f'<rect x="{xrail-1}" y="{y0+30}" width="2" height="{y - y0 - 84}" fill="{th["edge"]}"/>'
    b += card(0.5, y0 + 0.5, WIDTH - 1, h - y0, th) + rail + rows
    desc = "; ".join(f'{i["date"]}: {i["org"]}, {i["role"]} — {i["note"]}' for i in items)
    return doc(int(h + 2), b, "Professional and academic timeline", desc)


# ── research, credentials, recognition ──────────────────────────────────
def recognition(p, th):
    pub, aw, certs = p["publication"], p["awards"], p["certifications"]
    b = section(20, "03", "Research, credentials & recognition", th)
    y0, gap = 34, 12
    lw = (WIDTH - gap) * 2 / 5
    rw = WIDTH - gap - lw
    rh = 20 + len(aw) * 60
    b += card(0.5, y0 + 0.5, lw - 1, rh - 1, th)
    yy = y0 + 34
    b += t(22, yy, "PUBLISHED · " + pub["venue"].upper().split(" · ")[0], 11, th["amber"], mono=True, spacing=0.4)
    tl = wrap(pub["title"], lw - 44, 18)
    b += lines(22, yy + 30, tl, 18, th["text"], 24, weight=600)
    yy += 30 + len(tl) * 24 + 6
    al = wrap(pub["authors"], lw - 44, 12.5)
    b += lines(22, yy, al, 12.5, th["muted"], 18)
    yy += len(al) * 18 + 8
    il = wrap("Interests: " + pub["interests"], lw - 44, 12.5)
    b += lines(22, yy, il, 12.5, th["muted"], 18)
    b += t(22, y0 + rh - 22, "doi:" + pub["doi"], 11, th["teal"], mono=True)
    x2 = lw + gap
    b += card(x2 + 0.5, y0 + 0.5, rw - 1, rh - 1, th)
    for i, a in enumerate(aw):
        ay = y0 + 12 + i * 60
        if i:
            b += f'<rect x="{x2+22}" y="{ay}" width="{rw-44}" height="1" fill="{th["rule"]}"/>'
        b += t(x2 + 22, ay + 26, a["title"], 14, th["text"], weight=500)
        b += t(x2 + 22, ay + 45, a["detail"], 12, th["muted"])
        b += t(x2 + rw - 22, ay + 26, a["date"], 11, th["muted"], mono=True, anchor="end")
    # certifications
    feat = [c for c in certs if c.get("featured")]
    other = [c for c in certs if not c.get("featured")]
    cy = y0 + rh + gap
    cw = (WIDTH - gap * (len(feat) - 1)) / max(1, len(feat))
    for i, c in enumerate(feat):
        cx = i * (cw + gap)
        b += card(cx + 0.5, cy + 0.5, cw - 1, 92, th)
        b += t(cx + 18, cy + 28, c["issuer"], 11, th["amber"] if c["issuer"] == "AWS" else th["teal"], mono=True, spacing=0.4)
        b += t(cx + 18, cy + 52, c["name"], 15, th["text"], weight=600)
        b += t(cx + 18, cy + 76, c["date"], 12, th["muted"])
        b += t(cx + cw - 18, cy + 76, "verified ✓", 11, th["teal"], mono=True, anchor="end")
    h = cy + 93
    if other:
        h += 26
        b += t(4, h - 6, "Also: " + " · ".join(f'{c["issuer"] if len(c["issuer"]) <= 3 else c["issuer"].title()} {c["name"]} ({c["date"].split()[-1]})' for c in other), 12, th["muted"])
    desc = (f'Publication: {pub["title"]}, {pub["venue"]}, doi {pub["doi"]}. Certifications: ' +
            "; ".join(f'{c["issuer"]} {c["name"]} ({c["date"]})' for c in certs) + ". Awards: " +
            "; ".join(f'{a["title"]}, {a["detail"]} ({a["date"]})' for a in aw))
    return doc(int(h + 2), b, "Research, credentials and recognition", desc)


# ── expertise ───────────────────────────────────────────────────────────
def chips(x, y, items, maxw, th, kind):
    out, cx, cy = "", x, y
    if not items:
        return t(x, y + 16, "—", 12, th["faint"]), 26
    for it in items:
        w = text_width(it, 12) + 18
        if cx + w > x + maxw and cx > x:
            cx, cy = x, cy + 30
        if kind == "pro":
            out += f'<rect x="{cx}" y="{cy}" width="{w:.0f}" height="24" rx="6" fill="{th["chip_bg"]}" stroke="{th["chip_edge"]}"/>'
            out += t(cx + 9, cy + 16, it, 12, th["chip_text"])
        elif kind == "proj":
            out += f'<rect x="{cx}" y="{cy}" width="{w:.0f}" height="24" rx="6" fill="none" stroke="{th["edge2"]}"/>'
            out += t(cx + 9, cy + 16, it, 12, th["soft"])
        else:
            out += f'<rect x="{cx}" y="{cy}" width="{w:.0f}" height="24" rx="6" fill="none" stroke="{th["edge2"]}" stroke-dasharray="3 3"/>'
            out += t(cx + 9, cy + 16, it, 12, th["soft"])
        cx += w + 6
    return out, cy - y + 24


def skills(p, th):
    rows = p["skills"]
    b = section(20, "04", "Expertise", th)
    y0 = 34
    cols = [(24, 170), (206, 230), (448, 230), (690, 186)]
    y = y0 + 34
    body = ""
    for x, lab in zip((cols[1][0], cols[2][0], cols[3][0]), ("USED PROFESSIONALLY", "SHOWN IN PROJECTS", "LEARNING NOW")):
        body += t(x, y, lab, 11, th["muted"], mono=True, spacing=0.6)
    y += 18
    for r in rows:
        body += f'<rect x="24" y="{y}" width="{WIDTH-48}" height="1" fill="{th["rule"]}"/>'
        y += 14
        body += t(24, y + 16, r["domain"], 14, th["text"], weight=500)
        hs = []
        for (x, w), key, kind in zip(cols[1:], ("professional", "projects", "learning"), ("pro", "proj", "learn")):
            svg, hh = chips(x, y, r[key], w - 12, th, kind)
            body += svg
            hs.append(hh)
        y += max(hs) + 14
    h = y + 10
    b += card(0.5, y0 + 0.5, WIDTH - 1, h - y0, th) + body
    desc = "; ".join(f'{r["domain"]}: professional {", ".join(r["professional"]) or "none"}; projects {", ".join(r["projects"]) or "none"}; learning {", ".join(r["learning"]) or "none"}' for r in rows)
    return doc(int(h + 2), b, "Technical expertise by domain", desc)


# ── now & next ──────────────────────────────────────────────────────────
def now(p, th):
    n = p["now"]
    b = section(20, "06", "Now & next", th)
    y0, gap = 34, 12
    cw = (WIDTH - gap) / 2
    lb, lh = chips(22, y0 + 50, n["learning"], cw - 44, th, "learn")
    look = wrap(n["looking_for"], cw - 44, 16)
    roles = wrap(" · ".join(n["roles"]), cw - 44, 13)
    rh = max(50 + lh + 24, 50 + len(look) * 22 + 10 + len(roles) * 19 + 20)
    b += card(0.5, y0 + 0.5, cw - 1, rh, th) + t(22, y0 + 32, "CURRENTLY LEARNING", 11, th["teal"], mono=True, spacing=0.6) + lb
    x2 = cw + gap
    b += card(x2 + 0.5, y0 + 0.5, cw - 1, rh, th) + t(x2 + 22, y0 + 32, "LOOKING FOR", 11, th["amber"], mono=True, spacing=0.6)
    b += lines(x2 + 22, y0 + 64, look, 16, th["text"], 22, weight=500)
    b += lines(x2 + 22, y0 + 64 + len(look) * 22 + 8, roles, 13, th["soft"], 19)
    return doc(int(y0 + rh + 2), b, "Now and next",
               f'Currently learning: {", ".join(n["learning"])}. Looking for: {n["looking_for"]} Roles: {", ".join(n["roles"])}.')


# ── quote ───────────────────────────────────────────────────────────────
def quote(p, th):
    q = p["quote"]
    ql = wrap(f'“{q["text"]}”', 600, 27)
    H = 90 + len(ql) * 36
    b = card(0.5, 0.5, WIDTH - 1, H - 1, th)
    b += lines(40, 60, ql, 27, th["text"], 36, weight=500, spacing=-0.4)
    b += t(40, 60 + len(ql) * 36, q["attribution"], 12, th["muted"], mono=True)
    b += mascot.svg("celebrate", 112, x=WIDTH - 152, y=(H - 123) / 2)
    return doc(H, b, "Engineering philosophy", f'{q["text"]} {q["attribution"]}')


PANELS = {"hero": hero, "impact": impact, "timeline": timeline, "recognition": recognition,
          "skills": skills, "now": now, "quote": quote}


def main():
    p = load_profile()
    for theme, th in THEMES.items():
        for name, fn in PANELS.items():
            write(name, theme, fn(p, th))
    print(f"rendered {len(PANELS)} panels × {len(THEMES)} themes")


if __name__ == "__main__":
    main()
