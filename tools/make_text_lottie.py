#!/usr/bin/env python3
"""Hellotunes header text Lottie generator (375x70, vector, 6 s loop @30fps).

Builds every combination of
  festival  (Diwali, Christmas, Twinkle Grid, New Year)  x  text version  x  animation style (rise, cascade, reveal, cinematic)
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
    if len(keys) == 1:
        return {"a": 0, "k": keys[0][1] if len(keys[0][1]) > 1 else keys[0][1][0]}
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
grotesk = Face("SpaceGrotesk-Bold.ttf")
dmserif = Face("DMSerifDisplay-Regular.ttf")
dmserif_i = Face("DMSerifDisplay-Italic.ttf")
OVR = {"H": plain}

THEMES = {
    "diwali": {   # "Midnight Mandala": indigo night, gold foil, saffron glow, kandil lanterns
        "label": "Diwali · Diwali Beats",
        "lead": {"face": plain, "size": 19, "track": 4.2, "cap": 0.7, "ovr": None},
        "key": {"face": deco, "size": 34, "track": 0.6, "cap": 0.72, "ovr": OVR},
        "gap": 6,
        "foil": [(0, "#FFF6C2"), (0.45, "#FFD23F"), (1, "#F59E0B")],          # "Diwali Beats": sunny gold on magenta sunset
        "lead_fill": [(0, "#FFFFFF"), (1, "#FFD6E8")],
        "edge": "#4A0E3A", "shadow": "#2A0530", "shadow_op": (45, 20),
        "palette": {"GOLD": "#FFD23F", "IVORY": "#FFF6E0", "EMBER": "#FF8FB1"},
        "particles": "notes", "note_cols": ["#FFD23F", "#FFF6E0", "#FF8FB1"],
        "story": {"lead": (plain, 15, 3.6, 0.7), "key": (deco, 30, 0.5, 0.72), "sub": (plain, 8, 2.6, 0.7), "g1": 4, "g2": 6,
                  "sub_a": "FESTIVAL OF LIGHTS", "sub_b": "YOUR FESTIVE SOUNDTRACK", "sub_col": "#FFE6A8", "rule": "#FFD23F",
                  "comet": ("#FFFFFF", "#FFD23F", "#FF5FA2"), "spray": "marigold"},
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
        "label": "Christmas · Holiday Mixtape",
        "lead": {"face": italic, "size": 24, "track": 0.6, "cap": 0.66, "ovr": None},
        "key": {"face": playfair, "size": 37, "track": 0.4, "cap": 0.72, "ovr": None},
        "gap": 7,
        "foil": [(0, "#F04E5E"), (0.5, "#C8203A"), (1, "#8E1026")],          # "Holiday Mixtape": cherry red on mint
        "lead_fill": [(0, "#2F8A5E"), (1, "#17583A")],
        "edge": "#FFFFFF", "shadow": "#1F5A46", "shadow_op": (18, 9),
        "palette": {"GOLD": "#F2B33D", "IVORY": "#FFFFFF", "EMBER": "#D7263D"},
        "particles": "notes", "note_cols": ["#D7263D", "#1F6B47", "#F2B33D"],
        "story": {"lead": (italic, 18, 0.4, 0.66), "key": (playfair, 31, 0.4, 0.72), "sub": (plain, 8, 2.6, 0.7), "g1": 4, "g2": 6,
                  "sub_a": "THE SEASON OF JOY", "sub_b": "YOUR FESTIVE SOUNDTRACK", "sub_col": "#1F6B47", "rule": "#D7263D",
                  "comet": ("#FFFFFF", "#F2B33D", "#D7263D"), "spray": "holly"},
        "versions": [
            ("v1", "Merry Christmas → with Hellotunes", [("Merry", "Christmas", "tree"), ("with", "Hellotunes", "burst")]),
            ("v2", "Season’s Greetings → from Hellotunes", [("Season’s", "Greetings", "burst"), ("from", "Hellotunes", "bauble")]),
            ("v3", "Make it merry with Hellotunes", [("Make it merry with", "Hellotunes", "tree")]),
            ("v4", "Jingle all the way with Hellotunes", [("Jingle all the way with", "Hellotunes", "bauble")]),
            ("v5", "Tune in to the Holidays → only on Hellotunes", [("Tune in to", "the Holidays", "burst"), ("only on", "Hellotunes", "tree")]),
        ],
    },    "christmas-grid": {   # "Twinkle Grid": Blinking-Squares idea, static pixel Christmas BG; elegant serif type
        "label": "Christmas · Twinkle Grid",
        "lead": {"face": dmserif_i, "size": 20, "track": 0.6, "cap": 0.7, "ovr": None},
        "key": {"face": dmserif, "size": 36, "track": 0.4, "cap": 0.7, "ovr": None},
        "gap": 6,
        "foil": [(0, "#FFFFFF"), (0.5, "#FFF3D6"), (1, "#F2C14E")],
        "lead_fill": [(0, "#FF8FA3"), (1, "#FF4D6D")],
        "edge": "#03100B", "shadow": "#020806", "shadow_op": (55, 22),
        "palette": {"GOLD": "#FFD54A", "IVORY": "#FFF4DC", "EMBER": "#FF4D6D"},
        "particles": "pixels", "pixel": True,
        "matrix": {"lead": (grotesk, 17, 2.6, 0.71), "key": (grotesk, 36, 1.2, 0.71), "key_cell": 2.2, "lead_cell": 1.6,       # bigger pixels, even strokes
                   "lead_cols": ["#FF8FA3", "#FF6B85", "#FF4D6D"],
                   "key_cols": ["#FFFFFF", "#FFF6DE", "#FFE9A8", "#FFD86B", "#F2C14E"]},
        "lead_upper": True,
        "story": {"lead": (dmserif_i, 18, 0.5, 0.7), "key": (dmserif, 33, 0.3, 0.7), "sub": (grotesk, 7.5, 2.6, 0.71), "g1": 4, "g2": 6,
                  "sub_a": "MAKE THE SEASON SPARKLE", "sub_b": "YOUR FESTIVE SOUNDTRACK", "sub_col": "#9BE7C4", "rule": "#2ED47A",
                  "comet": ("#FFFFFF", "#FFD54A", "#FF4D6D"), "spray": "pixel"},
        "versions": [
            ("v1", "Merry Christmas → with Hellotunes", [("Merry", "Christmas", "tree"), ("with", "Hellotunes", "burst")]),
            ("v2", "Season’s Greetings → from Hellotunes", [("Season’s", "Greetings", "burst"), ("from", "Hellotunes", "bauble")]),
            ("v3", "Make it merry with Hellotunes", [("Make it merry with", "Hellotunes", "tree")]),
            ("v4", "Jingle all the way with Hellotunes", [("Jingle all the way with", "Hellotunes", "bauble")]),
            ("v5", "Tune in to the Holidays → only on Hellotunes", [("Tune in to", "the Holidays", "burst"), ("only on", "Hellotunes", "tree")]),
        ],
    },

    "holiday-grid": {   # "Midnight Gala": Christmas + New Year on the Blinking-Squares grid; navy, champagne, ivory
        "label": "Holidays · Twinkle Grid",
        "lead": {"face": grotesk, "size": 14, "track": 3.0, "cap": 0.71, "ovr": None},
        "key": {"face": grotesk, "size": 34, "track": 1.0, "cap": 0.71, "ovr": None},
        "gap": 6,
        "foil": [(0, "#FFFFFF"), (0.5, "#F6E3B4"), (1, "#D4AF5F")],
        "lead_fill": [(0, "#F6E3B4"), (1, "#D4AF5F")],
        "edge": "#04060F", "shadow": "#02030A", "shadow_op": (55, 22),
        "palette": {"GOLD": "#E9C77B", "IVORY": "#FFF8EA", "EMBER": "#C2334D"},
        "particles": "pixels", "pixel": True, "lead_upper": True, "solid_px": True, "px_cell": 1.8, "px_sub": 2,
        "pixel_cols": ["#FFFFFF", "#FFF8EA", "#F6E3B4", "#E9C77B", "#DCE3F2"],
        "tree_cols": {"S": "#E9C77B", "L": "#FFF3CF", "T": "#8A6A3A", "G": ["#1F7A55", "#2E9C6E", "#17694A"]},
        "matrix": {"lead": (grotesk, 10, 5.2, 0.71), "key": (grotesk, 36, 1.2, 0.71), "key_cell": 1.8, "lead_cell": 1.5,
                   "lead_vector": True, "lead_fill": [(0, "#FFF8EA"), (1, "#D4AF5F")], "key_maxw": MAXW - 2 * 40, "descender": 7,
                   "lead_cols": ["#F6E3B4", "#E9C77B", "#D4AF5F"],
                   "key_cols": ["#FFFFFF", "#FFF8EA", "#F6E3B4", "#EDD49A", "#E0BC70", "#D4AF5F"],
                   "spark_cols": ("#E9C77B", "#FFFFFF", "#F6E3B4")},
        "story": {"lead": (grotesk, 10, 5.2, 0.71), "key": (grotesk, 36, 1.2, 0.71), "sub": (grotesk, 7.2, 2.8, 0.71), "g1": 7, "g2": 6,
                  "sub_a": "", "sub_b": "", "sub_col": "#C9B48A", "rule": "#E9C77B",
                  "comet": ("#FFFFFF", "#E9C77B", "#C2334D"), "spray": "pixel", "spray_pair": ("pixel_flute", "pixel")},
        "versions": [
            ("v1", "HELLOTUNES · Happy Holidays", [("Hellotunes", "Happy Holidays", "star")]),
            ("v2", "HELLOTUNES · Happy Holidays → Happy New Year", [("Hellotunes", "Happy Holidays", "star"), ("Hellotunes", "Happy New Year", "star")]),
            ("v3", "HELLOTUNES · Merry & Bright", [("Hellotunes", "Merry & Bright", "star")]),
        ],
    },
    "newyear": {   # "Hello 2027": blush -> coral party sky; berry serif headline with gold-foil year, balloons, rising character
        "label": "New Year · Hello 2027",
        "lead": {"face": grotesk, "size": 13, "track": 3.0, "cap": 0.71, "ovr": None},
        "key": {"face": dmserif, "size": 36, "track": 0.4, "cap": 0.7, "ovr": None},
        "gap": 7,
        "foil": [(0, "#F0507A"), (0.5, "#C2185B"), (1, "#7A0E3E")],
        "digit_foil": [(0, "#F9C94E"), (0.5, "#DB8F17"), (1, "#94520A")],
        "lead_fill": [(0, "#B0306A"), (1, "#7A1F45")],
        "edge": "#FFFFFF", "shadow": "#8A1F3F", "shadow_op": (24, 10),
        "palette": {"GOLD": "#F5B83D", "IVORY": "#FFFFFF", "EMBER": "#FF6B81"},
        "particles": "confetti", "lead_upper": True,
        "story": {"lead": (dmserif_i, 17, 0.4, 0.7), "key": (dmserif, 33, 0.3, 0.7), "sub": (grotesk, 7.2, 1.7, 0.71), "g1": 4, "g2": 6,
                  "sub_a": "A FRESH YEAR. A MILLION POSSIBILITIES.", "sub_b": "YOUR NEW YEAR SOUNDTRACK", "sub_col": "#8A1F4A", "rule": "#E8A33A",
                  "comet": ("#FFFFFF", "#F5B83D", "#FF6B81"), "spray": None, "character": True, "lead_case": "keep"},
        "versions": [
            ("v1", "Hello, 2027! → ring it in with Hellotunes", [("Say", "Hello, 2027!", "character"), ("ring it in with", "Hellotunes", "balloons")]),
            ("v2", "Happy New Year → from Hellotunes", [("Happy", "New Year", "balloons"), ("from", "Hellotunes", "character")]),
            ("v3", "A fresh year. A million possibilities. Hello, 2027!", [("A fresh year. A million possibilities.", "Hello, 2027!", "character")]),
            ("v4", "Countdown to 2027 → only on Hellotunes", [("Countdown to", "2027", "balloons"), ("only on", "Hellotunes", "character")]),
            ("v5", "New year, new Hellotunes", [("New year, new", "Hellotunes", "character")]),
        ],
    },
}
STYLES = [
    ("story", "Story · comet wipe"),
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
        group(path_items(g["paths"]) + [stroke(TH["edge"], 1.1, 90)], "edge"),
        group(path_items(g["paths"]) + [fill(TH["shadow"], TH["shadow_op"][0])], "shadow near", p=(0, 1.0 if size < 30 else 1.2)),
        group(path_items(g["paths"]) + [fill(TH["shadow"], TH["shadow_op"][1])], "shadow soft", p=(0, 2.4)),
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
def note_particles(count):
    cols = TH.get("note_cols", [GOLD, IVORY])
    for n in range(count):
        P = rng.choice([90, 180]); phase = rng.uniform(0, P)
        x0 = rng.uniform(X0 + 4, 92) if n % 2 else rng.uniform(W - 92, X1 - 4)      # side zones only, keep the title clean
        y0 = rng.uniform(Y1 - 6, Y1 + 4)
        rise, sway, sc = rng.uniform(30, 50), rng.uniform(-6, 6), rng.uniform(0.55, 0.85)
        c = rng.choice(cols); double = rng.random() < 0.3
        head = [ell(3.4, 2.5, (0, 0))]
        stem = {"ty": "rc", "p": static([1.5, -4.2]), "s": static([0.9, 8.4]), "r": static(0), "nm": "stem"}
        shapes = [group(head + [stem] + ([ell(3.4, 2.5, (5.6, -1.2)), {"ty": "rc", "p": static([7.1, -5.4]), "s": static([0.9, 8.4]), "r": static(0), "nm": "stem2"},
                                          {"ty": "rc", "p": static([4.3, -9.2]), "s": static([6.4, 1.5]), "r": static(0), "nm": "beam"}] if double else
                                         [sh({"c": False, "v": [[1.9, -8.4], [4.6, -4.4]], "i": [[0, 0], [0.4, -2.2]], "o": [[2.6, 1], [0, 0]]}, "flag")]) + [fill(c)], "note")]
        if not double: shapes.insert(0, group([sh({"c": False, "v": [[1.9, -8.4], [4.6, -4.4]], "i": [[0, 0], [0.4, -2.2]], "o": [[2.6, 1], [0, 0]]}, "flag"), stroke(c, 1.0)], "flag"))
        start = phase - P
        while start < LOOP:
            pk = [(start, [x0, y0, 0]), (start + P / 2, [x0 + sway, y0 - rise / 2, 0]), (start + P, [x0 - sway * 0.5, y0 - rise, 0])]
            add(layer(0, "note", shapes,
                      ks(anim(pk, 3, SMOOTH, spatial=True), static([sc * 100, sc * 100, 100]),
                         anim([(start, [-14]), (start + P / 2, [12]), (start + P, [-14])], 1, SMOOTH),
                         anim([(start, [0]), (start + P * 0.2, [85]), (start + P * 0.7, [85]), (start + P, [0])], 1, SMOOTH)),
                      ip=max(0, int(start)), op=min(LOOP, int(start + P) + 1)))
            start += P

def pixel_particles(count):
    cols = TH.get("pixel_cols", ["#FFFFFF", "#FFF4DC", "#9BE7C4", "#FF4D6D", "#FFD54A"])
    for n in range(count):
        P = rng.choice([90, 180]); phase = rng.uniform(0, P)
        x0 = rng.uniform(X0 + 2, 96) if n % 2 else rng.uniform(W - 96, X1 - 2)
        gcell = TH.get("px_cell", 3.6); x0 = round(x0 / gcell) * gcell       # snap to the BG grid
        y0, fall = rng.uniform(Y0 - 2, Y0 + 8), rng.uniform(40, 56)
        sz = TH.get("px_cell", 3.6) + 0.06 if TH.get("solid_px") else rng.choice([1.8, 2.2, 2.4]); c = rng.choice(cols)
        shape = [group([{"ty": "rc", "p": static([0, 0]), "s": static([sz, sz]), "r": static(0.4), "nm": "sq"}, fill(c)], "px")]
        start = phase - P
        while start < LOOP:
            steps = 8; pk = [(start + P * i / steps, [x0 + (gcell if i % 4 in (1, 2) else 0), y0 + fall * i / steps, 0]) for i in range(steps + 1)]
            blink = [(start + P * i / 12, [85 if i % 2 == 0 else 25]) for i in range(13)]
            blink[0] = (start, [0]); blink[-1] = (start + P, [0])
            add(layer(0, "pixel", shape, ks(anim(pk, 3, None, spatial=True, hold=True), o=anim(blink, 1, SMOOTH)),
                      ip=max(0, int(start)), op=min(LOOP, int(start + P) + 1)))
            start += P

def particles(kind, count):
    if kind == "pixels":
        return pixel_particles(max(8, count // 2))
    if kind == "notes":
        return note_particles(max(6, count // 2))
    if kind == "confetti":
        return confetti_particles(max(8, count // 2))
    for n in range(count):
        if kind == "petals": kind_ = "snow"
        P = rng.choice([60, 90]) if kind == "dust" else rng.choice([90, 180])
        phase = rng.uniform(0, P)
        x0 = rng.uniform(X0 + 2, X1 - 2)
        if kind == "dust":
            y0, dy = rng.uniform(Y0 + 10, Y1 - 1), -rng.uniform(10, 16)
        else:
            y0, dy = rng.uniform(Y0, Y0 + 12), rng.uniform(34, 46)
        r = rng.uniform(0.9, 1.5) if kind == "dust" else rng.uniform(1.6, 2.6) if kind == "petals" else rng.uniform(1.2, 2.2)
        sway = rng.uniform(-5, 5)
        col = (rng.choice([GOLD, IVORY]) if kind == "dust" else
               rng.choice(["#FF9A2E", "#F0A020", "#E2650C", "#FF5FA2"]) if kind == "petals" else rng.choice(["#FFFFFF", "#FFFFFF", "#EAF6FF"]))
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


# ======================================================================== NEW YEAR: key fill, character, confetti
def key_fill(g):
    """gold foil for the year digits (e.g. 2027) when the theme defines one."""
    return TH["digit_foil"] if TH.get("digit_foil") and g["ch"].isdigit() else TH["foil"]

def gtr(p=(0, 0), a=(0, 0), r=None, s=None):
    return {"ty": "tr", "p": static(list(p)), "a": static(list(a)), "s": s or static([100, 100]), "r": r or static(0), "o": static(100),
            "sk": static(0), "sa": static(0), "nm": "t"}

def star5(R, k=0.45):
    pts = []
    for j in range(10):
        a = -math.pi / 2 + j * math.pi / 5; rr = R if j % 2 == 0 else R * k
        pts.append([round(math.cos(a) * rr, 3), round(math.sin(a) * rr, 3)])
    return {"c": True, "v": pts, "i": [[0, 0]] * 10, "o": [[0, 0]] * 10}

def confetti_burst(x, y, direction, t0, n=12, spread=1.0):
    cols = ["#F5B83D", "#FFD36E", "#FF6B6B", "#E8456B", "#FF9EC4", "#FFFFFF"]
    for i in range(n):
        ang = math.radians(rng.uniform(-80, -15)) if direction > 0 else math.radians(rng.uniform(-165, -100))
        v = rng.uniform(16, 34) * spread
        px, py = x + math.cos(ang) * v, y + math.sin(ang) * v
        fx, fy = px + direction * rng.uniform(2, 8), min(H + 6, py + rng.uniform(16, 30))
        c = rng.choice(cols); w_, h_ = rng.choice([(3.2, 1.4), (2.6, 2.6), (3.6, 1.2)])
        shape = group([{"ty": "rc", "p": static([0, 0]), "s": static([w_, h_]), "r": static(0.5 if w_ != h_ else 1.3), "nm": "c"}, fill(c)], "confetti")
        d = rng.uniform(30, 42); spin = rng.uniform(220, 520) * rng.choice([1, -1])
        add(layer(0, "confetti", [shape],
                  ks(anim([(t0, [x, y, 0]), (t0 + 10, [px, py, 0]), (t0 + d, [fx, fy, 0])], 3, [OUT_EASE, (0.4, 0, 0.8, 0.6)], spatial=True),
                     anim([(t0, [20, 20, 100]), (t0 + 6, [100, 100, 100]), (t0 + d, [100, 40, 100])], 3, SMOOTH),
                     anim([(t0, [0]), (t0 + d, [spin])], 1, LIN),
                     anim([(t0, [0]), (t0 + 3, [100]), (t0 + d * 0.65, [100]), (t0 + d, [0])], 1, SMOOTH)),
                  ip=int(t0), op=min(LOOP, int(t0 + d) + 1)))

def confetti_particles(count):
    """slow festive confetti drifting down the side zones (seamless over the loop)."""
    cols = ["#F5B83D", "#FF6B6B", "#FF9EC4", "#E8456B", "#FFD36E"]
    for n in range(count):
        P = rng.choice([90, 180]); phase = rng.uniform(0, P)
        x0 = rng.uniform(X0 + 2, 90) if n % 2 else rng.uniform(W - 90, X1 - 2)
        y0, fall, sway = rng.uniform(Y0 - 4, Y0 + 6), rng.uniform(40, 54), rng.uniform(-7, 7)
        c = rng.choice(cols); w_, h_ = rng.choice([(3, 1.3), (2.2, 2.2), (3.4, 1.1)])
        shape = [group([{"ty": "rc", "p": static([0, 0]), "s": static([w_, h_]), "r": static(0.5), "nm": "c"}, fill(c)], "c")]
        start = phase - P
        while start < LOOP:
            pk = [(start, [x0, y0, 0]), (start + P / 2, [x0 + sway, y0 + fall / 2, 0]), (start + P, [x0, y0 + fall, 0])]
            add(layer(0, "confetti", shape,
                      ks(anim(pk, 3, SMOOTH, spatial=True), static([100, 100, 100]),
                         anim([(start, [0]), (start + P, [rng.choice([1, -1]) * 360])], 1, LIN),
                         anim([(start, [0]), (start + P * 0.2, [85]), (start + P * 0.75, [85]), (start + P, [0])], 1, SMOOTH)),
                      ip=max(0, int(start)), op=min(LOOP, int(start + P) + 1)))
            start += P

IMG_ASSETS = {}   # id -> asset dict, embedded by _write when a theme uses image art

def character(x, t_in, t_out, base_y=H + 1):
    """Figma-AI illustrated party character (assets/figma/newyear/character@4x.png, Figma node 81985:3): rises from
    behind the banner edge (bottom of the 375x70 slot) with a small overshoot, settles with a gentle bob,
    sparkles appear and confetti bursts from her star wand and from the right side."""
    import base64 as _b64
    from struct import unpack
    path = os.path.join(ROOT, "assets", "figma", "newyear", "character@4x.png")
    raw = open(path, "rb").read(); iw, ih = unpack(">II", raw[16:24])
    IMG_ASSETS["char"] = {"id": "char", "w": iw, "h": ih, "u": "", "p": "data:image/png;base64," + _b64.b64encode(raw).decode(), "e": 1}
    disp_h = 58.0; k = disp_h / ih * 100
    rise = [(t_in, [x, base_y + 64, 0]), (t_in + 16, [x, base_y - 4, 0]), (t_in + 24, [x, base_y + 1, 0]), (t_in + 30, [x, base_y, 0])]
    f, up = t_in + 42, True
    while f < t_out - 10:
        rise.append((f, [x, base_y - 1.4 if up else base_y, 0])); up = not up; f += 20
    rise += [(t_out, [x, base_y, 0]), (t_out + 12, [x, base_y + 64, 0])]
    pe = [OUT_EASE, SMOOTH, SMOOTH] + [SMOOTH] * (len(rise) - 5) + [IN_EASE]
    add({"ddd": 0, "ind": 0, "ty": 2, "nm": "character", "refId": "char", "sr": 1, "ao": 0, "ip": int(t_in), "op": min(LOOP, int(t_out + 13)), "st": 0, "bm": 0,
         "ks": {"o": static(100), "a": static([iw / 2, ih, 0]), "s": static([k, k, 100]), "p": anim(rise, 3, pe, spatial=True),
                "r": anim([(t_in, [-6]), (t_in + 18, [3]), (t_in + 30, [0]), (t_out, [0]), (t_out + 12, [-5])], 1, [OUT_EASE, SMOOTH, SMOOTH, IN_EASE])}})
    glow = group([ell(60, 60, (0, -36)), radial("#FFF1C9", 30, 0.75)], "glow")
    add(layer(0, "character glow", [glow], ks(anim(rise, 3, pe, spatial=True), o=anim([(t_in + 10, [0]), (t_in + 26, [100]), (t_out, [100]), (t_out + 10, [0])], 1, SMOOTH)),
              ip=int(t_in), op=min(LOOP, int(t_out + 13))))
    sx, sy = x + (51 - iw / 2) * disp_h / ih, base_y - (ih - 52) * disp_h / ih          # the star wand tip
    for i, (dx, dy, sz) in enumerate([(-6, -6, 3.4), (8, 2, 2.6), (34, -36, 3.0), (-4, 18, 2.2)]):
        twinkle((sx + dx, sy + dy), int(t_in + 16 + i * 3), t_out, sz, i * 5)
    confetti_burst(sx, sy, 1, t_in + 24, 12)
    confetti_burst(X1 - 18, base_y - 30, -1, t_in + 27, 12)


# ======================================================================== STORY style (benchmark-inspired)
# edge sprays grow in -> 3-tier lockup reveals in random letter order, rules draw from centre ->
# comet sweeps right-to-left wiping phrase A and revealing phrase B -> sprays retract for the loop.
WIPE0, WIPE1 = 96, 118
def wipe_t(x):
    return WIPE0 + (W + 40 - x) / (W + 80) * (WIPE1 - WIPE0)

def leaf(pos, L_, w, ang, cols):
    lens = {"c": True, "v": [[0, 0], [L_, 0]], "o": [[L_ * .35, -w], [-L_ * .35, w]], "i": [[L_ * .35, w], [-L_ * .35, -w]]}
    g_ = group([sh(lens), grad([(0, cols[0]), (1, cols[1])], static([0, 0]), static([L_, 0])),
                sh(line_path(1, 0, L_ - 1, 0), "vein"), stroke(cols[2], 0.4, 70)], "leaf", p=pos)
    g_["it"][-1]["r"] = static(ang); return g_

def marigold(pos, r):
    petals = [ell(r * .7, r * .7, (math.cos(a) * r * .72, math.sin(a) * r * .72)) for a in [j * math.tau / 10 for j in range(10)]]
    return group([group([ell(r * .55, r * .55), fill("#9A4A06")], "eye"),
                  group([ell(r * 1.2, r * 1.2), fill("#FFC24A")], "inner"),
                  group(petals + [ell(r * 1.6, r * 1.6)] + [grad([(0, "#FFB13B"), (1, "#E2650C")], static([0, -r]), static([0, r]))], "petals")],
                 "marigold", p=pos)

def holly_leaf(pos, s_, ang):
    pts = [[0, 0], [3, -3.2], [6, -1.6], [9, -4], [12, -1.8], [15, -3.6], [18, 0], [15, 3.6], [12, 1.8], [9, 4], [6, 1.6], [3, 3.2]]
    pts = [[x * s_, y * s_] for x, y in pts]
    g_ = group([sh({"c": True, "v": pts, "i": [[0, 0]] * 12, "o": [[0, 0]] * 12}),
                grad([(0, "#2F8A5E"), (1, "#0F4A33")], static([0, 0]), static([18 * s_, 0])),
                sh(line_path(0, 0, 18 * s_, 0), "vein"), stroke("#8FD0A8", 0.4, 60)], "holly", p=pos)
    g_["it"][-1]["r"] = static(ang); return g_

def edge_spray(kind, side, t_in, t_out):
    """benchmark 'tulips': decoration grows in from the left/right edge and sways."""
    m = 1 if side == "left" else -1
    base = (X0 - 2, Y1 + 1) if side == "left" else (X1 + 2, Y1 + 1)
    stem = {"c": False, "v": [[0, 0], [16, -22], [30, -40]], "i": [[0, 0], [-6, 8], [-4, 8]], "o": [[6, -6], [6, -8], [0, 0]]}
    items = []
    if kind in ("pixel", "pixel_flute"):
        if kind == "pixel":
            PT = ["...S...", "..SSS..", "...G...", "..GGG..", ".GGLGG.", "..GGG..", ".GLGGG.", "GGGGGLG", "...T..."]
        else:                                            # New Year champagne flute, bubbles twinkle
            PT = ["..L.L..", "...L...", ".WWWWW.", ".GLGGG.", ".GGGGG.", "..GGG..", "...T...", "...T...", ".TTTTT."]
        cell, sq = (3.6, 3.66) if TH.get("solid_px") else (3.2, 2.3)   # solid themes: exactly the BG grid cell
        tc = TH.get("tree_cols", {})
        cols = {"S": tc.get("S", "#FFD54A"), "G": None, "L": tc.get("L", "#FF4D6D"), "T": tc.get("T", "#8A5A2B"), "W": "#FFF8EA"}
        if kind == "pixel_flute":
            cols.update({"G": None, "L": "#FFF3CF", "T": "#C9CED6"})
        greens = tc.get("G", ["#1FA35B", "#2ED47A", "#178A4A"]) if kind == "pixel" else ["#E9C77B", "#D4AF5F", "#F0D28E"]
        byc = {}
        sub = TH.get("px_sub", 1)                        # HD themes: every design pixel = sub x sub finer squares
        for r_, row in enumerate(PT):
            for c_, ch in enumerate(row):
                if ch == ".": continue
                for i_ in range(sub):
                    for j_ in range(sub):
                        col = cols[ch] or rng.choice(greens)
                        x0 = c_ * cell + 2 + (i_ - (sub - 1) / 2) * cell / sub; y0 = -(len(PT) - r_) * cell + 2 + (j_ - (sub - 1) / 2) * cell / sub
                        byc.setdefault((ch, col), []).append((x0, y0))
        if sub > 1: sq = cell / sub + 0.06
        for (ch, col), pts in byc.items():
            gp = group([{"ty": "rc", "p": static([round(x, 2), round(y, 2)]), "s": static([sq, sq]), "r": static(0 if TH.get("solid_px") else 0.6), "nm": "sq"} for x, y in pts] + [fill(col)], ch)
            if ch in ("S", "L"):
                gp["it"][-1]["o"] = pulse(t_in + 10, t_out, 14 if ch == "L" else 30, 25 if ch == "L" else 55, 100)
            items.append(gp)
        sway_amp = 2
    elif kind == "balloons":
        def balloon(c, r, cols, knot_to):
            x, y = c
            body = group([ell(r * 2, r * 2.3, (x, y)), grad(cols, static([x - r * 0.5, y - r * 0.8]), static([x + r * 0.6, y + r * 1.1]))], "balloon")
            hi = group([ell(r * 0.42, r * 0.75, (x - r * 0.42, y - r * 0.5)), fill("#FFFFFF", 70)], "hi")
            kt = group([sh({"c": True, "v": [[x, y + r * 1.1], [x - 1.6, y + r * 1.15 + 2], [x + 1.6, y + r * 1.15 + 2]], "i": [[0, 0]] * 3, "o": [[0, 0]] * 3}), fill(cols[2][1])], "knot")
            sx, sy = x, y + r * 1.15 + 2
            string = group([sh({"c": False, "v": [[sx, sy], knot_to], "i": [[0, 0], [-3, -6]], "o": [[2, 5], [0, 0]]}), stroke("#9A3A5C", 0.6, 70)], "string")
            return [hi, kt, body, string]
        items += balloon((14, -38), 7.2, [(0, "#FFC1B6"), (0.5, "#FF6B6B"), (1, "#C2304A")], [6, 0])
        items += balloon((28, -27), 6, [(0, "#FFF3C8"), (0.5, "#F5B83D"), (1, "#B9771E")], [7, 0])
        items += balloon((3, -24), 5.2, [(0, "#FFE1EE"), (0.5, "#FF8FB8"), (1, "#C94F86")], [5, 0])
        star = {"c": True, "v": [[0, -3.4], [0.6, -0.6], [3.4, 0], [0.6, 0.6], [0, 3.4], [-0.6, 0.6], [-3.4, 0], [-0.6, -0.6]], "i": [[0, 0]] * 8, "o": [[0, 0]] * 8}
        sp = group([sh(star), fill("#F5B83D")], "S", p=(34, -40))
        sp["it"][-1]["o"] = pulse(t_in + 10, t_out, 30, 30, 100)
        items.insert(0, sp)
        sway_amp = 2
    elif kind == "marigold":
        items += [marigold((30, -40), 6.2), marigold((15, -22), 5.2), marigold((36, -17), 4.4), marigold((5, -33), 3.6)]
        items += [leaf((4, -6), 15, 5, -70, ("#3FA66A", "#14522F", "#B6E8C6")), leaf((19, -27), 14, 4.5, -20, ("#3FA66A", "#14522F", "#B6E8C6")),
                  leaf((24, -8), 13, 4, 15, ("#2E8A57", "#0F4126", "#B6E8C6"))]
        items.append(group([sh(stem), stroke("#2E6B3E", 1.4)], "stem"))
    else:
        needles, needles2 = [], []
        for j in range(11):                                   # soft fir branch: varied, swept-back needles
            k_ = 0.08 + 0.9 * j / 10; x = 30 * k_; y = -40 * k_ + 6 * math.sin(k_ * 3)
            ln = 4.2 * (1 - 0.45 * k_) + rng.uniform(-0.6, 0.6)
            for sgn in (1, -1):
                (needles if j % 2 else needles2).append(sh(line_path(x, y, x + sgn * ln * 0.75 - ln * 0.45, y + ln * 0.55 + sgn * ln * 0.35)))
        items.append(group([sh(stem)] + [stroke("#3A2A1A", 1.1)], "twig"))
        items.append(group(needles + [stroke("#2E7A5E", 0.9, 90)], "pine a"))
        items.append(group(needles2 + [stroke("#1C5A45", 0.9, 90)], "pine b"))
        items += [holly_leaf((10, -18), 1.15, -40), holly_leaf((18, -24), 1.0, 25), holly_leaf((4, -8), 0.9, -80)]
        items += [group([ell(5.4, 5.4, p), grad([(0, "#E0566E"), (1, "#6E0A1E")], static([p[0] - 1.5, p[1] - 1.5]), static([p[0] + 2.5, p[1] + 2.5]))], "berry")
                  for p in [(15, -21), (19.5, -18.5), (14, -15.5)]]
        items += [group([ell(1.2, 1.2, (p[0] - 0.9, p[1] - 0.9)), fill("#FFFFFF", 80)], "glint") for p in [(15, -21), (19.5, -18.5), (14, -15.5)]]
    sway = pulse(t_in + 22, t_out, 64, -4 * m, 3 * m) if kind not in ("pixel", "pixel_flute", "balloons") else pulse(t_in + 22, t_out, 52, -3 * m, 3 * m) if kind == "balloons" else pulse(t_in + 22, t_out, 64, -1.5 * m, 1.5 * m)
    rot = {"a": 1, "k": [{"t": t_in, "s": [-35 * m], **ease(1, *OUT_EASE)}, {"t": t_in + 22, "s": [0]}]} if False else None
    sk = anim([(t_in, [0, 0, 100]), (t_in + 14, [108 * m, 108, 100]), (t_in + 22, [100 * m, 100, 100]),
               (t_out, [100 * m, 100, 100]), (t_out + 10, [0, 0, 100])], 3, [OUT_EASE, SMOOTH, SMOOTH, IN_EASE])
    add(layer(0, f"{kind} {side}", items, ks(static([base[0], base[1], 0]), sk, sway), ip=t_in, op=min(LOOP, t_out + 11)))

def comet(y, cols, t0, t1):
    head, mid, tail = cols
    if TH.get("pixel"):
        trail = [group([{"ty": "rc", "p": static([5 + i * 4.6, (i % 3 - 1) * 1.6]), "s": static([3 - i * 0.15, 3 - i * 0.15]), "r": static(0.35), "nm": "sq"},
                        fill(mid if i < 4 else tail, max(10, 95 - i * 9))], f"t{i}") for i in range(11)]
    else:
        trail = [group([ell(7 - i * 0.5, 7 - i * 0.5, (6 + i * 7, math.sin(i) * 0.8)), fill(mid if i < 4 else tail, max(8, 90 - i * 10))], f"t{i}") for i in range(10)]
    core = [group([ell(4.2, 4.2), fill(head)], "core"), group([ell(26, 26), radial(mid, 13, 0.85)], "glow"),
            group([ell(70, 14, (24, 0)), radial(mid, 35, 0.35)], "streak")]
    add(layer(0, "comet", core + trail,
              ks(anim([(t0, [W + 40, y + 6, 0]), (t0 + (t1 - t0) / 2, [W / 2, y - 2, 0]), (t1, [-40, y + 4, 0])], 3, [SMOOTH, SMOOTH], spatial=True),
                 o=anim([(t0, [0]), (t0 + 2, [100]), (t1 - 2, [100]), (t1, [0])], 1, LIN)),
              ip=t0, op=t1 + 1))
    for i in range(14):                                         # sparks left behind
        f = t0 + (t1 - t0) * i / 14; x = W + 40 - (W + 80) * i / 14
        r = rng.uniform(1.6, 3)
        dot = {"ty": "rc", "p": static([0, 0]), "s": static([r * 0.9, r * 0.9]), "r": static(0.3), "nm": "sq"} if TH.get("pixel") else ell(r, r)
        add(layer(0, "spark", [group([dot, fill(rng.choice([head, mid]))], "s")],
                  ks(anim([(f, [x, y + rng.uniform(-3, 3), 0]), (f + 16, [x + rng.uniform(-6, 6), y + rng.uniform(4, 12), 0])], 3, OUT_EASE, spatial=True),
                     o=anim([(f, [100]), (f + 16, [0])], 1, SMOOTH)),
                  ip=int(f), op=min(LOOP, int(f + 17))))

def foil_letter(g, fills, size, cap_r, pk, sk, ok, pe, se, oe, shine_keys, ip, op, rk=None):
    cap = size * cap_r
    sk_ = sorted(shine_keys, key=lambda kv: kv[0])
    shine_o = anim(sk_, 1, SMOOTH) if len(sk_) > 1 else static(0)      # 1-key animated props break lottie-web
    shine = {"ty": "fl", "c": static(rgb("#FFFFFF") + [1]), "r": 1, "nm": "shimmer", "o": shine_o}
    shapes = [
        group(path_items(g["paths"]) + [shine], "shimmer"),
        group(path_items(g["paths"]) + [grad(fills, static([0, -cap - 1]), static([0, 1]))], "foil"),
        group(path_items(g["paths"]) + [stroke(TH["edge"], 1.1, 90)], "edge"),
        group(path_items(g["paths"]) + [fill(TH["shadow"], TH["shadow_op"][0])], "shadow near", p=(0, 1.0)),
        group(path_items(g["paths"]) + [fill(TH["shadow"], TH["shadow_op"][1])], "shadow soft", p=(0, 2.2)),
    ]
    return layer(0, g["ch"], shapes, ks(anim(pk, 3, pe, spatial=True), anim(sk, 3, se), rk, anim(ok, 1, oe)), ip=max(0, int(ip)), op=min(LOOP, int(op)))

def build_story(theme_id, vid, phrases):
    ST = TH["story"]
    (lf, ls, lt, lc), (kf, ks_, kt, kc), (sf, ss, stt, sc) = ST["lead"], ST["key"], ST["sub"]
    block = ls * lc + ST["g1"] + ks_ * kc + ST["g2"] + ss * sc
    B1 = round(Y0 + (Y1 - Y0 - block) / 2 + ls * lc, 1)
    B2 = round(B1 + ST["g1"] + ks_ * kc, 1)
    B3 = round(B2 + ST["g2"] + ss * sc, 1)
    single = len(phrases) == 1
    ovr = OVR if kf is deco else None
    # ---- edge sprays + comet + gentle bloom
    if ST.get("character"):                  # New Year: balloons left in phase A, the character rises in phase B
        ch_t = 100 if not single else 64
        if ST["spray"]:
            edge_spray(ST["spray"], "left", 2, ch_t - 6)
            edge_spray(ST["spray"], "right", 6, 166)
        character(X0 + 24, ch_t, 166)
    else:
        edge_spray(ST["spray"], "left", 2, 166)
        edge_spray(ST["spray"], "right", 6, 166)
    comet(B2 - ks_ * kc / 2, ST["comet"], WIPE0, WIPE1)
    letters = []
    def lockup(lead, key, sub, phase):
        if TH.get("lead_upper") and ST.get("lead_case") != "keep": lead = lead.upper()
        s1 = fit(lf, lead, ls, lt, MAXW); s2 = fit(kf, key, ks_, kt, MAXW - 2 * 56); s3 = fit(sf, sub, ss, stt, MAXW - 2 * 56)
        g1 = layout(lf, lead, s1, lt, B1, override=ovr if lf is deco else None)
        g2 = layout(kf, key, s2, kt, B2, override=ovr)
        g3 = layout(sf, sub, s3, stt, B3)
        order = list(range(len(g2))); rng.shuffle(order)
        rnk = {i: r for r, i in enumerate(order)}
        out_end = 166
        for i, g in enumerate(g1):                                # eyebrow: soft rise, left -> right
            k = i / max(1, len(g1) - 1)
            if phase == "A":
                t0 = 8 + k * 10; to = wipe_t(g["x"]) if not single else out_end
            else:
                t0 = wipe_t(g["x"]) + 2; to = out_end + k * 3
            pk = [(t0, [g["x"], g["y"] + 4, 0]), (t0 + 12, [g["x"], g["y"], 0]), (to, [g["x"], g["y"], 0]), (to + 7, [g["x"] - 8, g["y"] - 2, 0])]
            sk = [(t0, [96, 96, 100]), (t0 + 12, [100, 100, 100]), (to, [100, 100, 100]), (to + 7, [80, 80, 100])]
            ok = [(t0, [0]), (t0 + 10, [100]), (to, [100]), (to + 6, [0])]
            letters.append(foil_letter(g, TH["lead_fill"], s1, lc, pk, sk, ok, [OUT_EASE, SMOOTH, IN_EASE], [OUT_EASE, SMOOTH, IN_EASE],
                                       [OUT_EASE, SMOOTH, IN_EASE], [(0, [0])], t0 - 1, to + 8))
        for i, g in enumerate(g2):                                # key word: RANDOM-order reveal (benchmark Women's Day)
            x, y = g["x"], g["y"]; k = (x - g2[0]["x"]) / max(1, g2[-1]["x"] - g2[0]["x"])
            if phase == "A":
                t0 = 16 + rnk[i] * 2.4; to = wipe_t(x) if not single else out_end
                pk = [(t0, [x, y + 5, 0]), (t0 + 12, [x, y - 0.8, 0]), (t0 + 18, [x, y, 0]), (to, [x, y, 0]), (to + 6, [x - 14, y - 3, 0])]
                sk = [(t0, [86, 86, 100]), (t0 + 12, [103, 103, 100]), (t0 + 18, [100, 100, 100]), (to, [100, 100, 100]), (to + 6, [70, 70, 100])]
                ok = [(t0, [0]), (t0 + 9, [100]), (to, [100]), (to + 5, [0])]
                tg = 64 + k * 14
                shine = [(0, [0]), (tg, [0]), (tg + 6, [40]), (tg + 18, [0])]
                if single:
                    tw = wipe_t(x); shine += [(tw - 1, [0]), (tw + 2, [85]), (tw + 12, [0])]
            else:
                t0 = wipe_t(x) + 1; to = out_end + k * 4
                pk = [(t0, [x + 14, y, 0]), (t0 + 10, [x - 1.2, y, 0]), (t0 + 15, [x, y, 0]), (to, [x, y, 0]), (to + 9, [x, y - 6, 0])]
                sk = [(t0, [125, 85, 100]), (t0 + 10, [96, 103, 100]), (t0 + 15, [100, 100, 100]), (to, [100, 100, 100]), (to + 9, [94, 94, 100])]
                ok = [(t0, [0]), (t0 + 5, [100]), (to, [100]), (to + 9, [0])]
                shine = [(0, [0]), (t0 + 1, [80]), (t0 + 12, [0]), (138 + k * 14, [0]), (144 + k * 14, [38]), (156 + k * 14, [0])]
            letters.append(foil_letter(g, key_fill(g), s2, kc, pk, sk, ok, [OUT_EASE, SMOOTH, SMOOTH, IN_EASE], [OUT_EASE, SMOOTH, SMOOTH, IN_EASE],
                                       [OUT_EASE, SMOOTH, IN_EASE], shine, t0 - 1, to + 10))
        # sub-line: centre-out fade + rules drawing outward
        cx_ = W / 2; xs = [g["x"] for g in g3]; half = max(1, (max(xs) - min(xs)) / 2)
        base_t = 40 if phase == "A" else WIPE1 + 6
        end_t = (WIPE0 + 4 if not single else out_end) if phase == "A" else out_end
        for g in g3:
            d = abs(g["x"] - cx_) / half
            t0 = base_t + d * 10
            pk = [(t0, [g["x"], g["y"] + 2, 0]), (t0 + 10, [g["x"], g["y"], 0]), (end_t, [g["x"], g["y"], 0]), (end_t + 6, [g["x"], g["y"] - 2, 0])]
            letters.append(layer(0, "sub", [group(path_items(g["paths"]) + [fill(ST["sub_col"])], "t"),
                                            group(path_items(g["paths"]) + [fill("#FFFFFF", 70)], "s", p=(0, 0.8))],
                                 ks(anim(pk, 3, [OUT_EASE, SMOOTH, IN_EASE], spatial=True),
                                    o=anim([(t0, [0]), (t0 + 10, [100]), (end_t, [100]), (end_t + 6, [0])], 1, [OUT_EASE, SMOOTH, IN_EASE])),
                                 ip=int(t0) - 1, op=min(LOOP, int(end_t + 7))))
        l3 = min(g["x"] - g["adv"] / 2 for g in g3); r3 = max(g["x"] + g["adv"] / 2 for g in g3)
        ry = B3 - ss * sc / 2
        for side, x_in, x_out in (("L", l3 - 6, l3 - 34), ("R", r3 + 6, r3 + 34)):
            ln = 28; ax = 0 if side == "L" else 0
            path = line_path(0, 0, -ln, 0) if side == "L" else line_path(0, 0, ln, 0)
            dot = ell(2.2, 2.2, (-ln - 2, 0) if side == "L" else (ln + 2, 0))
            letters.append(layer(0, f"rule {side}", [group([sh(path), stroke(ST["rule"], 0.8)], "rule"), group([dot, fill(ST["rule"])], "dot")],
                                 ks(static([x_in, ry, 0]),
                                    anim([(base_t + 4, [0, 100, 100]), (base_t + 20, [100, 100, 100]), (end_t, [100, 100, 100]), (end_t + 6, [0, 100, 100])], 3,
                                         [OUT_EASE, SMOOTH, IN_EASE]),
                                    o=anim([(base_t + 4, [0]), (base_t + 10, [100]), (end_t, [100]), (end_t + 6, [0])], 1, [OUT_EASE, SMOOTH, IN_EASE])),
                                 ip=int(base_t) + 3, op=min(LOOP, int(end_t + 7))))
    if single:
        lockup(phrases[0][0], phrases[0][1], ST["sub_a"], "A")
    else:
        lockup(phrases[0][0], phrases[0][1], ST["sub_a"], "A")
        lockup(phrases[1][0], phrases[1][1], ST["sub_b"], "B")
    layers.extend(letters)
    particles(TH["particles"], 12 if TH["particles"] == "dust" else 16)

# ---------------------------------------------------------------- assemble
def fit(face, text, size, track, maxw, ovr=None):
    while face.width(text, size, track) > maxw and size > 6: size -= 0.5
    return size

def bounds(glyphs):
    return min(g["x"] - g["adv"] / 2 for g in glyphs), max(g["x"] + g["adv"] / 2 for g in glyphs)


# ======================================================================== MATRIX text (Blinking Squares type)
# Glyph outlines are rasterised onto a fine square grid; every lit square blinks on, twinkles, blinks off.
MCELL, MSQ = 1.55, 1.12

def _flatten(contour, gx, gy, steps=8):
    v, i_, o = contour["v"], contour["i"], contour["o"]; n = len(v); pts = []
    for j in range(n):
        k = (j + 1) % n
        p0 = (gx + v[j][0], gy + v[j][1]); p3 = (gx + v[k][0], gy + v[k][1])
        p1 = (p0[0] + o[j][0], p0[1] + o[j][1]); p2 = (p3[0] + i_[k][0], p3[1] + i_[k][1])
        for t in range(steps):
            u = t / steps; a = (1 - u) ** 3; b = 3 * u * (1 - u) ** 2; c = 3 * u * u * (1 - u); d = u ** 3
            pts.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return pts

def _winding(polys, x, y):
    w = 0
    for poly in polys:
        n = len(poly)
        for j in range(n):
            (x0, y0), (x1, y1) = poly[j], poly[(j + 1) % n]
            if y0 <= y < y1 and (x1 - x0) * (y - y0) - (x - x0) * (y1 - y0) > 0: w += 1
            elif y1 <= y < y0 and (x1 - x0) * (y - y0) - (x - x0) * (y1 - y0) < 0: w -= 1
    return w

def rasterize(glyphs, cell=None):
    MCELL = cell or globals()["MCELL"]
    cells = []
    for g in glyphs:
        polys = [_flatten(c, g["x"], g["y"]) for c in g["paths"]]
        if not polys: continue
        xs = [p[0] for pl in polys for p in pl]; ys = [p[1] for pl in polys for p in pl]
        c0, c1 = int(min(xs) // MCELL), int(max(xs) // MCELL) + 1
        r0, r1 = int(min(ys) // MCELL), int(max(ys) // MCELL) + 1
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                x, y = (c + 0.5) * MCELL, (r + 0.5) * MCELL
                if _winding(polys, x, y) != 0: cells.append((x, y))
    return cells

TW_PERIOD, TW_PHASES = 21, 6          # ~1.4 twinkles / s, like Blinking Squares' twinkleSpeed

def matrix_times(style, phase, x, y, bx0, bx1, by0, by1, r, two):
    """density-sweep timing: a noisy edge of squares sweeps in (and out) along the style's direction."""
    u = (x - bx0) / max(1, bx1 - bx0); v = (y - by0) / max(1, by1 - by0)
    c = min(1, abs(u - 0.5) * 2)                       # 0 centre -> 1 edges
    prog = {"sweep": u, "rise": 1 - v, "cascade": v * 0.6 + u * 0.4, "reveal": c, "story": c, "cinematic": r}[style]
    spread, noise = (26, 14) if style != "cinematic" else (8, 40)
    if style == "story":
        if phase == "A": return 12 + prog * spread + r * noise, (wipe_t(x) if two else 162 + prog * 10 + r * 6)
        return wipe_t(x) + 2 + r * 8, 160 + prog * 10 + r * 6
    base, out = (6, 70) if phase == "A" else (96, 160)
    if not two: out = 160
    return base + prog * spread + r * noise, out + prog * 10 + r * 6

