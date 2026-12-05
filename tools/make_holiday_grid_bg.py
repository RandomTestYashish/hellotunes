#!/usr/bin/env python3
"""Holiday "Twinkle Grid" background, concept "Midnight Gala" (375x353): Christmas + New Year, classy.

Same fine Blinking-Squares grid as the Christmas Twinkle Grid (104 cells across, ~2.2 px squares), but a restrained
premium palette: midnight navy sky, champagne gold, ivory, with only a touch of ruby and emerald.
  * two pixel firework bursts (New Year) in champagne/ivory between the nav buttons + small distant bursts
  * a small glowing 8-point pixel star (Christmas) top centre
  * sparse twinkling starfield, light pixel snowfall low down; the 375x70 title slot stays calm
  * ending: a champagne pixel light string just below the album titles + the pixel snowbank into the white page

Writes lottie/holiday-grid/bg-375x353.json (vector source; tools/build.py renders it to the HD still and ships a
static BG Lottie).  Run from repo root:  python3 tools/make_holiday_grid_bg.py
"""
import json, math, os, random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS, LOOP = 375, 353, 30, 180
GRID, SQ = 104, 0.6
CELL = W / GRID                        # 3.6 px
SIDE = CELL * SQ                       # ~2.2 px squares
COLS, ROWS = GRID, int(math.ceil(H / CELL))
MIN_B, PHASES = 0.55, 8
SLOT_Y0, SLOT_Y1 = 88, 166             # 375x70 title slot (+margin)
TITLE_Y0, TITLE_Y1 = 282, 316          # album-title row
EDGE = 350                             # white page below the pixel lights + snowbank
rng = random.Random(2027)

def rgb(h): h = h.lstrip("#"); return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)] + [1]
static = lambda v: {"a": 0, "k": v}
def ease(): return {"o": {"x": [0.45], "y": [0]}, "i": {"x": [0.55], "y": [1]}}
tr0 = {"ty": "tr", "p": static([0, 0]), "a": static([0, 0]), "s": static([100, 100]), "r": static(0), "o": static(100), "sk": static(0), "sa": static(0), "nm": "t"}

# ---------------------------------------------------------------- pixel mosaics
def star_cells(cx, cy, R):
    out = {}
    for dc in range(-R, R + 1):
        for dr in range(-R, R + 1):
            a = math.atan2(dr, dc); d = math.hypot(dc, dr)
            ray = R * (0.38 + 0.62 * abs(math.cos(4 * a)) ** 6)
            if d <= ray: out[(cx + dc, cy + dr)] = "S" if d > R * 0.25 else "O"
    return out

MOSAIC = {}
MOSAIC.update(star_cells(52, 7, 5))                      # Christmas star, top centre (x~187)
for r in range(0, 2): MOSAIC[(52, r)] = "T"
def near_mosaic(c, r): return any((c + dc, r + dr) in MOSAIC for dc in (-2, -1, 0, 1, 2) for dr in (-2, -1, 0, 1, 2))
MOS_COL = {"S": ["#E9C77B", "#F6E3B4"], "O": ["#FFFFFF"], "T": ["#8A7448"]}

cells = []
taken = set()
def put(c, r, col, ph, b, kind):
    if (c, r) in taken or c < 0 or c >= COLS or r < 0: return
    taken.add((c, r)); cells.append(((c + 0.5) * CELL, (r + 0.5) * CELL, col, ph, b, kind))

for (c, r), ch in MOSAIC.items():
    put(c, r, rng.choice(MOS_COL[ch]), rng.randrange(PHASES), 1.0, "star" if ch in "SO" else "solid")

def burst(cx, cy, R, rays, cols, tip, dim=1.0):
    """pixel firework: rays of squares with a little gravity droop, ivory core -> champagne -> tip colour."""
    put(int(cx / CELL), int(cy / CELL), "#FFFFFF", 0, 1.0 * dim, "light")
    for k in range(rays):
        a = 2 * math.pi * k / rays + rng.uniform(-0.08, 0.08)
        rr = R * rng.uniform(0.8, 1.05); r = 7.0
        while r <= rr:
            f = r / rr
            x = cx + math.cos(a) * r; y = cy + math.sin(a) * r + 0.012 * r * r
            if rng.random() < (0.55 + 0.45 * min(1, f * 1.6)) * (1.0 - 0.25 * f):
                col = "#FFF8EA" if f < 0.3 else (rng.choice(cols) if f < 0.82 else tip)
                kind = "light" if f > 0.8 else "star"
                put(int(x / CELL), int(y / CELL), col, rng.randrange(PHASES), dim * (1 - 0.3 * f), kind)
            r += CELL * 0.95

