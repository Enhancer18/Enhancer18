"""Unit-18 — the profile mascot. Original artwork, drawn in code (no image files).

States: idle (waving), code (building), learn, celebrate, rest.
viewBox is 0 0 200 220; svg() returns a nested <svg> you can place with x/y.
"""

OUT = "#1A2230"      # outline
SHELL = "#EEF2F6"    # body
SHADE = "#C9D3DE"    # body shading
SCREEN = "#0F1A24"   # face / chest screen
TEAL = "#7EE7D6"     # screen glow
ACCENT = "#3CC9B4"   # ear pods, boots
AMBER = "#F5B85A"    # antenna light, sparks
JOINT = "#8A97A8"    # arm / leg hose


def limb(d):
    """Segmented hose limb: dark outline, metal fill, ring segments."""
    return (f'<path d="{d}" fill="none" stroke="{OUT}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{JOINT}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{OUT}" stroke-width="7" stroke-dasharray="1.6 5.4" stroke-linejoin="round" opacity="0.55"/>')


def hand(cx, cy, waving=False):
    fingers = ""
    if waving:
        for dx, dy in ((-9, -11), (-2, -15), (6, -13), (12, -6)):
            fingers += f'<rect x="{cx+dx-3.5}" y="{cy+dy-6}" width="7" height="12" rx="3.5" fill="{SHELL}" stroke="{OUT}" stroke-width="2.5" transform="rotate({dx*2} {cx+dx} {cy+dy})"/>'
    return fingers + f'<circle cx="{cx}" cy="{cy}" r="11" fill="{SHELL}" stroke="{OUT}" stroke-width="3"/><circle cx="{cx}" cy="{cy}" r="4" fill="{ACCENT}"/>'


def face(state):
    hl = lambda x, y: f'<circle cx="{x}" cy="{y}" r="2.6" fill="#FFFFFF"/>'
    cheeks = f'<ellipse cx="76" cy="88" rx="5" ry="3" fill="{AMBER}" opacity="0.45"/><ellipse cx="124" cy="88" rx="5" ry="3" fill="{AMBER}" opacity="0.45"/>'
    if state == "rest":
        return (f'<path d="M80 74 q6 6 12 0 M108 74 q6 6 12 0" fill="none" stroke="{TEAL}" stroke-width="3.5" stroke-linecap="round" opacity="0.7"/>'
                f'<path d="M96 88 h8" stroke="{TEAL}" stroke-width="3" stroke-linecap="round" opacity="0.7"/>')
    if state == "celebrate":
        return (f'<path d="M79 76 q7 -10 14 0 M107 76 q7 -10 14 0" fill="none" stroke="{TEAL}" stroke-width="4" stroke-linecap="round"/>'
                f'<path d="M89 84 q11 14 22 0 z" fill="{TEAL}" stroke="{TEAL}" stroke-width="2" stroke-linejoin="round"/>' + cheeks)
    if state == "code":
        return (f'<rect x="78" y="70" width="16" height="7" rx="3.5" fill="{TEAL}"/><rect x="106" y="70" width="16" height="7" rx="3.5" fill="{TEAL}"/>'
                f'<path d="M93 87 q7 4 14 0" fill="none" stroke="{TEAL}" stroke-width="3" stroke-linecap="round"/>')
    if state == "learn":
        return (f'<ellipse cx="86" cy="73" rx="8" ry="10" fill="{TEAL}"/><ellipse cx="114" cy="73" rx="8" ry="10" fill="{TEAL}"/>' + hl(89, 69) + hl(117, 69) +
                f'<circle cx="100" cy="89" r="3.5" fill="none" stroke="{TEAL}" stroke-width="2.5"/>')
    return (f'<ellipse cx="86" cy="73" rx="7" ry="9" fill="{TEAL}"/><ellipse cx="114" cy="73" rx="7" ry="9" fill="{TEAL}"/>' + hl(88.5, 69) + hl(116.5, 69) +
            f'<path d="M92 85 q8 8 16 0" fill="none" stroke="{TEAL}" stroke-width="3" stroke-linecap="round"/>' + cheeks)


def extras(state):
    if state == "rest":
        return (f'<text x="148" y="40" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="18" font-weight="700" fill="#8B95A5">z</text>'
                f'<text x="164" y="24" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="13" font-weight="700" fill="#8B95A5">z</text>')
    if state == "celebrate":
        return (f'<circle cx="30" cy="40" r="4" fill="{AMBER}"/><circle cx="172" cy="30" r="4" fill="{TEAL}"/>'
                f'<rect x="160" y="62" width="8" height="8" fill="{AMBER}" transform="rotate(30 164 66)"/>'
                f'<rect x="26" y="70" width="7" height="7" fill="{TEAL}" transform="rotate(20 29 73)"/>'
                f'<circle cx="150" cy="12" r="3" fill="{AMBER}"/><circle cx="46" cy="16" r="3" fill="{TEAL}"/>')
    if state == "code":
        return f'<text x="146" y="44" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="18" font-weight="700" fill="{AMBER}">&lt;/&gt;</text>'
    if state == "learn":
        return (f'<path d="M150 18 l4 10 10 4 -10 4 -4 10 -4 -10 -10 -4 10 -4z" fill="{AMBER}"/>'
                f'<path d="M170 46 l2 5 5 2 -5 2 -2 5 -2 -5 -5 -2 5 -2z" fill="{TEAL}"/>')
    return ""


