# -*- coding: utf-8 -*-
"""
拼接百炼 wan3.0-video 生成的 8 个分镜片段（video/bailian_v3d/shot01..08.mp4）并混入背景音乐
用法：
  python code/assemble_bailian_video.py                 # 用 video/bgm_placeholder.wav（原创占位 BGM）
  python code/assemble_bailian_video.py --bgm 路径.mp3   # 换成你选好的正版/免版权 BGM
  python code/assemble_bailian_video.py --bgm none       # 只拼接，不混 BGM
输出：video/knight_red_dragon_bailian_v2.mp4
"""
import os
import re
import subprocess
import sys
import imageio_ffmpeg

ROOT = r"C:\AI\3Danimation"
CLIP_DIR = os.path.join(ROOT, "video", "bailian_v3d")
SHOTS = ["01", "02", "03", "04", "05", "06", "07", "08"]
OUT_SILENT = os.path.join(ROOT, "video", "knight_red_dragon_bailian_silent.mp4")
OUT_FINAL = os.path.join(ROOT, "video", "knight_red_dragon_bailian_v2.mp4")
BGM_DEFAULT = os.path.join(ROOT, "video", "bgm_placeholder.wav")
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

bgm = BGM_DEFAULT
orig_gain = "0.40"
if "--bgm" in sys.argv:
    bgm = sys.argv[sys.argv.index("--bgm") + 1]
    if bgm == "none":
        bgm = None
if "--orig-gain" in sys.argv:
    orig_gain = sys.argv[sys.argv.index("--orig-gain") + 1]
if "--out" in sys.argv:
    OUT_FINAL = sys.argv[sys.argv.index("--out") + 1]

clips = []
for s in SHOTS:
    p = os.path.join(CLIP_DIR, "shot%s.mp4" % s)
    if not os.path.exists(p):
        print("[ERROR] missing clip:", p)
        sys.exit(1)
    clips.append(p)


def run(cmd):
    print("[RUN]", " ".join(os.path.basename(c) if os.path.exists(c) else c for c in cmd[:3]), "...")
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    if r.returncode != 0:
        print("[FFMPEG ERR]", r.stderr[-800:])
    return r.returncode


def duration(path):
    out = subprocess.run([FFMPEG, "-i", path], capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
    m = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", out)
    if not m:
        return 0.0
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


total = sum(duration(c) for c in clips)
print("[INFO] clips:", len(clips), "total duration ~ %.2fs" % total)

# 1) 拼接（优先无损 copy）
list_path = os.path.join(CLIP_DIR, "_concat_list.txt")
with open(list_path, "w", encoding="utf-8") as f:
    for c in clips:
        f.write("file '%s'\n" % c.replace("\\", "/"))
rc = run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", list_path, "-c", "copy", OUT_SILENT])
if rc != 0 or abs(duration(OUT_SILENT) - total) > 1.0:
    print("[INFO] stream copy concat failed or duration mismatch, re-encoding concat ...")
    n = len(clips)
    inputs = []
    for c in clips:
        inputs += ["-i", c]
    fc = "".join("[%d:v:0][%d:a:0]" % (i, i) for i in range(n)) + "concat=n=%d:v=1:a=1[v][a]" % n
    rc = run([FFMPEG, "-y"] + inputs + ["-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                                         "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                                         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", OUT_SILENT])
    if rc != 0:
        sys.exit(1)
print("[OK] silent concat ->", OUT_SILENT, "%.2fs" % duration(OUT_SILENT))

if bgm is None:
    import shutil
    shutil.copyfile(OUT_SILENT, OUT_FINAL)
    print("[OK] final (no bgm) ->", OUT_FINAL)
    sys.exit(0)

if not os.path.exists(bgm):
    print("[ERROR] bgm not found:", bgm)
    sys.exit(1)

# 2) 混音：原片段环境音(压低) + BGM
fc = "[0:a]volume=%s[orig];[1:a]volume=1.0[bgm];[orig][bgm]amix=inputs=2:duration=first:normalize=0[a]" % orig_gain
rc = run([FFMPEG, "-y", "-i", OUT_SILENT, "-i", bgm, "-filter_complex", fc,
          "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
          "-shortest", "-movflags", "+faststart", OUT_FINAL])
if rc != 0:
    sys.exit(1)
print("[OK] final with bgm ->", OUT_FINAL, "%.2fs" % duration(OUT_FINAL))