def twinkle_keys(ph, lo):
    """per-cell brightness oscillation (looping, phase-shifted) -- the Blinking Squares twinkle."""
    keys, n = [], LOOP // TW_PERIOD + 1
    for i in range(n * 2 + 1):
        t = i * TW_PERIOD / 2 + ph * TW_PERIOD / TW_PHASES
        keys.append((t, [100 if i % 2 == 0 else lo]))
    return anim(keys, 1, SMOOTH)

def matrix_phrase(text, face, size, track, base, cols, phase, style, two, ovr=None, cell=MCELL):
    """clean solid pixel letters that BUILD row by row from the bottom (like a growing pixel tree),
    with a little bounce; they dismantle top-down on exit. Twinkling pixel sparkles sit around the word."""
    glyphs = layout(face, text, size, track, base, override=ovr)
    sq = round(cell + 0.04, 2) if TH.get("solid_px") else round(cell - 0.38, 2)   # 100% squares on solid themes
    n = len(glyphs)
    order = list(range(n))
    if style in ("cinematic", "story"): rng.shuffle(order)
    elif style == "reveal": order = sorted(range(n), key=lambda i: abs(i - (n - 1) / 2))
    rank = {i: r for r, i in enumerate(order)}
    gap = {"cinematic": 3.6, "story": 2.2}.get(style, 2.0)
    row_dt = 0.75 if style != "cinematic" else 1.1
    all_cells = []
    for i, g in enumerate(glyphs):
        cells = rasterize([g], cell)
        if not cells: continue
        all_cells += cells
        gx = g["x"]
        if style == "story":
            t_in = 12 + rank[i] * gap if phase == "A" else wipe_t(gx) + 2
            t_out = wipe_t(gx) if (phase == "A" and two) else 158 + i * 1.0
        else:
            t_in = (6 if phase == "A" else 96) + rank[i] * gap + (6 if style == "cascade" and i % 2 else 0)
            t_out = (68 + i * 1.2) if (phase == "A" and two) else 158 + i * 1.0
        rows = {}
        for x, y in cells: rows.setdefault(round(y, 2), []).append(x)
        ys = sorted(rows)                              # top -> bottom
        y_top, y_bot = ys[0], ys[-1]
        nrows = len(ys)
        items = []
        for k, y in enumerate(ys):
            from_bottom = nrows - 1 - k
            band = min(len(cols) - 1, int((y - y_top) / max(1, y_bot - y_top + 0.01) * len(cols)))
            ti = t_in + from_bottom * row_dt                 # build bottom -> top
            to = t_out + k * 0.45                            # dismantle top -> bottom
            rects = [{"ty": "rc", "p": static([round(x, 2), 0]), "s": static([sq, sq]), "r": static(0 if TH.get("solid_px") else 0.25)} for x in rows[y]]
            gp = group(rects + [fill(cols[band])], "row")
            t = gp["it"][-1]
            t["p"] = anim([(ti, [0, y + 3.2]), (ti + 4, [0, y - 0.9]), (ti + 7, [0, y]), (to, [0, y]), (to + 4, [0, y + 2.4])], 2, [OUT_EASE, SMOOTH, SMOOTH, IN_EASE])
            t["s"] = anim([(ti, [100, 0]), (ti + 4, [100, 125]), (ti + 7, [100, 100]), (to, [100, 100]), (to + 4, [100, 0])], 2, [OUT_EASE, SMOOTH, SMOOTH, IN_EASE])
            items.append(gp)
        shadow = group([{"ty": "rc", "p": static([round(x, 1), round(y + 1, 1)]), "s": static([sq, sq]), "r": static(0.25)} for x, y in cells] + [fill("#020806", 50)], "shadow")
        t_last_in = t_in + nrows * row_dt
        shadow["it"][-1]["o"] = anim([(t_last_in, [0]), (t_last_in + 4, [100]), (t_out, [100]), (t_out + 2, [0])], 1, SMOOTH)
        items.append(shadow)
        add(layer(0, f"{text}:{g['ch']}", items, ks(static([0, 0, 0])), ip=max(0, int(t_in) - 1), op=min(LOOP, int(t_out + nrows * 0.45) + 6)))
    return all_cells

