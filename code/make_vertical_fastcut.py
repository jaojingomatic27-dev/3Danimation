# -*- coding: utf-8 -*-
"""
抖音 9:16 竖版高燃快切（≈15s，1080×1920）
- 素材：video/bailian_v3d/shot01~08.mp4（1280×720 横屏），逐段裁切 9:16（按主体位置选裁切中心）
- BGM：Scott Buckley《Legionnaire》高潮收尾段（161.9s 起，14.9s，CC-BY 4.0）
- 叠加文字：片头标题「宝宝骑士 VS 西方红龙」、常驻「AI 生成」角标、片尾标题 + BGM 署名
输出：video/knight_red_dragon_douyin_vertical_15s.mp4
"""
import os
import subprocess
import sys
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = r"C:\AI\3Danimation"
CLIP_DIR = os.path.join(ROOT, "video", "bailian_v3d")
OUT_DIR = os.path.join(ROOT, "video", "vertical")
TMP = os.path.join(OUT_DIR, "_tmp")
os.makedirs(TMP, exist_ok=True)
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
BGM_SRC = os.path.join(ROOT, "assets", "music", "sb_legionnaire.mp3")
BGM_START = 161.9
OUT_PATH = os.path.join(ROOT, "video", "knight_red_dragon_douyin_vertical_15s.mp4")

W, H = 1080, 1920
CROP_W = 405  # 720 * 9 / 16

# (shot, src_start, dur, crop_center_x)
SEGMENTS = [
    ("01", 0.30, 0.90, 520),   # 龙爪特写
    ("02", 0.85, 0.80, 640),   # 宝宝脸
    ("01", 2.55, 0.90, 560),   # 龙爪压顶：骑士举盾
    ("03", 2.45, 0.90, 600),   # 回合2 龙尾击盾
    ("04", 0.40, 0.90, 620),   # 回合3 龙喷焰对峙
    ("04", 4.50, 1.00, 640),   # 回合3 火焰直冲盾牌
    ("05", 0.60, 0.90, 640),   # 回合4 展翼腾空
    ("06", 0.50, 0.90, 640),   # 回合4 空中悬停
    ("06", 3.30, 1.00, 640),   # 回合4 瀑布烈焰吞没
    ("07", 0.35, 0.80, 560),   # 反击：持剑冲锋
    ("07", 1.55, 0.90, 630),   # 反击：腾空举剑
    ("02", 1.85, 0.80, 640),   # 宝宝脸：坚定眼神
    ("08", 0.70, 1.40, 560),   # 红龙飞离
    ("08", 2.90, 2.14, 600),   # 骑士背影目送（+定格淡出）
]
FADE_PAD = 0.7  # 最后一段定格 0.7s 后淡出


def run(cmd, check=True):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    if check and r.returncode != 0:
        print("[FFMPEG ERR]", r.stderr[-1200:])
        sys.exit(1)
    return r


def font(size, bold=True):
    path = r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc"
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.truetype(r"C:\Windows\Fonts\simhei.ttf", size)


def text_size(d, txt, f):
    bb = d.textbbox((0, 0), txt, font=f)
    return bb[2] - bb[0], bb[3] - bb[1]


