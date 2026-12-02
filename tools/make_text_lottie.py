#!/usr/bin/env python3
"""Hellotunes header text Lottie generator (375x70, vector, 6 s loop @30fps).

Builds every combination of
  festival  (Diwali, Christmas)  x  text version  x  animation style (rise, cascade, reveal, cinematic)
into lottie/<festival>/<version>-<style>.json plus lottie/manifest.json for the preview panel.

Art direction: gold-foil key word, small lead-in line, fine line-art ornaments, calm premium motion.
Everything stays inside the safe area (6px top/bottom, 10px sides -> 355x58).

Needs fontTools:  python3 -m pip install fonttools
Run from repo root: python3 tools/make_text_lottie.py
"""
import json, math, os, random
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "tools", "fonts")
W, H, FPS = 375, 70, 30
LOOP = 6 * FPS                       # 180 frames, seamless
rng = random.Random(1102)

# ---------------------------------------------------------------- glyphs -> Lottie paths
class LottiePen(BasePen):
    def __init__(self, gs, s, ox):
        super().__init__(gs); self.s, self.ox = s, ox; self.contours = []; self.cur = None
    def pt(self, p): return [round((p[0] - self.ox) * self.s, 3), round(-p[1] * self.s, 3)]
    def _moveTo(self, p):
        self.cur = {"v": [self.pt(p)], "i": [[0, 0]], "o": [[0, 0]]}
    def _lineTo(self, p):
        self.cur["v"].append(self.pt(p)); self.cur["i"].append([0, 0]); self.cur["o"].append([0, 0])
    def _curveToOne(self, c1, c2, p):
        a = self.cur["v"][-1]; c1, c2, b = self.pt(c1), self.pt(c2), self.pt(p)
        self.cur["o"][-1] = [round(c1[0] - a[0], 3), round(c1[1] - a[1], 3)]
        self.cur["v"].append(b); self.cur["i"].append([round(c2[0] - b[0], 3), round(c2[1] - b[1], 3)]); self.cur["o"].append([0, 0])
    def _qCurveToOne(self, q, p):
        a = self.cur["v"][-1]; qq = self.pt(q); b = self.pt(p)
        c1 = [a[0] + 2 / 3 * (qq[0] - a[0]), a[1] + 2 / 3 * (qq[1] - a[1])]
        c2 = [b[0] + 2 / 3 * (qq[0] - b[0]), b[1] + 2 / 3 * (qq[1] - b[1])]
        self.cur["o"][-1] = [round(c1[0] - a[0], 3), round(c1[1] - a[1], 3)]
        self.cur["v"].append(b); self.cur["i"].append([round(c2[0] - b[0], 3), round(c2[1] - b[1], 3)]); self.cur["o"].append([0, 0])
    def _closePath(self):
        c = self.cur
        if len(c["v"]) > 1 and c["v"][0] == c["v"][-1]:
            c["i"][0] = c["i"][-1]; c["v"].pop(); c["i"].pop(); c["o"].pop()
        c["c"] = True; self.contours.append(c); self.cur = None
    _endPath = _closePath

class Face:
    def __init__(self, file):
        self.f = TTFont(os.path.join(FONTS, file)); self.gs = self.f.getGlyphSet()
        self.cmap = self.f.getBestCmap(); self.upm = self.f["head"].unitsPerEm; self.hmtx = self.f["hmtx"]
    def glyph(self, ch, size):
        name = self.cmap[ord(ch)]; adv = self.hmtx[name][0]; s = size / self.upm
        pen = LottiePen(self.gs, s, adv / 2); self.gs[name].draw(pen)
        return pen.contours, adv * s
    def width(self, text, size, track):
        return sum(self.glyph(c, size)[1] for c in text) + track * (len(text) - 1)

def layout(face, text, size, track, baseline, cx=W / 2, override=None):
    """override: {char: Face} to take single glyphs from another face (e.g. a plain H)."""
    pick = lambda ch: (override or {}).get(ch, face)
    total = sum(pick(c).glyph(c, size)[1] for c in text) + track * (len(text) - 1)
    x = cx - total / 2; out = []
    for ch in text:
        paths, adv = pick(ch).glyph(ch, size)
        if ch != " ": out.append({"ch": ch, "paths": paths, "x": x + adv / 2, "y": baseline, "adv": adv, "size": size})
        x += adv + track
    return out

# ---------------------------------------------------------------- Lottie helpers
def static(v): return {"a": 0, "k": v}
def ease(n, ox=0.33, oy=0.0, ix=0.67, iy=1.0):
    return {"o": {"x": [ox] * n, "y": [oy] * n}, "i": {"x": [ix] * n, "y": [iy] * n}}
def anim(keys, n, easing=None, spatial=False, hold=False):
    """keys: list of (frame, value list). easing: per-segment tuple or None (smooth). hold: step keys."""
    keys = sorted(keys, key=lambda k: k[0]); out = []
    for j, (t, v) in enumerate(keys):
        k = {"t": round(t, 3), "s": v}
        if hold and j < len(keys) - 1:
            k["h"] = 1
        elif j < len(keys) - 1:
            e = easing[j] if isinstance(easing, list) else easing
            k.update(ease(1 if spatial else n, *e) if e else ease(1 if spatial else n))
            if spatial: k["to"] = [0, 0, 0]; k["ti"] = [0, 0, 0]
        out.append(k)
    return {"a": 1, "k": out}
LIN = (0, 0, 1, 1)

def rgb(h): h = h.lstrip("#"); return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
def path_items(paths): return [{"ty": "sh", "ks": static(p), "nm": "p"} for p in paths]
def fill(hexc, op=100): return {"ty": "fl", "c": static(rgb(hexc) + [1]), "o": static(op), "r": 1, "nm": "fill"}
def stroke(hexc, w, op=100): return {"ty": "st", "c": static(rgb(hexc) + [1]), "o": static(op), "w": static(w), "lc": 2, "lj": 2, "ml": 4, "nm": "stroke"}
def tr(p=(0, 0), s=100, o=100): return {"ty": "tr", "p": static(list(p)), "a": static([0, 0]), "s": static([s, s]), "r": static(0), "o": static(o), "sk": static(0), "sa": static(0), "nm": "t"}
def group(items, nm="g", p=(0, 0), o=100): return {"ty": "gr", "it": items + [tr(p, o=o)], "nm": nm}
def grad(stops, s, e, opac=None):
    flat = [v for st in stops for v in [st[0]] + rgb(st[1])]
    if opac: flat += [v for st in opac for v in st]
    return {"ty": "gf", "o": static(100), "r": 1, "g": {"p": len(stops), "k": static(flat)}, "s": s, "e": e, "t": 1, "nm": "grad"}

