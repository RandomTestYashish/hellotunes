#!/usr/bin/env python3
"""Christmas · Snowy Cabin: green aurora sky, snowy cabin scene + gold "Happy Holidays / with top Hellotunes" in the 375x70 text slot.

  BG   : assets/figma/christmas-cabin/sky-green.jpg (aurora sky, fades to white) scaled to the 375 wide header,
         snow (the cabin art's snow colour fading to white) filling it below the text slot
         -> assets/bg-christmas-cabin.jpg (1125x1059, @3x) + static lottie/christmas-cabin/bg-375x353.json
  SCENE: assets/figma/christmas-cabin/snow-cabin-375x353.png (transparent snow, tree + gifts, cabin) refitted into the
         375x70 text slot -> title-scene@3x.png: snow runs the full width along the bottom, the tree + gifts (left)
         and the cabin (right) are shrunk to fit the 70px height and sit on it; transparent above
  TEXT : letter pieces from tools/render_xmas_cabin_title.js (Lobster, gold; transparent, no background)
         "Happy Holidays" comes and goes, then "with top Hellotunes" comes and goes, looping; each of the 6 styles
         animates the letters its own way (motion helpers from tools/make_figma_lottie.py), the scene held still
         underneath -> lottie/christmas-cabin/v1-<style>.json
Usage (repo root):  node tools/render_xmas_cabin_title.js && python3 tools/make_xmas_cabin.py
"""
import base64, importlib.util, io, json, math, os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets", "figma", "christmas-cabin")
FEST, K = "christmas-cabin", 3
FESTIVAL = {"id": FEST, "label": "Christmas · Snowy Cabin", "versions": [{"id": "v1", "label": "Happy Holidays, then with top Hellotunes"}]}
STYLES = ["story", "sweep", "rise", "cascade", "reveal", "cinematic"]

def build_bg():
    W, H = 375 * K, 353 * K
    sky = Image.open(os.path.join(SRC, "sky-green.jpg")).convert("RGB")
    sky = sky.resize((W, round(sky.height * W / sky.width)), Image.LANCZOS).crop((0, 0, W, H))
    # the snow bank in the text slot (92..162) carries on below it, so the scene stands on snow down to the cards
    # (a smooth fade from the snow bank's bottom colour to white, so there is no seam or stretched texture)
    edge = Image.open(os.path.join(SRC, "snow-cabin-375x353.png")).convert("RGB").crop((90, 230, 270, 235)).resize((1, 1), Image.BOX).getpixel((0, 0))
    top, fade = 158 * K, 60 * K
    for y in range(top, H):
        t = min(1, (y - top) / fade); t = t * t * (3 - 2 * t)
        col = tuple(round(c + (255 - c) * t) for c in edge)
        sky.paste(col, (0, y, W, y + 1))
    jpg = os.path.join(ROOT, "assets", "bg-christmas-cabin.jpg")
    buf = io.BytesIO(); sky.convert("RGB").save(buf, "JPEG", quality=90, optimize=True, progressive=True)
    open(jpg, "wb").write(buf.getvalue())
    uri = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    doc = {"v": "5.7.4", "fr": 30, "ip": 0, "op": 180, "w": 375, "h": 353, "nm": f"hellotunes-{FEST}-bg-375x353", "ddd": 0,
           "assets": [{"id": "bg", "w": W, "h": H, "u": "", "p": uri, "e": 1}],
           "layers": [{"ddd": 0, "ind": 1, "ty": 2, "nm": "bg", "refId": "bg", "sr": 1,
                       "ks": {"o": {"a": 0, "k": 100}, "r": {"a": 0, "k": 0}, "p": {"a": 0, "k": [0, 0, 0]},
                              "a": {"a": 0, "k": [0, 0, 0]}, "s": {"a": 0, "k": [100 / K, 100 / K, 100]}},
                       "ao": 0, "ip": 0, "op": 180, "st": 0, "bm": 0}], "markers": []}
    out = os.path.join(ROOT, "lottie", FEST, "bg-375x353.json"); os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(doc, open(out, "w"), separators=(",", ":"))
    print(f"{FEST}: assets/bg-christmas-cabin.jpg {len(buf.getvalue()) / 1e3:.0f} KB + lottie/{FEST}/bg-375x353.json")

