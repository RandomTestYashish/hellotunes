#!/usr/bin/env python3
"""New Year "Hello 2027" art generated with Figma AI (hellotune file, nodes 81985:2 background, 81985:3 character).
  assets/figma/newyear/bg-ai.png         -> assets/bg-newyear-figma-ai.jpg (1125x1059 @3x) with the scalloped party edge
  assets/figma/newyear/character-ai.png  -> assets/figma/newyear/character@4x.png (white keyed out, cropped)
Needs Pillow."""
import os
from collections import deque
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "assets", "figma", "newyear")
S, W, H, EDGE = 3, 375, 353, 331

def background():
    im = Image.open(os.path.join(A, "bg-ai.png")).convert("RGB")
    w = im.width; h = round(w * H / W)                       # 375:353 crop, keep the decorated top
    im = im.crop((0, 0, w, h)).resize((W * S, H * S), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    tint = (255, 245, 244)
    d.rectangle([0, EDGE * S, W * S, H * S], fill=tint)        # page below the header
    for x in range(0, W + 13, 12):                             # scallops
        d.ellipse([(x - 6.2) * S, (EDGE - 6.2) * S, (x + 6.2) * S, (EDGE + 6.2) * S], fill=tint)
    for i, x in enumerate(range(6, W + 1, 12)):               # bead dots
        c = (232, 69, 107) if i % 3 == 0 else (242, 179, 61)
        d.ellipse([(x - 1.15) * S, (EDGE - 4.75) * S, (x + 1.15) * S, (EDGE - 2.45) * S], fill=c)
    for x in range(0, W + 1, 12):
        d.arc([(x - 6) * S, (EDGE + 4) * S, (x + 6) * S, (EDGE + 12) * S], 20, 160, fill=(242, 179, 61), width=2)
        d.ellipse([(x + 6 - 1) * S, (EDGE + 8 - 1) * S, (x + 6 + 1) * S, (EDGE + 8 + 1) * S], fill=(242, 179, 61))
    out = os.path.join(ROOT, "assets", "bg-newyear-figma-ai.jpg")
    im.save(out, quality=92); return out

def character():
    im = Image.open(os.path.join(A, "character-ai.png")).convert("RGBA")
    w, h = im.size; px = im.load()
    near_white = lambda p: p[0] > 236 and p[1] > 236 and p[2] > 236
    bg = bytearray(w * h); q = deque()
    for x in range(w):
        for y in (0, h - 1): q.append((x, y))
    for y in range(h):
        for x in (0, w - 1): q.append((x, y))
    while q:                                                   # flood the white backdrop from the border only
        x, y = q.popleft(); i = y * w + x
        if bg[i] or not near_white(px[x, y]): continue
        bg[i] = 1
        if x > 0: q.append((x - 1, y))
        if x < w - 1: q.append((x + 1, y))
        if y > 0: q.append((x, y - 1))
        if y < h - 1: q.append((x, y + 1))
    mask = Image.frombytes("L", (w, h), bytes(0 if b else 255 for b in bg))
    mask = mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))   # clean, soft edge
    im.putalpha(mask)
    box = mask.point(lambda v: 255 if v > 20 else 0).getbbox()
    im = im.crop((box[0], box[1], box[2], h))                 # keep the flat chest crop at the bottom
    th = 260; im = im.resize((round(im.width * th / im.height), th), Image.LANCZOS)
    a = im.getchannel("A"); fade = 34                       # soft fade at the chest so she "emerges" from the banner
    for y in range(th - fade, th):
        k = (th - y) / fade
        row = a.crop((0, y, im.width, y + 1)).point(lambda v, k=k: int(v * k))
        a.paste(row, (0, y))
    im.putalpha(a)
    out = os.path.join(A, "character@4x.png"); im.save(out, optimize=True); return out, im.size

if __name__ == "__main__":
    print(background()); print(character())