def layer(ind, nm, shapes, ks, ip=0, op=LOOP):
    return {"ddd": 0, "ind": ind, "ty": 4, "nm": nm, "sr": 1, "ks": ks, "ao": 0, "shapes": shapes,
            "ip": ip, "op": op, "st": 0, "bm": 0}
def ks(p, s=None, r=None, o=None, a=(0, 0, 0)):
    return {"o": o or static(100), "r": r or static(0), "p": p, "a": static(list(a)), "s": s or static([100, 100, 100])}


# ---------------------------------------------------------------- design system
PAD_X, PAD_Y = 10, 6
X0, X1, Y0, Y1 = PAD_X, W - PAD_X, PAD_Y, H - PAD_Y
MAXW = X1 - X0
MAXW_KEY = MAXW - 2 * 44
ORN = 0.9
OUT_EASE = (0.16, 1.0, 0.3, 1.0)
IN_EASE = (0.7, 0.0, 0.84, 0.0)
SMOOTH = (0.45, 0.0, 0.55, 1.0)
GOLD, IVORY, EMBER = "#F3CF78", "#FFF6E0", "#FFB347"

deco, plain = Face("CinzelDecorative-Bold.ttf"), Face("Cinzel-Bold.ttf")
italic = Face("CormorantGaramond-SemiBoldItalic.ttf")
playfair = Face("PlayfairDisplay-ExtraBold.ttf")
OVR = {"H": plain}

THEMES = {
    "diwali": {   # "Midnight Mandala": indigo night, gold foil, saffron glow, kandil lanterns
        "label": "Diwali",
        "lead": {"face": plain, "size": 19, "track": 4.2, "cap": 0.7, "ovr": None},
        "key": {"face": deco, "size": 34, "track": 0.6, "cap": 0.72, "ovr": OVR},
        "gap": 6,
        "foil": [(0, "#FFF6D2"), (0.28, "#F8D27A"), (0.5, "#BF8A2E"), (0.55, "#EDBB55"), (0.8, "#FFEBB0"), (1, "#CC9536")],
        "lead_fill": [(0, "#FFFFFF"), (0.6, "#F6E9FF"), (1, "#D8C6F0")],
        "edge": "#1A1446", "shadow": "#03041A",
        "particles": "dust",
        "versions": [
            ("v1", "Celebrate Diwali → with Hellotunes", [("Celebrate", "Diwali", "kandil"), ("with", "Hellotunes", "diya")]),
            ("v2", "Happy Diwali → from Hellotunes", [("Happy", "Diwali", "diya"), ("from", "Hellotunes", "phuljhari")]),
            ("v3", "Shubh Deepavali → wishes from Hellotunes", [("Shubh", "Deepavali", "kandil"), ("wishes from", "Hellotunes", "phuljhari")]),
            ("v4", "Light up Diwali with Hellotunes", [("Light up Diwali with", "Hellotunes", "diya")]),
            ("v5", "Sound of Festive Lights → only on Hellotunes", [("Sound of", "Festive Lights", "phuljhari"), ("only on", "Hellotunes", "kandil")]),
            ("v6", "Your Diwali, your Hellotune", [("Your Diwali, your", "Hellotune", "kandil")]),
        ],
    },
    "christmas": {   # "Mid-century Noir": ink-teal, champagne foil, coral accent, geometric trees
        "label": "Christmas",
        "lead": {"face": italic, "size": 24, "track": 0.6, "cap": 0.66, "ovr": None},
        "key": {"face": playfair, "size": 37, "track": 0.4, "cap": 0.72, "ovr": None},
        "gap": 7,
        "foil": [(0, "#FFF9E8"), (0.3, "#F1DEAE"), (0.5, "#B8984E"), (0.56, "#DCC07A"), (0.82, "#FFF3D2"), (1, "#B48E40")],
        "lead_fill": [(0, "#FFFFFF"), (0.6, "#FFE6DC"), (1, "#F3B6A2")],
        "edge": "#06141C", "shadow": "#01070B",
        "particles": "snow",
        "versions": [
            ("v1", "Merry Christmas → with Hellotunes", [("Merry", "Christmas", "tree"), ("with", "Hellotunes", "burst")]),
            ("v2", "Season’s Greetings → from Hellotunes", [("Season’s", "Greetings", "burst"), ("from", "Hellotunes", "bauble")]),
            ("v3", "Make it merry with Hellotunes", [("Make it merry with", "Hellotunes", "tree")]),
            ("v4", "Jingle all the way with Hellotunes", [("Jingle all the way with", "Hellotunes", "bauble")]),
            ("v5", "Tune in to the Holidays → only on Hellotunes", [("Tune in to", "the Holidays", "burst"), ("only on", "Hellotunes", "tree")]),
        ],
    },
}
STYLES = [
    ("sweep", "Side sweep"),
    ("rise", "Rise & shimmer"),
    ("cascade", "Cascade drop"),
    ("reveal", "Light reveal"),
    ("cinematic", "Cinematic tracking"),
]
TIMING = {
    2: [{"in": 6, "glints": [48], "out": 72}, {"in": 96, "glints": [138], "out": 160}],
    1: [{"in": 6, "glints": [60, 120], "out": 160}],
}

layers = []
add = lambda l: layers.append(l)
TH = None        # current theme dict