GOLDS = ["#E9C77B", "#F6E3B4", "#D4AF5F"]
burst(100, 40, 32, 16, GOLDS, "#F2B8A0")                # rose-gold tips
burst(276, 36, 28, 14, GOLDS, "#FFF8EA")
burst(150, 66, 8, 9, GOLDS, "#E9C77B", 0.6)               # small distant bursts
burst(234, 62, 10, 10, ["#F6E3B4"], "#C2334D", 0.65)      # one ruby-tipped accent

for r in range(ROWS):
    for c in range(COLS):
        x, y = (c + 0.5) * CELL, (r + 0.5) * CELL
        if y > H or (c, r) in taken or near_mosaic(c, r): continue
        if TITLE_Y0 < y < TITLE_Y1 or y >= TITLE_Y1: continue
        if y < 44 and (x < 70 or x > 300): continue                       # clock + status icons stay clean
        in_slot = SLOT_Y0 < y < SLOT_Y1
        p_star = 0.03 * math.exp(-y / 120) + 0.004
        if in_slot: p_star *= 0.25
        if rng.random() < p_star:
            put(c, r, rng.choice(["#FFF8EA", "#F6E3B4", "#E9C77B", "#CFD8F0"]), rng.randrange(PHASES), rng.uniform(0.45, 1), "twinkle"); continue
        if y > 170 and rng.random() < 0.016:                                # gentle pixel snowfall low down
            put(c, r, rng.choice(["#FFFFFF", "#E6ECF8"]), rng.randrange(PHASES), rng.uniform(0.35, 0.8), "twinkle")

for sx, sy in [(30, 70), (344, 74), (24, 150), (352, 138), (118, 176), (262, 172)]:      # a few cross-stars
    for dx, dy in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]:
        put(int(sx / CELL) + dx, int(sy / CELL) + dy, "#FFFFFF" if (dx, dy) == (0, 0) else "#F6E3B4", 0, 1 if (dx, dy) == (0, 0) else 0.55, "light")

# ---------------------------------------------------------------- the ending: champagne light string + snowbank
def snap(v): return (int(v / CELL) + 0.5) * CELL
wire_y = lambda x: 317 + 3.2 * (1 - math.cos(2 * math.pi * x / 125))
for c in range(COLS):
    x = (c + 0.5) * CELL
    cells.append((x, snap(wire_y(x)), "#4A5470", 0, 1, "solid"))
BULBS = [("#FFF3CF", "#D9B66A"), ("#E9C77B", "#A8823C"), ("#FFF3CF", "#D9B66A"), ("#C2334D", "#7A1428"),
         ("#E9C77B", "#A8823C"), ("#FFF3CF", "#D9B66A"), ("#2E9C6E", "#17573D")]
BULB = [".C.", "XHX", "XXX", "XXD", ".X."]
for i, bx_ in enumerate(range(10, W, 21)):
    c0 = int(bx_ / CELL); r0 = int(wire_y(bx_) / CELL) + 1
    lit, dark = BULBS[i % len(BULBS)]
    for rr, row in enumerate(BULB):
        for cc, ch in enumerate(row):
            if ch == ".": continue
            x, y = (c0 - 1 + cc + 0.5) * CELL, (r0 + rr + 0.5) * CELL
            col = {"C": "#B9A57A", "H": "#FFFFFF", "X": lit, "D": dark}[ch]
            cells.append((x, y, col, i % PHASES, 1.0, "solid" if ch == "C" else "bulb"))
for c in range(COLS):
    x = (c + 0.5) * CELL
    top = EDGE - 3 - 4 * (0.5 + 0.5 * math.sin(x / 19)) - 2.5 * (0.5 + 0.5 * math.sin(x / 7.3 + 1))
    for r in range(int(top / CELL), int(EDGE / CELL) + 1):
        y = (r + 0.5) * CELL
        cells.append((x, y, "#FFFFFF" if y > top + CELL * 1.5 else rng.choice(["#EEF1FA", "#FFFFFF", "#DCE3F2"]), 0, 1, "solid"))
    if rng.random() < 0.18:
        cells.append((x, snap(top), "#FFFFFF", rng.randrange(PHASES), 1, "light"))

# ---------------------------------------------------------------- Lottie
def rect(x, y, full=False):
    sz = CELL + 0.15 if full else SIDE
    return {"ty": "rc", "p": static([round(x, 2), round(y, 2)]), "s": static([round(sz, 2), round(sz, 2)]), "r": static(0 if full else 0.35), "nm": "sq"}
def tw(phase, b, strength, period):
    keys = []; n = LOOP // period * 4
    for i in range(n + 1):
        t = i * period / 4
        v = 0.5 + 0.5 * math.sin(2 * math.pi * (t / period) + phase * 2 * math.pi / PHASES)
        k = {"t": t, "s": [round(100 * b * (1 - strength * v), 2)]}
        if i < n: k.update(ease())
        keys.append(k)
    return {"a": 1, "k": keys}
