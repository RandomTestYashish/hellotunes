#!/usr/bin/env python3
"""Text Lottie (375x70) for "Diwali · Happy Diwali (Figma)", built from the Figma title artwork.

The Figma "Happy Diwali" lockup (hellotune page, node 81931:5811) is rendered by tools/figma-title.html into five
transparent @3x pieces on the 375x70 slot (assets/figma/diwali/title-*.png): shadow, happy, diwali, diya, flame.
Each piece is an image layer, so the type, gradients and the diya texture stay exactly as designed in Figma;
the motion is added here: 6 styles matching the panel (story, sweep, rise, cascade, reveal, cinematic).
"""
import base64, json, math, os, random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "assets", "figma", "diwali")
W, H, FPS, LOOP = 375, 70, 30, 180
FEST = "diwali-figma"
PIECES = ["shadow", "happy", "diwali", "diya", "flame"]
# piece centres on the slot (from the Figma frame) used as transform anchors
C = {"shadow": (188, 62), "happy": (105, 45), "diwali": (276, 45), "diya": (195, 52), "flame": (195, 56)}
# roles above are the Diwali names; another lockup can reuse build() by calling configure() (see make_xmas_cabin_lottie.py)
NAMES = {}            # role -> layer name / image file piece, e.g. {"happy": "merry", "diya": "tree", "flame": "star"}
LABEL = "Diwali · Happy Diwali (Figma)"
BACKDROP = None       # optional full-slot still image (title-<name>@3x.png) held under the lockup for the whole loop
def configure(fest, folder, centres, names, label, backdrop=None):
    global FEST, D, LABEL, BACKDROP
    FEST, D, LABEL, BACKDROP = fest, folder, label, backdrop
    C.clear(); C.update(centres); NAMES.clear(); NAMES.update(names)
OUT, IN, SMOOTH, LIN = (0.16, 1, 0.3, 1), (0.7, 0, 0.84, 0), (0.45, 0, 0.55, 1), (0, 0, 1, 1)
BACK = (0.34, 1.56, 0.64, 1)

def static(v): return {"a": 0, "k": v}
def anim(keys, easing=SMOOTH):
    keys = sorted(keys, key=lambda k: k[0])
    if len(keys) == 1: return static(keys[0][1])
    out = []
    for j, (t, v) in enumerate(keys):
        k = {"t": round(t, 2), "s": v if isinstance(v, list) else [v]}
        if j < len(keys) - 1:
            e = easing[j] if isinstance(easing, list) else easing
            n = len(k["s"])
            k["o"] = {"x": [e[0]] * n, "y": [e[1]] * n}; k["i"] = {"x": [e[2]] * n, "y": [e[3]] * n}
        out.append(k)
    return {"a": 1, "k": out}

def img_layer(piece, p=None, s=None, o=None, r=None, ip=0, op=LOOP, bm=0, masks=None):
    cx, cy = C[piece]
    l = {"ddd": 0, "ty": 2, "nm": NAMES.get(piece, piece), "_role": piece, "refId": piece, "sr": 1, "ao": 0, "ip": ip, "op": op, "st": 0, "bm": bm,
         "ks": {"o": o or static(100), "r": r or static(0), "p": p or static([cx, cy, 0]),
                "a": static([cx * 3, cy * 3, 0]), "s": s or static([100 / 3, 100 / 3, 100])}}
    if masks: l["hasMask"] = True; l["masksProperties"] = masks
    return l

def sc(v): return [v / 3, v / 3, 100]                      # image layers are @3x
def scxy(x, y): return [x / 3, y / 3, 100]

def spark(x, y, r, t0, rise, period, col="#FFB933"):
    """Figma's soft gold sparkle (blurred #FFB933 dot): fades in, drifts up, fades out; seamless loop."""
    grad = {"ty": "gf", "o": static(100), "r": 1, "t": 2, "nm": "soft", "s": static([0, 0]), "e": static([r * 2.2, 0]), "h": static(0), "a": static(0),
            "g": {"p": 3, "k": static([0, 1, .85, .45, .5, 1, .73, .2, 1, 1, .73, .2, 0, 1, .5, .9, 1, 0])}}
    core = {"ty": "gr", "nm": "dot", "it": [{"ty": "el", "p": static([0, 0]), "s": static([r * 4.4, r * 4.4]), "nm": "e"}, grad,
                                             {"ty": "tr", "p": static([0, 0]), "a": static([0, 0]), "s": static([100, 100]), "r": static(0), "o": static(100), "sk": static(0), "sa": static(0)}]}
    layers, start = [], t0 - period
    while start < LOOP:
        layers.append({"ddd": 0, "ty": 4, "nm": "spark", "sr": 1, "ao": 0, "ip": max(0, int(start)), "op": min(LOOP, int(start + period) + 1), "st": 0, "bm": 2,
                       "shapes": [core],
                       "ks": {"o": anim([(start, 0), (start + period * .25, 100), (start + period * .7, 80), (start + period, 0)]),
                              "r": static(0), "a": static([0, 0, 0]), "s": anim([(start, [40, 40, 100]), (start + period * .3, [100, 100, 100]), (start + period, [60, 60, 100])]),
                              "p": anim([(start, [x, y, 0]), (start + period, [x + random.uniform(-3, 3), y - rise, 0])], SMOOTH)}})
        start += period
    return layers

