#!/usr/bin/env python3
"""Vector Lottie for the 375x70 text slot (Yatra One, 50px, two lines).
"Celebrate / Diwali" with phuljhari sparklers + diyas, then "with / Hellotunes"
with anar fountains + diyas. Letters rise in, glint, pulse and fly out together
with their Diwali elements.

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

def layout(face, text, size, track, baseline, cx=W / 2):
    total = face.width(text, size, track); x = cx - total / 2; out = []
    for ch in text:
        paths, adv = face.glyph(ch, size)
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
yatra = Face("YatraOne-Regular.ttf")

# Two phrases take turns, each on TWO lines at exactly 50px (user spec).
# Yatra One at 50px: 35.5px above baseline, 1.5px below -> 37px per line; lines overlap 4px to fit 70px.
SIZE = 50
CAP = 35.5
Y1, Y2 = 36, 68                    # 50px x 2 lines in 70px: ~2px line overlap, ~1px outline trim at edges
PHRASES = {
    "A": [("Celebrate", Y1, "cream"), ("Diwali", Y2, "gold")],
    "B": [("with", Y1, "cream"), ("Hellotunes", Y2, "gold")],
}
FILLS = {
    "gold":  [(0, "#FFFBE0"), (0.3, "#FFE27A"), (0.65, "#FFB326"), (1, "#E8700F")],
    "cream": [(0, "#FFFFFF"), (0.6, "#FFF1D6"), (1, "#FFD9A0")],
}
# timeline (frames @30fps, 180 = 6s loop)
PH = {"A": {"in": 4, "out": 80, "glint": 44, "pulse": 58},
      "B": {"in": 94, "out": 166, "glint": 128, "pulse": 142}}
STEP = 2.0

layers = []
add = lambda l: layers.append(l)

def letter(i, g, ph, style):
    t0 = ph["in"] + i * STEP
    x, y = g["x"], g["y"]
    rot0 = rng.choice([-1, 1]) * rng.uniform(6, 14)
    tp, to = ph["pulse"] + i * 1.2, ph["out"] + i * 0.8
    pk = [(t0, [x, y + 38, 0]), (t0 + 8, [x, y - 2, 0]), (t0 + 12, [x, y, 0]), (to, [x, y, 0]), (to + 9, [x, y - 30, 0])]
    sk = [(t0, [60, 60, 100]), (t0 + 8, [108, 108, 100]), (t0 + 12, [100, 100, 100]),
          (tp, [100, 100, 100]), (tp + 4, [109, 109, 100]), (tp + 9, [100, 100, 100]),
          (to, [100, 100, 100]), (to + 9, [80, 80, 100])]
    rk = [(t0, [rot0]), (t0 + 12, [0]), (to, [0]), (to + 9, [-rot0])]
    ok = [(t0, [0]), (t0 + 5, [100]), (to, [100]), (to + 8, [0])]
    tg = ph["glint"] + i * 1.4
    shine = {"ty": "fl", "c": static(rgb("#FFFFFF") + [1]), "r": 1, "nm": "shine",
             "o": anim([(0, [0]), (tg, [0]), (tg + 3, [75]), (tg + 8, [0])], 1)}
    shapes = [
        group(path_items(g["paths"]) + [shine], "shine"),
        group(path_items(g["paths"]) + [grad(FILLS[style], static([0, -CAP]), static([0, 1]))], "fill"),
        group(path_items(g["paths"]) + [stroke("#3A0508", 3.2)], "outline"),
        group(path_items(g["paths"]) + [fill("#1A0204", 80)], "shadow", p=(1, 1.4)),
        group(path_items(g["paths"]) + [stroke("#FFA53A", 8, 22)], "glow"),
    ]
    return layer(0, g["ch"], shapes, ks(anim(pk, 3, spatial=True), anim(sk, 3), anim(rk, 1), anim(ok, 1)),
                 ip=max(0, int(t0) - 1), op=min(LOOP, int(to + 10)))

def pop_ks(pos, t_in, t_out, enter_dx=0, sway=0, anchor=(0, 0)):
    x, y = pos
    p = anim([(t_in, [x + enter_dx, y + 10, 0]), (t_in + 10, [x, y, 0]), (t_out, [x, y, 0]), (t_out + 9, [x + enter_dx, y + 6, 0])], 3, spatial=True)
    s = anim([(t_in, [0, 0, 100]), (t_in + 8, [112, 112, 100]), (t_in + 12, [100, 100, 100]), (t_out, [100, 100, 100]), (t_out + 9, [0, 0, 100])], 3)
    r = static(0)
    if sway:
        rk = [(t_in, [0])]
        f = t_in + 12
        while f < t_out - 6:
            rk.append((f, [sway])); rk.append((f + 9, [-sway])); f += 18
        rk.append((t_out, [0]))
        r = anim(rk, 1)
    o = anim([(t_in, [0]), (t_in + 4, [100]), (t_out + 5, [100]), (t_out + 9, [0])], 1)
    return ks(p, s, r, o, a=(anchor[0], anchor[1], 0))

def radial(hexc, r, a0=1.0):
    return {"ty": "gf", "o": static(100), "r": 1, "t": 2, "nm": "radial", "s": static([0, 0]), "e": static([r, 0]),
            "h": static(0), "a": static(0), "g": {"p": 2, "k": static([0] + rgb(hexc) + [1] + rgb(hexc) + [0, a0, 1, 0])}}
def line_path(x0, y0, x1, y1): return {"c": False, "v": [[x0, y0], [x1, y1]], "i": [[0, 0], [0, 0]], "o": [[0, 0], [0, 0]]}
def ell(w, h, p=(0, 0)): return {"ty": "el", "p": static(list(p)), "s": static([w, h]), "nm": "el"}

# ---- phuljhari (sparkler): stick + crackling spark star at the tip
def sparkler(tip, stick_dir, t_in, t_out, name):
    tx, ty = tip; dx, dy = stick_dir
    stick = group([{"ty": "sh", "ks": static(line_path(0, 0, dx * 30, dy * 30)), "nm": "s"}, stroke("#9A9A9A", 1.6)], "stick")
    coat = group([{"ty": "sh", "ks": static(line_path(0, 0, dx * 9, dy * 9)), "nm": "c"}, stroke("#4A2A1A", 2.6)], "coat")
    glow = group([ell(34, 34), radial("#FFE9A0", 17)], "glow")
    glow["it"][-1]["o"] = anim([(t, [rng.choice([55, 75, 95])]) for t in range(t_in, t_out + 1, 2)], 1, hold=True)
    core = group([ell(4.5, 4.5), fill("#FFFFFF")], "core")
    spark_groups = []
    for k, (r0, r1, col, wdt) in enumerate([(3, 15, "#FFF7D0", 1.1), (5, 12, "#FFC94A", 1.0), (4, 17, "#FF9EC7", 0.8)]):
        n = 9
        items = []
        for j in range(n):
            a = j / n * math.tau + rng.uniform(-0.2, 0.2); rr = r1 * rng.uniform(0.6, 1)
            items.append({"ty": "sh", "ks": static(line_path(math.cos(a) * r0, math.sin(a) * r0, math.cos(a) * rr, math.sin(a) * rr)), "nm": "l"})
            # little fork at the end of some sparks
            if j % 3 == 0:
                b = a + 0.5
                items.append({"ty": "sh", "ks": static(line_path(math.cos(a) * rr * 0.75, math.sin(a) * rr * 0.75,
                              math.cos(a) * rr * 0.75 + math.cos(b) * 4, math.sin(a) * rr * 0.75 + math.sin(b) * 4)), "nm": "f"})
        gr = group(items + [stroke(col, wdt)], f"sparks{k}")
        t = gr["it"][-1]
        t["r"] = anim([(f, [rng.uniform(0, 360)]) for f in range(t_in, t_out + 1, 2)], 1, hold=True)
        t["o"] = anim([(f, [rng.choice([0, 60, 100, 100])]) for f in range(t_in, t_out + 1, 2)], 1, hold=True)
        t["s"] = anim([(f, [s_, s_]) for f in range(t_in, t_out + 1, 2) for s_ in [rng.uniform(80, 120)]], 2, hold=True)
        spark_groups.append(gr)
    shapes = spark_groups + [core, coat, stick, glow]
    # anchor at the stick's bottom end so the sparkler sways from the hand
    anchor = (dx * 30, dy * 30)
    add(layer(0, name, shapes, pop_ks((tx + dx * 30, ty + dy * 30), t_in, t_out, enter_dx=-18 if dx < 0 else 18, sway=7, anchor=anchor),
              ip=t_in, op=min(LOOP, t_out + 10)))

# ---- diya with flickering flame
def diya(pos, t_in, t_out, name, scale=1.0):
    s_ = scale
    bowl = {"c": True, "v": [[-13 * s_, -2 * s_], [13 * s_, -3.5 * s_], [0, 7 * s_]],
            "i": [[0, 0], [0, 0], [9 * s_, 0]], "o": [[0, 0], [-2 * s_, 7 * s_], [-9 * s_, 0]]}
    flame_shape = {"c": True, "v": [[8 * s_, -4 * s_], [9 * s_, -17 * s_]],
                   "i": [[-3.5 * s_, 0], [-4.5 * s_, 7 * s_]], "o": [[3.5 * s_, 0], [4.5 * s_, 7 * s_]]}
    flame_shape = {"c": True, "v": [[8 * s_, -4 * s_], [9 * s_, -17 * s_]],
                   "i": [[-4.5 * s_, 7 * s_], [0, 0]], "o": [[0, 0], [4.8 * s_, 8 * s_]]}
    flame_shape = {"c": True, "v": [[8 * s_, -4 * s_], [6 * s_, -9 * s_], [9 * s_, -18 * s_], [11 * s_, -9 * s_]],
                   "i": [[2 * s_, 0], [0, 3 * s_], [0, 0], [1 * s_, -4 * s_]], "o": [[-2 * s_, 0], [1 * s_, -4 * s_], [0, 0], [0, 3 * s_]]}
    fl = group([{"ty": "sh", "ks": static(flame_shape), "nm": "f"},
                grad([(0, "#FFFFFF"), (0.35, "#FFE066"), (1, "#FF6A13")], static([9 * s_, -18 * s_]), static([8 * s_, -4 * s_]))], "flame")
    ftr = fl["it"][-1]
    ftr["a"] = static([8 * s_, -4 * s_]); ftr["p"] = static([8 * s_, -4 * s_])
    ftr["s"] = anim([(f, [rng.uniform(88, 104), rng.uniform(85, 118)]) for f in range(t_in, t_out + 1, 3)], 2, hold=True)
    halo = group([ell(30 * s_, 30 * s_, (8 * s_, -10 * s_)), radial("#FFB347", 15 * s_, 0.75)], "halo")
    rim = group([{"ty": "sh", "ks": static(line_path(-12 * s_, -2.3 * s_, 12.5 * s_, -3.6 * s_)), "nm": "r"}, stroke("#FFE08A", 1.4 * s_)], "rim")
    body = group([{"ty": "sh", "ks": static(bowl), "nm": "b"},
                  grad([(0, "#FFB347"), (0.5, "#D2601A"), (1, "#7A2A08")], static([0, -3 * s_]), static([0, 7 * s_])),
                  stroke("#3A0508", 1.2)], "bowl")
    dots = group([ell(1.6 * s_, 1.6 * s_, (k * 5 * s_, 1.5 * s_)) for k in (-1, 0, 1)] + [fill("#FFE3A0")], "dots")
    add(layer(0, name, [dots, rim, body, fl, halo], pop_ks(pos, t_in, t_out), ip=t_in, op=min(LOOP, t_out + 10)))

# ---- anar (flower-pot) fountain
def anar(base, t_in, t_out, name):
    bx, by = base
    cone = {"c": True, "v": [[-8, 0], [8, 0], [3.5, -15], [-3.5, -15]], "i": [[0, 0]] * 4, "o": [[0, 0]] * 4}
    stripes = [group([{"ty": "sh", "ks": static(line_path(-7 + k * 0.9, -3 - k * 4, 7 - k * 0.9, -3 - k * 4)), "nm": "st"},
                      stroke("#FFE08A", 1.2)], "stripe") for k in range(3)]
    body = group([{"ty": "sh", "ks": static(cone), "nm": "c"},
                  grad([(0, "#2EC4B6"), (1, "#136F63")], static([-8, 0]), static([8, 0])), stroke("#0B3D36", 1)], "cone")
    mouth = group([ell(22, 22, (0, -16)), radial("#FFE9A0", 11)], "mouth")
    add(layer(0, name, stripes + [body, mouth], pop_ks((bx, by), t_in, t_out), ip=t_in, op=min(LOOP, t_out + 10)))
    # fountain sparks
    cols = ["#FFFFFF", "#FFE066", "#FFB347", "#FF7EB6"]
    f = t_in + 8
    while f < t_out - 4:
        vx, vy, life = rng.uniform(-1.3, 1.3), rng.uniform(-3.9, -3.0), rng.randint(13, 18)
        pk = []
        for k in range(0, life + 1, 2):
            pk.append((f + k, [round(bx + vx * k, 2), round(by - 16 + vy * k + 0.2 * k * k, 2), 0]))
        r = rng.uniform(1.4, 2.2)
        add(layer(0, "spark", [group([ell(r, r), fill(rng.choice(cols))], "p")],
                  ks(anim(pk, 3, LIN, spatial=True), o=anim([(f, [100]), (f + life - 5, [100]), (f + life, [0])], 1, LIN)),
                  ip=int(f), op=min(LOOP, int(f + life))))
        f += 1.4

# sparkles (stars) around each phrase
def star_path(r):
    k = r * 0.18
    return {"c": True, "v": [[0, -r], [r, 0], [0, r], [-r, 0]],
            "i": [[-k, 0], [0, -k], [k, 0], [0, k]], "o": [[0, k], [-k, 0], [0, -k], [k, 0]]}
def sparkle(t, x, y, r):
    sh = [group([{"ty": "sh", "ks": static(star_path(r)), "nm": "star"}, fill("#FFFFFF")], "core"),
          group([ell(r * 2.6, r * 2.6), fill("#FFD27A", 30)], "halo")]
    add(layer(0, "sparkle", sh, ks(static([x, y, 0]),
              anim([(t, [0, 0, 100]), (t + 6, [100, 100, 100]), (t + 13, [0, 0, 100])], 3),
              anim([(t, [0]), (t + 13, [90])], 1, LIN)), ip=t, op=min(LOOP, t + 14)))

# ---------------------------------------------------------------- assemble (first added = top)
A_in, A_out, B_in, B_out = PH["A"]["in"], PH["A"]["out"], PH["B"]["in"], PH["B"]["out"]
for t in [30, 42, 56, 70, 120, 134, 150, 160]:
    sparkle(t, rng.choice([rng.uniform(70, 110), rng.uniform(265, 305)]), rng.uniform(6, 64), rng.uniform(3, 5))

# Phrase A elements: phuljhari on both sides, diyas beside "Diwali"
sparkler((40, 22), (-0.45, 1), A_in + 6, A_out, "phuljhari L")
sparkler((335, 22), (0.45, 1), A_in + 10, A_out, "phuljhari R")
diya((94, 62), A_in + 18, A_out, "diya A L", 0.9)
diya((281, 62), A_in + 22, A_out, "diya A R", 0.9)

# Phrase B elements: anar fountains in bottom corners, diyas beside "with"
anar((28, 70), B_in + 6, B_out, "anar L")
anar((347, 70), B_in + 10, B_out, "anar R")
diya((112, 30), B_in + 4, B_out, "diya B L", 0.9)
diya((263, 30), B_in + 8, B_out, "diya B R", 0.9)

idx = 0
for key in ("A", "B"):
    for text, base, style in PHRASES[key]:
        for g in layout(yatra, text, SIZE, 0, base):
            add(letter(idx, g, PH[key], style)); idx += 1
    idx = 0

# warm glow behind everything (bottom-most), dips between phrases
glow_t = tr(); glow_t["s"] = static([100, 30])
glow = {"ty": "gr", "nm": "glow", "it": [ell(340, 340), radial("#FF9A3C", 170), glow_t]}
add(layer(0, "warm glow", [glow], ks(static([W / 2, H / 2, 0]),
          o=anim([(0, [0]), (20, [50]), (A_out, [50]), (B_in - 4, [12]), (B_in + 16, [50]), (B_out, [50]), (LOOP, [0])], 1))))

for n, l in enumerate(layers): l["ind"] = n + 1
doc = {"v": "5.7.4", "fr": FPS, "ip": 0, "op": LOOP, "w": W, "h": H, "nm": "hellotunes-text-375x70",
       "ddd": 0, "assets": [], "layers": layers, "markers": []}
out = os.path.join(ROOT, "lottie", "hellotunes-text-375x70.json")
with open(out, "w") as f: json.dump(doc, f, separators=(",", ":"))
print(f"{out}: {len(layers)} vector layers, {LOOP} frames @ {FPS}fps, {os.path.getsize(out) / 1e3:.0f} KB, text {SIZE}px Yatra One")