def pixel_sparkle(x, y, t0, t1, col, big=True):
    pts = [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)] + ([(2, 0), (-2, 0), (0, 2), (0, -2)] if big else [])
    c = 1.6
    gp = group([{"ty": "rc", "p": static([dx * c, dy * c]), "s": static([1.3, 1.3]), "r": static(0)} for dx, dy in pts] + [fill(col)], "spark")
    add(layer(0, "sparkle", [gp], ks(static([x, y, 0]), anim([(t0, [0, 0, 100]), (t0 + 6, [120, 120, 100]), (t0 + 10, [100, 100, 100]), (t1, [100, 100, 100]), (t1 + 6, [0, 0, 100])], 3, [OUT_EASE, SMOOTH, SMOOTH, IN_EASE]),
              None, pulse(t0 + 10, t1, rng.choice([16, 20, 24]), 30, 100)), ip=int(t0), op=min(LOOP, int(t1) + 7)))

add_back = []
def build_matrix(theme_id, vid, phrases, style):
    ST = TH["story"]; MX = TH["matrix"]
    (lf, ls, lt, lc), (kf, ks_, kt, kc), (sf, ss, stt, sc) = MX["lead"], MX["key"], ST["sub"]
    has_sub = bool(ST.get("sub_a"))
    block = ls * lc + ST["g1"] + ks_ * kc + ((ST["g2"] + ss * sc) if has_sub else MX.get("descender", 0))
    B1 = round(Y0 + (Y1 - Y0 - block) / 2 + ls * lc, 1)
    B2 = round(B1 + ST["g1"] + ks_ * kc, 1)
    B3 = round(B2 + ST["g2"] + ss * sc, 1)
    two = len(phrases) == 2
    add_back.clear()
    left_kind, right_kind = ST.get("spray_pair") or (ST["spray"], ST["spray"])
    edge_spray(left_kind, "left", 2, 166)
    edge_spray(right_kind, "right", 6, 166)
    if style == "story" and two:
        comet(B2 - ks_ * kc / 2, ST["comet"], WIPE0, WIPE1)
    for pi, (lead, key, _orn) in enumerate(phrases):
        phase = "A" if pi == 0 else "B"
        if TH.get("lead_upper") and ST.get("lead_case") != "keep": lead = lead.upper()
        s1 = fit(lf, lead, ls, lt, MAXW); s2 = fit(kf, key, ks_, kt, MX.get("key_maxw", MAXW - 2 * 56))
        same_lead = two and phrases[0][0] == phrases[1][0]
        if MX.get("lead_vector") and phase == "B" and same_lead:
            pass                                 # the wordmark stays on from phase A
        elif MX.get("lead_vector"):            # crisp tracked wordmark above the pixel word
            g1 = layout(lf, lead, s1, lt, B1); cx1 = W / 2; half = max(1, max(abs(g["x"] - cx1) for g in g1))
            t_in = (8 if phase == "A" else (WIPE1 if style == "story" else 96))
            t_out = (WIPE0 - 4 if style == "story" else 70) if (phase == "A" and two and not same_lead) else 162
            for g in g1:
                d = abs(g["x"] - cx1) / half; ti = t_in + d * 12; to = t_out + d * 4
                add(layer(0, "lead", [group(path_items(g["paths"]) + [grad(MX["lead_fill"], static([0, -s1 * lc]), static([0, 0]))], "t")],
                          ks(anim([(ti, [g["x"], g["y"] + 3, 0]), (ti + 12, [g["x"], g["y"], 0]), (to, [g["x"], g["y"], 0]), (to + 8, [g["x"], g["y"] - 3, 0])], 3, [OUT_EASE, SMOOTH, IN_EASE], spatial=True),
                             o=anim([(ti, [0]), (ti + 12, [100]), (to, [100]), (to + 8, [0])], 1, [OUT_EASE, SMOOTH, IN_EASE])),
                          ip=int(ti) - 1, op=min(LOOP, int(to) + 9)))
            l1 = min(g["x"] - g["adv"] / 2 for g in g1); r1 = max(g["x"] + g["adv"] / 2 for g in g1); ry = B1 - s1 * lc / 2
            for side, x_in in (("L", l1 - 7), ("R", r1 + 7)):
                path = line_path(0, 0, -18, 0) if side == "L" else line_path(0, 0, 18, 0)
                add(layer(0, f"lead rule {side}", [group([sh(path), stroke(ST["rule"], 0.7, 80)], "rule")],
                          ks(static([x_in, ry, 0]), anim([(t_in + 10, [0, 100, 100]), (t_in + 26, [100, 100, 100]), (t_out, [100, 100, 100]), (t_out + 6, [0, 100, 100])], 3, [OUT_EASE, SMOOTH, IN_EASE]),
                             o=anim([(t_in + 10, [0]), (t_in + 16, [100]), (t_out, [100]), (t_out + 6, [0])], 1, SMOOTH)),
                          ip=int(t_in) + 9, op=min(LOOP, int(t_out) + 7)))
        else:
            matrix_phrase(lead, lf, s1, lt, B1, MX["lead_cols"], phase, style, two, cell=MX.get("lead_cell", MCELL))
        kc_cells = matrix_phrase(key, kf, s2, kt, B2, MX["key_cols"], phase, style, two, cell=MX.get("key_cell", MCELL))
        if kc_cells:
            kx0 = min(c[0] for c in kc_cells); kx1 = max(c[0] for c in kc_cells); ky0 = min(c[1] for c in kc_cells); ky1 = max(c[1] for c in kc_cells)
            if phase == "A": s0, s1_ = 40, ((WIPE0 if style == "story" else 70) if two else 160)
            else: s0, s1_ = 128, 160
            sc1, sc2, sc3 = MX.get("spark_cols", ("#FFD54A", "#FFFFFF", "#FF4D6D"))
            pixel_sparkle(kx1 + 7, ky0 + 2, s0, s1_, sc1)
            pixel_sparkle(kx0 - 8, ky1 - 3, s0 + 6, s1_, sc2, False)
            pixel_sparkle(kx1 - 18, ky1 + 6, s0 + 12, s1_, sc3, False)
        # vector sub-line + rules (small text stays crisp)
        if not has_sub: continue
        sub = ST["sub_a"] if phase == "A" else ST["sub_b"]
        g3 = layout(sf, sub, fit(sf, sub, ss, stt, MAXW - 2 * 56), stt, B3)
        t_in = (40 if style == "story" else 30) if phase == "A" else (WIPE1 + 6 if style == "story" else 124)
        t_out = (WIPE0 + 4 if style == "story" else 74) if (phase == "A" and two) else 166
        for g in g3:
            add(layer(0, "sub", [group(path_items(g["paths"]) + [fill(ST["sub_col"])], "t")],
                      ks(static([g["x"], g["y"], 0]), o=anim([(t_in, [0]), (t_in + 10, [100]), (t_out, [100]), (t_out + 6, [0])], 1, SMOOTH)),
                      ip=int(t_in) - 1, op=min(LOOP, int(t_out) + 7)))
        l3 = min(g["x"] - g["adv"] / 2 for g in g3); r3 = max(g["x"] + g["adv"] / 2 for g in g3); ry = B3 - ss * sc / 2
        for side, x_in in (("L", l3 - 6), ("R", r3 + 6)):
            path = line_path(0, 0, -26, 0) if side == "L" else line_path(0, 0, 26, 0)
            add(layer(0, f"rule {side}", [group([sh(path), stroke(ST["rule"], 0.8)], "rule")],
                      ks(static([x_in, ry, 0]), anim([(t_in + 4, [0, 100, 100]), (t_in + 18, [100, 100, 100]), (t_out, [100, 100, 100]), (t_out + 6, [0, 100, 100])], 3, [OUT_EASE, SMOOTH, IN_EASE]),
                         o=anim([(t_in + 4, [0]), (t_in + 10, [100]), (t_out, [100]), (t_out + 6, [0])], 1, SMOOTH)),
                      ip=int(t_in) + 3, op=min(LOOP, int(t_out) + 7)))
    layers.extend(add_back)
    particles(TH["particles"], 16)

