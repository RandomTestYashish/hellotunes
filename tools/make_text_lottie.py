#!/usr/bin/env python3
"""Vector Lottie for the 375x70 text slot: "Celebrate Diwali / with Hellotunes"
with a party animation (letter pop-in, shimmer, hops, confetti, sparkles).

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
def anim(keys, n, easing=None, spatial=False):
    """keys: list of (frame, value list). easing: per-segment tuple or None (smooth)."""
    keys = sorted(keys, key=lambda k: k[0]); out = []
    for j, (t, v) in enumerate(keys):
        k = {"t": round(t, 3), "s": v}
        if j < len(keys) - 1:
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
cinzel, poppins = Face("CinzelDecorative-Bold.ttf"), Face("Poppins-SemiBold.ttf")
size1, track1 = 29, 0.6
while cinzel.width("Celebrate Diwali", size1, track1) > 339: size1 -= 0.5
L1 = layout(cinzel, "Celebrate Diwali", size1, track1, baseline=38)
L2 = layout(poppins, "with Hellotunes", 13.5, 1.4, baseline=60)
CAP = size1 * 0.72

layers = []
add = lambda l: layers.append(l)

# timeline (frames)
INTRO1, STEP1 = 4, 2.2          # line 1 pop-in
INTRO2, STEP2 = 38, 1.3          # line 2 slide-in
SHINE = (60, 86)                 # gold shimmer sweep
HOPS = [92, 128]                 # party wave hops
OUT = 166                        # outro start (loop resets at 180)

GOLD = [(0, "#FFF6D6"), (0.35, "#FFD978"), (0.7, "#F2A93B"), (1, "#B8640F")]

def letter1(i, g):
    t0 = INTRO1 + i * STEP1
    x, y = g["x"], g["y"]
    rot0 = rng.choice([-1, 1]) * rng.uniform(12, 28)
    # position: drop in from below, party hops, outro float
    pk = [(t0, [x, y + 22, 0]), (t0 + 7, [x, y - 7, 0]), (t0 + 12, [x, y + 1.5, 0]), (t0 + 16, [x, y, 0])]
    for h in HOPS:
        th = h + i * 1.6
        pk += [(th, [x, y, 0]), (th + 5, [x, y - 6, 0]), (th + 10, [x, y + 1, 0]), (th + 13, [x, y, 0])]
    to = OUT + i * 0.6
    pk += [(to, [x, y, 0]), (to + 9, [x, y - 10, 0])]
    sk = [(t0, [0, 0, 100]), (t0 + 7, [122, 122, 100]), (t0 + 12, [94, 94, 100]), (t0 + 16, [100, 100, 100]),
          (to, [100, 100, 100]), (to + 9, [40, 40, 100])]
    rk = [(t0, [rot0]), (t0 + 10, [-rot0 * 0.15]), (t0 + 16, [0]), (to, [0]), (to + 9, [rot0 * 0.5])]
    ok = [(t0, [0]), (t0 + 4, [100]), (to, [100]), (to + 9, [0])]
    adv = g["adv"]
    # shine: a white glint ripples across the letters, left to right
    ts = SHINE[0] + i * 1.5
    shine = {"ty": "fl", "c": static(rgb("#FFFFFF") + [1]), "r": 1, "nm": "shine",
             "o": anim([(0, [0]), (ts, [0]), (ts + 3, [70]), (ts + 8, [0])], 1)}
    shapes = [
        group(path_items(g["paths"]) + [grad([(0, "#FFFFFF"), (1, "#FFFFFF")], static([0, 0]), static([1, 0]),
              opac=[[0, 0], [1, 0]])], "pad"),           # keeps bbox stable
        group(path_items(g["paths"]) + [shine], "shine"),
        group(path_items(g["paths"]) + [stroke("#7A3A0A", 0.7), grad(GOLD, static([0, -CAP - 2]), static([0, 2]))], "gold"),
        group(path_items(g["paths"]) + [fill("#2B0507", 75)], "shadow", p=(1.2, 2)),
        group(path_items(g["paths"]) + [stroke("#FFB347", 5, 18)], "glow"),
    ]
    shapes = shapes[1:]                                 # drop pad group
    return layer(0, f"L1 {g['ch']}", shapes,
                 ks(anim(pk, 3, spatial=True), anim(sk, 3), anim(rk, 1), anim(ok, 1)))

def letter2(i, g, hello):
    t0 = INTRO2 + i * STEP2
    x, y = g["x"], g["y"]
    to = OUT + 4
    pk = [(t0, [x, y + 9, 0]), (t0 + 8, [x, y, 0]), (to, [x, y, 0]), (to + 8, [x, y + 6, 0])]
    ok = [(t0, [0]), (t0 + 6, [100]), (to, [100]), (to + 8, [0])]
    col = "#FFD166" if hello else "#FFE7C4"
    shapes = [group(path_items(g["paths"]) + [fill(col)], "txt"),
              group(path_items(g["paths"]) + [fill("#2B0507", 70)], "shadow", p=(0.8, 1.2))]
    return layer(0, f"L2 {g['ch']}", shapes, ks(anim(pk, 3, spatial=True), o=anim(ok, 1)))

# sparkles (top-most)
def star_path(r):
    k = r * 0.18
    return {"c": True, "v": [[0, -r], [r, 0], [0, r], [-r, 0]],
            "i": [[-k, 0], [0, -k], [k, 0], [0, k]], "o": [[0, k], [-k, 0], [0, -k], [k, 0]]}
SPARK_T = [30, 44, 58, 70, 84, 96, 108, 118, 132, 146, 156, 18, 64, 124]
for n, t in enumerate(SPARK_T):
    sx, sy = rng.uniform(14, W - 14), rng.choice([rng.uniform(5, 16), rng.uniform(44, 66)])
    r = rng.uniform(3.5, 6.5)
    sh = [group([{"ty": "sh", "ks": static(star_path(r)), "nm": "star"}, fill("#FFFFFF")], "core"),
          group([{"ty": "el", "p": static([0, 0]), "s": static([r * 2.6, r * 2.6]), "nm": "halo"}, fill("#FFD27A", 30)], "halo")]
    add(layer(0, f"sparkle {n}", sh, ks(static([sx, sy, 0]),
              anim([(t, [0, 0, 100]), (t + 6, [100, 100, 100]), (t + 13, [0, 0, 100])], 3),
              anim([(t, [0]), (t + 13, [90])], 1, LIN)), ip=t, op=t + 14))

# confetti
CONF = ["#FFD166", "#FF5FA2", "#34D1FF", "#7BE07B", "#FFFFFF", "#FF8A2A", "#B48CFF"]
def confetti_burst(t0, origins, count):
    for n in range(count):
        ox, oy, dirx = origins[n % len(origins)]
        ang = math.radians(rng.uniform(55, 85)); sp = rng.uniform(3.2, 5.2)
        vx, vy = dirx * math.cos(ang) * sp, -math.sin(ang) * sp
        x, y = ox, oy; life = rng.randint(34, 48); pk, sk = [], []
        spin = rng.uniform(-24, 24); flip = rng.uniform(0.25, 0.5)
        for f in range(0, life + 1, 2):
            pk.append((t0 + f, [round(x, 2), round(y, 2), 0]))
            sk.append((t0 + f, [round(100 * math.cos(f * flip), 1), 100, 100]))
            for _ in range(2):
                vx *= 0.965; vy = vy * 0.965 + 0.16; x += vx; y += vy
        w, h = (rng.uniform(3, 4.5), rng.uniform(6, 8)) if rng.random() < 0.7 else (3.6, 3.6)
        shape = {"ty": "rc", "p": static([0, 0]), "s": static([w, h]), "r": static(1 if w != h else 1.8), "nm": "bit"}
        c = rng.choice(CONF)
        add(layer(0, "confetti", [group([shape, fill(c)], "c")],
                  ks(anim(pk, 3, LIN, spatial=True), anim(sk, 3, LIN), anim([(t0, [0]), (t0 + life, [spin * life])], 1, LIN),
                     anim([(t0, [100]), (t0 + life - 8, [100]), (t0 + life, [0])], 1, LIN)),
                  ip=t0, op=t0 + life))

confetti_burst(INTRO1 + len(L1) * STEP1 + 4, [(8, 72, 1), (W - 8, 72, -1)], 40)
confetti_burst(HOPS[1] - 4, [(W * 0.25, 74, 1), (W * 0.75, 74, -1), (8, 72, 1), (W - 8, 72, -1)], 32)

for i, g in enumerate(L1): add(letter1(i, g))
hello_start = len("with")                  # letters after "with" are Hellotunes
for i, g in enumerate(L2): add(letter2(i, g, i >= hello_start))

# warm glow behind text (bottom-most)
glow_t = tr(); glow_t["s"] = static([100, 22])
glow = {"ty": "gr", "nm": "glow", "it": [
    {"ty": "el", "p": static([0, 0]), "s": static([320, 320]), "nm": "e"},
    {"ty": "gf", "o": static(100), "r": 1, "t": 2, "nm": "radial", "s": static([0, 0]), "e": static([160, 0]),
     "h": static(0), "a": static(0),
     "g": {"p": 2, "k": static([0] + rgb("#FF9A3C") + [1] + rgb("#FF9A3C") + [0, 1, 1, 0])}},
    glow_t]}
glow_ks = ks(static([W / 2, 32, 0]), anim([(0, [60, 60, 100]), (INTRO1 + 20, [100, 100, 100]), (OUT, [100, 100, 100]), (LOOP, [60, 60, 100])], 3),
             o=anim([(0, [0]), (INTRO1 + 20, [45]), (90, [60]), (OUT, [45]), (LOOP, [0])], 1))
gl = layer(0, "warm glow", [glow], glow_ks)
gl["ef"] = []
add(gl)

for n, l in enumerate(layers): l["ind"] = n + 1
doc = {"v": "5.7.4", "fr": FPS, "ip": 0, "op": LOOP, "w": W, "h": H, "nm": "hellotunes-text-375x70",
       "ddd": 0, "assets": [], "layers": layers, "markers": []}
out = os.path.join(ROOT, "lottie", "hellotunes-text-375x70.json")
with open(out, "w") as f: json.dump(doc, f, separators=(",", ":"))
print(f"{out}: {len(layers)} vector layers, {LOOP} frames @ {FPS}fps, {os.path.getsize(out) / 1e3:.0f} KB, line1 {size1}px")
