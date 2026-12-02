#!/usr/bin/env python3
"""Build both header assets.
  1. BG  : tools/bg.html rendered in headless Chrome -> assets/bg-hd.jpg (1125x1059, 3x)
           and lottie/hellotunes-bg-375x353.json (that still image held for the loop)
  2. TEXT: tools/make_text_lottie.py -> lottie/hellotunes-text-375x70.json (vector)
Usage (repo root):  python3 tools/build.py      # needs: python3 -m pip install fonttools
"""
import base64, html, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

dom = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--virtual-time-budget=5000", "--dump-dom",
                      "file://" + os.path.join(ROOT, "tools", "bg.html")], capture_output=True, text=True, timeout=120).stdout
m = re.search(r'<pre id="out">(data:image/jpeg;base64,[^<]+)</pre>', dom)
if not m: sys.exit("bg render failed")
uri = html.unescape(m.group(1))
png = os.path.join(ROOT, "assets", "bg-hd.jpg")
with open(png, "wb") as f: f.write(base64.b64decode(uri.split(",", 1)[1]))
print(f"{png}: {os.path.getsize(png) / 1e3:.0f} KB")

FR, OP = 30, 180
doc = {"v": "5.7.4", "fr": FR, "ip": 0, "op": OP, "w": 375, "h": 353, "nm": "hellotunes-bg-375x353", "ddd": 0,
       "assets": [{"id": "bg", "w": 1125, "h": 1059, "u": "", "p": uri, "e": 1}],
       "layers": [{"ddd": 0, "ind": 1, "ty": 2, "nm": "bg", "refId": "bg", "sr": 1,
                   "ks": {"o": {"a": 0, "k": 100}, "r": {"a": 0, "k": 0}, "p": {"a": 0, "k": [0, 0, 0]},
                          "a": {"a": 0, "k": [0, 0, 0]}, "s": {"a": 0, "k": [100 / 3, 100 / 3, 100]}},
                   "ao": 0, "ip": 0, "op": OP, "st": 0, "bm": 0}], "markers": []}
out = os.path.join(ROOT, "lottie", "hellotunes-bg-375x353.json")
with open(out, "w") as f: json.dump(doc, f, separators=(",", ":"))
print(f"{out}: static, {os.path.getsize(out) / 1e3:.0f} KB")

subprocess.run([sys.executable, os.path.join(ROOT, "tools", "make_text_lottie.py")], check=True)