def _write(theme_id, vid, style):
    for n, l in enumerate(layers): l["ind"] = n + 1
    doc = {"v": "5.7.4", "fr": FPS, "ip": 0, "op": LOOP, "w": W, "h": H, "nm": f"hellotunes-{theme_id}-{vid}-{style}",
           "ddd": 0, "assets": list(IMG_ASSETS.values()), "layers": list(layers), "markers": []}
    os.makedirs(os.path.join(ROOT, "lottie", theme_id), exist_ok=True)
    out = os.path.join(ROOT, "lottie", theme_id, f"{vid}-{style}.json")
    with open(out, "w") as f: json.dump(doc, f, separators=(",", ":"))
    return out

def build(theme_id, vid, phrases, style):
    global rng, TH, GOLD, IVORY, EMBER
    TH = THEMES[theme_id]
    GOLD, IVORY, EMBER = TH["palette"]["GOLD"], TH["palette"]["IVORY"], TH["palette"]["EMBER"]
    rng = random.Random(1102); layers.clear(); IMG_ASSETS.clear()
    if TH.get("matrix"):
        build_matrix(theme_id, vid, phrases, style)
        return _write(theme_id, vid, style)
    if style == "story":
        build_story(theme_id, vid, phrases)
        return _write(theme_id, vid, style)
    L, K = TH["lead"], TH["key"]
    block = L["size"] * L["cap"] + TH["gap"] + K["size"] * K["cap"]
    B1 = round(Y0 + (Y1 - Y0 - block) / 2 + L["size"] * L["cap"], 1)
    B2 = round(B1 + TH["gap"] + K["size"] * K["cap"], 1)
    TW = [((X0 + 12, Y0 + 8), 4.5), ((X1 - 12, Y0 + 6), 4), ((X0 + 6, Y1 - 8), 3.2), ((X1 - 6, Y1 - 9), 3.2)]
    letter_layers = []
    for ph, (lead, key, orn) in zip(TIMING[len(phrases)], phrases):
        if TH.get("lead_upper"): lead = lead.upper()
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
        elif orn == "character":
            cxp = max(X0 + 19, min(l1, l2) - 36)
            character(cxp, orn_in, t_out)
        elif orn == "balloons":        # the illustrated BG already frames the slot with balloons: just sparkle
            pass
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
                letter_layers.append(letter(g, ph, key_fill(g) if line_no == 1 else fills, line_no, k, idx, cx, size, cap_r, style))
    layers.extend(letter_layers)
    particles(TH["particles"], 16 if TH["particles"] == "dust" else 22)
    return _write(theme_id, vid, style)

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
        if tid == "diwali":               # Figma artwork version of Diwali sits right after it (tools/make_figma_lottie.py)
            import importlib.util
            spec = importlib.util.spec_from_file_location("mfl", os.path.join(ROOT, "tools", "make_figma_lottie.py"))
            mfl = importlib.util.module_from_spec(spec); spec.loader.exec_module(mfl)
            manifest["festivals"].append(mfl.build_all([s for s, _ in STYLES]))
            print("diwali-figma: 1 version x 6 styles (Figma artwork)")
        if tid == "christmas":            # Snowy Cabin: gold lettering lockup (tools/make_xmas_cabin.py) right after Christmas
            import importlib.util
            spec = importlib.util.spec_from_file_location("mxc", os.path.join(ROOT, "tools", "make_xmas_cabin.py"))
            mxc = importlib.util.module_from_spec(spec); spec.loader.exec_module(mxc)
            manifest["festivals"].append(mxc.build_text([s for s, _ in STYLES]))
            print("christmas-cabin: 1 version x 6 styles (gold lettering)")
    with open(os.path.join(ROOT, "lottie", "manifest.json"), "w") as f: json.dump(manifest, f, indent=1, ensure_ascii=False)
    shutil.copy(os.path.join(ROOT, "lottie", "diwali", "v1-story.json"), os.path.join(ROOT, "lottie", "hellotunes-text-375x70.json"))
    print(f"total {total / 1e6:.1f} MB; manifest + default written")