def layer(nm, shapes, opacity):
    return {"ddd": 0, "ind": 0, "ty": 4, "nm": nm, "sr": 1, "ao": 0, "ip": 0, "op": LOOP, "st": 0, "bm": 0,
            "ks": {"o": opacity, "r": static(0), "p": static([0, 0, 0]), "a": static([0, 0, 0]), "s": static([100, 100, 100])}, "shapes": shapes}

groups = {}
for x, y, col, ph, b, kind in cells:
    key = (kind, col, ph if kind not in ("solid", "snowsolid") else 0, round(b * 4) / 4)
    groups.setdefault(key, []).append((x, y))

layers = []
order = {"star": 0, "light": 1, "bulb": 1, "solid": 2, "snowsolid": 2, "twinkle": 3, "snow": 4}
for (kind, col, ph, b), pts in sorted(groups.items(), key=lambda kv: order[kv[0][0]]):
    shapes = [{"ty": "gr", "nm": "g", "it": [rect(x, y) for x, y in pts] + [{"ty": "fl", "c": static(rgb(col)), "o": static(100), "r": 1, "nm": "f"}, tr0]}]
    op = tw(ph, 1.0, 0.55, 24) if kind == "bulb" else static(round(100 * b, 1)) if kind in ("solid", "snowsolid") else tw(ph, 1.0, 0.35, 30) if kind == "star" else tw(ph, b, 0.5, 20) if kind == "light" \
        else tw(ph, 1.0, 0.5, 60) if kind == "snow" else tw(ph, b, 0.9, 30)
    layers.append(layer(f"{kind} {col}", shapes, op))
    if kind in ("star", "light", "bulb"):
        gs = SIDE * (2.6 if kind == "star" else 3.4 if kind == "bulb" else 3.4)
        glow = [{"ty": "gr", "nm": "glow", "it": [{"ty": "el", "p": static([round(x, 2), round(y, 2)]), "s": static([gs, gs]), "nm": "e"} for x, y in pts] +
                 [{"ty": "fl", "c": static(rgb(col)), "o": static(9), "r": 1, "nm": "f"}, tr0]}]
        layers.append(layer(f"glow {col}", glow, op))

def gf(stops, s, e, t=1, opac=None):
    flat = [v for p, c in stops for v in [p] + rgb(c)[:3]] + (opac or [])
    g = {"ty": "gf", "o": static(100), "r": 1, "t": t, "nm": "grad", "s": static(s), "e": static(e), "g": {"p": len(stops), "k": static(flat)}}
    if t == 2: g.update({"h": static(0), "a": static(0)})
    return g
def box(nm, cx, cy, w, h, paint): return [{"ty": "gr", "nm": nm, "it": [{"ty": "rc", "p": static([cx, cy]), "s": static([w, h]), "r": static(0), "nm": "r"}, paint, tr0]}]

def soft(cx, cy, r, col, a0):
    return {"ty": "gr", "nm": "glow", "it": [{"ty": "el", "p": static([cx, cy]), "s": static([r * 2, r * 2]), "nm": "e"},
            gf([(0, col), (1, col)], [cx, cy], [cx + r, cy], t=2, opac=[0, a0, 1, 0]), tr0]}
wash = [soft(100, 42, 62, "#E9C77B", 0.16), soft(276, 38, 56, "#E9C77B", 0.14), soft(187, 24, 26, "#F6E3B4", 0.18)]
layers.append(layer("page", box("page", W / 2, (EDGE + H) / 2, W, H - EDGE, {"ty": "fl", "c": static(rgb("#FFFFFF")), "o": static(100), "r": 1, "nm": "f"}), static(100)))
layers.append(layer("gala glow", wash, static(100)))
layers.append(layer("sky", box("sky", W / 2, H / 2, W, H, gf([(0, "#04060F"), (0.45, "#080D1F"), (1, "#111A36")], [0, 0], [0, EDGE])), static(100)))
for i, L in enumerate(layers): L["ind"] = i + 1

doc = {"v": "5.7.4", "fr": FPS, "ip": 0, "op": LOOP, "w": W, "h": H, "nm": "hellotunes-holiday-grid-midnight-gala-bg-375x353",
       "ddd": 0, "assets": [], "layers": layers, "markers": []}
out = os.path.join(ROOT, "lottie", "holiday-grid", "bg-375x353.json"); os.makedirs(os.path.dirname(out), exist_ok=True)
json.dump(doc, open(out, "w"), separators=(",", ":"))
print(f"{out}: {len(cells)} squares in {len(groups)} groups, {os.path.getsize(out) / 1e3:.0f} KB (render source)")
