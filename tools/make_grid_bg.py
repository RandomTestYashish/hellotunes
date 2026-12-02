#!/usr/bin/env python3
"""Christmas "Twinkle Grid" header background (375x353) as an ANIMATED vector Lottie.

Inspired by React Bits "Blinking Squares": a grid of uniform squares (gridSize 52, squareSize 0.57)
that twinkle per-cell with random phase/brightness, dense at an edge and fading out (here: both side
edges, so the title in the middle stays clean). Christmas elements are drawn WITH the same squares:
a pixel tree with blinking lights + star, a pixel snowflake, and a dissolve of white squares into the page.

Output: lottie/christmas-grid/bg-375x353.json  (6 s loop @30fps, seamless; squares batched into
phase groups so the file stays light).  Run from repo root:  python3 tools/make_grid_bg.py
"""
import json, math, os, random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS, LOOP = 375, 353, 30, 180
GRID, SQ = 52, 0.57                      # cells along the long axis, square fill within a cell
CELL = W / GRID                          # 7.21 px
SIDE = CELL * SQ                         # 4.11 px square
COLS, ROWS = GRID, int(math.ceil(H / CELL))
FADE_START, FADE_END, FALLOFF = 0.30, 1.0, 1.25
MIN_B, STRENGTH, PERIOD = 0.55, 0.94, 30   # twinkle: 1 cycle/s -> 6 cycles per loop (seamless)
PHASES = 8
TEXT_Y0, TEXT_Y1 = 88, 168              # 375x70 text slot (+ margin): keep calm
EDGE = 326                              # white dissolve starts below the thumbnail titles (y 284-310)
TITLE_Y0, TITLE_Y1 = 282, 316           # thumbnail-title band: keep empty
rng = random.Random(2512)

def rgb(h): h = h.lstrip("#"); return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)] + [1]
static = lambda v: {"a": 0, "k": v}
def ease(): return {"o": {"x": [0.45], "y": [0]}, "i": {"x": [0.55], "y": [1]}}

def cell_xy(c, r): return (c + 0.5) * CELL, (r + 0.5) * CELL

# ---------------------------------------------------------------- masks for Christmas mosaics
TREE_CX, TREE_TOP, TREE_BOT = 84, 30, 86
TIERS = [(34, 54, 15), (46, 70, 22), (58, 86, 30)]     # (top y, bottom y, half-width at bottom)
def in_tree(x, y):
    for top, bot, half in TIERS:
        if top <= y <= bot and abs(x - TREE_CX) <= 2 + half * (y - top) / (bot - top): return True
    return False
def in_trunk(x, y): return abs(x - TREE_CX) <= 4 and TREE_BOT < y <= TREE_BOT + 8
def in_star(x, y): return abs(x - TREE_CX) + abs(y - TREE_TOP) <= 8

FLAKE_CX, FLAKE_CY, FLAKE_R = 290, 60, 30
def in_flake(x, y):
    dx, dy = x - FLAKE_CX, y - FLAKE_CY; r = math.hypot(dx, dy)
    if r > FLAKE_R or r < 2: return r < 4
    a = math.atan2(dy, dx)
    for k in range(6):
        arm = k * math.pi / 3
        d = abs(math.sin(a - arm)) * r            # distance to the arm line
        along = math.cos(a - arm) * r
        if along > 0 and d < 3.7: return True
        for f in (0.55, 0.8):                     # branch ticks
            bx, by = math.cos(arm) * FLAKE_R * f, math.sin(arm) * FLAKE_R * f
            for s in (1, -1):
                ba = arm + s * 0.75
                ex, ey = dx - bx, dy - by
                al = ex * math.cos(ba) + ey * math.sin(ba); dd = abs(-ex * math.sin(ba) + ey * math.cos(ba))
                if 0 < al < FLAKE_R * 0.3 and dd < 3: return True
    return False

# ---------------------------------------------------------------- pixel-art mosaics (grid cells)
TREE = ["...S...",
        "..SSS..",
        "...G...",
        "..GGG..",
        ".GLGGG.",
        "..GGG..",
        ".GGGLG.",
        "GLGGGGG",
        "...T..."]
FLAKE = ["...X...",
         ".X.X.X.",
         "..XXX..",
         "XXXOXXX",
         "..XXX..",
         ".X.X.X.",
         "...X..."]
MOSAIC = {}
def place(bmp, c0, r0):
    for r, row in enumerate(bmp):
        for c, ch in enumerate(row):
            if ch != ".": MOSAIC[(c0 + c, r0 + r)] = ch
place(TREE, 8, 5)          # between the back button and the title, above the text slot
place(FLAKE, 36, 6)        # left of the search button, above the text slot
def near_mosaic(c, r): return any((c + dc, r + dr) in MOSAIC for dc in (-1, 0, 1) for dr in (-1, 0, 1))

