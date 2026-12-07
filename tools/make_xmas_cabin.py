#!/usr/bin/env python3
"""Christmas · Snowy Cabin: green aurora sky, snowy cabin scene + gold "Happy Holidays / with top Hellotunes" in the 375x70 text slot.

  BG   : assets/figma/christmas-cabin/sky-green.jpg (aurora sky, fades to white) scaled to the 375 wide header,
         snow (the cabin art's snow colour fading to white) filling it below the text slot
         -> assets/bg-christmas-cabin.jpg (1125x1059, @3x) + static lottie/christmas-cabin/bg-375x353.json
  SCENE: assets/figma/christmas-cabin/snow-cabin-375x353.png (transparent snow, tree + gifts, cabin) refitted into the
         375x70 text slot -> title-scene@3x.png: snow runs the full width along the bottom, the tree + gifts (left)
         and the cabin (right) are shrunk to fit the 70px height and sit on it; transparent above
  TEXT : title pieces from tools/render_xmas_cabin_title.js (transparent, no background, drawn above the scene)
         animated with the same 6 styles as the Diwali Figma lockup (tools/make_figma_lottie.py), the scene held
         still underneath -> lottie/christmas-cabin/v1-<style>.json
Usage (repo root):  node tools/render_xmas_cabin_title.js && python3 tools/make_xmas_cabin.py
"""
import base64, importlib.util, io, json, os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets", "figma", "christmas-cabin")
FEST, K = "christmas-cabin", 3
FESTIVAL = {"id": FEST, "label": "Christmas · Snowy Cabin", "versions": [{"id": "v1", "label": "Happy Holidays → with top Hellotunes"}]}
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

def build_scene():
    """refit the 375x353 snowy cabin art (content y 122..235) into the 375x70 slot, @3x"""
    src = Image.open(os.path.join(SRC, "snow-cabin-375x353.png")).convert("RGBA")
    up = lambda im, w, h: im.resize((round(w * K), round(h * K)), Image.LANCZOS)
    out = Image.new("RGBA", (375 * K, 70 * K), (0, 0, 0, 0))
    SNOW_TOP = 50                                       # slot y where the snow bank starts
    snow = src.crop((90, 194, 270, 236))                # plain snow bank from the middle (no gifts / fence in it),
    out.alpha_composite(up(snow, 375, 70 - SNOW_TOP), (0, SNOW_TOP * K))   # stretched to the full width: snow is shapeless
    f = 0.6                                             # tree + gifts and cabin shrink to 60% so they fit the 70px slot
    for box, right in [((0, 132, 84, 212), False), ((276, 118, 375, 212), True)]:
        g = src.crop(box); w, h = g.size
        g = up(g, w * f, h * f)
        a = g.split()[3]; fade = 10 * K                 # fade the cut-out's bottom so it melts into the snow bank
        for y in range(g.height - fade, g.height):
            k = (g.height - y) / fade
            a.paste(a.crop((0, y, g.width, y + 1)).point(lambda v, k=k: int(v * k)), (0, y))
        g.putalpha(a)
        x = 375 * K - g.width if right else 0
        out.alpha_composite(g, (x, (SNOW_TOP + 10) * K - g.height))   # stand them in the snow, not on its edge
    out.save(os.path.join(SRC, "title-scene@3x.png"))
    print(f"{FEST}: assets/figma/christmas-cabin/title-scene@3x.png (snow + cabin refitted to 375x70)")

def build_text(styles=STYLES):
    spec = importlib.util.spec_from_file_location("mfl", os.path.join(ROOT, "tools", "make_figma_lottie.py"))
    mfl = importlib.util.module_from_spec(spec); spec.loader.exec_module(mfl)
    c = json.load(open(os.path.join(SRC, "title-centres.json")))
    # line 1 "Happy Holidays" moves like "Happy" / "Diwali", line 2 "with top Hellotunes" like the diya, the star like its flame
    centres = {"shadow": tuple(c["shadow"]), "happy": tuple(c["happy"]), "diwali": tuple(c["holidays"]),
               "diya": tuple(c["tagline"]), "flame": tuple(c["star"])}
    mfl.configure(FEST, SRC, centres, {"happy": "happy", "diwali": "holidays", "diya": "tagline", "flame": "star"}, FESTIVAL["label"],
                  backdrop="scene")
    for s in styles: print(mfl.build(s))
    return FESTIVAL

def add_to_manifest():
    p = os.path.join(ROOT, "lottie", "manifest.json"); m = json.load(open(p))
    m["festivals"] = [f for f in m["festivals"] if f["id"] != FEST]
    i = next((n + 1 for n, f in enumerate(m["festivals"]) if f["id"] == "christmas"), len(m["festivals"]))
    m["festivals"].insert(i, FESTIVAL)
    json.dump(m, open(p, "w"), indent=1, ensure_ascii=False)

if __name__ == "__main__":
    build_bg(); build_scene(); build_text(); add_to_manifest()