# the scene's animated parts, as boxes in the 375x353 source art: they are cut out of the still "scene" layer and
# exported as their own full-slot images; the chimney smoke is removed and redrawn as rising puffs
PARTS = {"tree-l": [(0, 125, 36, 196)], "gifts": [(25, 174, 73, 205)], "tree-r": [(346, 139, 375, 197)]}   # above the snow line
SMOKE = [(328, 112, 346, 149), (346, 112, 366, 139), (343, 134, 352, 143)]                                                       # stops at the tree top
GROUPS = [((0, 132, 84, 212), False), ((276, 118, 375, 212), True)]   # source box, right-aligned?
SNOW_TOP, F = 50, 0.6        # slot y where the snow bank starts; tree + gifts and cabin shrink to 60% to fit the slot

def to_slot(x, y):
    """source-art point -> 375x70 slot point (1x), matching build_scene's placement"""
    for (x0, y0, x1, y1), right in GROUPS:
        if x0 <= x <= x1:
            gx = 375 - (x1 - x0) * F if right else 0
            return gx + (x - x0) * F, (SNOW_TOP + 10) - (y1 - y0) * F + (y - y0) * F
    raise ValueError((x, y))

def build_scene():
    """refit the 375x353 snowy cabin art (content y 122..235) into the 375x70 slot, @3x: one still layer (snow bank,
    cabin, fence) plus separate images for the parts that move (trees, gifts)"""
    src = Image.open(os.path.join(SRC, "snow-cabin-375x353.png")).convert("RGBA")
    up = lambda im, w, h: im.resize((round(w * K), round(h * K)), Image.LANCZOS)
    def only(boxes, keep=True, minus=()):    # copy of the art with just these boxes (keep) or without them, less `minus`
        a = src.split()[3]; m = Image.new("L", src.size, 0 if keep else 255)
        for b in boxes: m.paste(255 if keep else 0, b)
        for b in minus: m.paste(0, b)
        im = src.copy(); im.putalpha(Image.composite(a, Image.new("L", src.size, 0), m)); return im
    def place(art, with_snow):
        out = Image.new("RGBA", (375 * K, 70 * K), (0, 0, 0, 0))
        if with_snow:                        # plain snow bank from the middle, stretched to the full width (snow is shapeless)
            out.alpha_composite(up(art.crop((90, 194, 270, 236)), 375, 70 - SNOW_TOP), (0, SNOW_TOP * K))
        for box, right in GROUPS:
            g = art.crop(box); w, h = g.size
            g = up(g, w * F, h * F)
            a = g.split()[3]; fade = 10 * K  # fade the cut-out's bottom so it melts into the snow bank
            for y in range(g.height - fade, g.height):
                k = (g.height - y) / fade
                a.paste(a.crop((0, y, g.width, y + 1)).point(lambda v, k=k: int(v * k)), (0, y))
            g.putalpha(a)
            out.alpha_composite(g, (375 * K - g.width if right else 0, (SNOW_TOP + 10) * K - g.height))
        return out
    moving = [b for bs in PARTS.values() for b in bs]
    place(only(moving + SMOKE, keep=False), True).save(os.path.join(SRC, "title-scene@3x.png"))
    for name, boxes in PARTS.items():
        place(only(boxes, minus=SMOKE), False).save(os.path.join(SRC, f"title-{name}@3x.png"))
    print(f"{FEST}: title-scene@3x.png (snow, cabin) + " + ", ".join(f"title-{n}@3x.png" for n in PARTS) + " (refitted to 375x70)")

