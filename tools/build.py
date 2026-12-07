#!/usr/bin/env python3
"""Build both header assets.
  1. BG  : tools/bg.html?theme=... rendered in headless Chrome -> HD JPG (1125x1059, 3x) + static BG Lottie
           diwali "Diwali Beats": assets/bg-diwali-beats.jpg, lottie/diwali/bg-375x353.json
           christmas "Holiday Mixtape": assets/bg-christmas-mixtape.jpg, lottie/christmas/bg-375x353.json
           christmas-cabin "Snowy Cabin": tools/make_xmas_cabin.py -> assets/bg-christmas-cabin.jpg, lottie/christmas-cabin/bg-375x353.json
           newyear "Hello 2027": Figma-AI art -> assets/bg-newyear-figma-ai.jpg, lottie/newyear/bg-375x353.json
  2. COVERS: tools/covers.html?theme=... -> assets/covers/<festival>/<song-id>.jpg (from data/themes.json)
  3. TEXT: tools/make_text_lottie.py -> lottie/<festival>/<version>-<style>.json + lottie/manifest.json
Usage (repo root):  python3 tools/build.py      # needs: python3 -m pip install fonttools
"""
import base64, html, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

FR, OP = 30, 180
def static_bg_lottie(theme, uri, lottie_out, k=3):
    doc = {"v": "5.7.4", "fr": FR, "ip": 0, "op": OP, "w": 375, "h": 353, "nm": f"hellotunes-{theme}-bg-375x353", "ddd": 0,
           "assets": [{"id": "bg", "w": 375 * k, "h": 353 * k, "u": "", "p": uri, "e": 1}],
           "layers": [{"ddd": 0, "ind": 1, "ty": 2, "nm": "bg", "refId": "bg", "sr": 1,
                       "ks": {"o": {"a": 0, "k": 100}, "r": {"a": 0, "k": 0}, "p": {"a": 0, "k": [0, 0, 0]},
                              "a": {"a": 0, "k": [0, 0, 0]}, "s": {"a": 0, "k": [100 / k, 100 / k, 100]}},
                       "ao": 0, "ip": 0, "op": OP, "st": 0, "bm": 0}], "markers": []}
    out = os.path.join(ROOT, lottie_out); os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as f: json.dump(doc, f, separators=(",", ":"))
    return out

def build_bg(theme, jpg, lottie_out):
    dom = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--virtual-time-budget=5000", "--dump-dom",
                          "file://" + os.path.join(ROOT, "tools", "bg.html") + f"?theme={theme}"],
                         capture_output=True, text=True, timeout=120).stdout
    m = re.search(r'<pre id="out">(data:image/jpeg;base64,[^<]+)</pre>', dom)
    if not m: sys.exit(f"bg render failed ({theme})")
    uri = html.unescape(m.group(1))
    path = os.path.join(ROOT, jpg)
    with open(path, "wb") as f: f.write(base64.b64decode(uri.split(",", 1)[1]))
    doc = {"v": "5.7.4", "fr": FR, "ip": 0, "op": OP, "w": 375, "h": 353, "nm": f"hellotunes-{theme}-bg-375x353", "ddd": 0,
           "assets": [{"id": "bg", "w": 1125, "h": 1059, "u": "", "p": uri, "e": 1}],
           "layers": [{"ddd": 0, "ind": 1, "ty": 2, "nm": "bg", "refId": "bg", "sr": 1,
                       "ks": {"o": {"a": 0, "k": 100}, "r": {"a": 0, "k": 0}, "p": {"a": 0, "k": [0, 0, 0]},
                              "a": {"a": 0, "k": [0, 0, 0]}, "s": {"a": 0, "k": [100 / 3, 100 / 3, 100]}},
                       "ao": 0, "ip": 0, "op": OP, "st": 0, "bm": 0}], "markers": []}
    out = os.path.join(ROOT, lottie_out); os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as f: json.dump(doc, f, separators=(",", ":"))
    print(f"{theme}: {jpg} {os.path.getsize(path) / 1e3:.0f} KB, {lottie_out} {os.path.getsize(out) / 1e3:.0f} KB")

