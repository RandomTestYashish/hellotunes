#!/usr/bin/env python3
"""Vector Lottie for the 375x70 text slot - Cinzel Decorative 45px, two lines per phrase.
Art direction: gold-foil type on maroon, ivory secondary line, fine gold line-art ornaments,
calm editorial motion. "Celebrate / Diwali" with phuljhari sparklers, then
"with / Hellotunes" with diyas; gold dust drifts throughout.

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

# ---------------------------------------------------------------- build
deco, plain = Face("CinzelDecorative-Bold.ttf"), Face("Cinzel-Bold.ttf")
OVR = {"H": plain}                   # Cinzel Decorative's swash H is 46px tall; plain Cinzel H keeps both lines in 70px

# Art direction: gold-foil typography on maroon, ivory secondary line, fine gold line-art ornaments,
# calm editorial motion (rise in, foil shimmer, lift out). Two lines per phrase at 45px (user: 50px - 10%).
SIZE, TRACK = 45, 0.4
CAP = 32.4
B1, B2 = 33.5, 68.0                  # line 1 occupies ~1..34, line 2 ~36..69
PHRASES = {
    "A": [("Celebrate", B1, "ivory"), ("Diwali", B2, "gold")],
    "B": [("with", B1, "ivory"), ("Hellotunes", B2, "gold")],
}
FOIL = {
    "gold":  [(0, "#FFF4C8"), (0.28, "#F6CF6B"), (0.5, "#B8822A"), (0.55, "#E6B450"), (0.8, "#FFE9A8"), (1, "#C99234")],
    "ivory": [(0, "#FFFFFF"), (0.55, "#FBF1DC"), (1, "#E9D0A0")],
}
GOLD, IVORY, EMBER = "#F3CF78", "#FFF6E0", "#FFB347"
OUT_EASE = (0.16, 1.0, 0.3, 1.0)     # ease-out (expo-like)
IN_EASE = (0.7, 0.0, 0.84, 0.0)      # ease-in
SMOOTH = (0.45, 0.0, 0.55, 1.0)

PH = {"A": {"in": 6, "glint": 44, "out": 72}, "B": {"in": 96, "glint": 134, "out": 160}}

layers = []
add = lambda l: layers.append(l)

def letter(g, ph, style, line_no, x_min, span):
    k = (g["x"] - x_min) / max(span, 1)                    # 0..1 left -> right
    t0 = ph["in"] + line_no * 7 + k * 12
    tg = ph["glint"] + line_no * 3 + k * 14
    to = ph["out"] + line_no * 3 + k * 8
    x, y = g["x"], g["y"]
    pk = [(t0, [x, y + 12, 0]), (t0 + 16, [x, y, 0]), (to, [x, y, 0]), (to + 11, [x, y - 9, 0])]
    sk = [(t0, [94, 94, 100]), (t0 + 16, [100, 100, 100]), (to, [100, 100, 100]), (to + 11, [97, 97, 100])]
    ok = [(t0, [0]), (t0 + 9, [100]), (to, [100]), (to + 10, [0])]
    shine = {"ty": "fl", "c": static(rgb("#FFFFFF") + [1]), "r": 1, "nm": "foil shimmer",
             "o": anim([(0, [0]), (tg, [0]), (tg + 4, [42]), (tg + 12, [0])], 1, SMOOTH)}
    shapes = [
        group(path_items(g["paths"]) + [shine], "shimmer"),
        group(path_items(g["paths"]) + [grad(FOIL[style], static([0, -CAP - 1]), static([0, 1]))], "foil"),
        group(path_items(g["paths"]) + [stroke("#5A2A06", 0.7, 75)], "edge"),
        group(path_items(g["paths"]) + [fill("#14010A", 55)], "shadow near", p=(0, 1.2)),
        group(path_items(g["paths"]) + [fill("#14010A", 22)], "shadow soft", p=(0, 3)),
    ]
    return layer(0, g["ch"], shapes,
                 ks(anim(pk, 3, [OUT_EASE, SMOOTH, IN_EASE], spatial=True), anim(sk, 3, [OUT_EASE, SMOOTH, IN_EASE]),
                    o=anim(ok, 1, [OUT_EASE, SMOOTH, IN_EASE])),
                 ip=max(0, int(t0) - 1), op=min(LOOP, int(to + 12)))

def radial(hexc, r, a0=1.0):
    return {"ty": "gf", "o": static(100), "r": 1, "t": 2, "nm": "radial", "s": static([0, 0]), "e": static([r, 0]),
            "h": static(0), "a": static(0), "g": {"p": 2, "k": static([0] + rgb(hexc) + [1] + rgb(hexc) + [0, a0, 1, 0])}}
def line_path(x0, y0, x1, y1): return {"c": False, "v": [[x0, y0], [x1, y1]], "i": [[0, 0], [0, 0]], "o": [[0, 0], [0, 0]]}
def ell(w, h, p=(0, 0)): return {"ty": "el", "p": static(list(p)), "s": static([w, h]), "nm": "el"}
def sh(path, nm="p"): return {"ty": "sh", "ks": static(path), "nm": nm}

def ornament_ks(pos, t_in, t_out, drift=(0, 6)):
    x, y = pos
    return ks(anim([(t_in, [x + drift[0], y + drift[1], 0]), (t_in + 18, [x, y, 0]), (t_out, [x, y, 0]), (t_out + 12, [x - drift[0], y - 7, 0])],
                   3, [OUT_EASE, SMOOTH, IN_EASE], spatial=True),
              anim([(t_in, [85, 85, 100]), (t_in + 18, [100, 100, 100]), (t_out, [100, 100, 100]), (t_out + 12, [92, 92, 100])], 3, [OUT_EASE, SMOOTH, IN_EASE]),
              o=anim([(t_in, [0]), (t_in + 12, [100]), (t_out, [100]), (t_out + 11, [0])], 1, [OUT_EASE, SMOOTH, IN_EASE]))

def pulse(t_in, t_out, period, lo, hi, n=1, phase=0):
    """smooth looping keyframes between lo and hi."""
    keys, f, up = [], t_in + phase, True
    keys.append((t_in, [lo] * n))
    while f < t_out:
        keys.append((f, [hi if up else lo] * n)); up = not up; f += period / 2
    keys.append((t_out + 12, [lo] * n))
    return anim(keys, n, SMOOTH)

# ---- phuljhari: fine gold stick, radiant twinkling head, falling embers
def phuljhari(head, base, t_in, t_out, name):
    hx, hy = head; bx, by = base
    dx, dy = bx - hx, by - hy; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
    rays = []
    for setno, (n, r_in, r_long, r_short, w, col, ph) in enumerate([(12, 2.5, 12, 7, 0.9, IVORY, 0), (12, 2.5, 9, 5.5, 0.8, GOLD, 4)]):
        items = []
        for j in range(n):
            a = (j + 0.5 * setno) / n * math.tau
            r = r_long if j % 2 == 0 else r_short
            items.append(sh(line_path(math.cos(a) * r_in, math.sin(a) * r_in, math.cos(a) * r, math.sin(a) * r)))
        gr = group(items + [stroke(col, w)], f"rays {setno}")
        t = gr["it"][-1]
        t["s"] = pulse(t_in, t_out, 8, 72, 112, 2, ph)
        t["o"] = pulse(t_in, t_out, 8, 55, 100, 1, ph)
        t["r"] = anim([(t_in, [setno * 7]), (t_out + 12, [setno * 7 + (40 if setno == 0 else -40)])], 1, LIN)
        rays.append(gr)
    core = group([ell(3.4, 3.4), fill("#FFFFFF")], "core")
    halo = group([ell(30, 30), radial("#FFD98A", 15, 0.7)], "halo")
    halo["it"][-1]["o"] = pulse(t_in, t_out, 10, 70, 100)
    stick = group([sh(line_path(ux * 3, uy * 3, dx, dy)), stroke("#C9A86A", 1.1)], "stick")
    coat = group([sh(line_path(ux * 3, uy * 3, ux * 11, uy * 11)), stroke("#5A3218", 2.2)], "coat")
    add(layer(0, name, rays + [core, coat, stick, halo], ornament_ks(head, t_in, t_out), ip=t_in, op=min(LOOP, t_out + 13)))
    # embers falling from the head
    f = t_in + 14
    while f < t_out:
        vx, life = rng.uniform(-0.6, 0.6), rng.randint(12, 16)
        pk = [(f + k, [round(hx + vx * k, 2), round(hy + 1 + 0.12 * k * k, 2), 0]) for k in range(0, life + 1, 2)]
        add(layer(0, "ember", [group([ell(1.3, 1.3), fill(rng.choice([GOLD, IVORY, EMBER]))], "e")],
                  ks(anim(pk, 3, LIN, spatial=True), o=anim([(f, [90]), (f + life, [0])], 1, LIN)),
                  ip=int(f), op=min(LOOP, int(f + life) + 1)))
        f += 3.2

# ---- diya: gold-rimmed bowl, layered flame with gentle flicker, soft halo
def diya(pos, t_in, t_out, name):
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
    ftr["s"] = anim([(f, [rng.uniform(96, 104), rng.uniform(94, 108)]) for f in range(t_in, t_out + 13, 5)], 2, SMOOTH)
    ftr["r"] = anim([(f, [rng.uniform(-4, 4)]) for f in range(t_in, t_out + 13, 7)], 1, SMOOTH)
    halo = group([ell(38, 38, (fx, fy - 7)), radial("#FFB347", 19, 0.55)], "halo")
    halo["it"][-1]["o"] = pulse(t_in, t_out, 14, 75, 100)
    rim = group([sh(line_path(-15, -3, 15, -3)), stroke("#FFE3A0", 1.0)], "rim")
    body = group([sh(bowl), sh(spout, "spout"),
                  grad([(0, "#E6B450"), (0.5, "#A8641C"), (1, "#5A2A08")], static([0, -3]), static([0, 7.5])),
                  stroke("#FFE3A0", 0.6, 60)], "bowl")
    motif = group([ell(1.4, 1.4, (k * 5, 1.4)) for k in (-2, -1, 0, 1, 2)] + [fill("#FFE9B0", 90)], "motif")
    add(layer(0, name, [motif, rim, body, fl, halo], ornament_ks(pos, t_in, t_out), ip=t_in, op=min(LOOP, t_out + 13)))

# ---- fine twinkle star (long thin rays)
def twinkle(pos, t_in, t_out, size, phase):
    r, k = size, size * 0.12
    star = {"c": True, "v": [[0, -r], [k, -k], [r, 0], [k, k], [0, r], [-k, k], [-r, 0], [-k, -k]],
            "i": [[0, 0]] * 8, "o": [[0, 0]] * 8}
    g_ = group([sh(star), fill(IVORY)], "star")
    g_["it"][-1]["s"] = pulse(t_in, t_out, 18, 35, 100, 2, phase)
    add(layer(0, "twinkle", [g_, group([ell(r * 1.6, r * 1.6), radial(GOLD, r * 0.8, 0.6)], "glow")],
              ornament_ks(pos, t_in, t_out, drift=(0, 0)), ip=t_in, op=min(LOOP, t_out + 13)))

# ---- gold dust drifting up through the whole loop (seamless)
def gold_dust(count):
    for n in range(count):
        P = rng.choice([60, 90]); phase = rng.uniform(0, P)
        x0, y0 = rng.uniform(6, W - 6), rng.uniform(30, 72); r = rng.uniform(0.9, 1.6); rise = rng.uniform(14, 24)
        sway = rng.uniform(-4, 4)
        start = phase - P
        while start < LOOP:
            pk = [(start, [x0, y0, 0]), (start + P, [x0 + sway, y0 - rise, 0])]
            add(layer(0, "dust", [group([ell(r, r), fill(rng.choice([GOLD, IVORY]))], "d")],
                      ks(anim(pk, 3, LIN, spatial=True),
                         o=anim([(start, [0]), (start + P * 0.25, [70]), (start + P * 0.7, [70]), (start + P, [0])], 1, SMOOTH)),
                      ip=max(0, int(start)), op=min(LOOP, int(start + P) + 1)))
            start += P

# ---------------------------------------------------------------- assemble (first added = top-most)
A_in, A_out, B_in, B_out = PH["A"]["in"], PH["A"]["out"], PH["B"]["in"], PH["B"]["out"]

# Phrase A: phuljhari flanking "Diwali"
phuljhari((64, 47), (40, 70), A_in + 10, A_out, "phuljhari left")
phuljhari((311, 47), (335, 70), A_in + 14, A_out, "phuljhari right")
for i, (p, sz) in enumerate([((28, 18), 5), ((349, 14), 4.5), ((86, 62), 3.5), ((290, 63), 3.5)]):
    twinkle(p, A_in + 16 + i * 3, A_out, sz, i * 4)

# Phrase B: diyas flanking "with"
diya((92, 30), B_in + 4, B_out, "diya left")
diya((283, 30), B_in + 8, B_out, "diya right")
for i, (p, sz) in enumerate([((40, 14), 5), ((338, 12), 4.5), ((22, 52), 3.5), ((354, 50), 3.5)]):
    twinkle(p, B_in + 14 + i * 3, B_out, sz, i * 4)

for key in ("A", "B"):
    for line_no, (text, base, style) in enumerate(PHRASES[key]):
        glyphs = layout(deco, text, SIZE, TRACK, base, override=OVR)
        xs = [g["x"] for g in glyphs]
        for g in glyphs:
            add(letter(g, PH[key], style, line_no, min(xs), max(xs) - min(xs)))

gold_dust(18)

# warm glow behind the type (bottom-most)
glow_t = tr(); glow_t["s"] = static([100, 34])
glow = {"ty": "gr", "nm": "glow", "it": [ell(360, 360), radial("#FF9A3C", 180), glow_t]}
add(layer(0, "warm glow", [glow], ks(static([W / 2, H / 2, 0]),
          o=anim([(0, [0]), (24, [38]), (A_out + 8, [38]), (B_in, [14]), (B_in + 20, [38]), (B_out + 8, [38]), (LOOP, [0])], 1, SMOOTH))))

for n, l in enumerate(layers): l["ind"] = n + 1
doc = {"v": "5.7.4", "fr": FPS, "ip": 0, "op": LOOP, "w": W, "h": H, "nm": "hellotunes-text-375x70",
       "ddd": 0, "assets": [], "layers": layers, "markers": []}
out = os.path.join(ROOT, "lottie", "hellotunes-text-375x70.json")
with open(out, "w") as f: json.dump(doc, f, separators=(",", ":"))
print(f"{out}: {len(layers)} vector layers, {LOOP} frames @ {FPS}fps, {os.path.getsize(out) / 1e3:.0f} KB, text {SIZE}px Cinzel Decorative")
