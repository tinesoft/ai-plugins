#!/usr/bin/env python3
# concept-infographic tools v3
"""Build concept-infographic SVGs from a JSON spec.

Usage:
  python3 build_infographic.py .infographic/<slug>/spec.json [--only N]

Writes .infographic/<slug>/<slug>-<n>.svg next to the spec, one per entry in
"images". Layouts: "stack" (5 or 6 layers), "cards" (2x2), "workflow"
(bars + 5 user columns + model cards). Animation per image: "none",
"sequence" (blocks play in order, SMIL-chained) or "ambient" (CSS loops).
Coordinates, step chaining, loop clock and data-loop are computed here.
"""
import argparse
import html
import json
import pathlib
import sys

RAMPS = {
    "green": dict(F="#F4F7EC", S="#7A9A4A", T="#4E6B22", B="#FBFDF7"),
    "teal": dict(F="#EEF6F6", S="#3E8E95", T="#2A6A70", B="#F7FBFB"),
    "orange": dict(F="#FDF4EA", S="#E0893A", T="#B5621C", B="#FFF8F0"),
    "blue": dict(F="#EEF4FB", S="#378ADD", T="#1F5E99", B="#F6FAFE"),
    "purple": dict(F="#F5F1FA", S="#7A5BA8", T="#5B3E8A", B="#FAF7FD"),
    "dgreen": dict(F="#EEF5F0", S="#3F7A5A", T="#2D5E43", B="#F6FAF7"),
    "accent": dict(F="#FDF4EA", S="#D9733A", T="#B5621C", B="#FDF4EA"),
}
ORDER = {5: ["green", "teal", "orange", "purple", "dgreen"],
         6: ["green", "teal", "orange", "blue", "purple", "dgreen"],
         4: ["green", "teal", "orange", "purple"]}
STATUS = {"red": "#C2413B", "green": "#1F8A5B", "grey": "#6B6B6B"}
FONT = "font-family:-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
STEP = 0.7

ICONS = {
    "box": '<path d="M-13 -8 L0 -16 L13 -8 L13 8 L0 16 L-13 8 Z"/><path d="M-13 -8 L0 0 L13 -8"/><line x1="0" y1="0" x2="0" y2="16"/>',
    "doc": '<rect x="-13" y="-16" width="26" height="32" rx="3"/><line x1="-7" y1="-6" x2="7" y2="-6"/><line x1="-7" y1="1" x2="7" y2="1"/><line x1="-7" y1="8" x2="3" y2="8"/>',
    "dollar": '<circle cx="0" cy="0" r="13"/><line x1="0" y1="-8" x2="0" y2="8"/><path d="M5 -5 C2 -8 -5 -7 -5 -3 C-5 1 5 -1 5 3 C5 7 -2 8 -5 5"/>',
    "calc": '<rect x="-13" y="-16" width="26" height="32" rx="3"/><line x1="-8" y1="-8" x2="8" y2="-8"/><circle cx="-6" cy="1" r="1"/><circle cx="0" cy="1" r="1"/><circle cx="6" cy="1" r="1"/><circle cx="-6" cy="8" r="1"/><circle cx="0" cy="8" r="1"/><circle cx="6" cy="8" r="1"/>',
    "circles": '<circle cx="-10" cy="-6" r="8"/><circle cx="10" cy="4" r="8"/>',
    "stairs": '<polyline points="-17,14 -17,4 -5,4 -5,-6 7,-6 7,-16 19,-16"/>',
    "chart": '<polyline points="-15,10 -5,0 5,4 15,-12"/><line x1="-17" y1="14" x2="17" y2="14"/>',
    "folder": '<path d="M-15 -12 H-3 L1 -7 H15 V14 H-15 Z"/>',
    "warn": '<path d="M0 -14 L15 12 L-15 12 Z"/><line x1="0" y1="-4" x2="0" y2="4"/>',
}


def e(s):
    return html.escape(str(s), quote=True)


def txt(x, y, s, fill="#333", size=12, weight=None, anchor=None, central=False, extra=""):
    st = f"fill:{fill};font-size:{size}px" + (f";font-weight:{weight}" if weight else "") + extra
    a = f' text-anchor="{anchor}"' if anchor else ""
    c = ' dominant-baseline="central"' if central else ""
    return f'<text class="t" x="{x:g}" y="{y:g}"{a}{c} style="{st}">{e(s)}</text>'


def rect(x, y, w, h, rx=5, fill="#FFFFFF", stroke=None, sw=0.8, extra="", child=""):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    tag = f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:g}" fill="{fill}"{s}{extra}'
    return tag + (f">{child}</rect>" if child else "/>")