def arms(state):
    """Returns (behind_body, in_front) markup."""
    if state == "idle":      # wave with the left arm
        return limb("M70 132 Q 40 130 28 108") + hand(24, 98, waving=True) + limb("M130 132 Q 150 144 156 164") + hand(158, 170), ""
    if state == "celebrate":
        return (limb("M70 130 Q 40 120 30 92") + hand(26, 82, waving=True) +
                limb("M130 130 Q 160 120 170 92") + hand(174, 82, waving=True)), ""
    if state == "code":      # typing on a little keyboard in front
        kb = (f'<rect x="64" y="158" width="72" height="14" rx="4" fill="#2A3442" stroke="{OUT}" stroke-width="3"/>' +
              "".join(f'<rect x="{70+i*10}" y="162" width="6" height="3" rx="1" fill="{TEAL}" opacity="0.6"/>' for i in range(6)))
        return limb("M70 134 Q 54 150 72 158") + limb("M130 134 Q 146 150 128 158"), kb + hand(78, 158) + hand(122, 158)
    if state == "rest":
        return limb("M70 134 Q 58 152 60 168") + hand(60, 174) + limb("M130 134 Q 142 152 140 168") + hand(140, 174), ""
    return limb("M70 132 Q 48 140 48 160") + hand(48, 166) + limb("M130 132 Q 160 128 170 108") + hand(174, 100), ""   # learn: hand raised, curious


def svg(state="idle", size=160, label=None, x=None, y=None):
    a = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    pos = f' x="{x}" y="{y}"' if x is not None else ""
    ball = "#5B6472" if state == "rest" else AMBER
    h = round(size * 1.1)
    behind, front = arms(state)
    return (
        f'<svg{pos} width="{size}" height="{h}" viewBox="0 0 200 220" {a}>'
        f'{extras(state)}'
        # legs + boots
        f'{limb("M88 170 Q 84 184 82 196")}{limb("M112 170 Q 118 182 120 194")}'
        f'<rect x="64" y="192" width="34" height="18" rx="9" fill="{ACCENT}" stroke="{OUT}" stroke-width="3"/>'
        f'<rect x="106" y="190" width="34" height="18" rx="9" fill="{ACCENT}" stroke="{OUT}" stroke-width="3"/>'
        f'<rect x="70" y="195" width="12" height="4" rx="2" fill="#FFFFFF" opacity="0.5"/><rect x="112" y="193" width="12" height="4" rx="2" fill="#FFFFFF" opacity="0.5"/>'
        # arms (behind body)
        f'{behind}'
        # neck + body
        f'<rect x="90" y="108" width="20" height="12" rx="3" fill="{JOINT}" stroke="{OUT}" stroke-width="3"/>'
        f'<rect x="66" y="116" width="68" height="58" rx="22" fill="{SHELL}" stroke="{OUT}" stroke-width="3"/>'
        f'<path d="M72 150 q28 22 56 0 v6 q-4 16 -28 16 q-24 0 -28 -16z" fill="{SHADE}" opacity="0.7"/>'
        f'<rect x="78" y="128" width="44" height="26" rx="7" fill="{SCREEN}" stroke="{OUT}" stroke-width="2.5"/>'
        f'<path d="M82 142 h7 l3 -7 l5 14 l4 -11 l3 4 h14" fill="none" stroke="{TEAL}" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/>'
        f'<circle cx="114" cy="133" r="1.6" fill="{AMBER}"/><circle cx="118" cy="133" r="1.6" fill="{TEAL}"/>'
        f'{front}'
        # antenna
        f'<path d="M100 40 V 22" stroke="{OUT}" stroke-width="7" stroke-linecap="round"/><path d="M100 40 V 22" stroke="{JOINT}" stroke-width="3" stroke-linecap="round"/>'
        f'<circle cx="100" cy="16" r="7" fill="{ball}" stroke="{OUT}" stroke-width="3"/><circle cx="98" cy="14" r="2" fill="#FFFFFF" opacity="0.7"/>'
        # ear pods
        f'<rect x="38" y="60" width="18" height="34" rx="9" fill="{ACCENT}" stroke="{OUT}" stroke-width="3"/>'
        f'<rect x="144" y="60" width="18" height="34" rx="9" fill="{ACCENT}" stroke="{OUT}" stroke-width="3"/>'
        # head + face screen
        f'<rect x="50" y="38" width="100" height="74" rx="30" fill="{SHELL}" stroke="{OUT}" stroke-width="3"/>'
        f'<path d="M58 92 q42 22 84 0 v4 q-8 14 -42 14 q-34 0 -42 -14z" fill="{SHADE}" opacity="0.6"/>'
        f'<rect x="64" y="50" width="72" height="50" rx="18" fill="{SCREEN}" stroke="{OUT}" stroke-width="2.5"/>'
        f'<path d="M72 58 q10 -4 22 -3" fill="none" stroke="#FFFFFF" stroke-width="2.5" stroke-linecap="round" opacity="0.25"/>'
        f'{face(state)}'
        f'</svg>'
    )