def build_covers(theme):
    dom = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--allow-file-access-from-files", "--virtual-time-budget=15000", "--dump-dom",
                          "file://" + os.path.join(ROOT, "tools", "covers.html") + f"?theme={theme}"],
                         capture_output=True, text=True, timeout=180).stdout
    m = re.search(r'<pre id="out">(.+?)</pre>', dom, re.S)
    if not m or not m.group(1).strip(): sys.exit(f"cover render failed ({theme})")
    covers = json.loads(html.unescape(m.group(1)))
    d = os.path.join(ROOT, "assets", "covers", theme); os.makedirs(d, exist_ok=True)
    for cid, uri in covers.items():
        with open(os.path.join(d, f"{cid}.jpg"), "wb") as f: f.write(base64.b64decode(uri.split(",", 1)[1]))
    print(f"{theme}: {len(covers)} covers -> assets/covers/{theme}/")

build_bg("diwali", "assets/bg-diwali-beats.jpg", "lottie/diwali/bg-375x353.json")
build_bg("christmas", "assets/bg-christmas-mixtape.jpg", "lottie/christmas/bg-375x353.json")
# New Year: Figma-AI illustrated background (tools/process_newyear_art.py adds the scalloped party edge)
subprocess.run([sys.executable, os.path.join(ROOT, "tools", "process_newyear_art.py")], check=True)
ny = os.path.join(ROOT, "assets", "bg-newyear-figma-ai.jpg")
static_bg_lottie("newyear", "data:image/jpeg;base64," + base64.b64encode(open(ny, "rb").read()).decode(), "lottie/newyear/bg-375x353.json")
# Twinkle Grids: designed as vector square grids (tools/make_grid_bg.py, tools/make_holiday_grid_bg.py), shipped STATIC:
# rendered once at 3x -> HD JPG, and a static BG Lottie holding that still (only the 375x70 text animates)
def build_grid(script, fest, jpg_name, scale=3):
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", script)], check=True)
    src = os.path.join(ROOT, "lottie", fest, "_grid-source.json")
    os.replace(os.path.join(ROOT, "lottie", fest, "bg-375x353.json"), src)
    shot = os.path.join(ROOT, "assets", "_grid.png"); jpg = os.path.join(ROOT, "assets", jpg_name)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--allow-file-access-from-files", "--virtual-time-budget=5000",
                    f"--force-device-scale-factor={scale}", f"--screenshot={shot}", "--window-size=375,353",
                    "file://" + os.path.join(ROOT, "tools", "bg-shot.html") + f"?file=lottie/{fest}/_grid-source.json&f=8"], capture_output=True)
    subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "92", shot, "--out", jpg], capture_output=True)
    os.remove(shot); os.remove(src)
    uri = "data:image/jpeg;base64," + base64.b64encode(open(jpg, "rb").read()).decode()
    static_bg_lottie(fest, uri, f"lottie/{fest}/bg-375x353.json", scale)
    print(f"{fest}: @{scale}x assets/{jpg_name} {os.path.getsize(jpg) / 1e3:.0f} KB (static) + static lottie/{fest}/bg-375x353.json")
build_grid("make_grid_bg.py", "christmas-grid", "bg-christmas-twinkle-grid.jpg")
build_grid("make_holiday_grid_bg.py", "holiday-grid", "bg-holiday-midnight-gala-hd.jpg", 4)      # HD: 1500x1412
# Diwali (Figma): background + title pieces exported straight from the Figma "How it looks" frame
sys.path.insert(0, os.path.join(ROOT, "tools")); import figma_export
fuel = figma_export.export_bg(); figma_export.export_title()
static_bg_lottie("diwali-figma", fuel, "lottie/diwali-figma/bg-375x353.json")
print("diwali-figma: assets/bg-diwali-figma.jpg + title pieces (from Figma)")
# Christmas · Snowy Cabin: green sky + snowy cabin art, gold title pieces rendered with playwright
subprocess.run(["node", os.path.join(ROOT, "tools", "render_xmas_cabin_title.js")], check=True)
import make_xmas_cabin; make_xmas_cabin.build_bg()
build_covers("diwali")
build_covers("christmas")

if "--no-text" not in sys.argv:
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "make_text_lottie.py")], check=True)
