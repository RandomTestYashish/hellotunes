#!/usr/bin/env python3
"""Fetch official cover art for every song in data/themes.json from the public iTunes Search API.
Saves 600x600 art to assets/covers/real/<id>.jpg and records "art" + matched track/artist in themes.json.
Songs with no match keep their designed tile (assets/covers/<festival>/<id>.jpg).
Prototype use only: album artwork belongs to its rights holders."""
import json, os, re, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "covers", "real"); os.makedirs(OUT, exist_ok=True)
data = json.load(open(os.path.join(ROOT, "data", "themes.json")))
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())

def search(term, country):
    url = "https://itunes.apple.com/search?" + urllib.parse.urlencode({"term": term, "entity": "song", "limit": 10, "country": country})
    req = urllib.request.Request(url, headers={"User-Agent": "cover-fetch/1.0"})
    return json.load(urllib.request.urlopen(req, timeout=20)).get("results", [])

import sys
only = sys.argv[1:]          # optional: festival ids to fetch (default: all)
for fest, t in data.items():
    if only and fest not in only: continue
    country = "in" if fest in ("diwali", "diwali-figma", "newyear") else "us"
    for group in ("picks", "trending", "special"):
        items = t[group]
        for s in items + ([t["manage"]] if group == "special" else []):
            term = s.get("q") or f'{s["title"]} {re.sub(r"^(Song|Playlist) • ", "", s["sub"])}'
            try: res = search(term, country) or search(s["title"], country)
            except Exception as e: print("ERR", s["id"], e); continue
            want = norm(s["title"])[:10]
            hit = next((r for r in res if want and want in norm(r.get("trackName", ""))), None)
            if not hit: print("no match:", s["id"]); s.pop("art", None); continue
            art = hit["artworkUrl100"].replace("100x100bb", "600x600bb")
            path = os.path.join(OUT, f'{s["id"]}.jpg')
            urllib.request.urlretrieve(art, path)
            s["art"] = f"assets/covers/real/{s['id']}.jpg"; s["match"] = f'{hit["trackName"]} — {hit["artistName"]}'
            print("ok", s["id"], "->", s["match"])
            time.sleep(0.4)
json.dump(data, open(os.path.join(ROOT, "data", "themes.json"), "w"), indent=1, ensure_ascii=False)