def flame_flicker(t_on, t_off):
    """flame lights up (scale from the wick) then flickers: Figma flame image + screen-blended glow."""
    keys_s, keys_r, f = [(t_on, scxy(10, 10)), (t_on + 8, scxy(108, 116)), (t_on + 14, scxy(100, 100))], [], t_on + 14
    rnd = random.Random(7)
    while f < t_off - 6:
        keys_s.append((f, scxy(rnd.uniform(95, 103), rnd.uniform(96, 108)))); keys_r.append((f, rnd.uniform(-3, 3))); f += rnd.uniform(4, 7)
    keys_s += [(t_off, scxy(100, 100)), (t_off + 8, scxy(10, 10))]
    keys_r = [(t_on, 0)] + keys_r + [(t_off, 0)]
    return img_layer("flame", s=anim(keys_s), r=anim(keys_r), o=anim([(t_on, 0), (t_on + 4, 100), (t_off + 4, 100), (t_off + 8, 0)]),
                     ip=int(t_on), op=min(LOOP, int(t_off + 9)))

def sparks(t0):
    random.seed(11); out = []; ox, oy = C["diya"][0] - 195, C["diya"][1] - 52      # sparkles sit around the centre motif
    for (x, y, r, rise, per, ph) in [(179, 36, 2.6, 14, 60, 0), (184, 14, 1.5, 10, 50, 18), (206, 6, 2.2, 8, 70, 30),
                                     (214, 28, 2.2, 12, 56, 10), (172, 20, 1.6, 10, 64, 40), (220, 14, 1.4, 9, 48, 24)]:
        out += spark(x + ox, y + oy, r, t0 + ph, rise, per)
    return out

def mask_wipe(t0, t1, x_from=-10, x_to=W + 10, feather=24):
    """rectangular mask whose right edge sweeps x_from -> x_to (in image px, layer is @3x)."""
    def rect(xr): return {"c": True, "v": [[-60, -60], [xr * 3, -60], [xr * 3, H * 3 + 60], [-60, H * 3 + 60]], "i": [[0, 0]] * 4, "o": [[0, 0]] * 4}
    return [{"inv": False, "mode": "a", "nm": "wipe", "o": static(100), "x": static(0), "f": static([feather * 3, feather * 3]) if False else static([0, 0]),
             "pt": {"a": 1, "k": [{"t": t0, "s": [rect(x_from)], "o": {"x": [SMOOTH[0]], "y": [SMOOTH[1]]}, "i": {"x": [SMOOTH[2]], "y": [SMOOTH[3]]}},
                                  {"t": t1, "s": [rect(x_to)]}]}}]

def light_bar(t0, t1):
    bar = {"ty": "gr", "nm": "bar", "it": [{"ty": "el", "p": static([0, 0]), "s": static([22, 70]), "nm": "e"},
           {"ty": "gf", "o": static(100), "r": 1, "t": 2, "nm": "g", "s": static([0, 0]), "e": static([18, 0]), "h": static(0), "a": static(0),
            "g": {"p": 2, "k": static([0, 1, .93, .7, 1, 1, .87, .6, 0, .6, 1, 0])}},
           {"ty": "tr", "p": static([0, 0]), "a": static([0, 0]), "s": static([100, 100]), "r": static(0), "o": static(100), "sk": static(0), "sa": static(0)}]}
    return {"ddd": 0, "ty": 4, "nm": "light", "sr": 1, "ao": 0, "ip": int(t0), "op": int(t1) + 1, "st": 0, "bm": 2, "shapes": [bar],
            "ks": {"o": anim([(t0, 0), (t0 + 4, 100), (t1 - 4, 100), (t1, 0)]), "r": static(0), "a": static([0, 0, 0]), "s": static([100, 100, 100]),
                   "p": anim([(t0, [30, 40, 0]), (t1, [345, 40, 0])], SMOOTH)}}

