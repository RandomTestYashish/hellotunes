#!/usr/bin/env python3
"""Holiday "Twinkle Grid" background, concept "Midnight Gala" (375x353): Christmas + New Year, classy.

HD Blinking-Squares grid: 208 cells across, 1.8 px solid squares (exported @4x, 1500x1412), with a restrained
premium palette: midnight navy sky, champagne gold, ivory, with only a touch of ruby and emerald.
  * two pixel firework bursts (New Year) in champagne/ivory between the nav buttons + small distant bursts
  * a small glowing 8-point pixel star (Christmas) top centre
  * sparse twinkling starfield, light pixel snowfall low down; the 375x70 title slot stays calm
  * ending: a snowy pixel city at midnight (lit windows, clock tower at 12, firs) below the album titles
  * squares fill 100% of their cell (solid pixel art)

Writes lottie/holiday-grid/bg-375x353.json (vector source; tools/build.py renders it to the HD still and ships a
static BG Lottie).  Run from repo root:  python3 tools/make_holiday_grid_bg.py
"""
import json, math, os, random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS, LOOP = 375, 353, 30, 180
GRID, SQ = 208, 1.0                    # HD: 208 squares across (1.8 px), each fills 100% of its cell
CELL = W / GRID                        # 1.8 px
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
MOSAIC.update(star_cells(104, 14, 10))                   # Christmas star, top centre (x~187)
for r in range(0, 4): MOSAIC[(104, r)] = "T"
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
        p_star = (0.03 * math.exp(-y / 120) + 0.004) / 3.2
        if in_slot: p_star *= 0.25
        if rng.random() < p_star:
            put(c, r, rng.choice(["#FFF8EA", "#F6E3B4", "#E9C77B", "#CFD8F0"]), rng.randrange(PHASES), rng.uniform(0.45, 1), "twinkle"); continue
        if y > 170 and rng.random() < 0.005:                                # gentle pixel snowfall low down
            put(c, r, rng.choice(["#FFFFFF", "#E6ECF8"]), rng.randrange(PHASES), rng.uniform(0.35, 0.8), "twinkle")

for sx, sy in [(30, 70), (344, 74), (24, 150), (352, 138), (118, 176), (262, 172)]:      # a few cross-stars
    for dx, dy in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2)]:
        d = abs(dx) + abs(dy)
        put(int(sx / CELL) + dx, int(sy / CELL) + dy, "#FFFFFF" if d == 0 else "#F6E3B4", 0, [1, 0.7, 0.35][d], "light")

# ---------------------------------------------------------------- the ending: snowy pixel city at midnight
# rows below the album titles only (title band ends y316 -> first row 88), ground snow melts into the white page
R0, RG = int(TITLE_Y1 / CELL) + 1, int(EDGE / CELL)          # first skyline row, ground row
city = {}                                                    # (c, r) -> (colour, kind)
def cset(c, r, col, kind="solid"):
    if 0 <= c < COLS and R0 - 1 <= r <= RG + 2: city[(c, r)] = (col, kind)
WALLS = ["#18203A", "#1D2645", "#141B31", "#222B4C"]
WARM = ["#F6E3B4", "#E9C77B", "#FFF3CF", "#F0D28E"]
c = 0; mid = COLS // 2
while c < COLS:
    if abs(c - mid) <= 7: c = mid + 8; continue                # room for the clock tower
    w = rng.randint(8, 16); h = rng.randint(6, RG - R0 - 3)
    if rng.random() < 0.22 and c > 4:                         # a pixel fir between buildings
        for k in range(8):
            half = k // 2 + (1 if k >= 6 else 0)
            for dc in range(-half, half + 1):
                cset(c + 3 + dc, RG - 8 + k, rng.choice(["#1F7A55", "#2E9C6E", "#17694A", "#23885F"]))
        for k in (2, 4, 6): cset(c + 3 + rng.choice([-1, 0, 1]) * (k // 2), RG - 8 + k, rng.choice(["#E9C77B", "#FFF3CF"]), "bulb")
        cset(c + 3, RG - 9, "#E9C77B", "light"); cset(c + 3, RG, "#6B4A2E")
        c += 7; continue
    wall = rng.choice(WALLS); top = RG - h
    for cc in range(c, min(COLS, c + w)):
        for r in range(top, RG + 1): cset(cc, r, wall)
        cset(cc, top - 1, rng.choice(["#FFFFFF", "#EEF1FA"]))                        # snow on the roof
        if rng.random() < 0.3: cset(cc, top - 2, "#FFFFFF")
    for cc in (c, min(COLS, c + w) - 1):                                             # subtle edge shading
        for r in range(top, RG + 1): cset(cc, r, "#10172B")
    for cc in range(c + 2, min(COLS, c + w) - 2, 3):                                 # 2x2 windows on a 3-cell rhythm
        for r in range(top + 2, RG - 2, 3):
            lit = rng.random() < 0.55; col = rng.choice(WARM) if lit else "#2A3458"
            for dx in (0, 1):
                for dy in (0, 1): cset(cc + dx, r + dy, col, "bulb" if lit else "solid")
            if lit: cset(cc, r, "#FFF8EA", "bulb")                                     # tiny highlight
    c += w + rng.choice([0, 0, 1, 2])
# clock tower striking midnight (centre): spire, round ivory face with ticks, both hands at 12
for r in range(R0 + 4, RG + 1):
    for cc in range(mid - 6, mid + 7): cset(cc, r, "#1A2240")
    for cc in (mid - 6, mid + 6): cset(cc, r, "#121931")
for k in range(4):                                                                    # spire
    for cc in range(mid - k * 2, mid + k * 2 + 1): cset(cc, R0 + k, "#222B4C")
cset(mid, R0 - 1, "#FFFFFF", "star"); cset(mid, R0, "#E9C77B", "star")
for dc in range(-4, 5):
    for dr in range(-4, 5):
        if dc * dc + dr * dr <= 18: cset(mid + dc, R0 + 9 + dr, "#FFF8EA", "light")         # face
        elif dc * dc + dr * dr <= 26: cset(mid + dc, R0 + 9 + dr, "#B8862B")                 # gold rim
for dc, dr in ((0, -3), (3, 0), (0, 3), (-3, 0)): cset(mid + dc, R0 + 9 + dr, "#9A7A3A")    # ticks
for dr in range(0, 4): cset(mid, R0 + 9 - dr, "#7A5A20")                                     # hands at 12
cset(mid + 1, R0 + 8, "#7A5A20")
cset(mid, R0 + 9, "#C2334D")
for cc in range(COLS):                                                                # ground snow
    for r in (RG, RG + 1, RG + 2): cset(cc, r, rng.choice(["#FFFFFF", "#F2F5FC"]))
    if rng.random() < 0.3: cset(cc, RG - 1, rng.choice(["#FFFFFF", "#EEF1FA"]))
for (cc, r), (col, kind) in city.items():
    cells.append(((cc + 0.5) * CELL, (r + 0.5) * CELL, col, rng.randrange(PHASES), 1.0, kind))

# ---------------------------------------------------------------- Lottie
def rect(x, y, full=False):
    sz = CELL + 0.06                                   # 100% squares (+ hairline overlap so no seams show)
    return {"ty": "rc", "p": static([round(x, 2), round(y, 2)]), "s": static([round(sz, 2), round(sz, 2)]), "r": static(0), "nm": "sq"}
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
    if False and kind in ("star", "light", "bulb"):      # no halos: crisp solid pixel art (ambient glow comes from the soft washes)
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
