# -*- coding: utf-8 -*-
"""把分镜概念图压缩成网页用缩略图（image/storyboard(_v2)/web/*.jpg）"""
import os
import glob
from PIL import Image

BASE = r"C:\AI\3Danimation\image"

for sub in ("storyboard", "storyboard_v2"):
    src_dir = os.path.join(BASE, sub)
    if not os.path.isdir(src_dir):
        continue
    dst_dir = os.path.join(src_dir, "web")
    os.makedirs(dst_dir, exist_ok=True)
    for p in sorted(glob.glob(os.path.join(src_dir, "*.png"))):
        name = os.path.basename(p)
        if name.startswith("review"):
            continue
        im = Image.open(p).convert("RGB")
        w, h = im.size
        nw = 1400
        nh = int(h * nw / w)
        im = im.resize((nw, nh), Image.LANCZOS)
        out = os.path.join(dst_dir, os.path.splitext(name)[0] + ".jpg")
        im.save(out, "JPEG", quality=82, optimize=True)
        print(sub, "/", os.path.basename(out), os.path.getsize(out) // 1024, "KB")
