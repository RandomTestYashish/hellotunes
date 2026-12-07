#!/usr/bin/env python3
"""Christmas · Snowy Cabin: green aurora sky + snowy cabin scene background, gold "Merry Christmas" title.

  BG   : assets/figma/christmas-cabin/sky-green.jpg (aurora sky, fades to white) scaled to the 375 wide header,
         with assets/figma/christmas-cabin/snow-cabin-375x353.png (transparent snow, trees, gifts, cabin) on top
         -> assets/bg-christmas-cabin.jpg (1125x1059, @3x) + static lottie/christmas-cabin/bg-375x353.json
  TEXT : title pieces from tools/render_xmas_cabin_title.js (transparent, no background) animated with the same
         6 styles as the Diwali Figma lockup (tools/make_figma_lottie.py) -> lottie/christmas-cabin/v1-<style>.json
Usage (repo root):  node tools/render_xmas_cabin_title.js && python3 tools/make_xmas_cabin.py
"""
import base64, importlib.util, io, json, os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets", "figma", "christmas-cabin")
FEST, K = "christmas-cabin", 3
FESTIVAL = {"id": FEST, "label": "Christmas · Snowy Cabin", "versions": [{"id": "v1", "label": "Merry Christmas · gold lettering"}]}
STYLES = ["story", "sweep", "rise", "cascade", "reveal", "cinematic"]

def build_bg():
    W, H = 375 * K, 353 * K
    sky = Image.open(os.path.join(SRC, "sky-green.jpg")).convert("RGB")
    sky = sky.resize((W, round(sky.height * W / sky.width)), Image.LANCZOS).crop((0, 0, W, H)).convert("RGBA")
    scene = Image.open(os.path.join(SRC, "snow-cabin-375x353.png")).convert("RGBA").resize((W, H), Image.LANCZOS)
    sky.alpha_composite(scene)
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

def build_text(styles=STYLES):
    spec = importlib.util.spec_from_file_location("mfl", os.path.join(ROOT, "tools", "make_figma_lottie.py"))
    mfl = importlib.util.module_from_spec(spec); spec.loader.exec_module(mfl)
    c = json.load(open(os.path.join(SRC, "title-centres.json")))
    centres = {"shadow": tuple(c["shadow"]), "happy": tuple(c["merry"]), "diwali": tuple(c["christmas"]),
               "diya": tuple(c["tree"]), "flame": tuple(c["star"])}
    mfl.configure(FEST, SRC, centres, {"happy": "merry", "diwali": "christmas", "diya": "tree", "flame": "star"}, FESTIVAL["label"])
    for s in styles: print(mfl.build(s))
    return FESTIVAL

def add_to_manifest():
    p = os.path.join(ROOT, "lottie", "manifest.json"); m = json.load(open(p))
    m["festivals"] = [f for f in m["festivals"] if f["id"] != FEST]
    i = next((n + 1 for n, f in enumerate(m["festivals"]) if f["id"] == "christmas"), len(m["festivals"]))
    m["festivals"].insert(i, FESTIVAL)
    json.dump(m, open(p, "w"), indent=1, ensure_ascii=False)

if __name__ == "__main__":
    build_bg(); build_text(); add_to_manifest()
