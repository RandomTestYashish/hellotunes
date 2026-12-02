#!/usr/bin/env python3
"""Render hd.js frame-by-frame in headless Chrome and pack two image-sequence Lottie files.
Usage: python3 tools/build_lottie.py   (from the repo root)"""
import html, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
dom = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--allow-file-access-from-files",
                      "--virtual-time-budget=15000", "--dump-dom",
                      "file://" + os.path.join(ROOT, "tools", "export.html")],
                     capture_output=True, text=True, timeout=300).stdout
m = re.search(r'<pre id="out">(.*?)</pre>', dom, re.S)
if not m or not m.group(1).strip():
    sys.exit("export page produced no frames")
data = json.loads(html.unescape(m.group(1)))

def lottie(name, w, h, frames, total=None):
    """total: hold a single still frame for this many frames (static layer)."""
    s = data["scale"]
    total = total or len(frames)
    assets, layers = [], []
    for i, uri in enumerate(frames):
        assets.append({"id": f"f{i}", "w": w * s, "h": h * s, "u": "", "p": uri, "e": 1})
        layers.append({"ddd": 0, "ind": i + 1, "ty": 2, "nm": f"frame {i}", "refId": f"f{i}", "sr": 1,
                       "ks": {"o": {"a": 0, "k": 100}, "r": {"a": 0, "k": 0}, "p": {"a": 0, "k": [0, 0, 0]},
                              "a": {"a": 0, "k": [0, 0, 0]}, "s": {"a": 0, "k": [100 / s, 100 / s, 100]}},
                       "ao": 0, "ip": i, "op": total if len(frames) == 1 else i + 1, "st": 0, "bm": 0})
    doc = {"v": "5.7.4", "fr": data["fps"], "ip": 0, "op": total, "w": w, "h": h, "nm": name,
           "ddd": 0, "assets": assets, "layers": layers, "markers": []}
    path = os.path.join(ROOT, "lottie", f"{name}.json")
    with open(path, "w") as f:
        json.dump(doc, f, separators=(",", ":"))
    print(f"{path}: {len(frames)} image(s) over {total} frames @ {data['fps']}fps, {os.path.getsize(path) / 1e6:.2f} MB")

lottie("hellotunes-bg-375x353", 375, 353, data["bg"], total=data["frames"])
lottie("hellotunes-text-375x70", 375, 70, data["text"])