# ---------------------------------------------------------------- letters (one layer per glyph)
def letter(g, ph, fill_stops, line_no, k, idx, cx, size, cap_r, style):
    cap = size * cap_r
    x, y = g["x"], g["y"]
    E3 = [OUT_EASE, SMOOTH, IN_EASE]
    SPRING = [OUT_EASE, SMOOTH, SMOOTH, SMOOTH, IN_EASE]
    if style == "sweep":           # lead-in streams in from the LEFT, key word sweeps in from the RIGHT; they cross out
        BACK = (0.2, 1.0, 0.3, 1.0)
        if line_no == 0:
            t0 = ph["in"] + (1 - k) * 9; to = ph["out"] + (1 - k) * 5     # rightmost leaves first (moving right)
            sx, ox_, ex = x - 260 - (1 - k) * 30, x + 7, x + 230
        else:
            t0 = ph["in"] + 7 + k * 9; to = ph["out"] + k * 5           # leftmost leaves first (moving left)
            sx, ox_, ex = x + 300 + k * 30, x - 7, x - 260
        pk = [(t0, [sx, y, 0]), (t0 + 14, [ox_, y, 0]), (t0 + 20, [x + (x - ox_) * 0.25, y, 0]), (t0 + 25, [x, y, 0]), (to, [x, y, 0]), (to + 10, [ex, y, 0])]
        sk = [(t0, [135, 92, 100]), (t0 + 14, [94, 104, 100]), (t0 + 20, [102, 99, 100]), (t0 + 25, [100, 100, 100]), (to, [100, 100, 100]), (to + 10, [130, 94, 100])]
        rk = None
        ok = [(t0, [0]), (t0 + 6, [100]), (to + 5, [100]), (to + 10, [0])]
        pe = se = [BACK, SMOOTH, SMOOTH, SMOOTH, IN_EASE]; oe = E3
    elif style == "rise":            # springy rise: overshoot up, settle, slight tilt
        t0 = ph["in"] + line_no * 7 + k * 16; to = ph["out"] + line_no * 3 + k * 9
        tilt = (k - 0.5) * 8
        pk = [(t0, [x, y + 14, 0]), (t0 + 12, [x, y - 3, 0]), (t0 + 20, [x, y + 0.8, 0]), (to, [x, y, 0]), (to + 14, [x, y - 9, 0])]
        sk = [(t0, [88, 88, 100]), (t0 + 12, [105, 105, 100]), (t0 + 20, [99, 99, 100]), (to, [100, 100, 100]), (to + 14, [96, 96, 100])]
        rk = anim([(t0, [tilt]), (t0 + 16, [0]), (to, [0]), (to + 14, [-tilt * 0.5])], 1, [OUT_EASE, SMOOTH, IN_EASE])
        ok = [(t0, [0]), (t0 + 10, [100]), (to, [100]), (to + 13, [0])]
        pe = se = [OUT_EASE, SMOOTH, SMOOTH, IN_EASE]; oe = E3
    elif style == "cascade":       # drop with a real bounce and squash
        t0 = ph["in"] + line_no * 6 + idx * 2.2; to = ph["out"] + line_no * 2 + idx * 1.1
        tilt = 9 if idx % 2 else -9
        pk = [(t0, [x, y - 22, 0]), (t0 + 9, [x, y + 2.5, 0]), (t0 + 14, [x, y - 3, 0]), (t0 + 19, [x, y + 0.6, 0]), (t0 + 23, [x, y, 0]),
              (to, [x, y, 0]), (to + 11, [x, y + 12, 0])]
        sk = [(t0, [92, 120, 100]), (t0 + 9, [112, 84, 100]), (t0 + 14, [96, 106, 100]), (t0 + 19, [102, 98, 100]), (t0 + 23, [100, 100, 100]),
              (to, [100, 100, 100]), (to + 11, [100, 60, 100])]
        rk = anim([(t0, [tilt]), (t0 + 14, [-tilt * 0.25]), (t0 + 22, [0]), (to, [0]), (to + 11, [-tilt * 0.6])], 1, [OUT_EASE, SMOOTH, SMOOTH, IN_EASE])
        ok = [(t0, [0]), (t0 + 5, [100]), (to, [100]), (to + 10, [0])]
        pe = se = [OUT_EASE, SMOOTH, SMOOTH, SMOOTH, SMOOTH, IN_EASE]; oe = E3
    elif style == "reveal":        # light passes -> letter pops with a flash
        t0 = ph["in"] + line_no * 10 + k * 26; to = ph["out"] + line_no * 2 + k * 12
        pk = [(t0, [x, y + 2, 0]), (t0 + 10, [x, y, 0]), (to, [x, y, 0]), (to + 10, [x, y - 4, 0])]
        sk = [(t0, [125, 125, 100]), (t0 + 7, [95, 95, 100]), (t0 + 13, [100, 100, 100]), (to, [100, 100, 100]), (to + 10, [106, 106, 100])]
        rk = None
        ok = [(t0, [0]), (t0 + 3, [100]), (to, [100]), (to + 8, [0])]
        pe = E3; se = [OUT_EASE, SMOOTH, SMOOTH, IN_EASE]; oe = E3
    else:                          # cinematic: tracking-in + zoom settle
        t0 = ph["in"] + line_no * 6; to = ph["out"] + line_no * 2
        sx = cx + (x - cx) * 1.45; ex = cx + (x - cx) * 1.18
        pk = [(t0, [sx, y + 3, 0]), (t0 + 44, [x, y, 0]), (to, [x, y, 0]), (to + 18, [ex, y - 2, 0])]
        sk = [(t0, [118, 118, 100]), (t0 + 44, [100, 100, 100]), (to, [100, 100, 100]), (to + 18, [104, 104, 100])]
        rk = None
        ok = [(t0, [0]), (t0 + 24, [100]), (to, [100]), (to + 16, [0])]
        pe = se = oe = E3
    # breathing float while holding (key word only): soft sine bob, phase by position
    if line_no == 1:
        settle = max(kk for kk, _ in pk if kk < to)
        hold = [kv for kv in pk if kv[0] <= settle]; tail = [kv for kv in pk if kv[0] >= to]
        f, up = settle + 12 + k * 10, True
        while f < to - 10:
            hold.append((f, [x, y - 1.6 if up else y + 0.6, 0])); up = not up; f += 22
        hold = [(t, [v[0], v[1], 0]) for t, v in hold]
        pk = hold + tail
        pe = [OUT_EASE] + [SMOOTH] * (len(pk) - 3) + [IN_EASE]
    shine_keys = [(0, [0])]
    for gl in ph["glints"]:
        tg = gl + line_no * 3 + k * 16
        shine_keys += [(tg, [0]), (tg + 6, [38]), (tg + 18, [0])]
    if style == "reveal":                                   # bright flash as the light passes
        shine_keys = [(0, [0]), (t0 - 0.5, [0]), (t0 + 2, [85]), (t0 + 12, [0])] + [kv for kv in shine_keys[1:] if kv[0] > t0 + 14]
    shine = {"ty": "fl", "c": static(rgb("#FFFFFF") + [1]), "r": 1, "nm": "shimmer", "o": anim(shine_keys, 1, SMOOTH)}
    shapes = [
        group(path_items(g["paths"]) + [shine], "shimmer"),
        group(path_items(g["paths"]) + [grad(fill_stops, static([0, -cap - 1]), static([0, 1]))], "foil"),
        group(path_items(g["paths"]) + [stroke(TH["edge"], 0.6, 75)], "edge"),
        group(path_items(g["paths"]) + [fill(TH["shadow"], 55)], "shadow near", p=(0, 1.0 if size < 30 else 1.2)),
        group(path_items(g["paths"]) + [fill(TH["shadow"], 20)], "shadow soft", p=(0, 2.4)),
    ]
    return layer(0, g["ch"], shapes,
                 ks(anim(pk, 3, pe, spatial=True), anim(sk, 3, se), rk, anim(ok, 1, oe)),
                 ip=max(0, int(t0) - 1), op=min(LOOP, int(to + 19)))