def scene_layers(m, LOOP):
    """the scene comes alive: trees sway from their base, the gifts hop, cabin windows glow, chimney smoke puffs
    rise, and snowflakes drift down. All seamless over the loop. Returns layers (back to front order handled by rank)."""
    A, st = m.anim, m.static
    L, TAU = [], 2 * math.pi
    def wave(n, amp, phase=0, steps=8):      # n full sine cycles per loop, as keyframes
        return [(LOOP * i / (steps * n), amp * math.sin(TAU * i / steps + phase)) for i in range(steps * n + 1)]
    # trees: rotate about the trunk base (image layers anchor at their centre point, so use the base as the centre)
    for name, base, n, ph in [("tree-l", (17, 199), 2, 0), ("tree-r", (360, 200), 2, 1.3)]:
        m.C[name] = to_slot(*base)
        L.append(m.img_layer(name, r=A(wave(n, 2.2, ph), m.SMOOTH)))
    # gifts: two little hops per loop with a squash on landing
    m.C["gifts"] = to_slot(48, 209); gx, gy = m.C["gifts"]
    keys_p, keys_s = [(0, [gx, gy, 0])], [(0, m.sc(100))]
    for t in (40, 145):
        keys_p += [(t, [gx, gy, 0]), (t + 5, [gx, gy - 3.5, 0]), (t + 10, [gx, gy, 0]), (t + 14, [gx, gy, 0])]
        keys_s += [(t, m.scxy(106, 92)), (t + 4, m.scxy(96, 106)), (t + 10, m.scxy(108, 90)), (t + 14, m.sc(100))]
    keys_p.append((LOOP, [gx, gy, 0])); keys_s.append((LOOP, m.sc(100)))
    L.append(m.img_layer("gifts", p=A(keys_p, m.SMOOTH), s=A(keys_s, m.SMOOTH)))
    def shape(nm, items, p, o, s=None, ip=0, op=LOOP, bm=0):
        return {"ddd": 0, "ty": 4, "nm": nm, "sr": 1, "ao": 0, "ip": ip, "op": op, "st": 0, "bm": bm, "shapes": items,
                "ks": {"o": o, "r": st(0), "a": st([0, 0, 0]), "s": s or st([100, 100, 100]), "p": p}}
    def blob(r, col, soft=0.0):
        g = [{"ty": "el", "p": st([0, 0]), "s": st([r * 2, r * 2]), "nm": "e"}]
        if soft:
            g.append({"ty": "gf", "o": st(100), "r": 1, "t": 2, "nm": "soft", "s": st([0, 0]), "e": st([r, 0]), "h": st(0), "a": st(0),
                      "g": {"p": 2, "k": st([0, *col, 1, *col, 0, 1, soft, .75, 1, 0])}})   # colour stops, then opacity: solid core -> clear edge
        else:
            g.append({"ty": "fl", "c": st([*col, 1]), "o": st(100), "r": 1, "nm": "f"})
        g.append({"ty": "tr", "p": st([0, 0]), "a": st([0, 0]), "s": st([100, 100]), "r": st(0), "o": st(100), "sk": st(0), "sa": st(0)})
        return [{"ty": "gr", "nm": "g", "it": g}]
    # cabin windows: warm glow breathing
    for i, (wx, wy) in enumerate([(306, 181), (320, 168), (334, 181)]):
        x, y = to_slot(wx, wy)
        L.append(shape("window-glow", blob(3.2, [1, .8, .4], soft=.3), st([x, y, 0]),
                       A([(t, v) for t, v in [(0, 30), (LOOP * .25, 75), (LOOP * .5, 30), (LOOP * .75, 75), (LOOP, 30)]], m.SMOOTH), bm=2))
    # chimney smoke: soft puffs rise from the chimney, grow, drift right and fade; one every 21 frames
    cx, cy = to_slot(340, 150)
    PER, LIFE = 21, 63
    for j in range(LOOP // PER):
        t0 = j * PER
        for start in (t0 - LOOP, t0):                     # wrap so a puff that crosses the loop end continues at frame 0
            ip, op = max(0, start), min(LOOP, start + LIFE)
            if op <= ip: continue
            L.append(shape("smoke", blob(2.6, [1, 1, 1], soft=.35),
                           A([(start, [cx, cy, 0]), (start + LIFE, [cx + 6 + (j % 3), cy - 17, 0])], m.SMOOTH),
                           A([(start, 0), (start + 8, 70), (start + LIFE * .6, 45), (start + LIFE, 0)]),
                           A([(start, [60, 60, 100]), (start + LIFE, [190, 170, 100])]), ip=int(ip), op=int(op) + 1))
    # snowflakes drifting down across the slot (each falls in LOOP / k frames, k flakes in a cycle)
    rnd = __import__("random").Random(3)
    for f in range(22):
        x, r = rnd.uniform(4, 371), rnd.choice([.7, .9, 1.1, 1.4])
        k = rnd.choice([2, 3]); per = LOOP / k; ph = rnd.uniform(0, per); sway = rnd.uniform(3, 7)
        for c in range(-1, k + 1):
            start = c * per + ph - per
            ip, op = max(0, start), min(LOOP, start + per)
            if op <= ip: continue
            p = [(start + per * q / 4, [x + sway * math.sin(q * math.pi / 2), -4 + 76 * q / 4, 0]) for q in range(5)]
            L.append(shape("snowflake", blob(r, [1, 1, 1]), A(p, m.LIN), st(rnd.choice([70, 85, 100])), ip=int(ip), op=int(op) + 1))
    return L

def build_text(styles=STYLES):
    """the two lines take turns: "Happy Holidays" comes in and goes, then "with top Hellotunes" comes in and goes,
    looping (7 s). Letters animate one by one (each letter is its own image), every style its own letter motion,
    plus a small wave through the letters while a line holds. The snowy scene is held still underneath."""
    spec = importlib.util.spec_from_file_location("mfl", os.path.join(ROOT, "tools", "make_figma_lottie.py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    info = json.load(open(os.path.join(SRC, "title-centres.json")))
    m.LOOP = LOOP = 210                                   # 2 x 105 frames, one line each
    SPAN, SET, OUT_AT = 105, 32, 74                       # per line: letters settle by SET, start leaving at OUT_AT
    centres = {"scene": (187.5, 35), "diya": (195, 52)}
    for n, ln in enumerate(info["lines"]):
        centres[f"shadow{n + 1}"] = tuple(ln["shadow"])
        for l in ln["letters"]: centres[l["id"]] = tuple(l["c"])
    m.configure(FEST, SRC, centres, {}, FESTIVAL["label"])
    A, sc, scxy, EO, EI, SM = m.anim, m.sc, m.scxy, m.OUT, m.IN, m.SMOOTH
    BACK = m.BACK                                         # overshoot easing

    def letter(l, i, n, t0, style, order):
        x, y = l["c"]; P = lambda dx=0, dy=0: [x + dx, y + dy, 0]
        k = i / max(1, n - 1)                             # 0..1 across the line
        so, si = order[i] * 2.0, i * 1.0                  # stagger in (by order) / out (left -> right)
        ti, to = t0 + so, t0 + OUT_AT + si
        wave = t0 + 40 + i * 1.0                          # hold: one soft wave runs through the letters
        hold = [(wave, P()), (wave + 5, P(0, -3)), (wave + 11, P())]
        if style == "story":      # typed on behind a travelling light; leave by drifting up
            p = [(ti, P(0, 4)), (ti + 7, P())] + hold + [(to, P()), (to + 10, P(0, -10))]
            s = [(ti, sc(55)), (ti + 6, sc(112)), (ti + 10, sc(100))]
            o = [(ti, 0), (ti + 4, 100), (to + 2, 100), (to + 10, 0)]; r = None
        elif style == "sweep":    # letters skate in from the left one after another, skate out to the right
            p = [(ti, P(-70)), (ti + 12, P(3)), (ti + 17, P())] + hold + [(to, P()), (to + 12, P(80))]
            s = [(ti, scxy(140, 85)), (ti + 12, scxy(95, 104)), (ti + 17, sc(100)), (to, sc(100)), (to + 12, scxy(140, 85))]
            o = [(ti, 0), (ti + 5, 100), (to + 6, 100), (to + 12, 0)]; r = None
        elif style == "rise":     # springy rise, shimmer passes while holding; float up and out
            p = [(ti, P(0, 22)), (ti + 10, P(0, -4)), (ti + 16, P(0, 1)), (ti + 20, P())] + hold + [(to, P()), (to + 12, P(0, -16))]
            s = None; o = [(ti, 0), (ti + 6, 100), (to + 4, 100), (to + 12, 0)]; r = None
        elif style == "cascade":  # letters fall like snowflakes with a tilt and land with a squash; then sink into the snow
            rot = (-14 if i % 2 else 12)
            p = [(ti, P(0, -46)), (ti + 12, P(0, 2)), (ti + 16, P(0, -3)), (ti + 20, P())] + hold + [(to, P()), (to + 12, P(0, 26))]
            s = [(ti, sc(100)), (ti + 12, scxy(112, 86)), (ti + 16, scxy(97, 104)), (ti + 20, sc(100)), (to, sc(100)), (to + 12, scxy(100, 70))]
            r = [(ti, rot), (ti + 12, 0), (to, 0), (to + 12, -rot / 2)]
            o = [(ti, 0), (ti + 5, 100), (to + 6, 100), (to + 12, 0)]
        elif style == "reveal":   # letters pop in a scattered order like twinkling lights; shrink away
            p = [(ti, P())] + hold
            s = [(ti, sc(0)), (ti + 7, sc(125)), (ti + 12, sc(100)), (to, sc(100)), (to + 9, sc(0))]
            o = [(ti, 0), (ti + 4, 100), (to + 6, 100), (to + 9, 0)]; r = None
        else:                     # cinematic: the line arrives spread out and slowly tracks together, then spreads out again
            spread = (k - 0.5) * 60
            p = [(t0, P(spread, 0)), (t0 + 38, P())] + hold + [(t0 + OUT_AT, P()), (t0 + OUT_AT + 18, P(spread * 0.8, 0))]
            s = [(t0, sc(115)), (t0 + 40, sc(100)), (t0 + OUT_AT, sc(100)), (t0 + OUT_AT + 18, sc(108))]
            o = [(t0 + i * 0.8, 0), (t0 + 24 + i * 0.8, 100), (t0 + OUT_AT, 100), (t0 + OUT_AT + 16, 0)]; r = None
        ease = EO if style != "cinematic" else SM
        return m.img_layer(l["id"], p=A(p, ease), s=A(s, BACK if style == "reveal" else ease) if s else None,
                           r=A(r, ease) if r else None, o=A(o), ip=0, op=LOOP)

    for style in styles:
        L = []
        for n, ln in enumerate(info["lines"]):
            t0, lt = n * SPAN + 2, ln["letters"]; cnt = len(lt)
            if style == "reveal":                          # scattered pop order (fixed, so it repeats every loop)
                rnd = list(range(cnt)); __import__("random").Random(5 + n).shuffle(rnd); order = {i: rnd.index(i) * 0.8 for i in range(cnt)}
            else:
                order = {i: i for i in range(cnt)}
            L += [letter(l, i, cnt, t0, style, order) for i, l in enumerate(lt)]
            L.append(m.img_layer(f"shadow{n + 1}", o=A([(t0 + 6, 0), (t0 + SET, 100), (t0 + OUT_AT + 6, 100), (t0 + OUT_AT + 20, 0)])))
            if style == "story": L.append(m.light_bar(t0 - 2, t0 + cnt * 2 + 10))
            if style == "rise":  L.append(m.light_bar(t0 + 56, t0 + 78))
        # little gold sparkles twinkle above the text the whole time
        import random; random.seed(11)
        for (x, y, r, rise, per, ph) in [(80, 10, 2.2, 8, 60, 0), (140, 5, 1.5, 6, 50, 18), (205, 8, 2, 7, 70, 30),
                                         (262, 6, 1.8, 7, 56, 10), (300, 14, 1.6, 8, 64, 40), (110, 18, 1.3, 6, 48, 24)]:
            L += m.spark(x, y, r, ph, rise, per)
        L += scene_layers(m, LOOP)                         # trees, gifts, window glow, smoke, snowflakes
        L.append(m.img_layer("scene"))                     # still part of the scene (snow bank, cabin), at the back
        RANK = {"spark": 0, "light": 1, "snowflake": 4, "gifts": 7, "tree-r": 7, "tree-l": 7, "window-glow": 7.5, "smoke": 8, "scene": 9}
        rank = lambda l: 5 if l["nm"].startswith("shadow") else RANK.get(l["nm"], 3)
        L.sort(key=rank)
        for n, l in enumerate(L): l["ind"] = n + 1; l.pop("_role", None)
        pieces = ["scene", *PARTS] + [f"shadow{n + 1}" for n in range(len(info["lines"]))] + [l["id"] for ln in info["lines"] for l in ln["letters"]]
        assets = [{"id": pc, "w": 375 * K, "h": 70 * K, "u": "", "e": 1,
                   "p": "data:image/png;base64," + base64.b64encode(open(os.path.join(SRC, f"title-{pc}@3x.png"), "rb").read()).decode()}
                  for pc in pieces]
        doc = {"v": "5.7.4", "fr": 30, "ip": 0, "op": LOOP, "w": 375, "h": 70, "nm": f"hellotunes-{FEST}-v1-{style}", "ddd": 0,
               "assets": assets, "layers": L, "markers": []}
        out = os.path.join(ROOT, "lottie", FEST, f"v1-{style}.json"); os.makedirs(os.path.dirname(out), exist_ok=True)
        json.dump(doc, open(out, "w"), separators=(",", ":")); print(out, f"{os.path.getsize(out) / 1e3:.0f} KB")
    return FESTIVAL

def add_to_manifest():
    p = os.path.join(ROOT, "lottie", "manifest.json"); m = json.load(open(p))
    m["festivals"] = [f for f in m["festivals"] if f["id"] != FEST]
    i = next((n + 1 for n, f in enumerate(m["festivals"]) if f["id"] == "christmas"), len(m["festivals"]))
    m["festivals"].insert(i, FESTIVAL)
    json.dump(m, open(p, "w"), indent=1, ensure_ascii=False)

if __name__ == "__main__":
    build_bg(); build_scene(); build_text(); add_to_manifest()