def build(style):
    L, T_OUT = [], 158                                  # hold, then everything leaves by ~176 for a clean loop
    hx, hy = C["happy"]; dx, dy = C["diwali"]; yx, yy = C["diya"]
    fade_out = lambda t: [(t, 100), (t + 12, 0)]
    if style == "story":        # diya rises & lights, words slide out from behind it, light sweep, embers
        L.append(img_layer("diya", p=anim([(0, [yx, yy + 30, 0]), (16, [yx, yy - 2, 0]), (24, [yx, yy, 0]), (T_OUT + 4, [yx, yy, 0]), (T_OUT + 16, [yx, yy + 24, 0])], [OUT, SMOOTH, SMOOTH, IN]),
                           o=anim([(0, 0), (8, 100)] + fade_out(T_OUT + 4))))
        L.append(flame_flicker(18, T_OUT + 4))
        L.append(img_layer("happy", p=anim([(26, [hx + 70, hy, 0]), (50, [hx, hy, 0]), (T_OUT, [hx, hy, 0]), (T_OUT + 12, [hx - 30, hy, 0])], [OUT, SMOOTH, IN]),
                           o=anim([(26, 0), (40, 100)] + fade_out(T_OUT))))
        L.append(img_layer("diwali", p=anim([(30, [dx - 70, dy, 0]), (54, [dx, dy, 0]), (T_OUT, [dx, dy, 0]), (T_OUT + 12, [dx + 30, dy, 0])], [OUT, SMOOTH, IN]),
                           o=anim([(30, 0), (44, 100)] + fade_out(T_OUT))))
        L.append(light_bar(70, 104))
        L += sparks(26)
    elif style == "sweep":      # words sweep in from opposite edges and cross out
        L.append(img_layer("happy", p=anim([(4, [hx - 220, hy, 0]), (26, [hx + 6, hy, 0]), (34, [hx, hy, 0]), (T_OUT, [hx, hy, 0]), (T_OUT + 14, [hx + 330, hy, 0])], [OUT, SMOOTH, SMOOTH, IN]),
                           s=anim([(4, scxy(130, 92)), (26, scxy(96, 103)), (34, sc(100)), (T_OUT, sc(100)), (T_OUT + 14, scxy(125, 94))]),
                           o=anim([(4, 0), (12, 100), (T_OUT + 8, 100), (T_OUT + 14, 0)])))
        L.append(img_layer("diwali", p=anim([(10, [dx + 220, dy, 0]), (32, [dx - 6, dy, 0]), (40, [dx, dy, 0]), (T_OUT, [dx, dy, 0]), (T_OUT + 14, [dx - 330, dy, 0])], [OUT, SMOOTH, SMOOTH, IN]),
                           s=anim([(10, scxy(130, 92)), (32, scxy(96, 103)), (40, sc(100)), (T_OUT, sc(100)), (T_OUT + 14, scxy(125, 94))]),
                           o=anim([(10, 0), (18, 100), (T_OUT + 8, 100), (T_OUT + 14, 0)])))
        L.append(img_layer("diya", s=anim([(30, sc(0)), (44, sc(112)), (52, sc(100)), (T_OUT, sc(100)), (T_OUT + 10, sc(0))], [OUT, SMOOTH, SMOOTH, IN])))
        L.append(flame_flicker(44, T_OUT))
        L += sparks(48)
    elif style == "rise":       # springy staggered rise: Happy, diya, Diwali
        for i, pc in enumerate(["happy", "diya", "diwali"]):
            x, y = C[pc]; t0 = 6 + i * 9
            L.append(img_layer(pc, p=anim([(t0, [x, y + 26, 0]), (t0 + 14, [x, y - 4, 0]), (t0 + 22, [x, y + 1, 0]), (t0 + 28, [x, y, 0]), (T_OUT + i * 3, [x, y, 0]), (T_OUT + i * 3 + 12, [x, y - 16, 0])],
                                           [OUT, SMOOTH, SMOOTH, SMOOTH, IN]),
                               o=anim([(t0, 0), (t0 + 8, 100)] + fade_out(T_OUT + i * 3))))
        L.append(flame_flicker(30, T_OUT + 3))
        L += sparks(34)
    elif style == "cascade":    # drop from above with a bounce + squash
        for i, pc in enumerate(["happy", "diya", "diwali"]):
            x, y = C[pc]; t0 = 4 + i * 7
            L.append(img_layer(pc, p=anim([(t0, [x, y - 50, 0]), (t0 + 12, [x, y + 2, 0]), (t0 + 18, [x, y - 5, 0]), (t0 + 24, [x, y, 0]), (T_OUT + i * 2, [x, y, 0]), (T_OUT + i * 2 + 12, [x, y + 30, 0])],
                                           [IN, OUT, SMOOTH, SMOOTH, IN]),
                               s=anim([(t0, scxy(92, 115)), (t0 + 12, scxy(112, 86)), (t0 + 18, scxy(97, 104)), (t0 + 24, sc(100)), (T_OUT + i * 2, sc(100)), (T_OUT + i * 2 + 12, scxy(100, 70))]),
                               o=anim([(t0, 0), (t0 + 5, 100)] + fade_out(T_OUT + i * 2))))
        L.append(flame_flicker(32, T_OUT + 2))
        L += sparks(36)
    elif style == "reveal":     # a light passes left -> right and reveals the lockup behind it
        for pc in ["happy", "diya", "diwali"]:
            L.append(img_layer(pc, o=anim([(6, 100)] + fade_out(T_OUT)), masks=mask_wipe(6, 40)))
        L.append(flame_flicker(26, T_OUT))
        L.append(light_bar(4, 42))
        L.append(light_bar(110, 140))
        L += sparks(30)
    else:                        # cinematic: slow push-in, words track together, long fades
        L.append(img_layer("happy", p=anim([(0, [hx - 26, hy + 2, 0]), (60, [hx, hy, 0]), (T_OUT, [hx, hy, 0]), (T_OUT + 18, [hx - 10, hy - 2, 0])], SMOOTH),
                           s=anim([(0, sc(112)), (60, sc(100)), (T_OUT, sc(100)), (T_OUT + 18, sc(104))]), o=anim([(0, 0), (30, 100), (T_OUT, 100), (T_OUT + 16, 0)])))
        L.append(img_layer("diwali", p=anim([(0, [dx + 26, dy + 2, 0]), (60, [dx, dy, 0]), (T_OUT, [dx, dy, 0]), (T_OUT + 18, [dx + 10, dy - 2, 0])], SMOOTH),
                           s=anim([(0, sc(112)), (60, sc(100)), (T_OUT, sc(100)), (T_OUT + 18, sc(104))]), o=anim([(0, 0), (30, 100), (T_OUT, 100), (T_OUT + 16, 0)])))
        L.append(img_layer("diya", s=anim([(10, sc(118)), (60, sc(100)), (T_OUT, sc(100)), (T_OUT + 18, sc(104))]), o=anim([(10, 0), (36, 100), (T_OUT, 100), (T_OUT + 16, 0)])))
        L.append(flame_flicker(40, T_OUT + 4))
        L += sparks(44)
    # Figma's soft shadow under the lockup (always, fades with it)
    L.append(img_layer("shadow", o=anim([(10, 0), (40, 100), (T_OUT, 100), (T_OUT + 14, 0)])))
    # z-order: lottie draws the first layer on top -> sparks/light on top, then flame, diya (words slide out from behind it), words, shadow
    if BACKDROP:
        C[BACKDROP] = (W / 2, H / 2); L.append(img_layer(BACKDROP))
    order = {"spark": 0, "light": 1, "flame": 2, "diya": 2.5, "happy": 3, "diwali": 3, "shadow": 5, BACKDROP: 6}
    L.sort(key=lambda l: order.get(l.get("_role", l["nm"]), 3))
    for n, l in enumerate(L): l["ind"] = n + 1; l.pop("_role", None)
    assets = []
    for pc in PIECES + ([BACKDROP] if BACKDROP else []):
        b64 = base64.b64encode(open(os.path.join(D, f"title-{NAMES.get(pc, pc)}@3x.png"), "rb").read()).decode()
        assets.append({"id": pc, "w": W * 3, "h": H * 3, "u": "", "p": "data:image/png;base64," + b64, "e": 1})
    doc = {"v": "5.7.4", "fr": FPS, "ip": 0, "op": LOOP, "w": W, "h": H, "nm": f"hellotunes-{FEST}-v1-{style}", "ddd": 0,
           "assets": assets, "layers": L, "markers": []}
    out = os.path.join(ROOT, "lottie", FEST, f"v1-{style}.json"); os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as f: json.dump(doc, f, separators=(",", ":"))
    return out

FESTIVAL = {"id": FEST, "label": "Diwali · Happy Diwali (Figma)", "versions": [{"id": "v1", "label": "Happy Diwali · Figma artwork"}]}

def build_all(styles):
    for s in styles: build(s)
    return FESTIVAL

if __name__ == "__main__":
    for s in ["story", "sweep", "rise", "cascade", "reveal", "cinematic"]: print(build(s))