def light_bar(x_from, x_to, yc, h, t0, dur, name):
    """glowing vertical light that sweeps across a line (reveal style)."""
    bar = group([ell(4, h), radial("#FFFFFF", h / 2, 0.95)], "core")
    bar["it"][-1]["s"] = static([100, 100])
    glow = group([ell(26, h * 1.5), radial("#FFE6A6", h * 0.75, 0.55)], "glow")
    add(layer(0, name, [bar, glow],
              ks(anim([(t0, [x_from, yc, 0]), (t0 + dur, [x_to, yc, 0])], 3, SMOOTH, spatial=True),
                 o=anim([(t0, [0]), (t0 + 4, [100]), (t0 + dur - 4, [100]), (t0 + dur, [0])], 1, SMOOTH)),
              ip=int(t0), op=min(LOOP, int(t0 + dur) + 1)))

def radial(hexc, r, a0=1.0):
    return {"ty": "gf", "o": static(100), "r": 1, "t": 2, "nm": "radial", "s": static([0, 0]), "e": static([r, 0]),
            "h": static(0), "a": static(0), "g": {"p": 2, "k": static([0] + rgb(hexc) + [1] + rgb(hexc) + [0, a0, 1, 0])}}
def line_path(x0, y0, x1, y1): return {"c": False, "v": [[x0, y0], [x1, y1]], "i": [[0, 0], [0, 0]], "o": [[0, 0], [0, 0]]}
def ell(w, h, p=(0, 0)): return {"ty": "el", "p": static(list(p)), "s": static([w, h]), "nm": "el"}
def sh(path, nm="p"): return {"ty": "sh", "ks": static(path), "nm": nm}

def side_off(x, d=52):
    """ornaments enter from (and leave to) their nearest side edge."""
    return -d if x < W / 2 else d

def ornament_ks(pos, t_in, t_out, drift=None, mirror=False, sc=1.0):
    x, y = pos; m = (-1 if mirror else 1) * sc
    drift = drift if drift is not None else (side_off(x), 3)
    return ks(anim([(t_in, [x + drift[0], y + drift[1], 0]), (t_in + 20, [x, y, 0]), (t_out, [x, y, 0]), (t_out + 10, [x + drift[0] * 0.8, y - 3, 0])],
                   3, [OUT_EASE, SMOOTH, IN_EASE], spatial=True),
              anim([(t_in, [85 * m, 85 * sc, 100]), (t_in + 20, [100 * m, 100 * sc, 100]), (t_out, [100 * m, 100 * sc, 100]), (t_out + 10, [92 * m, 92 * sc, 100])], 3, [OUT_EASE, SMOOTH, IN_EASE]),
              o=anim([(t_in, [0]), (t_in + 10, [100]), (t_out, [100]), (t_out + 10, [0])], 1, [OUT_EASE, SMOOTH, IN_EASE]))

def pulse(t_in, t_out, period, lo, hi, n=1, phase=0):
    """smooth looping keyframes between lo and hi."""
    keys, f, up = [], t_in + phase, True
    keys.append((t_in, [lo] * n))
    while f < t_out:
        keys.append((f, [hi if up else lo] * n)); up = not up; f += period / 2
    keys.append((t_out + 12, [lo] * n))
    return anim(keys, n, SMOOTH)

# ---- phuljhari: fine gold stick, radiant twinkling head, falling embers
def phuljhari(head, base, t_in, t_out, name, mirror=False):
    hx, hy = head; bx, by = base
    dx, dy = bx - hx, by - hy; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
    rays = []
    for setno, (n, r_in, r_long, r_short, w, col, ph) in enumerate([(12, 2.2, 10, 6, 0.8, IVORY, 0), (12, 2.2, 7.5, 4.5, 0.7, GOLD, 11)]):
        items = []
        for j in range(n):
            a = (j + 0.5 * setno) / n * math.tau
            r = r_long if j % 2 == 0 else r_short
            items.append(sh(line_path(math.cos(a) * r_in, math.sin(a) * r_in, math.cos(a) * r, math.sin(a) * r)))
        gr = group(items + [stroke(col, w)], f"rays {setno}")
        t = gr["it"][-1]
        t["s"] = pulse(t_in, t_out, 22, 80, 108, 2, ph)
        t["o"] = pulse(t_in, t_out, 22, 60, 100, 1, ph)
        t["r"] = anim([(t_in, [setno * 7]), (t_out + 12, [setno * 7 + (40 if setno == 0 else -40)])], 1, LIN)
        rays.append(gr)
    core = group([ell(3.4, 3.4), fill("#FFFFFF")], "core")
    halo = group([ell(30, 30), radial("#FFD98A", 15, 0.7)], "halo")
    halo["it"][-1]["o"] = pulse(t_in, t_out, 26, 70, 100)
    stick = group([sh(line_path(ux * 3, uy * 3, dx, dy)), stroke("#C9A86A", 1.1)], "stick")
    coat = group([sh(line_path(ux * 3, uy * 3, ux * 11, uy * 11)), stroke("#5A3218", 2.2)], "coat")
    add(layer(0, name, rays + [core, coat, stick, halo], ornament_ks(head, t_in, t_out, sc=ORN), ip=t_in, op=min(LOOP, t_out + 15)))
    # embers falling from the head
    f = t_in + 14
    while f < t_out:
        vx, life = rng.uniform(-0.6, 0.6), rng.randint(9, 13)
        pk = [(f + k, [round(hx + vx * k, 2), round(hy + 1 + 0.09 * k * k, 2), 0]) for k in range(0, life + 1, 2)]
        add(layer(0, "ember", [group([ell(1.3, 1.3), fill(rng.choice([GOLD, IVORY, EMBER]))], "e")],
                  ks(anim(pk, 3, LIN, spatial=True), o=anim([(f, [90]), (f + life, [0])], 1, LIN)),
                  ip=int(f), op=min(LOOP, int(f + life) + 1)))
        f += 4.5