def arrow(x1, y1, x2, y2, color="#4A4A4A", sw=1, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<line{c} x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke="{color}" stroke-width="{sw}" marker-end="url(#arrow)"/>'


def color_of(c, default):
    if not c:
        return default
    return STATUS.get(c, RAMPS[c]["S"] if c in RAMPS else c)


class Anim:
    """Collects the timeline for one image."""

    def __init__(self, mode):
        self.mode = mode
        self.prev = None
        self.total = 0.0
        self.n = 0

    @property
    def seq(self):
        return self.mode == "sequence"

    @property
    def amb(self):
        return self.mode == "ambient"

    def _id(self, p):
        self.n += 1
        return f"{p}{self.n}"

    def _begin(self):
        return "0s;rest.end" if self.prev is None else f"{self.prev}.end"

    def step(self, rects, fill, dur=STEP, peak=0.32, prefix="s", fills=None):
        """Sequence step: overlay rects lit together. Returns (svg, id)."""
        sid = self._id(prefix)
        begin = self._begin()
        out = []
        for k, (x, y, w, h, rx) in enumerate(rects):
            f = fills[k] if fills else fill
            b = begin if k == 0 else f"{sid}.begin"
            idattr = f' id="{sid}"' if k == 0 else ""
            out.append(rect(x, y, w, h, rx, f, extra=' opacity="0"',
                            child=f'<animate{idattr} attributeName="opacity" values="0;{peak};{peak};0" keyTimes="0;.15;.85;1" dur="{dur}s" begin="{b}"/>'))
        self.prev = sid
        self.total += dur
        return "".join(out), sid

    def token(self, path, dur=0.8, r=5):
        tid = self._id("m")
        svg = (f'<circle r="{r}" opacity="0"><set attributeName="opacity" to="1" begin="{tid}.begin" end="{tid}.end"/>'
               f'<animateMotion id="{tid}" dur="{dur}s" begin="{self._begin()}" path="{path}"/></circle>')
        self.prev = tid
        self.total += dur
        return svg, tid

    def rest(self, dur=1.2):
        return f'<rect width="0" height="0"><animate id="rest" attributeName="x" from="0" to="0" dur="{dur}s" begin="{self.prev}.end"/></rect>', dur


def ambient_hl(rects, fill, start, step, dur, cls="hl"):
    out = []
    for k, (x, y, w, h, rx) in enumerate(rects):
        out.append(rect(x, y, w, h, rx, fill, extra=f' class="{cls}" style="animation-duration:{dur}s;animation-delay:{start + k * step:g}s"'))
    return "".join(out)


def style_block(mode):
    if mode == "sequence":
        return ("<style>@keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}"
                ".ly{animation:rise .7s ease-out both}.stage{opacity:.45}.ly:hover{cursor:pointer}"
                "@media (prefers-reduced-motion:reduce){*{animation:none!important}.stage{opacity:1!important}.seq{display:none}}</style>")
    if mode == "ambient":
        return ("<style>@keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}"
                "@keyframes dash{to{stroke-dashoffset:-18}}@keyframes ants{to{stroke-dashoffset:-20}}"
                "@keyframes pulse{0%,100%{opacity:1}50%{opacity:.5}}@keyframes seq{0%,30%{opacity:.3}36%,100%{opacity:0}}"
                "@keyframes seq6{0%,18%{opacity:.3}22%,100%{opacity:0}}@keyframes spin{to{transform:rotate(360deg)}}"
                ".ly{animation:rise .7s ease-out both}.flow{stroke-dasharray:6 3;animation:dash 1.2s linear infinite}"
                ".ants{animation:ants 1.5s linear infinite}.badge{animation:pulse 2.4s ease-in-out infinite}"
                ".hl{opacity:0;animation:seq 3s linear infinite}.hl6{opacity:0;animation:seq6 6s linear infinite}"
                ".card{transition:stroke-width .2s}.ly:hover .card{stroke-width:2.6}.ly:hover{cursor:pointer}"
                ".spark{transform-origin:250px 32px;animation:spin 12s linear infinite}"
                "@media (prefers-reduced-motion:reduce){*{animation:none!important}.hl,.hl6{opacity:0}.mover{display:none}}</style>")
    return ""


def wrap(content, delay, tooltip=None, mode="none", spot=None):
    """Entrance group, optional tooltip and (sequence) spotlight group."""
    t = f"<title>{e(tooltip)}</title>" if tooltip else ""
    if mode == "none":
        return f"<g>{t}{content}</g>"
    if mode == "sequence" and spot == "dim":
        return f'<g class="ly" style="animation-delay:{delay:g}s"><g class="stage">{t}{content}</g></g>'
    if mode == "sequence" and spot:
        a, b = spot
        inner = f'<g class="stage">{t}<set attributeName="opacity" to="1" begin="{a}.begin" end="{b}.end"/>{content}</g>'
        return f'<g class="ly" style="animation-delay:{delay:g}s">{inner}</g>'
    return f'<g class="ly" style="animation-delay:{delay:g}s">{t}{content}</g>'


def card_rect(x, y, w, h, rx, fill, stroke, sw, mode, spot, cls_card=True, dash=None):
    extra = ""
    if mode == "ambient" and cls_card:
        extra += ' class="card"'
    if dash:
        extra += f' stroke-dasharray="{dash}"'
    child = ""
    if mode == "sequence" and spot:
        child = f'<set attributeName="stroke-width" to="2.6" begin="{spot[0]}.begin" end="{spot[1]}.end"/>'
    return rect(x, y, w, h, rx, fill, stroke, sw, extra, child)


def header(spec, mode):
    spark_cls = ' class="spark"' if mode == "ambient" else ""
    out = [f'<g{spark_cls} stroke="#D9733A" stroke-width="2" stroke-linecap="round">'
           '<line x1="250" y1="22" x2="250" y2="42"/><line x1="240" y1="32" x2="260" y2="32"/>'
           '<line x1="243" y1="25" x2="257" y2="39"/><line x1="257" y1="25" x2="243" y2="39"/></g>',
           txt(270, 37, spec.get("eyebrow", ""), "#3A3A3A", 13, 500, extra=";letter-spacing:2px"),
           txt(340, 76, spec["title"], "#1F2A2E", 30, 500, "middle", extra=";font-family:Georgia,'Times New Roman',serif"),
           txt(340, 102, spec.get("formula", ""), "#1F2A2E", 14, 500, "middle")]
    link = spec.get("link")
    if link:
        lt = link["text"]
        out.append(f'<a href="{e(link["url"])}" target="_blank" rel="noopener noreferrer"><title>Open {e(lt)}</title>'
                   '<g stroke="#2A6A70" stroke-width="1.3" fill="none" stroke-linejoin="round" stroke-linecap="round">'
                   '<path d="M86 109 H97 V124 H88 A2 2 0 0 1 86 122 Z"/><line x1="89" y1="109" x2="89" y2="121"/>'
                   '<path d="M91 124 V128 L92.5 126.8 L94 128 V124"/></g>'
                   + txt(102, 121, lt, "#2A6A70", 12, 500, extra=";text-decoration:underline") + "</a>")
        out.append(txt(102 + 7 * len(lt) + 6, 121, "· " + spec.get("subtitle", ""), "#6B6B6B", 12))
    else:
        out.append(txt(340, 121, spec.get("subtitle", ""), "#6B6B6B", 12, anchor="middle"))
    return wrap("".join(out), 0, None, mode)


def root(spec, H, mode, body, loop):
    dl = f' data-loop="{loop:g}"' if mode != "none" else ""
    return (f'<svg width="100%" viewBox="0 0 680 {H}" role="img" xmlns="http://www.w3.org/2000/svg"{dl} style="{FONT}">'
            f'<title>{e(spec["title"])}</title><desc>{e(spec.get("desc", spec.get("subtitle", "")))}</desc>'
            '<defs><marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
            '<path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>'
            + style_block(mode)
            + f'<rect x="0" y="0" width="680" height="{H}" rx="16" fill="#FBF7F0"/>' + body + "</svg>")


# ---------------- stack ----------------

def stack_geom(n):
    if n == 5:
        return dict(H=1030, y0=130, pitch=162, h=150, rows=[44, 74, 104], flow=112, note=(42, 94, [26, 42, 62, 78]),
                    py=360, strip=945, conn=dict(top=205, bot=853, v1=358, v2=702))
    return dict(H=1060, y0=130, pitch=140, h=130, rows=[42, 70, 98], flow=98, note=(40, 80, [22, 36, 54, 68]),
                py=380, strip=975, conn=dict(top=195, bot=895, v1=378, v2=722))


def panel_parts(p, px, py, mode, anim_overlays="", spot=None, meter=False):
    cx = px + 55
    out = [card_rect(px, py, 110, 340, 12, "#FDF4EA", "#D9733A", 1.2, mode, spot)]
    icon = ICONS.get(p.get("icon", "doc"), ICONS["doc"])
    out.append(f'<g transform="translate({cx},{py + 34})" stroke="#D9733A" stroke-width="1.5" fill="none" stroke-linecap="round" stroke-linejoin="round">{icon}</g>')
    t = p.get("title", ["", ""])
    out.append(txt(cx, py + 72, t[0], "#1F2A2E", 16, 500, "middle"))
    if len(t) > 1:
        out.append(txt(cx, py + 92, t[1], "#1F2A2E", 16, 500, "middle"))
    out.append(f'<line x1="{cx - 15}" y1="{py + 106}" x2="{cx + 15}" y2="{py + 106}" stroke="#D9733A" stroke-width="1.5"/>')
    geoms = []
    texts = []
    if "bullets" in p:
        for k, b in enumerate(p["bullets"]):
            texts.append(txt(px + 10, py + 134 + 24 * k, "• " + b, "#333", 12))
    elif "boxes" in p:
        y = py + 120
        gap = 22 if p.get("arrows") else 8
        for k, b in enumerate(p["boxes"]):
            hh = 38 if b.get("sub") else 24
            hi = b.get("highlight")
            out.append(rect(px + 8, y, 94, hh, 5, "#F7DCC8" if hi else "#FFFFFF", "#D9733A", 0.9 if hi else 0.7))
            geoms.append((px + 8, y, 94, hh, 5))
            if b.get("sub"):
                texts.append(txt(cx, y + 15, b["label"], "#B5621C", 11, 500, "middle"))
                texts.append(txt(cx, y + 29, b["sub"], "#555", 11, anchor="middle"))
            else:
                texts.append(txt(cx, y + 12, b["label"], "#B5621C" if hi else "#333", 11, 500 if hi else None, "middle", True))
            if p.get("arrows") and k < len(p["boxes"]) - 1:
                texts.append(arrow(cx, y + hh + 3, cx, y + hh + gap - 3, "#D9733A"))
            y += hh + gap
    if meter and mode == "ambient":
        out.append(f'<g class="mover">{rect(px + 15, py + 248, 80, 7, 3.5, "#FFFFFF", "#D9733A", 0.6)}'
                   + rect(px + 15, py + 248, 10, 7, 3.5, "#E0893A",
                          child='<animate attributeName="width" values="10;80;80;10" keyTimes="0;0.6;0.85;1" dur="4s" repeatCount="indefinite"/>')
                   + f'{txt(cx, py + 270, p["meter"], "#6B6B6B", 11, anchor="middle")}</g>')
    f = p.get("footer", [])
    for k, line in enumerate(f):
        y = py + 316 - 16 * (len(f) - 1 - k)
        texts.append(txt(cx, y, line, "#B5621C" if k == 0 else "#555", 11, 500 if k == 0 else None, "middle"))
    return out, geoms, texts


def build_stack(spec, mode):
    layers = spec["layers"]
    n = len(layers)
    G = stack_geom(n)
    ramps = [RAMPS[c] for c in (spec.get("ramps") or ORDER[n])]
    A = Anim(mode)
    label = spec.get("layer_label", "Layer")
    L_TOP = f"M75 {G['conn']['v1']} V{G['conn']['top']} H136"
    L_BOT = f"M75 {G['conn']['v2']} V{G['conn']['bot']} H136"
    R_TOP = f"M544 {G['conn']['top']} H605 V{G['conn']['v1'] - 2}"
    R_BOT = f"M605 {G['conn']['v2']} V{G['conn']['bot']} H544"
    left, right = spec.get("left"), spec.get("right")
    pp = spec.get("panel_play")  # {"side": "right"|"left"} plays before the last layer

    # pre-compute panel geometry
    pgeo = {}
    for side, p, px in (("left", left, 20), ("right", right, 550)):
        if p:
            _, g, _ = panel_parts(p, px, G["py"], "none")
            pgeo[side] = g

    def layer_rects(i, L):
        Y = G["y0"] + G["pitch"] * i
        play = L.get("play") or ("flow" if L.get("flow") else "chips")
        if play == "flow":
            fl = L["flow"]
            xs, w = ([154, 249, 344], 78) if len(fl) == 3 else ([154, 224, 294, 364], 56)
            return [[(x, Y + G["flow"], w, 24, 5)] for x in xs], [color_of(c, ramps[i]["S"]) for c in (L.get("flow_colors") or [None] * len(fl))]
        rows = G["rows"][:len(L["chips"])]
        return [[(154, Y + r, 130, 22, 5), (292, Y + r, 130, 22, 5)] for r in rows], [ramps[i]["S"]] * len(rows)

    overlays = {}
    spots = {}
    panel_ov = {"left": "", "right": ""}
    panel_spot = {}
    tokens = []
    if A.seq:
        if left and spec.get("intro_token", True):
            svg, tid = A.token(L_TOP)
            tokens.append(svg)
            panel_spot["left"] = (tid, tid)
        for i, L in enumerate(layers):
            if pp and i == n - 1:
                side = pp.get("side", "right")
                firsts = None
                ov = ""
                for gm in pgeo.get(side, []):
                    svg, sid = A.step([gm], "#D9733A", peak=0.3, prefix="q")
                    ov += svg
                    firsts = firsts or sid
                panel_ov[side] += ov
                svg, tid = A.token(R_BOT if side == "right" else L_BOT)
                tokens.append(svg)
                panel_spot[side] = (firsts or tid, tid)
            groups, fills = layer_rects(i, L)
            ov = ""
            first = last = None
            for k, gm in enumerate(groups):
                svg, sid = A.step(gm, fills[k])
                ov += svg
                first = first or sid
                last = sid
            overlays[i] = ov
            spots[i] = (first, last)
        rest_svg, rdur = A.rest()
        A.total += rdur
    elif A.amb:
        for i, L in enumerate(layers):
            if L.get("flow"):
                groups, fills = layer_rects(i, dict(L, play="flow"))
                k = len(groups)
                overlays[i] = "".join(ambient_hl(gm, fills[j], 0.5 * i + j * (1 if k <= 4 else 1.2), 0, k if k <= 4 else 6, "hl" if k <= 4 else "hl6") for j, gm in enumerate(groups))

    body = []
    if A.seq:
        body.append(rest_svg)
    body.append(header(spec, mode))
    for i, L in enumerate(layers):
        Y = G["y0"] + G["pitch"] * i
        R = ramps[i]
        sp = spots.get(i)
        c = [card_rect(140, Y, 400, G["h"], 12, R["F"], R["S"], 1.2, mode, sp),
             rect(154, Y + 12, 22, 22, 5, R["S"], extra=(f' class="badge" style="animation-delay:{0.4 * i:g}s"' if A.amb else "")),
             txt(165, Y + 23, i + 1, "#FFFFFF", 12, 500, "middle", True),
             txt(186, Y + 23, f"{label} {i + 1} — {L['name']}", R["T"], 15, 500, central=True),
             txt(526, Y + 23, L.get("tagline", ""), R["T"], 12, anchor="end", central=True)]
        chips = L.get("chips", [])
        rows = G["rows"][:len(chips)]
        c.append('<g fill="#FFFFFF" stroke="%s" stroke-width="0.8">' % R["S"]
                 + "".join(rect(154, Y + r, 130, 22) + rect(292, Y + r, 130, 22) for r in rows) + "</g>")
        flow = L.get("flow")
        if flow:
            xs, w = ([154, 249, 344], 78) if len(flow) == 3 else ([154, 224, 294, 364], 56)
            c.append(f'<g fill="{R["B"]}" stroke="{R["S"]}" stroke-width="0.8">' + "".join(rect(x, Y + G["flow"], w, 24) for x in xs) + "</g>")
        if overlays.get(i):
            c.append(f'<g class="seq">{overlays[i]}</g>' if A.seq else overlays[i])
        for k, r in enumerate(rows):
            for j, x in enumerate((219, 357)):
                if j < len(chips[k]):
                    c.append(txt(x, Y + r + 11, chips[k][j], "#333", 12, anchor="middle", central=True))
        if flow:
            fy = Y + G["flow"] + 12
            for j in range(len(flow) - 1):
                c.append(arrow(xs[j] + w + 1, fy, xs[j + 1] - 2, fy, R["T"]))
            for j, s in enumerate(flow):
                c.append(txt(xs[j] + w / 2, fy, s, R["T"], 11, anchor="middle", central=True))
        ny, nh, nl = G["note"]
        c.append(rect(432, Y + ny, 96, nh, 8, "#FFFFFF", R["S"], 0.8, ' stroke-dasharray="3 2"'))
        for k, line in enumerate(L.get("note", [])[:4]):
            c.append(txt(480, Y + ny + nl[k], line, R["T"] if k < 2 else "#555", 11, 500 if k < 2 else None, "middle"))
        body.append(wrap("".join(c), 0.15 * (i + 1), L.get("tooltip"), mode, sp))
    for side, p, px, d in (("left", left, 20, 0.9), ("right", right, 550, 1.0)):
        if not p:
            continue
        parts, geoms, texts = panel_parts(p, px, G["py"], mode, spot=panel_spot.get(side), meter=bool(p.get("meter")))
        ov = f'<g class="seq">{panel_ov[side]}</g>' if panel_ov[side] else ""
        body.append(wrap("".join(parts) + ov + "".join(texts), d, p.get("tooltip"), mode))
    conn = []
    paths = []
    if left:
        paths += [L_TOP, L_BOT]
    if right:
        paths += [R_TOP, R_BOT]
    cls = ' class="flow"' if A.amb else ""
    conn.append('<g stroke="#4A4A4A" stroke-width="1.2" fill="none">' + "".join(f'<path{cls} d="{d}" marker-end="url(#arrow)"/>' for d in paths) + "</g>")
    if A.seq and tokens:
        conn.append(f'<g class="seq" fill="#D9733A">{"".join(tokens)}</g>')
    if A.amb:
        conn.append('<g class="mover" fill="#D9733A">' + "".join(
            f'<circle r="3.5"><animateMotion dur="2.4s" begin="{b}" repeatCount="indefinite" path="{d}"/></circle>'
            for d in paths for b in ("0s", "1.2s")) + "</g>")
    body.append(wrap("".join(conn), 1.1, None, mode))
    strip = spec.get("strip")
    if strip:
        sy = G["strip"]
        if len(strip) == 5:
            xs, ws = [26, 158, 290, 422, 554], [100] * 5
        else:
            xs, ws = [26, 132, 238, 344, 450, 556], [84] * 5 + [98]
        s = [rect(20, sy, 640, 64, 12, "#FFFDF9", "#E3D9CB", 1)]
        s += [rect(xs[k], sy + 8, ws[k], 48, 8, ramps[k]["F"], ramps[k]["S"]) for k in range(len(strip))]
        if A.seq:
            s.append('<g class="seq">' + "".join(
                rect(xs[k], sy + 8, ws[k], 48, 8, ramps[k]["S"], extra=' opacity="0"',
                     child=f'<set attributeName="opacity" to=".25" begin="{spots[k][0]}.begin" end="{spots[k][1]}.end"/>')
                for k in range(len(strip)) if k in spots) + "</g>")
        elif A.amb:
            s.append("".join(rect(xs[k], sy + 8, ws[k], 48, 8, ramps[k]["S"], extra=f' class="hl6" style="animation-delay:{6 / len(strip) * k:g}s"') for k in range(len(strip))))
        for k in range(len(strip) - 1):
            s.append(arrow(xs[k] + ws[k] + 2, sy + 32, xs[k + 1] - 3, sy + 32, cls="flow" if A.amb else ""))
        for k, (a, b) in enumerate(strip):
            cx = xs[k] + ws[k] / 2
            s.append(txt(cx, sy + 27, a, ramps[k]["T"], 11, 500, "middle") + txt(cx, sy + 43, b, "#555", 11, anchor="middle"))
        body.append(wrap("".join(s), 1.2, None, mode))
    loop = round(A.total, 2) if A.seq else 12
    return root(spec, G["H"], mode, "".join(body), loop)


# ---------------- cards ----------------

def build_cards(spec, mode):
    A = Anim(mode)
    cards = spec["cards"]
    ramps = [RAMPS[c] for c in (spec.get("ramps") or ORDER[4])]
    pos = [(20, 210), (345, 210), (20, 432), (345, 432)]
    label = spec.get("card_label", "Card")
    body_parts = {}
    ov = {}
    spots = {}
    tokens = ""
    sec_ov = ""
    rule_spot = None
    if A.seq:
        svg, tid = A.token("M300 167 H352", dur=0.8, r=4)
        tokens = svg
        for i, C in enumerate(cards):
            X, Y = pos[i]
            o = ""
            first = last = None
            for j in range(len(C.get("flow", []))):
                svg, sid = A.step([(X + 14 + 100 * j, Y + 138, 86, 24, 5)], ramps[i]["S"])
                o += svg
                first = first or sid
                last = sid
            ov[i] = o
            spots[i] = (first, last)
        sec = spec.get("section")
        if sec:
            for k in range(len(sec["items"])):
                svg, sid = A.step([(20 + 130 * k, 674, 120, 48, 8)], RAMPS[ORDER[5][k]]["S"], peak=0.25)
                sec_ov += svg
        svg, zid = A.step([(20, 734, 640, 48, 10)], "#D9733A", dur=1.2, peak=0.15, prefix="z")
        rule_ov = svg
        rule_spot = (zid, zid)
        rest_svg, rdur = A.rest()
        A.total += rdur
    body = []
    if A.seq:
        body.append(rest_svg)
    body.append(header(spec, mode))
    bn = spec.get("banner")
    if bn:
        b = [rect(20, 135, 640, 62, 12, "#FFFDF9", "#D9733A", 1.2),
             txt(36, 157, bn["left"][0], "#B5621C", 13, 500, central=True), txt(36, 177, bn["left"][1], "#6B6B6B", 11, central=True),
             arrow(300, 167, 356, 167, sw=1.2, cls="flow" if A.amb else ""),
             txt(372, 157, bn["right"][0], "#2D5E43", 13, 500, central=True), txt(372, 177, bn["right"][1], "#6B6B6B", 11, central=True)]
        if A.seq:
            b.append(f'<g class="seq" fill="#D9733A">{tokens}</g>')
        if A.amb:
            b.append('<g class="mover" fill="#D9733A">' + "".join(
                f'<circle r="3"><animateMotion dur="1.6s" begin="{t}s" repeatCount="indefinite" path="M300 167 H352"/></circle>' for t in (0, 0.4, 0.8, 1.2)) + "</g>")
        body.append(wrap("".join(b), 0.1, None, mode))
    for i, C in enumerate(cards):
        X, Y = pos[i]
        R = ramps[i]
        sp = spots.get(i)
        c = [card_rect(X, Y, 315, 210, 12, R["F"], R["S"], 1.2, mode, sp),
             rect(X + 14, Y + 12, 22, 22, 5, R["S"], extra=(f' class="badge" style="animation-delay:{0.4 * i:g}s"' if A.amb else "")),
             txt(X + 25, Y + 23, i + 1, "#FFFFFF", 12, 500, "middle", True),
             txt(X + 46, Y + 23, f"{label} {i + 1} — {C['name']}", R["T"], 15, 500, central=True),
             txt(X + 14, Y + 50, C.get("subtitle", ""), R["T"], 13, central=True)]
        chips = C.get("chips", [])
        c.append(f'<g fill="#FFFFFF" stroke="{R["S"]}" stroke-width="0.8">' + "".join(
            rect(X + 14 + 98 * j, Y + 68 + 30 * r, 90, 22) for r in range(len(chips)) for j in range(len(chips[r]))) + "</g>")
        flow = C.get("flow", [])
        pills = C.get("pills")
        if pills:
            c.append(f'<g fill="{R["S"]}" fill-opacity="0.12" stroke="{R["S"]}" stroke-width="0.8">' + "".join(rect(X + 14 + 100 * j, Y + 138, 86, 24, 12) for j in range(len(flow))) + "</g>")
        else:
            c.append(f'<g fill="{R["B"]}" stroke="{R["S"]}" stroke-width="0.8">' + "".join(rect(X + 14 + 100 * j, Y + 138, 86, 24) for j in range(len(flow))) + "</g>")
        if A.seq and ov.get(i):
            c.append(f'<g class="seq">{ov[i]}</g>')
        if A.amb and flow:
            c.append(ambient_hl([(X + 14 + 100 * j, Y + 138, 86, 24, 5) for j in range(len(flow))], R["S"], 0.5 * i, 1, 3))
        for r in range(len(chips)):
            for j, s in enumerate(chips[r]):
                c.append(txt(X + 59 + 98 * j, Y + 79 + 30 * r, s, "#333", 12, anchor="middle", central=True))
        if not pills:
            for j in range(len(flow) - 1):
                c.append(arrow(X + 101 + 100 * j, Y + 150, X + 112 + 100 * j, Y + 150, R["T"]))
        for j, s in enumerate(flow):
            c.append(txt(X + 57 + 100 * j, Y + 150, s, R["T"], 11, anchor="middle", central=True))
        c.append(f'<line x1="{X + 14}" y1="{Y + 176}" x2="{X + 300}" y2="{Y + 176}" stroke="{R["S"]}" stroke-width="0.6" stroke-dasharray="3 2"/>')
        c.append(txt(X + 157, Y + 193, C.get("takeaway", ""), "#555", 11, anchor="middle", central=True))
        body.append(wrap("".join(c), 0.25 + 0.15 * i, C.get("tooltip"), mode, sp))
    sec = spec.get("section")
    if sec:
        s = [txt(20, 664, sec["label"], "#B5621C", 12, 500, extra=";letter-spacing:1px"),
             txt(28 + 8.5 * len(sec["label"]), 664, sec.get("phrase", ""), "#6B6B6B", 12)]
        for k, (a, b) in enumerate(sec["items"]):
            R = RAMPS[ORDER[5][k]]
            s.append(rect(20 + 130 * k, 674, 120, 48, 8, R["F"], R["S"]))
        if A.seq:
            s.append(f'<g class="seq">{sec_ov}</g>')
        if A.amb:
            s.append("".join(rect(20 + 130 * k, 674, 120, 48, 8, RAMPS[ORDER[5][k]]["S"], extra=f' class="hl6" style="animation-delay:{1.2 * k:g}s"') for k in range(len(sec["items"]))))
        for k, (a, b) in enumerate(sec["items"]):
            R = RAMPS[ORDER[5][k]]
            s.append(txt(80 + 130 * k, 693, a, R["T"], 12, 500, "middle") + txt(80 + 130 * k, 710, b, "#555", 11, anchor="middle"))
        body.append(wrap("".join(s), 0.85, sec.get("tooltip"), mode))
    rl = spec.get("rule")
    if rl:
        if A.amb:
            r = [rect(20, 734, 640, 48, 10, "#FFFFFF", "#D9733A", 1, ' class="ants" stroke-dasharray="6 4"')]
        else:
            r = [card_rect(20, 734, 640, 48, 10, "#FFFFFF", "#D9733A", 0.8, mode, rule_spot, False, "3 2")]
        if A.seq:
            r.append(f'<g class="seq">{rule_ov}</g>')
        r.append(f'<text class="t" x="340" y="752" text-anchor="middle" dominant-baseline="central" style="fill:#1F2A2E;font-size:12px">'
                 f'<tspan style="font-weight:500;fill:#B5621C">Rule:</tspan> {e(rl[0])}</text>')
        if len(rl) > 1:
            r.append(txt(340, 770, rl[1], "#555", 11, anchor="middle", central=True))
        body.append(wrap("".join(r), 1.0, None, mode))
    loop = round(A.total, 2) if A.seq else 12
    return root(spec, 800, mode, "".join(body), loop)


# ---------------- workflow ----------------

def build_workflow(spec, mode):
    if mode == "ambient":
        mode = "sequence"  # a workflow is a process: always play it in order
    A = Anim(mode)
    cols = spec["columns"]
    models = spec.get("models", [None] * 5)
    ramps = [RAMPS[c] for c in ORDER[5]]
    XS = [20, 151, 282, 413, 544]
    bars = spec.get("bars", [])
    bar_y = [135 + 54 * k for k in range(len(bars))]
    bars_end = (bar_y[-1] + 46) if bars else 135
    LY = bars_end + 23
    CY = LY + 10
    MY = CY + 180
    RY = MY + 114
    KY = RY + 63
    H = KY + 10 + 64 + 21

    bar_ov, bar_spot = {}, {}
    col_ov, col_spot = {}, {}
    mod_ov, mod_spot = {}, {}
    tokens = []
    rule_ov = ""
    rule_spot = None
    calls = []
    for c, C in enumerate(cols):
        for m in C.get("calls", []):
            calls.append((c, m))

    def call_path(c, m):
        x1 = XS[c] + 58
        if c == m:
            return f"M{x1} {CY + 132} V{MY - 6}", (x1, CY + 132, x1, MY - 4)
        x1 = XS[c] + 77
        x2 = XS[m] + 46
        return f"M{x1} {CY + 132} L{x2 - 2} {MY - 5}", (x1, CY + 132, x2, MY - 4)

    if A.seq:
        for k, B in enumerate(bars):
            svg, sid = A.step([(452, bar_y[k] + 11, 194, 24, 6)], RAMPS[B.get("ramp", "accent")]["S"], dur=1.2, peak=0.3, prefix="b")
            bar_ov[k] = svg
            bar_spot[k] = (sid, sid)
        for c, C in enumerate(cols):
            chips = C.get("chips", [])
            if len(chips) == 1:
                rects = [(XS[c] + 10, CY + 62, 96, 22, 5)]
            else:
                rects = [(XS[c] + 10, CY + 60 + 24 * j, 96, 20, 5) for j in range(len(chips))]
            svg, sid = A.step(rects, ramps[c]["S"], prefix="u")
            col_ov[c] = svg
            last = sid
            for m in C.get("calls", []):
                p, _ = call_path(c, m)
                svg, tid = A.token(p, dur=0.6, r=4.5)
                tokens.append(svg)
                svg, kid = A.step([(XS[m], MY, 116, 100, 12)], ramps[m]["S"], peak=0.2, prefix="k")
                mod_ov[m] = mod_ov.get(m, "") + svg
                mod_spot.setdefault(m, (kid, kid))
                last = kid
            col_spot[c] = (sid, last)
        if spec.get("rule"):
            svg, zid = A.step([(20, RY, 640, 40, 10)], "#D9733A", dur=1.2, peak=0.15, prefix="z")
            rule_ov, rule_spot = svg, (zid, zid)
        rest_svg, rdur = A.rest()
        A.total += rdur

    body = []
    if A.seq:
        body.append(rest_svg)
    body.append(header(spec, mode))
    for k, B in enumerate(bars):
        y = bar_y[k]
        R = RAMPS[B.get("ramp", "accent")]
        opt = B.get("optional")
        b = [card_rect(20, y, 640, 46, 12, "#FFFDF9", R["S"], 1 if opt else 1.2, mode, bar_spot.get(k), False, "5 3" if opt else None),
             txt(36, y + 16, B["title"], "#1F2A2E" if not opt else R["T"], 13, 500, central=True),
             txt(36, y + 33, B.get("sub", ""), "#6B6B6B", 11, central=True),
             rect(452, y + 11, 194, 24, 6, R["F"], R["S"])]
        if k in bar_ov:
            b.append(f'<g class="seq">{bar_ov[k]}</g>')
        b.append(txt(549, y + 23, B.get("chip", ""), R["T"], 12, 500, "middle", True))
        body.append(wrap("".join(b), 0.1 + 0.05 * k, B.get("tooltip"), mode))
    tl = spec.get("top_label", ["USER-INVOKED", ""])
    hdr = [txt(20, LY, tl[0], "#B5621C", 12, 500, extra=";letter-spacing:1px"), txt(28 + 8.5 * len(tl[0]), LY, tl[1], "#6B6B6B", 12)]
    hdr += [arrow(XS[c] + 117, CY + 65, XS[c + 1] - 2, CY + 65, sw=1.2) for c in range(len(cols) - 1)]
    body.append(wrap("".join(hdr), 0.2, None, mode))
    for c, C in enumerate(cols):
        X, R = XS[c], ramps[c]
        sp = col_spot.get(c)
        chips = C.get("chips", [])
        k = [card_rect(X, CY, 116, 130, 12, R["F"], R["S"], 1.2, mode, sp),
             rect(X + 47, CY + 10, 22, 22, 5, R["S"]), txt(X + 58, CY + 21, c + 1, "#FFFFFF", 12, 500, "middle", True),
             txt(X + 58, CY + 50, C["name"], R["T"], 14, 500, "middle", True)]
        if len(chips) == 1:
            k.append(rect(X + 10, CY + 62, 96, 22, 5, "#FFFFFF", R["S"]))
        else:
            k += [rect(X + 10, CY + 60 + 24 * j, 96, 20, 5, "#FFFFFF", R["S"]) for j in range(len(chips))]
        if c in col_ov:
            k.append(f'<g class="seq">{col_ov[c]}</g>')
        if len(chips) == 1:
            k.append(txt(X + 58, CY + 73, chips[0], "#333", 11, anchor="middle", central=True))
            for j, line in enumerate(C.get("desc", [])[:2]):
                k.append(txt(X + 58, CY + 104 + 15 * j, line, "#555", 11, anchor="middle"))
        else:
            for j, s in enumerate(chips):
                k.append(txt(X + 58, CY + 70 + 24 * j, s, "#333", 11, anchor="middle", central=True))
            if C.get("desc"):
                k.append(txt(X + 58, CY + 120, C["desc"][0], "#555", 11, anchor="middle"))
        body.append(wrap("".join(k), 0.3 + 0.1 * c, C.get("tooltip"), mode, sp))
    cn = ['<g stroke="#8A8A8A" stroke-width="1" stroke-dasharray="4 3" fill="none">']
    for c, m in calls:
        _, (x1, y1, x2, y2) = call_path(c, m)
        cn.append(f'<path d="M{x1} {y1} L{x2} {y2}" marker-end="url(#arrow)"/>')
    cn.append("</g>")
    if calls:
        c0 = calls[0][0]
        cn.append(txt(XS[c0] + 66, CY + 158, spec.get("calls_label", "calls"), "#6B6B6B", 11))
    if tokens:
        cn.append(f'<g class="seq" fill="#D9733A">{"".join(tokens)}</g>')
    bl = spec.get("bottom_label", ["MODEL-INVOKED", ""])
    cn.append(txt(20, MY - 10, bl[0], "#B5621C", 12, 500, extra=";letter-spacing:1px") + txt(28 + 8.5 * len(bl[0]), MY - 10, bl[1], "#6B6B6B", 12))
    body.append(wrap("".join(cn), 0.8, None, mode))
    for m, M in enumerate(models):
        if not M:
            continue
        X, R = XS[m], ramps[m]
        sp = mod_spot.get(m)
        od = M.get("on_demand")
        k = [card_rect(X, MY, 116, 100, 12, "#FFFDF9", R["S"], 1, mode, None, False, "4 3" if od else None)]
        if m in mod_ov:
            k.append(f'<g class="seq">{mod_ov[m]}</g>')
        k.append(txt(X + 58, MY + 24, M["name"], R["T"], 12, 500, "middle"))
        k.append(f'<line x1="{X + 42}" y1="{MY + 34}" x2="{X + 74}" y2="{MY + 34}" stroke="{R["S"]}" stroke-width="0.6"/>')
        lines = M.get("lines", [])
        for j, line in enumerate(lines[:3]):
            last_od = od and j == len(lines) - 1
            k.append(txt(X + 58, MY + 54 + 15 * j, line, R["T"] if last_od else "#555", 11, anchor="middle"))
        body.append(wrap("".join(k), 0.9 + 0.05 * m, M.get("tooltip"), mode, sp or "dim"))
    rl = spec.get("rule")
    if rl:
        r = [card_rect(20, RY, 640, 40, 10, "#FFFFFF", "#D9733A", 0.8, mode, rule_spot, False, "3 2")]
        if rule_ov:
            r.append(f'<g class="seq">{rule_ov}</g>')
        r.append(f'<text class="t" x="340" y="{RY + 20}" text-anchor="middle" dominant-baseline="central" style="fill:#1F2A2E;font-size:12px">'
                 f'<tspan style="font-weight:500;fill:#B5621C">Rule:</tspan> {e(rl[0])}</text>')
        body.append(wrap("".join(r), 1.2, None, mode))
    kit = spec.get("kit")
    if kit:
        kx = [26, 158, 290, 422, 554]
        s = [txt(20, KY, kit["label"], "#B5621C", 12, 500, extra=";letter-spacing:1px"),
             rect(20, KY + 10, 640, 64, 12, "#FFFDF9", "#E3D9CB", 1)]
        for j, (a, b) in enumerate(kit["items"][:5]):
            R = ramps[j]
            s.append(rect(kx[j], KY + 18, 100, 48, 8, R["F"], R["S"]))
            s.append(txt(kx[j] + 50, KY + 37, a, R["T"], 11, 500, "middle") + txt(kx[j] + 50, KY + 53, b, "#555", 11, anchor="middle"))
        body.append(wrap("".join(s), 1.3, None, mode))
    loop = round(A.total, 2) if A.seq else 12
    return root(spec, H, mode, "".join(body), loop)


BUILDERS = {"stack": build_stack, "cards": build_cards, "workflow": build_workflow}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--only", type=int, default=None, help="build only image N (1-based)")
    args = ap.parse_args()
    sp = pathlib.Path(args.spec)
    data = json.loads(sp.read_text(encoding="utf-8"))
    slug = data["slug"]
    for n, img in enumerate(data["images"], 1):
        if args.only and n != args.only:
            continue
        img = {**{k: v for k, v in data.items() if k not in ("images",)}, **img}
        mode = img.get("animate", "none")
        svg = BUILDERS[img["layout"]](img, mode)
        out = sp.parent / f"{slug}-{n}.svg"
        out.write_text(svg, encoding="utf-8")
        loop = svg.split('data-loop="', 1)[1].split('"', 1)[0] if 'data-loop="' in svg else "-"
        print(f"wrote {out} ({img['layout']}, {mode}, loop {loop}s, {len(svg) // 1024} KB)")


if __name__ == "__main__":
    sys.exit(main())
