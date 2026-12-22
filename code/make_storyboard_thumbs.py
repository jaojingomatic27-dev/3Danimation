# -*- coding: utf-8 -*-
"""把分镜概念图压缩成网页用缩略图（image/storyboard/web/*.jpg）"""
import os
from PIL import Image

SRC = r"C:\AI\3Danimation\image\storyboard"
DST = os.path.join(SRC, "web")
os.makedirs(DST, exist_ok=True)

names = {
    "00_knight_design.png": "00_knight_design.jpg",
    "01_dragon_claw_slam.png": "01_dragon_claw_slam.jpg",
    "02_knight_kneel.png": "02_knight_kneel.jpg",
    "03_dragon_charge.png": "03_dragon_charge.jpg",
    "04_fire_breath.png": "04_fire_breath.jpg",
    "05_shield_charge.png": "05_shield_charge.jpg",
    "06_tail_leap.png": "06_tail_leap.jpg",
    "07_strike_sparks.png": "07_strike_sparks.jpg",
}
for src, dst in names.items():
    p = os.path.join(SRC, src)
    if not os.path.exists(p):
        print("MISSING", p)
        continue
    im = Image.open(p).convert("RGB")
    w, h = im.size
    nw = 1400
    nh = int(h * nw / w)
    im = im.resize((nw, nh), Image.LANCZOS)
    out = os.path.join(DST, dst)
    im.save(out, "JPEG", quality=82, optimize=True)
    print(dst, os.path.getsize(out) // 1024, "KB")