# ---- diya: gold-rimmed bowl, layered flame with gentle flicker, soft halo
def diya(pos, t_in, t_out, name, mirror=False):
    bowl = {"c": True, "v": [[-15, -3], [15, -3], [0, 7.5]], "i": [[0, 0], [0, 0], [11, 0]], "o": [[0, 0], [-3, 8], [-11, 0]]}
    spout = {"c": True, "v": [[11, -3], [19, -5.5], [14, 0.5]], "i": [[0, 0], [0, 0], [0, 0]], "o": [[0, 0], [0, 0], [0, 0]]}
    flame = lambda w, h: {"c": True, "v": [[0, 0], [-w, -h * 0.42], [0, -h], [w, -h * 0.42]],
                          "i": [[w * 0.55, 0], [0, h * 0.25], [-w * 0.15, -h * 0.05], [0, -h * 0.25]],
                          "o": [[-w * 0.55, 0], [0, -h * 0.3], [w * 0.15, -h * 0.05], [0, h * 0.3]]}
    fx, fy = 17, -6
    outer = group([sh(flame(4.2, 15)), grad([(0, "#FFE7A0"), (0.6, "#FFB347"), (1, "#E8640F")], static([0, -15]), static([0, 0]))], "flame outer")
    inner = group([sh(flame(1.9, 8.5)), fill("#FFFDF2")], "flame core")
    fl = group([inner, outer], "flame")
    ftr = fl["it"][-1]; ftr["p"] = static([fx, fy])
    ftr["s"] = anim([(f, [rng.uniform(97, 103), rng.uniform(96, 106)]) for f in range(t_in, t_out + 15, 9)], 2, SMOOTH)
    ftr["r"] = anim([(f, [rng.uniform(-3, 3)]) for f in range(t_in, t_out + 15, 12)], 1, SMOOTH)
    halo = group([ell(38, 38, (fx, fy - 7)), radial("#FFB347", 19, 0.55)], "halo")
    halo["it"][-1]["o"] = pulse(t_in, t_out, 30, 75, 100)
    rim = group([sh(line_path(-15, -3, 15, -3)), stroke("#FFE3A0", 1.0)], "rim")
    body = group([sh(bowl), sh(spout, "spout"),
                  grad([(0, "#E6B450"), (0.5, "#A8641C"), (1, "#5A2A08")], static([0, -3]), static([0, 7.5])),
                  stroke("#FFE3A0", 0.6, 60)], "bowl")
    motif = group([ell(1.4, 1.4, (k * 5, 1.4)) for k in (-2, -1, 0, 1, 2)] + [fill("#FFE9B0", 90)], "motif")
    add(layer(0, name, [motif, rim, body, fl, halo], ornament_ks(pos, t_in, t_out, mirror=mirror, sc=ORN), ip=t_in, op=min(LOOP, t_out + 15)))

# ---- fine twinkle star (long thin rays)
def twinkle(pos, t_in, t_out, size, phase):
    r, k = size, size * 0.12
    star = {"c": True, "v": [[0, -r], [k, -k], [r, 0], [k, k], [0, r], [-k, k], [-r, 0], [-k, -k]],
            "i": [[0, 0]] * 8, "o": [[0, 0]] * 8}
    g_ = group([sh(star), fill(IVORY)], "star")
    g_["it"][-1]["s"] = pulse(t_in, t_out, 34, 35, 100, 2, phase)
    add(layer(0, "twinkle", [g_, group([ell(r * 1.6, r * 1.6), radial(GOLD, r * 0.8, 0.6)], "glow")],
              ornament_ks(pos, t_in, t_out, drift=(0, 0)), ip=t_in, op=min(LOOP, t_out + 13)))


# ---- Christmas: hanging bauble (burgundy glass, gold cap and band), gentle swing
def bauble(attach, drop, t_in, t_out, name, color="burgundy", r=7.5):
    ax, ay = attach
    cols = {"burgundy": [(0, "#D2405A"), (0.45, "#9C1430"), (1, "#3E0511")],
            "emerald": [(0, "#3FAE7E"), (0.45, "#11603F"), (1, "#03281A")],
            "gold": [(0, "#FFF3C6"), (0.45, "#D9AE4E"), (1, "#7A5214")],
            "coral": [(0, "#FFB3A0"), (0.45, "#E8735A"), (1, "#7E2618")],
            "champagne": [(0, "#FFF8E6"), (0.45, "#E2C88C"), (1, "#8A6A2C")]}[color]
    thread = group([sh(line_path(0, 0, 0, drop)), stroke("#E9D29A", 0.7, 85)], "thread")
    cap = group([{"ty": "rc", "p": static([0, drop + 1.4]), "s": static([4.4, 3]), "r": static(0.6), "nm": "cap"},
                 grad([(0, "#FFF0BE"), (1, "#A07A2C")], static([-2, 0]), static([2, 0]))], "cap")
    cy = drop + 3 + r
    ball = group([ell(r * 2, r * 2, (0, cy)), grad(cols, static([-r * 0.4, cy - r * 0.6]), static([r * 0.5, cy + r]))], "ball")
    band = group([sh({"c": False, "v": [[-r * 0.92, cy + 1], [r * 0.92, cy + 1]], "i": [[0, 0], [-r * 0.5, -1.6]], "o": [[r * 0.5, -1.6], [0, 0]]}),
                  stroke("#F1D58E", 0.9)], "band")
    hi = group([ell(r * 0.55, r * 0.9, (-r * 0.42, cy - r * 0.35)), fill("#FFFFFF", 45)], "highlight")
    halo = group([ell(r * 4, r * 4, (0, cy)), radial("#F3D58A", r * 2, 0.35)], "halo")
    shapes = [hi, band, ball, cap, thread, halo]
    swing = pulse(t_in, t_out, 70, -5, 5)
    add(layer(0, name, shapes,
              ks(anim([(t_in, [ax + side_off(ax), ay - 6, 0]), (t_in + 22, [ax, ay, 0]), (t_out, [ax, ay, 0]), (t_out + 10, [ax + side_off(ax), ay - 6, 0])],
                      3, [OUT_EASE, SMOOTH, IN_EASE], spatial=True),
                 static([100 * ORN, 100 * ORN, 100]), swing,
                 anim([(t_in, [0]), (t_in + 10, [100]), (t_out, [100]), (t_out + 12, [0])], 1, [OUT_EASE, SMOOTH, IN_EASE])),
              ip=t_in, op=min(LOOP, t_out + 15)))

# ---- Christmas: gold five-point star, slow turn and breathing glow
def gold_star(pos, t_in, t_out, name, R=8.5):
    pts = []
    for j in range(10):
        a = -math.pi / 2 + j * math.pi / 5; rr = R if j % 2 == 0 else R * 0.42
        pts.append([round(math.cos(a) * rr, 3), round(math.sin(a) * rr, 3)])
    star = {"c": True, "v": pts, "i": [[0, 0]] * 10, "o": [[0, 0]] * 10}
    body = group([sh(star), grad([(0, "#FFF6D2"), (0.5, "#E2BC5E"), (1, "#9A6B1C")], static([0, -R]), static([0, R])),
                  stroke("#FFF3CF", 0.6, 80)], "star")
    halo = group([ell(R * 4, R * 4), radial("#F3D58A", R * 2, 0.5)], "halo")
    halo["it"][-1]["o"] = pulse(t_in, t_out, 40, 55, 100)
    sp = group([sh(line_path(0, -R * 1.9, 0, R * 1.9)), sh(line_path(-R * 1.9, 0, R * 1.9, 0)), stroke(IVORY, 0.5, 70)], "rays")
    sp["it"][-1]["s"] = pulse(t_in, t_out, 40, 60, 105, 2, 10)
    sp["it"][-1]["r"] = static(45)
    k_ = ornament_ks(pos, t_in, t_out, drift=(0, 5), sc=ORN)
    k_["r"] = anim([(t_in, [-25]), (t_in + 26, [0]), (t_out, [8]), (t_out + 14, [20])], 1, [OUT_EASE, SMOOTH, IN_EASE])
    add(layer(0, name, [sp, body, halo], k_, ip=t_in, op=min(LOOP, t_out + 15)))


