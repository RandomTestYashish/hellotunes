#!/usr/bin/env python3
"""Diwali · Festive Lights: plum night sky with marigold toran and kandils, a diya-lit ledge strip with a festive house,
and gold "Happy Diwali" / "with top Hellotunes" taking turns in the 375x70 text slot. All art is drawn here as
vector (tools/render_diwali_lights_art.js), no paid generator.

  BG   : assets/figma/diwali-lights/sky.png -> assets/bg-diwali-lights.jpg (1125x1059, @3x) + lottie/diwali-lights/bg-375x353.json
  SCENE: assets/figma/diwali-lights/title-scene@3x.png (ledge, diyas, samai, marigolds, house) held still in the text
         Lottie, brought to life with Lottie shapes: every diya / samai flame flickers with a glow, the house windows
         breathe, the roof bulbs chase, and small firework bursts pop in the corners
  TEXT : letter pieces from tools/render_xmas_cabin_title.js (Yatra One, gold with a maroon outline), animated with the
         same 6 letter-by-letter styles as Christmas · Snowy Cabin (tools/make_xmas_cabin.py build_text)
Usage (repo root):
  node tools/render_diwali_lights_art.js
  MAXW=222 OUTLINE='#540C04' node tools/render_xmas_cabin_title.js assets/figma/diwali-lights YatraOne-Regular.woff2 'Happy Diwali' 'with top Hellotunes'
  python3 tools/make_diwali_lights.py
"""
import base64, importlib.util, io, json, math, os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets", "figma", "diwali-lights")
FEST, K = "diwali-lights", 3
FESTIVAL = {"id": FEST, "label": "Diwali · Festive Lights", "versions": [{"id": "v1", "label": "Happy Diwali, then with top Hellotunes"}]}

def build_bg():
    W, H = 375 * K, 353 * K
    sky = Image.open(os.path.join(SRC, "sky.png")).convert("RGB")
    buf = io.BytesIO(); sky.save(buf, "JPEG", quality=90, optimize=True, progressive=True)
    open(os.path.join(ROOT, "assets", "bg-diwali-lights.jpg"), "wb").write(buf.getvalue())
    uri = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    doc = {"v": "5.7.4", "fr": 30, "ip": 0, "op": 180, "w": 375, "h": 353, "nm": f"hellotunes-{FEST}-bg-375x353", "ddd": 0,
           "assets": [{"id": "bg", "w": W, "h": H, "u": "", "p": uri, "e": 1}],
           "layers": [{"ddd": 0, "ind": 1, "ty": 2, "nm": "bg", "refId": "bg", "sr": 1,
                       "ks": {"o": {"a": 0, "k": 100}, "r": {"a": 0, "k": 0}, "p": {"a": 0, "k": [0, 0, 0]},
                              "a": {"a": 0, "k": [0, 0, 0]}, "s": {"a": 0, "k": [100 / K, 100 / K, 100]}},
                       "ao": 0, "ip": 0, "op": 180, "st": 0, "bm": 0}], "markers": []}
    out = os.path.join(ROOT, "lottie", FEST, "bg-375x353.json"); os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(doc, open(out, "w"), separators=(",", ":"))
    print(f"{FEST}: assets/bg-diwali-lights.jpg {len(buf.getvalue()) / 1e3:.0f} KB + lottie/{FEST}/bg-375x353.json")

