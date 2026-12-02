#!/usr/bin/env python3
"""Christmas "Twinkle Grid" background, concept "Pixel Aurora" (375x353).

Built from React Bits "Blinking Squares" principles -- a grid of tiny uniform squares with per-cell random
brightness -- but art-directed into a composition instead of noise:
  * fine grain: 104 cells across, ~2.2 px squares
  * an aurora ribbon of squares sweeping across the top (green -> teal, pink/violet crown, vertical curtains)
  * sparse star squares + a few bright cross-stars
  * a detailed pixel bauble hanging on the left and a glowing 8-point pixel star on the right (between nav buttons)
  * the 375x70 title slot is kept dark and calm; nothing behind the album-title row
  * a pixel snowdrift rising from the bottom, fading night -> white into the page

Writes lottie/christmas-grid/bg-375x353.json (vector source; tools/build.py renders it to the HD still and
ships a static BG Lottie).  Run from repo root:  python3 tools/make_grid_bg.py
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
rng = random.Random(2512)

def rgb(h): h = h.lstrip("#"); return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)] + [1]
static = lambda v: {"a": 0, "k": v}
def ease(): return {"o": {"x": [0.45], "y": [0]}, "i": {"x": [0.55], "y": [1]}}
tr0 = {"ty": "tr", "p": static([0, 0]), "a": static([0, 0]), "s": static([100, 100]), "r": static(0), "o": static(100), "sk": static(0), "sa": static(0), "nm": "t"}

# ---------------------------------------------------------------- pixel-art mosaics (fine grid)
def bauble_cells(cx, cy, r):
    out = {}
    for dc in range(-r, r + 1):
        for dr in range(-r, r + 1):
            d = math.hypot(dc, dr)
            if d <= r + 0.3:
                if math.hypot(dc + r * 0.38, dr + r * 0.38) < r * 0.28: out[(cx + dc, cy + dr)] = "H"
                elif abs(dr) <= 1 and d < r - 0.5: out[(cx + dc, cy + dr)] = "B"
                elif d > r - 1.1: out[(cx + dc, cy + dr)] = "E"
                else: out[(cx + dc, cy + dr)] = "R"
    for dc in range(-2, 3):
        for dr in range(1, 3): out[(cx + dc, cy - r - dr)] = "C"
    return out

def star_cells(cx, cy, R):
    out = {}
    for dc in range(-R, R + 1):
        for dr in range(-R, R + 1):
            a = math.atan2(dr, dc); d = math.hypot(dc, dr)
            ray = R * (0.38 + 0.62 * abs(math.cos(4 * a)) ** 6)
            if d <= ray: out[(cx + dc, cy + dr)] = "S" if d > R * 0.25 else "O"
    return out

MOSAIC = {}
bx, by, br = 25, 17, 7                       # bauble x~92: clear of the back button
for r in range(0, by - br - 2): MOSAIC[(bx, r)] = "T"
MOSAIC.update(bauble_cells(bx, by, br))
MOSAIC.update(star_cells(78, 15, 8))           # star x~283: clear of the search button
def near_mosaic(c, r): return any((c + dc, r + dr) in MOSAIC for dc in (-2, -1, 0, 1, 2) for dr in (-2, -1, 0, 1, 2))
MOS_COL = {"R": ["#E8344F", "#C8203A"], "E": ["#8E1026"], "B": ["#F2C14E"], "H": ["#FFE3E9", "#FFFFFF"], "C": ["#D9A93C"],
           "T": ["#C9A24E"], "S": ["#FFD54A", "#FFE58A"], "O": ["#FFFFFF"]}

# ---------------------------------------------------------------- aurora field
def aurora(x, y):
    yc = 46 + 20 * math.sin(x / 68 + 0.7) + 8 * math.sin(x / 29 + 1.3)
    width = 17 + 7 * math.sin(x / 47)
    d = (y - yc) / width
    core = math.exp(-d * d)
    curtain = 0.55 + 0.45 * math.sin(x / 5.3 + math.sin(x / 23) * 2) ** 2
    tail = math.exp(-max(0, d) * 0.9) * 0.35 if d > 0 else 0
    return min(1, core * curtain + tail * curtain), d

def aurora_col(d):
    if d < -0.7: return rng.choice(["#FF7AB6", "#C48CFF", "#FF9AD0"])
    if d < 0.4: return rng.choice(["#4DF5A6", "#2ED47A", "#9BFFD2"])
    return rng.choice(["#2BC4B8", "#5FE0D2", "#1E9C8F"])

cells = []
for r in range(ROWS):
    for c in range(COLS):
        x, y = (c + 0.5) * CELL, (r + 0.5) * CELL
        if y > H: continue
        ch = MOSAIC.get((c, r))
        if ch:
            kind = "star" if ch in "SO" else ("light" if ch == "H" else "solid")
            cells.append((x, y, rng.choice(MOS_COL[ch]), rng.randrange(PHASES), 1.0 if ch in "SOHB" else rng.uniform(0.85, 1), kind)); continue
        if TITLE_Y0 < y < TITLE_Y1: continue
        if y >= TITLE_Y1:
            continue                                                    # bottom handled by the light string + snowbank below
        if near_mosaic(c, r): continue
        a, d = aurora(x, y)
        p = min(1, a * 1.05)
        if SLOT_Y0 < y < SLOT_Y1: p *= 0.04
        if y < 44 and (x < 70 or x > 300): p *= 0.4
        if 178 < y < TITLE_Y0: p *= 0.25
        if rng.random() < p:
            cells.append((x, y, aurora_col(d), rng.randrange(PHASES), rng.uniform(MIN_B, 1) * (0.55 + 0.45 * a), "twinkle")); continue
        star_p = 0.012 if not (SLOT_Y0 < y < SLOT_Y1) else 0.003
        if rng.random() < star_p:
            cells.append((x, y, rng.choice(["#FFFFFF", "#FFF4DC", "#CFE8FF"]), rng.randrange(PHASES), rng.uniform(0.5, 1), "twinkle"))

for sx, sy in [(150, 22), (214, 70), (120, 176), (262, 172), (24, 140), (352, 128)]:
    for dx, dy in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]:
        cells.append((sx + dx * CELL, sy + dy * CELL, "#FFFFFF" if (dx, dy) == (0, 0) else "#CFE8FF", 0, 1 if (dx, dy) == (0, 0) else 0.6, "light"))

# ---------------------------------------------------------------- the ending: pixel light string + snowbank
def snap(v): return (int(v / CELL) + 0.5) * CELL
wire_y = lambda x: 317 + 3.2 * (1 - math.cos(2 * math.pi * x / 125))            # three swags just below the album titles
for c in range(COLS):
    x = (c + 0.5) * CELL
    cells.append((x, snap(wire_y(x)), "#4A6458", 0, 1, "solid"))                  # wire
BULBS = [("#FF4D6D", "#8E1026"), ("#FFD54A", "#B8862B"), ("#2ED47A", "#16804A"), ("#6EC6FF", "#2C6FA8"), ("#FF9F43", "#B3561A")]
BULB = [".C.",          # cap
        "XHX",          # H = highlight
        "XXX",
        "XXD",          # D = darker shade
        ".X."]
for i, bx_ in enumerate(range(10, W, 21)):
    c0 = int(bx_ / CELL); r0 = int(wire_y(bx_) / CELL) + 1
    lit, dark = BULBS[i % len(BULBS)]
    for rr, row in enumerate(BULB):
        for cc, ch in enumerate(row):
            if ch == ".": continue
            x, y = (c0 - 1 + cc + 0.5) * CELL, (r0 + rr + 0.5) * CELL
            col = {"C": "#9AA3AD", "H": "#FFFFFF", "X": lit, "D": dark}[ch]
            cells.append((x, y, col, i % PHASES, 1.0, "solid" if ch == "C" else "bulb"))
# snowbank: stepped pixel mounds forming the edge into the white page
for c in range(COLS):
    x = (c + 0.5) * CELL
    top = EDGE - 3 - 4 * (0.5 + 0.5 * math.sin(x / 19)) - 2.5 * (0.5 + 0.5 * math.sin(x / 7.3 + 1))
    for r in range(int(top / CELL), int(EDGE / CELL) + 1):
        y = (r + 0.5) * CELL
        cells.append((x, y, "#FFFFFF" if y > top + CELL * 1.5 else rng.choice(["#E8F2FF", "#FFFFFF", "#CFE3F7"]), 0, 1, "solid"))
    if rng.random() < 0.18:                                                       # sparkles on the snow
        cells.append((x, snap(top) - CELL * 0, "#FFFFFF", rng.randrange(PHASES), 1, "light"))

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
        gs = SIDE * (3.6 if kind == "star" else 5.0 if kind == "bulb" else 4.2)
        glow = [{"ty": "gr", "nm": "glow", "it": [{"ty": "el", "p": static([round(x, 2), round(y, 2)]), "s": static([gs, gs]), "nm": "e"} for x, y in pts] +
                 [{"ty": "fl", "c": static(rgb(col)), "o": static(9), "r": 1, "nm": "f"}, tr0]}]
        layers.append(layer(f"glow {col}", glow, op))

def gf(stops, s, e, t=1, opac=None):
    flat = [v for p, c in stops for v in [p] + rgb(c)[:3]] + (opac or [])
    g = {"ty": "gf", "o": static(100), "r": 1, "t": t, "nm": "grad", "s": static(s), "e": static(e), "g": {"p": len(stops), "k": static(flat)}}
    if t == 2: g.update({"h": static(0), "a": static(0)})
    return g
def box(nm, cx, cy, w, h, paint): return [{"ty": "gr", "nm": nm, "it": [{"ty": "rc", "p": static([cx, cy]), "s": static([w, h]), "r": static(0), "nm": "r"}, paint, tr0]}]

wash = [{"ty": "gr", "nm": f"aurora wash {k}", "it": [{"ty": "el", "p": static([W / 2, 52]), "s": static([560 - k * 60, 132 - k * 15]), "nm": "e"},
         {"ty": "fl", "c": static(rgb("#1E6B58")), "o": static(5), "r": 1, "nm": "f"}, tr0]} for k in range(7)]
layers.append(layer("page", box("page", W / 2, (EDGE + H) / 2, W, H - EDGE, {"ty": "fl", "c": static(rgb("#FFFFFF")), "o": static(100), "r": 1, "nm": "f"}), static(100)))
layers.append(layer("aurora wash", wash, static(100)))
layers.append(layer("sky", box("sky", W / 2, H / 2, W, H, gf([(0, "#030A12"), (0.45, "#06161C"), (1, "#0C1A2C")], [0, 0], [0, EDGE])), static(100)))
for i, L in enumerate(layers): L["ind"] = i + 1

doc = {"v": "5.7.4", "fr": FPS, "ip": 0, "op": LOOP, "w": W, "h": H, "nm": "hellotunes-christmas-pixel-aurora-bg-375x353",
       "ddd": 0, "assets": [], "layers": layers, "markers": []}
out = os.path.join(ROOT, "lottie", "christmas-grid", "bg-375x353.json"); os.makedirs(os.path.dirname(out), exist_ok=True)
json.dump(doc, open(out, "w"), separators=(",", ":"))
print(f"{out}: {len(cells)} squares in {len(groups)} groups, {os.path.getsize(out) / 1e3:.0f} KB (render source)")