# ---- Diwali: geometric akash-kandil lantern, glowing, hanging and swaying
def kandil(attach, drop, t_in, t_out, name, w=15, h=20, hue=("#FFD27A", "#FF7A3C", "#C2186B")):
    ax, ay = attach
    top = drop
    body_pts = [[0, top], [w / 2, top + h * 0.42], [0, top + h], [-w / 2, top + h * 0.42]]
    thread = group([sh(line_path(0, 0, 0, top)), stroke("#E9C98A", 0.7, 85)], "thread")
    body = group([sh({"c": True, "v": body_pts, "i": [[0, 0]] * 4, "o": [[0, 0]] * 4}),
                  grad([(0, hue[0]), (0.55, hue[1]), (1, hue[2])], static([0, top]), static([0, top + h])),
                  stroke("#FFE6A6", 0.8)], "body")
    ribs = group([sh(line_path(-w / 2, top + h * 0.42, w / 2, top + h * 0.42)), sh(line_path(0, top, 0, top + h)),
                  stroke("#FFF1C8", 0.5, 70)], "ribs")
    tassels = group([sh(line_path(t * 1.6, top + h, t * 2.2, top + h + 7)) for t in (-2, -1, 0, 1, 2)] + [stroke("#FFD27A", 0.6)], "tassels")
    glow = group([ell(w * 3.2, w * 3.2, (0, top + h * 0.45)), radial("#FFB65C", w * 1.6, 0.55)], "glow")
    glow["it"][-1]["o"] = pulse(t_in, t_out, 36, 60, 100)
    add(layer(0, name, [tassels, ribs, body, thread, glow],
              ks(anim([(t_in, [ax + side_off(ax), ay - 6, 0]), (t_in + 16, [ax - side_off(ax, 4), ay + 1, 0]), (t_in + 24, [ax, ay, 0]), (t_out, [ax, ay, 0]), (t_out + 10, [ax + side_off(ax), ay - 6, 0])],
                      3, [OUT_EASE, SMOOTH, SMOOTH, IN_EASE], spatial=True),
                 static([100 * ORN, 100 * ORN, 100]), pulse(t_in, t_out, 56, -7, 7),
                 anim([(t_in, [0]), (t_in + 8, [100]), (t_out, [100]), (t_out + 12, [0])], 1, [OUT_EASE, SMOOTH, IN_EASE])),
              ip=t_in, op=min(LOOP, t_out + 15)))

# ---- Christmas: geometric mid-century tree that grows up, star pops on top
def geo_tree(base, h, t_in, t_out, name, w=None):
    bx, by = base; w = w or h * 0.62
    tiers = []
    for t in range(3):
        ty = -h + t * h * 0.28; tw = w * (0.55 + t * 0.22)
        tiers.append(sh({"c": True, "v": [[0, ty], [tw / 2, ty + h * 0.42], [-tw / 2, ty + h * 0.42]], "i": [[0, 0]] * 3, "o": [[0, 0]] * 3}, f"tier{t}"))
    body = group(tiers + [grad([(0, "#3E9A86"), (1, "#0F4A45")], static([0, -h]), static([0, 0])), stroke("#F1DEAE", 0.7, 90)], "tiers")
    trunk = group([sh(line_path(0, -h, 0, 0)), stroke("#F1DEAE", 0.6, 70)], "spine")
    dots = group([ell(1.6, 1.6, (dx_, -h * f)) for dx_, f in [(-3, 0.35), (3.5, 0.55), (-4.5, 0.15), (2, 0.78)]] + [fill("#F2836B")], "lights")
    dots["it"][-1]["o"] = pulse(t_in, t_out, 24, 40, 100)
    star_r = 4.2
    pts = [[round(math.cos(-math.pi / 2 + j * math.pi / 5) * (star_r if j % 2 == 0 else star_r * 0.42), 3),
            round(-h - 3 + math.sin(-math.pi / 2 + j * math.pi / 5) * (star_r if j % 2 == 0 else star_r * 0.42), 3)] for j in range(10)]
    star = group([sh({"c": True, "v": pts, "i": [[0, 0]] * 10, "o": [[0, 0]] * 10}), fill("#FFE9B0")], "star")
    st = star["it"][-1]; st["a"] = static([0, -h - 3]); st["p"] = static([0, -h - 3])
    st["s"] = anim([(t_in + 10, [0, 0]), (t_in + 20, [140, 140]), (t_in + 26, [100, 100]), (t_out, [100, 100]), (t_out + 10, [0, 0])], 2, [OUT_EASE, SMOOTH, SMOOTH, IN_EASE])
    halo = group([ell(18, 18, (0, -h - 3)), radial("#FFE3A0", 9, 0.6)], "halo")
    halo["it"][-1]["o"] = pulse(t_in + 20, t_out, 30, 50, 100)
    add(layer(0, name, [star, halo, dots, trunk, body],
              ks(anim([(t_in, [bx + side_off(bx), by, 0]), (t_in + 16, [bx, by, 0]), (t_out, [bx, by, 0]), (t_out + 10, [bx + side_off(bx), by, 0])], 3, [OUT_EASE, SMOOTH, IN_EASE], spatial=True),
                 anim([(t_in, [100 * ORN, 0, 100]), (t_in + 14, [100 * ORN, 108 * ORN, 100]), (t_in + 20, [100 * ORN, 100 * ORN, 100]),
                       (t_out, [100 * ORN, 100 * ORN, 100]), (t_out + 12, [100 * ORN, 0, 100])], 3, [OUT_EASE, SMOOTH, SMOOTH, IN_EASE]),
                 None, anim([(t_in, [0]), (t_in + 6, [100]), (t_out, [100]), (t_out + 12, [0])], 1, [OUT_EASE, SMOOTH, IN_EASE])),
              ip=t_in, op=min(LOOP, t_out + 15)))