# ---------------------------------------------------------------- classify every cell
FIELD_COLS = [("#FFF4DC", 0.42), ("#F2C14E", 0.18), ("#FF4D6D", 0.2), ("#2ED47A", 0.2)]
def pick(cols):
    r = rng.random(); acc = 0
    for c, w in cols:
        acc += w
        if r <= acc: return c
    return cols[-1][0]

cells = []          # (x, y, color, phase, brightness, kind)
for r in range(ROWS):
    for c in range(COLS):
        x, y = cell_xy(c, r)
        if y > H: continue
        ch = MOSAIC.get((c, r))
        if ch == "S": cells.append((x, y, "#FFD54A", rng.randrange(PHASES), 1.0, "star")); continue
        if ch == "L": cells.append((x, y, rng.choice(["#FF4D6D", "#FFD54A", "#FFF4DC"]), rng.randrange(PHASES), 1.0, "light")); continue
        if ch == "G": cells.append((x, y, rng.choice(["#1FA35B", "#178A4A", "#2ED47A"]), 0, rng.uniform(0.8, 1), "solid")); continue
        if ch == "T": cells.append((x, y, "#8A5A2B", 0, 1, "solid")); continue
        if ch in ("X", "O"): cells.append((x, y, "#FFFFFF" if ch == "O" else rng.choice(["#CFF4FF", "#E8FAFF"]), rng.randrange(PHASES), 1.0, "flake")); continue
        if y >= EDGE - 2:                                 # white dissolve into the page
            t = min(1, (y - (EDGE - 2)) / (H - EDGE))
            if rng.random() < 0.25 + 0.75 * t ** 0.8:
                cells.append((x, y, rng.choice(["#FFFFFF", "#DFF5EA", "#FFE3E9"]), rng.randrange(PHASES), 1, "snow" if t < 0.6 else "solid"))
            continue
        # blinking-squares field: dense at both side edges, empty toward the centre
        if near_mosaic(c, r): continue                                   # breathing room around the mosaics
        t = abs(x - W / 2) / (W / 2)
        p = 0 if t < FADE_START else min(1, ((t - FADE_START) / (FADE_END - FADE_START)) ** FALLOFF)
        if TEXT_Y0 < y < TEXT_Y1: p *= 0.12
        if y < 44: p *= 0.25                                 # status bar
        if 44 <= y <= 88 and (x < 48 or x > 316): p *= 0.15  # back / search buttons
        if TITLE_Y0 < y < TITLE_Y1: continue                # never behind the album titles
        if 178 < y < 282 and 10 < x < 365: p *= 0.5        # mostly hidden by the thumbnail row anyway
        if rng.random() < p * 0.8:
            cells.append((x, y, pick(FIELD_COLS), rng.randrange(PHASES), rng.uniform(MIN_B, 1), "twinkle"))

# ---------------------------------------------------------------- Lottie
def rect(x, y, s=SIDE): return {"ty": "rc", "p": static([round(x, 2), round(y, 2)]), "s": static([round(s, 2), round(s, 2)]), "r": static(0.6), "nm": "sq"}
def twinkle_opacity(phase, b, strength, period):
    keys = []; n = LOOP // period * 4
    for i in range(n + 1):
        t = i * period / 4
        v = 0.5 + 0.5 * math.sin(2 * math.pi * (t / period) + phase * 2 * math.pi / PHASES)
        k = {"t": t, "s": [round(100 * b * (1 - strength * v), 2)]}
        if i < n: k.update(ease())
        keys.append(k)
    return {"a": 1, "k": keys}

def layer(ind, nm, shapes, opacity):
    return {"ddd": 0, "ind": ind, "ty": 4, "nm": nm, "sr": 1, "ao": 0, "ip": 0, "op": LOOP, "st": 0, "bm": 0,
            "ks": {"o": opacity, "r": static(0), "p": static([0, 0, 0]), "a": static([0, 0, 0]), "s": static([100, 100, 100])},
            "shapes": shapes}

groups = {}
for x, y, col, ph, b, kind in cells:
    if kind == "solid": key = ("solid", col, 0, round(b, 1))
    else:
        bq = round(b * 4) / 4
        key = (kind, col, ph, bq)
    groups.setdefault(key, []).append((x, y))