def make_title_png():
    """片头标题：宝宝骑士 VS 西方红龙 + 副标题"""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = W // 2
    # 顶部渐变暗角（提升文字可读性）
    grad = Image.new("RGBA", (W, 620), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(620):
        a = int(150 * (1 - y / 620.0))
        gd.line([(0, y), (W, y)], fill=(5, 5, 8, a))
    img.alpha_composite(grad, (0, 0))
    f1 = font(132, True)
    f2 = font(84, True)
    f3 = font(40, False)
    # 主标题
    t1 = "宝宝骑士"
    t2 = "VS 西方红龙"
    for txt, f, y, col, sh in ((t1, f1, 250, (245, 236, 224, 255), 5), (t2, f2, 410, (255, 170, 70, 255), 4)):
        w, h = text_size(d, txt, f)
        x = cx - w // 2
        for dx, dy in ((sh, sh), (-sh, sh), (sh, -sh), (-sh, -sh), (0, sh * 2)):
            d.text((x + dx, y + dy), txt, font=f, fill=(0, 0, 0, 200))
        d.text((x, y), txt, font=f, fill=col)
    # 副标题条
    sub = "四 回 合  ·  权 游 风 写 实 短 片"
    ws, hs = text_size(d, sub, f3)
    pad_x, pad_y = 34, 18
    x0 = cx - ws // 2 - pad_x
    y0 = 560
    d.rounded_rectangle([x0, y0, x0 + ws + pad_x * 2, y0 + hs + pad_y * 2], radius=12,
                        fill=(10, 10, 12, 170), outline=(255, 170, 70, 200), width=3)
    d.text((cx - ws // 2, y0 + pad_y - 4), sub, font=f3, fill=(245, 236, 224, 255))
    img.save(os.path.join(TMP, "title.png"))


def make_ai_label_png():
    """常驻角标：AI 生成（合规显式标识）+ 底部小字 BGM 署名"""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font(30, True)
    txt = "AI 生成"
    w, h = text_size(d, txt, f)
    x1, y1 = W - 36, 1500
    d.rounded_rectangle([x1 - w - 28, y1, x1, y1 + h + 22], radius=10, fill=(8, 8, 10, 150),
                        outline=(235, 230, 220, 140), width=2)
    d.text((x1 - w - 14, y1 + 8), txt, font=f, fill=(240, 235, 228, 235))
    img.save(os.path.join(TMP, "ai_label.png"))


def make_end_png():
    """片尾标题 + BGM 署名（CC-BY 4.0）"""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = W // 2
    # 底部渐变暗角
    grad = Image.new("RGBA", (W, 560), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(560):
        a = int(170 * (y / 560.0) ** 1.4)
        gd.line([(0, y), (W, y)], fill=(4, 4, 6, a))
    img.alpha_composite(grad, (0, H - 560))
    f1 = font(78, True)
    f2 = font(34, False)
    f3 = font(26, False)
    t = "宝 宝 骑 士 与 西 方 红 龙"
    w, h = text_size(d, t, f1)
    y = 1300
    for dx, dy in ((4, 4), (-4, 4), (4, -4), (-4, -4)):
        d.text((cx - w // 2 + dx, y + dy), t, font=f1, fill=(0, 0, 0, 190))
    d.text((cx - w // 2, y), t, font=f1, fill=(245, 236, 224, 255))
    c1 = "BGM: 'Legionnaire (Original)' by Scott Buckley"
    c2 = "released under CC-BY 4.0 · www.scottbuckley.com.au"
    w1, _ = text_size(d, c1, f2)
    w2, _ = text_size(d, c2, f2)
    d.text((cx - w1 // 2, y + 130), c1, font=f2, fill=(235, 225, 210, 235))
    d.text((cx - w2 // 2, y + 180), c2, font=f2, fill=(235, 225, 210, 235))
    c3 = "画面由 AI 生成 · 剧本分镜原创"
    w3, _ = text_size(d, c3, f3)
    d.text((cx - w3 // 2, y + 245), c3, font=f3, fill=(200, 190, 175, 210))
    img.save(os.path.join(TMP, "end.png"))


def render_segments():
    seg_paths = []
    n = len(SEGMENTS)
    for i, (shot, start, dur, cx) in enumerate(SEGMENTS):
        src = os.path.join(CLIP_DIR, "shot%s.mp4" % shot)
        x = int(max(0, min(1280 - CROP_W, cx - CROP_W // 2)))
        vf = "crop=%d:720:%d:0,scale=%d:%d:flags=lanczos,setsar=1,fps=30" % (CROP_W, x, W, H)
        if i == n - 1:
            vf += ",tpad=stop_mode=clone:stop_duration=%.2f,fade=t=out:st=%.2f:d=%.2f" % (
                FADE_PAD, dur, FADE_PAD)
        out = os.path.join(TMP, "seg%02d.mp4" % i)
        run([FFMPEG, "-y", "-loglevel", "error", "-ss", "%.3f" % start, "-t", "%.3f" % dur,
             "-i", src, "-vf", vf, "-an", "-c:v", "libx264", "-crf", "16", "-preset", "medium",
             "-pix_fmt", "yuv420p", out])
        seg_paths.append(out)
        print("[SEG %02d] shot%s %.2fs+%.2fs cx=%d -> %s" % (i + 1, shot, start, dur, cx, os.path.basename(out)))
    return seg_paths


def main():
    make_title_png()
    make_ai_label_png()
    make_end_png()
    segs = render_segments()
    list_path = os.path.join(TMP, "_list.txt")
    with open(list_path, "w", encoding="utf-8") as f:
        for s in segs:
            f.write("file '%s'\n" % s.replace("\\", "/"))
    silent = os.path.join(TMP, "_silent.mp4")
    run([FFMPEG, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", list_path, "-c", "copy", silent])

    total = sum(s[2] for s in SEGMENTS) + FADE_PAD
    title_end = 2.35
    end_start = 11.6
    end_end = total - 0.35
    # 音频：截取 Legionnaire 高潮收尾段 + 淡入淡出 + 响度归一
    bgm_dur = total
    fc = (
        "[0:v][1:v]overlay=0:0:enable='between(t,%.2f,%.2f)'[v1];"
        "[v1][2:v]overlay=0:0:enable='gte(t,0)'[v2];"
        "[v2][3:v]overlay=0:0:enable='between(t,%.2f,%.2f)'[v3];"
        "[4:a]atrim=0:%.2f,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.35,"
        "afade=t=out:st=%.2f:d=1.5,loudnorm=I=-14:TP=-1.0:LRA=11[a]"
    ) % (0.08, title_end, end_start, end_end, bgm_dur, bgm_dur - 1.5)
    cmd = [FFMPEG, "-y", "-loglevel", "error",
           "-i", silent,
           "-loop", "1", "-framerate", "30", "-t", "%.2f" % total, "-i", os.path.join(TMP, "title.png"),
           "-loop", "1", "-framerate", "30", "-t", "%.2f" % total, "-i", os.path.join(TMP, "ai_label.png"),
           "-loop", "1", "-framerate", "30", "-t", "%.2f" % total, "-i", os.path.join(TMP, "end.png"),
           "-ss", "%.2f" % BGM_START, "-t", "%.2f" % total, "-i", BGM_SRC,
           "-filter_complex", fc,
           "-map", "[v3]", "-map", "[a]",
           "-t", "%.2f" % total,
           "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "30",
           "-ar", "44100", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT_PATH]
    run(cmd)
    print("[OK] vertical fast-cut ->", OUT_PATH, "total=%.2fs" % total)


if __name__ == "__main__":
    main()