# ---- Christmas: atomic starburst, spins in and keeps a slow rotation + pulse
def atomic(pos, R, t_in, t_out, name):
    items = []
    for j in range(8):
        a = j * math.pi / 4; rr = R if j % 2 == 0 else R * 0.55
        items.append(sh(line_path(math.cos(a) * R * 0.2, math.sin(a) * R * 0.2, math.cos(a) * rr, math.sin(a) * rr)))
    rays = group(items + [stroke("#F1DEAE", 0.9)], "rays")
    rays["it"][-1]["s"] = pulse(t_in + 18, t_out, 34, 88, 108, 2)
    dots = group([ell(1.8, 1.8, (math.cos(j * math.pi / 2 + math.pi / 4) * R * 0.72, math.sin(j * math.pi / 2 + math.pi / 4) * R * 0.72)) for j in range(4)] + [fill("#F2836B")], "beads")
    core = group([ell(3, 3), fill("#FFF6DE")], "core")
    halo = group([ell(R * 2.6, R * 2.6), radial("#F1DEAE", R * 1.3, 0.45)], "halo")
    k_ = ks(anim([(t_in, [pos[0] + side_off(pos[0]), pos[1], 0]), (t_in + 18, [pos[0], pos[1], 0]), (t_out, [pos[0], pos[1], 0]), (t_out + 10, [pos[0] + side_off(pos[0]), pos[1], 0])],
                 3, [OUT_EASE, SMOOTH, IN_EASE], spatial=True),
            anim([(t_in, [0, 0, 100]), (t_in + 14, [118 * ORN, 118 * ORN, 100]), (t_in + 22, [100 * ORN, 100 * ORN, 100]), (t_out, [100 * ORN, 100 * ORN, 100]), (t_out + 12, [0, 0, 100])],
                 3, [OUT_EASE, SMOOTH, SMOOTH, IN_EASE]),
            anim([(t_in, [-120]), (t_in + 22, [0]), (t_out + 12, [40])], 1, [OUT_EASE, LIN]),
            anim([(t_in, [0]), (t_in + 8, [100]), (t_out, [100]), (t_out + 12, [0])], 1, [OUT_EASE, SMOOTH, IN_EASE]))
    add(layer(0, name, [core, dots, rays, halo], k_, ip=t_in, op=min(LOOP, t_out + 15)))

# ---- reveal: sparkle trail left behind the light bar
def sparkle_trail(x_from, x_to, yc, t0, dur, n=9):
    for i in range(n):
        f = t0 + dur * i / n; x = x_from + (x_to - x_from) * i / n
        y = yc + rng.uniform(-9, 9); r = rng.uniform(2.2, 3.6)
        st = {"c": True, "v": [[0, -r], [r * 0.18, -r * 0.18], [r, 0], [r * 0.18, r * 0.18], [0, r], [-r * 0.18, r * 0.18], [-r, 0], [-r * 0.18, -r * 0.18]],
              "i": [[0, 0]] * 8, "o": [[0, 0]] * 8}
        add(layer(0, "trail", [group([sh(st), fill("#FFF6E0")], "s")],
                  ks(anim([(f, [x, y, 0]), (f + 16, [x + rng.uniform(-4, 4), y - rng.uniform(3, 7), 0])], 3, OUT_EASE, spatial=True),
                     anim([(f, [0, 0, 100]), (f + 5, [120, 120, 100]), (f + 16, [0, 0, 100])], 3, SMOOTH),
                     anim([(f, [0]), (f + 16, [90])], 1, LIN), anim([(f, [100]), (f + 16, [0])], 1, SMOOTH)),
                  ip=int(f), op=min(LOOP, int(f + 17))))

# ---- particles: Diwali gold dust rises, Christmas snow falls (seamless over the loop)
def particles(kind, count):
    for n in range(count):
        P = rng.choice([60, 90]) if kind == "dust" else rng.choice([90, 180])
        phase = rng.uniform(0, P)
        x0 = rng.uniform(X0 + 2, X1 - 2)
        if kind == "dust":
            y0, dy = rng.uniform(Y0 + 10, Y1 - 1), -rng.uniform(10, 16)
        else:
            y0, dy = rng.uniform(Y0, Y0 + 12), rng.uniform(34, 46)
        r = rng.uniform(0.9, 1.5) if kind == "dust" else rng.uniform(1.0, 2.0)
        sway = rng.uniform(-5, 5)
        col = rng.choice([GOLD, IVORY]) if kind == "dust" else rng.choice(["#FFFFFF", "#F4EEDD"])
        start = phase - P
        while start < LOOP:
            pk = [(start, [x0, y0, 0]), (start + P / 2, [x0 + sway, y0 + dy / 2, 0]), (start + P, [x0, y0 + dy, 0])]
            pk = [(t, [v[0], min(v[1], Y1 - 1), 0]) for t, v in pk]
            add(layer(0, kind, [group([ell(r, r), fill(col)], "d")],
                      ks(anim(pk, 3, SMOOTH, spatial=True),
                         o=anim([(start, [0]), (start + P * 0.2, [75]), (start + P * 0.75, [75]), (start + P, [0])], 1, SMOOTH)),
                      ip=max(0, int(start)), op=min(LOOP, int(start + P) + 1)))
            start += P

def snowflake(pos, size, t_in, t_out, phase):
    items = []
    for j in range(6):
        a = j * math.pi / 3; ca, sa = math.cos(a), math.sin(a)
        items.append(sh(line_path(0, 0, ca * size, sa * size)))
        for f, b in [(0.55, 0.45)]:
            bx, by = ca * size * f, sa * size * f
            for s_ in (1, -1):
                aa = a + s_ * 0.8
                items.append(sh(line_path(bx, by, bx + math.cos(aa) * size * b * 0.6, by + math.sin(aa) * size * b * 0.6)))
    g_ = group(items + [stroke("#FFFFFF", 0.6, 85)], "flake")
    g_["it"][-1]["r"] = anim([(t_in, [0]), (t_out + 12, [90])], 1, LIN)
    x, y = pos
    add(layer(0, "snowflake", [g_],
              ks(anim([(t_in, [x, y - 6, 0]), (t_out + 12, [x + 3, y + 6, 0])], 3, LIN, spatial=True),
                 o=anim([(t_in, [0]), (t_in + 16, [80]), (t_out, [80]), (t_out + 12, [0])], 1, SMOOTH)),
              ip=t_in, op=min(LOOP, t_out + 13)))

# ---------------------------------------------------------------- assemble
def fit(face, text, size, track, maxw, ovr=None):
    while face.width(text, size, track) > maxw and size > 6: size -= 0.5
    return size

def bounds(glyphs):
    return min(g["x"] - g["adv"] / 2 for g in glyphs), max(g["x"] + g["adv"] / 2 for g in glyphs)