layers = []
for (kind, col, ph, b), pts in sorted(groups.items(), key=lambda kv: (kv[0][0] != "star", kv[0][0] != "light", kv[0][0] == "solid")):
    shapes = [{"ty": "gr", "nm": "g", "it": [rect(x, y) for x, y in pts] +
               [{"ty": "fl", "c": static(rgb(col)), "o": static(100), "r": 1, "nm": "f"},
                {"ty": "tr", "p": static([0, 0]), "a": static([0, 0]), "s": static([100, 100]), "r": static(0), "o": static(100), "sk": static(0), "sa": static(0), "nm": "t"}]}]
    if kind == "solid": op = static(round(100 * b, 1))
    elif kind == "star": op = twinkle_opacity(ph, 1.0, 0.45, 30)
    elif kind == "light": op = twinkle_opacity(ph, 1.0, 0.85, 15)
    elif kind == "snow": op = twinkle_opacity(ph, 1.0, 0.6, 60)
    elif kind == "flake": op = twinkle_opacity(ph, 1.0, 0.35, 45)
    else: op = twinkle_opacity(ph, b, STRENGTH, PERIOD)
    layers.append(layer(0, f"{kind} {col} p{ph}", shapes, op))
    if kind in ("star", "light", "flake"):                       # soft glow behind lights/star
        gs, go = (SIDE * 2.2, 10) if kind == "flake" else (SIDE * 3.2, 22)
        glow = [{"ty": "gr", "nm": "glow", "it": [{"ty": "el", "p": static([round(x, 2), round(y, 2)]), "s": static([gs, gs]), "nm": "e"} for x, y in pts] +
                 [{"ty": "fl", "c": static(rgb(col)), "o": static(go), "r": 1, "nm": "f"},
                  {"ty": "tr", "p": static([0, 0]), "a": static([0, 0]), "s": static([100, 100]), "r": static(0), "o": static(100), "sk": static(0), "sa": static(0), "nm": "t"}]}]
        layers.append(layer(0, f"glow {col} p{ph}", glow, op))

# backdrop: midnight evergreen gradient + soft centre light + white page
def gr_fill(stops, s, e, t=1):
    flat = [v for p, c in stops for v in [p] + rgb(c)[:3]]
    g = {"ty": "gf", "o": static(100), "r": 1, "t": t, "nm": "grad", "s": static(s), "e": static(e), "g": {"p": len(stops), "k": static(flat)}}
    if t == 2: g.update({"h": static(0), "a": static(0)})
    return g
tr0 = {"ty": "tr", "p": static([0, 0]), "a": static([0, 0]), "s": static([100, 100]), "r": static(0), "o": static(100), "sk": static(0), "sa": static(0), "nm": "t"}
sky = [{"ty": "gr", "nm": "sky", "it": [{"ty": "rc", "p": static([W / 2, H / 2]), "s": static([W, H]), "r": static(0), "nm": "r"},
                                        gr_fill([(0, "#06120E"), (0.5, "#0A1C1A"), (1, "#0E1528")], [0, 0], [0, EDGE]), tr0]}]
glow_c = [{"ty": "gr", "nm": "centre light", "it": [{"ty": "el", "p": static([W / 2, 128]), "s": static([300, 200]), "nm": "e"},
                                                    {"ty": "gf", "o": static(100), "r": 1, "t": 2, "nm": "rg", "s": static([W / 2, 128]), "e": static([W / 2 + 150, 128]),
                                                     "h": static(0), "a": static(0), "g": {"p": 2, "k": static([0, 0.2, 0.4, 0.35, 1, 0.2, 0.4, 0.35, 0, 0.18, 1, 0])}}, tr0]}]
page = [{"ty": "gr", "nm": "page", "it": [{"ty": "rc", "p": static([W / 2, (EDGE + 14 + H) / 2]), "s": static([W, H - EDGE - 14]), "r": static(0), "nm": "r"},
                                          {"ty": "fl", "c": static(rgb("#FFFFFF")), "o": static(100), "r": 1, "nm": "f"}, tr0]}]
# stepped fade from night to white over the dissolve zone (no dark strip above the page)
FADE_TOP = TITLE_Y1
steps = 18; band_h = (EDGE + 14 - FADE_TOP) / steps
for i in range(steps):
    y0 = FADE_TOP + i * band_h
    band = [{"ty": "gr", "nm": f"fade{i}", "it": [{"ty": "rc", "p": static([W / 2, y0 + band_h / 2]), "s": static([W, band_h + 0.6]), "r": static(0), "nm": "r"},
                                               {"ty": "fl", "c": static(rgb("#FFFFFF")), "o": static(round(100 * ((i + 1) / steps) ** 1.4, 1)), "r": 1, "nm": "f"}, tr0]}]
    layers.append(layer(0, f"fade {i}", band, static(100)))
layers.append(layer(0, "page", page, static(100)))
layers.append(layer(0, "centre light", glow_c, static(100)))
layers.append(layer(0, "sky", sky, static(100)))
for i, L in enumerate(layers): L["ind"] = i + 1

doc = {"v": "5.7.4", "fr": FPS, "ip": 0, "op": LOOP, "w": W, "h": H, "nm": "hellotunes-christmas-twinkle-grid-bg-375x353",
       "ddd": 0, "assets": [], "layers": layers, "markers": []}
out = os.path.join(ROOT, "lottie", "christmas-grid", "bg-375x353.json"); os.makedirs(os.path.dirname(out), exist_ok=True)
json.dump(doc, open(out, "w"), separators=(",", ":"))
print(f"{out}: {len(cells)} squares in {len(groups)} groups, {len(layers)} layers, {os.path.getsize(out) / 1e3:.0f} KB")
