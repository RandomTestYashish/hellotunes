#!/usr/bin/env python3
"""Render the Figma Diwali assets with headless Chrome:
   tools/figma-bg.html    -> assets/bg-diwali-figma.jpg (1125x1059) + static lottie/diwali-figma/bg-375x353.json
   tools/figma-title.html -> assets/figma/diwali/title-<piece>@3x.png (used by tools/make_figma_lottie.py)"""
import base64, html, json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
def dump(page):
    dom = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--allow-file-access-from-files", "--virtual-time-budget=8000", "--dump-dom",
                          "file://" + os.path.join(ROOT, "tools", page)], capture_output=True, text=True, timeout=120).stdout
    v = html.unescape(re.search(r'<pre id="out">([^<]*)</pre>', dom).group(1))
    if not v or v.startswith("ERR"): sys.exit(f"{page}: {v[:200]}")
    return v
def export_bg():
    uri = dump("figma-bg.html")
    jpg = os.path.join(ROOT, "assets", "bg-diwali-figma.jpg")
    with open(jpg, "wb") as f: f.write(base64.b64decode(uri.split(",", 1)[1]))
    return uri
def export_title():
    for k, u in json.loads(dump("figma-title.html")).items():
        with open(os.path.join(ROOT, "assets", "figma", "diwali", f"title-{k}@3x.png"), "wb") as f: f.write(base64.b64decode(u.split(",", 1)[1]))
if __name__ == "__main__":
    export_bg(); export_title(); print("figma assets exported")