def scene_layers(m, LOOP):
    """diya / samai flames flicker with a warm glow, windows breathe, roof bulbs chase, corner fireworks pop."""
    info = json.load(open(os.path.join(SRC, "scene.json")))
    A, st = m.anim, m.static
    rnd = __import__("random").Random(9)
    L = []
    def tr(): return {"ty": "tr", "p": st([0, 0]), "a": st([0, 0]), "s": st([100, 100]), "r": st(0), "o": st(100), "sk": st(0), "sa": st(0)}
    def shape(nm, items, p, o=None, s=None, r=None, ip=0, op=LOOP, bm=0):
        return {"ddd": 0, "ty": 4, "nm": nm, "sr": 1, "ao": 0, "ip": ip, "op": op, "st": 0, "bm": bm, "shapes": items,
                "ks": {"o": o or st(100), "r": r or st(0), "a": st([0, 0, 0]), "s": s or st([100, 100, 100]), "p": p}}
    def glow(rad, col, a0=1):                # radial gradient disc: solid core -> clear edge
        return [{"ty": "gr", "nm": "g", "it": [{"ty": "el", "p": st([0, 0]), "s": st([rad * 2, rad * 2]), "nm": "e"},
                {"ty": "gf", "o": st(100), "r": 1, "t": 2, "nm": "g", "s": st([0, 0]), "e": st([rad, 0]), "h": st(0), "a": st(0),
                 "g": {"p": 2, "k": st([0, *col, 1, *col, 0, a0, .35, a0 * .55, 1, 0])}}, tr()]}]
    def drop(sz):                            # teardrop flame, tip up, base at (0, 0)
        w, h = sz * 1.15, sz * 2.6
        v = [[0, -h], [w, -h * .3], [0, 0], [-w, -h * .3]]                      # tip, right bulge, base, left bulge
        i = [[-w * .15, 0], [0, -h * .35], [w * .55, 0], [0, h * .3]]          # in-tangents
        o = [[w * .15, 0], [0, h * .3], [-w * .55, 0], [0, -h * .35]]          # out-tangents
        path = {"ty": "sh", "nm": "p", "ks": st({"c": True, "v": v, "i": i, "o": o})}
        grad = {"ty": "gf", "o": st(100), "r": 1, "t": 1, "nm": "g", "s": st([0, 0]), "e": st([0, -h]), "h": st(0), "a": st(0),
                "g": {"p": 3, "k": st([0, 1, .55, .12, .5, 1, .82, .3, 1, 1, .97, .78])}}
        core = {"ty": "gr", "nm": "core", "it": [{"ty": "el", "p": st([0, -h * .22]), "s": st([w * .7, h * .38]), "nm": "c"},
                {"ty": "fl", "c": st([1, 1, .93, 1]), "o": st(85), "r": 1, "nm": "f"}, tr()]}
        return [core, {"ty": "gr", "nm": "flame", "it": [path, grad, tr()]}]
    # flames: flicker = jittered scale (from the wick) + small lean, warm glow behind breathing with it
    for n, (x, y, sz) in enumerate(info["flames"]):
        keys_s, keys_r, keys_g, t = [], [], [], 0
        while t < LOOP - 4:
            keys_s.append((t, [rnd.uniform(88, 104), rnd.uniform(86, 112), 100])); keys_r.append((t, rnd.uniform(-6, 6)))
            keys_g.append((t, rnd.uniform(55, 85))); t += rnd.uniform(3, 6)
        keys_s.append((LOOP, keys_s[0][1])); keys_r.append((LOOP, keys_r[0][1])); keys_g.append((LOOP, keys_g[0][1]))
        L.append(shape("flame-glow", glow(6.5 * sz, [1, .7, .25]), st([x, y - 2.5 * sz, 0]), o=A(keys_g, m.SMOOTH), bm=2))
        L.append(shape("flame", drop(1.55 * sz), st([x, y + .6, 0]), s=A(keys_s, m.SMOOTH), r=A(keys_r, m.SMOOTH)))
    # house windows: warm glow breathing
    for (x, y) in info["windows"]:
        L.append(shape("window-glow", glow(6, [1, .78, .35], .9), st([x, y, 0]),
                       o=A([(0, 35), (LOOP * .25, 80), (LOOP * .5, 35), (LOOP * .75, 80), (LOOP, 35)], m.SMOOTH), bm=2))
    # roof bulbs: colours chase along the string (each bulb pulses, offset along the line)
    cols = [[1, .82, .3], [1, .35, .45], [.45, .9, 1], [.6, 1, .5]]
    per = LOOP / 6
    for i, (x, y) in enumerate(info["bulbs"]):
        ph = (i % 6) / 6 * per; keys = []
        for c in range(-1, 7):
            t0 = c * per + ph
            keys += [(t0, 25), (t0 + per * .2, 100), (t0 + per * .55, 25)]
        keys = sorted({round(t, 2): v for t, v in keys if 0 <= t <= LOOP}.items())
        if keys[0][0] > 0: keys.insert(0, (0, 25))
        if keys[-1][0] < LOOP: keys.append((LOOP, keys[0][1]))
        col = cols[i % 4]
        L.append(shape("bulb", [{"ty": "gr", "nm": "b", "it": [{"ty": "el", "p": st([0, 0]), "s": st([2.4, 2.4]), "nm": "e"},
                                  {"ty": "fl", "c": st([*col, 1]), "o": st(100), "r": 1, "nm": "f"}, tr()]}] + glow(3.2, col, .8),
                       st([x, y, 0]), o=A(keys, m.SMOOTH), bm=0))
    # small firework bursts in the top corners (over the samai and the house), twice each per loop
    for (cx, cy, rad, col, times) in [(40, 10, 9, [1, .8, .3], (20, 125)), (352, 7, 7, [1, .45, .7], (72, 178)), (300, 12, 6, [.5, .9, 1], (160,))]:
        for t0 in times:
            rays = []
            for k in range(12):
                a = k / 12 * math.tau
                rays.append({"ty": "gr", "nm": "ray", "it": [{"ty": "el", "p": st([math.cos(a) * rad, math.sin(a) * rad]), "s": st([1.3, 1.3]), "nm": "d"},
                             {"ty": "fl", "c": st([*col, 1]), "o": st(100), "r": 1, "nm": "f"}, tr()]})
            ip, op = t0, min(LOOP, t0 + 26)
            L.append(shape("firework", rays + glow(rad * .6, col, .6), st([cx, cy, 0]), ip=ip, op=op,
                           s=A([(t0, [15, 15, 100]), (t0 + 10, [100, 100, 100]), (t0 + 26, [125, 125, 100])], m.OUT),
                           o=A([(t0, 0), (t0 + 3, 100), (t0 + 14, 85), (t0 + 26, 0)])))
    return L

def build_text():
    spec = importlib.util.spec_from_file_location("mxc", os.path.join(ROOT, "tools", "make_xmas_cabin.py"))
    x = importlib.util.module_from_spec(spec); spec.loader.exec_module(x)
    x.FEST, x.SRC, x.FESTIVAL, x.PARTS, x.scene_layers = FEST, SRC, FESTIVAL, {}, scene_layers
    x.RANK.update({"firework": 2, "bulb": 6, "flame": 6, "flame-glow": 6.5, "window-glow": 7.5})
    return x.build_text()

def add_to_manifest():
    p = os.path.join(ROOT, "lottie", "manifest.json"); m = json.load(open(p))
    m["festivals"] = [f for f in m["festivals"] if f["id"] != FEST]
    i = next((n + 1 for n, f in enumerate(m["festivals"]) if f["id"] == "diwali-figma"), len(m["festivals"]))
    m["festivals"].insert(i, FESTIVAL)
    json.dump(m, open(p, "w"), indent=1, ensure_ascii=False)

if __name__ == "__main__":
    build_bg(); build_text(); add_to_manifest()