def build(theme_id, vid, phrases, style):
    global rng, TH
    TH = THEMES[theme_id]
    rng = random.Random(1102); layers.clear()
    L, K = TH["lead"], TH["key"]
    block = L["size"] * L["cap"] + TH["gap"] + K["size"] * K["cap"]
    B1 = round(Y0 + (Y1 - Y0 - block) / 2 + L["size"] * L["cap"], 1)
    B2 = round(B1 + TH["gap"] + K["size"] * K["cap"], 1)
    TW = [((X0 + 12, Y0 + 8), 4.5), ((X1 - 12, Y0 + 6), 4), ((X0 + 6, Y1 - 8), 3.2), ((X1 - 6, Y1 - 9), 3.2)]
    letter_layers = []
    for ph, (lead, key, orn) in zip(TIMING[len(phrases)], phrases):
        s1 = fit(L["face"], lead, L["size"], L["track"], MAXW)
        s2 = fit(K["face"], key, K["size"], K["track"], MAXW_KEY)
        g1 = layout(L["face"], lead, s1, L["track"], B1, override=L["ovr"])
        g2 = layout(K["face"], key, s2, K["track"], B2, override=K["ovr"])
        l1, r1 = bounds(g1); l2, r2 = bounds(g2)
        t_in, t_out = ph["in"], ph["out"]
        orn_in = t_in + (14 if style != "cinematic" else 20)
        if orn == "phuljhari":
            hx = max(X0 + 14, l2 - 18); hy = B2 - 14
            bx = hx - 18 / ORN; by = hy + (Y1 - 1 - hy) / ORN
            phuljhari((hx, hy), (bx, by), orn_in, t_out, "phuljhari left")
            phuljhari((W - hx, hy), (W - bx, by), orn_in + 4, t_out, "phuljhari right")
        elif orn == "diya":
            dx = max(X0 + 16, l2 - 28)
            diya((dx, B2 - 5), orn_in, t_out, "diya left")
            diya((W - dx, B2 - 5), orn_in + 4, t_out, "diya right", mirror=True)
        elif orn == "bauble":
            bx_ = max(X0 + 12, min(l1, l2) - 18)
            drop = (B2 - 20 - Y0) / ORN
            bauble((bx_, Y0), drop, orn_in, t_out, "bauble left", "coral")
            bauble((W - bx_, Y0), drop * 0.78, orn_in + 5, t_out, "bauble right", "champagne")
            if l1 - 22 < l2 - 10 and abs((l1 - 22) - bx_) > 22:
                bauble((l1 - 22, Y0), drop * 0.35, orn_in + 8, t_out, "bauble small left", "champagne", 5)
                bauble((r1 + 22, Y0), drop * 0.45, orn_in + 11, t_out, "bauble small right", "coral", 5)
        elif orn == "star":
            sx_ = max(X0 + 14, l2 - 22)
            gold_star((sx_, B2 - 11), orn_in, t_out, "star left")
            gold_star((W - sx_, B2 - 11), orn_in + 4, t_out, "star right")
        elif orn == "kandil":
            kx = max(X0 + 9, min(l1, l2) - 16)
            drop = (B2 - 30 - Y0) / ORN
            kandil((kx, Y0), drop, orn_in, t_out, "kandil left")
            kandil((W - kx, Y0), drop * 0.7, orn_in + 6, t_out, "kandil right", hue=("#FFE6A6", "#FFB347", "#E0532A"))
            if l1 - 20 < l2 - 8 and abs((l1 - 20) - kx) > 22:   # small lanterns only in clear space
                kandil((l1 - 20, Y0), drop * 0.25, orn_in + 9, t_out, "kandil small left", 10, 13, ("#F6D9FF", "#B07CFF", "#5A2A9A"))
                kandil((r1 + 20, Y0), drop * 0.3, orn_in + 12, t_out, "kandil small right", 10, 13, ("#F6D9FF", "#B07CFF", "#5A2A9A"))
        elif orn == "tree":
            tx = max(X0 + 14, l2 - 22)
            geo_tree((tx, Y1 - 1), 34, orn_in, t_out, "tree left")
            geo_tree((W - tx, Y1 - 1), 28, orn_in + 6, t_out, "tree right")
        elif orn == "burst":
            ax_ = max(X0 + 14, l2 - 22)
            atomic((ax_, B2 - 11), 12, orn_in, t_out, "atomic left")
            atomic((W - ax_, B2 - 13), 9, orn_in + 5, t_out, "atomic right")
        for i, (p, sz) in enumerate(TW):
            if l1 - 8 < p[0] < r1 + 8 and p[1] < B1 + 4: continue
            if not (p[0] < l2 - 34 or p[0] > r2 + 34) and p[1] > B1: continue
            if TH["particles"] == "snow" and i < 2:
                snowflake(p, 4.2, t_in + 10 + i * 6, t_out, i)
            else:
                twinkle(p, t_in + 18 + i * 4, t_out, sz, i * 6)
        if style == "reveal":
            light_bar(l1 - 10, r1 + 10, B1 - s1 * L["cap"] / 2, s1 * 1.3, t_in, 26, "light 1")
            light_bar(l2 - 10, r2 + 10, B2 - s2 * K["cap"] / 2, s2 * 1.2, t_in + 10, 26, "light 2")
            sparkle_trail(l2, r2, B2 - s2 * K["cap"] / 2, t_in + 10, 26)
        for line_no, (glyphs, fills, size, cap_r) in enumerate([(g1, TH["lead_fill"], s1, L["cap"]), (g2, TH["foil"], s2, K["cap"])]):
            xs = [g["x"] for g in glyphs]; x_min, span = min(xs), max(xs) - min(xs); cx = (min(xs) + max(xs)) / 2
            for idx, g in enumerate(glyphs):
                k = (g["x"] - x_min) / max(span, 1)
                letter_layers.append(letter(g, ph, fills, line_no, k, idx, cx, size, cap_r, style))
    layers.extend(letter_layers)
    particles(TH["particles"], 16 if TH["particles"] == "dust" else 22)
    for n, l in enumerate(layers): l["ind"] = n + 1
    doc = {"v": "5.7.4", "fr": FPS, "ip": 0, "op": LOOP, "w": W, "h": H, "nm": f"hellotunes-{theme_id}-{vid}-{style}",
           "ddd": 0, "assets": [], "layers": list(layers), "markers": []}
    os.makedirs(os.path.join(ROOT, "lottie", theme_id), exist_ok=True)
    out = os.path.join(ROOT, "lottie", theme_id, f"{vid}-{style}.json")
    with open(out, "w") as f: json.dump(doc, f, separators=(",", ":"))
    return out

if __name__ == "__main__":
    import shutil
    manifest = {"styles": [{"id": s, "label": l} for s, l in STYLES], "festivals": []}
    total = 0
    for tid, th in THEMES.items():
        fest = {"id": tid, "label": th["label"], "versions": []}
        for vid, label, phrases in th["versions"]:
            for sid, _ in STYLES:
                p = build(tid, vid, phrases, sid); total += os.path.getsize(p)
            fest["versions"].append({"id": vid, "label": label})
        manifest["festivals"].append(fest)
        print(f"{tid}: {len(th['versions'])} versions x {len(STYLES)} styles")
    with open(os.path.join(ROOT, "lottie", "manifest.json"), "w") as f: json.dump(manifest, f, indent=1, ensure_ascii=False)
    shutil.copy(os.path.join(ROOT, "lottie", "diwali", "v1-sweep.json"), os.path.join(ROOT, "lottie", "hellotunes-text-375x70.json"))
    print(f"total {total / 1e6:.1f} MB; manifest + default written")
