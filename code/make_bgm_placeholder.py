# -*- coding: utf-8 -*-
"""
生成占位背景音乐（原创合成，无版权问题）：按 8 个分镜片段时长合成一条 39s 左右暗黑奇幻配乐
- 低音弦乐持续音 + 弦乐固定音型 + 太鼓 + 火焰噼啪 + 起飞呼啸 + 蓄势渐强
- 镜07（挥剑反击）按分镜脚本“背景音乐骤停（留白），只有锐利的剑鸣声”：留白 0.45s → 剑鸣 → 命中重击
- 镜08 低沉弦乐渐弱收尾
用法：python code/make_bgm_placeholder.py   → video/bgm_placeholder.wav
"""
import os
import re
import subprocess
import wave
import numpy as np
import imageio_ffmpeg

ROOT = r"C:\AI\3Danimation"
CLIP_DIR = os.path.join(ROOT, "video", "bailian_v3d")
OUT_WAV = os.path.join(ROOT, "video", "bgm_placeholder.wav")
SR = 48000
rng = np.random.default_rng(7)

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()


def clip_duration(path):
    out = subprocess.run([FFMPEG, "-i", path], capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
    m = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", out)
    if not m:
        return 5.0
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


SHOTS = ["01", "02", "03", "04", "05", "06", "07", "08"]
DEFAULT = {"01": 4.0, "02": 3.0, "03": 5.0, "04": 7.0, "05": 4.0, "06": 6.0, "07": 5.0, "08": 5.0}
durs = []
for s in SHOTS:
    p = os.path.join(CLIP_DIR, "shot%s.mp4" % s)
    durs.append(clip_duration(p) if os.path.exists(p) else DEFAULT[s])
START = [0.0]
for d in durs:
    START.append(START[-1] + d)
TOTAL = START[-1]
N = int(TOTAL * SR) + 1
t = np.arange(N) / SR
L = np.zeros(N)
R = np.zeros(N)


def env_seg(t0, t1, attack=0.05, release=0.05):
    e = np.zeros(N)
    a = max(0, int(t0 * SR))
    b = min(N, int(t1 * SR))
    e[a:b] = 1.0
    na = int(attack * SR)
    nr = int(release * SR)
    if na > 0:
        e[a:min(b, a + na)] = np.linspace(0, 1, min(b, a + na) - a)
    if nr > 0:
        e[max(a, b - nr):b] = np.minimum(e[max(a, b - nr):b], np.linspace(1, 0, b - max(a, b - nr)))
    return e


def add(buf, sig, gain=1.0, pan=0.0):
    """pan -1..1"""
    gl = gain * np.sqrt((1 - pan) / 2)
    gr = gain * np.sqrt((1 + pan) / 2)
    L[:] += buf * 0 + 0  # no-op keep
    return sig * gl, sig * gr


def harm_saw(freq, tt, harmonics=8, rolloff=1.0, detune=0.0):
    out = np.zeros_like(tt)
    f = freq * (1.0 + detune)
    for k in range(1, harmonics + 1):
        out += np.sin(2 * np.pi * f * k * tt) / (k ** rolloff)
    return out


def place(t0, sig, gain=1.0, pan=0.0):
    a = int(t0 * SR)
    if a >= N:
        return
    b = min(N, a + len(sig))
    seg = sig[:b - a]
    gl = gain * np.sqrt((1 - pan) / 2) * 1.414
    gr = gain * np.sqrt((1 + pan) / 2) * 1.414
    L[a:b] += seg * gl
    R[a:b] += seg * gr


def lowpass_noise(n, smooth=40):
    x = rng.standard_normal(n)
    k = np.ones(smooth) / smooth
    return np.convolve(x, k, mode="same")


# ---------- 1) 低音持续音（D 小调暗黑氛围） ----------
drone_freqs = [36.71, 73.42, 110.0, 146.83, 174.61]
drone_gain_by_shot = [0.30, 0.20, 0.32, 0.40, 0.36, 0.48, 0.02, 0.34]
for i, f in enumerate(drone_freqs):
    lfo = 0.75 + 0.25 * np.sin(2 * np.pi * (0.07 + 0.013 * i) * t + i)
    sig = np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 0.11 * t)) * lfo
    if i >= 2:
        sig += 0.4 * harm_saw(f, t, harmonics=4, rolloff=1.4) * lfo
    for s in range(8):
        seg_env = env_seg(START[s] + 0.02, START[s + 1] - 0.02, 0.6, 0.5)
        w = drone_gain_by_shot[s] * (1.0 if i < 2 else 0.35)
        L[:] += sig * seg_env * w * 0.20
        R[:] += sig * seg_env * w * 0.20 * (0.9 + 0.1 * np.sin(t * 0.5))

# 镜02 心跳低鼓（紧张感）
t02a, t02b = START[1], START[2]
hb = t02a + 0.25
while hb < t02b - 0.2:
    for k, off in enumerate((0.0, 0.16)):
        tt = np.arange(int(0.28 * SR)) / SR
        pulse = np.sin(2 * np.pi * (58 - 18 * tt) * tt) * np.exp(-tt / 0.07)
        place(hb + off, pulse, gain=0.5 if k == 0 else 0.3)
    hb += 0.72

# ---------- 2) 弦乐固定音型（8 分音符） ----------
BPM = 104.0
eighth = 60.0 / BPM / 2.0
pattern_a = [73.42, 73.42, 87.31, 73.42, 110.0, 73.42, 65.41, 73.42]
pattern_b = [58.27, 58.27, 73.42, 58.27, 87.31, 58.27, 65.41, 73.42]
pattern_c = [65.41, 65.41, 82.41, 65.41, 98.0, 65.41, 73.42, 82.41]
section_pattern = {2: pattern_a, 3: pattern_b, 4: pattern_a, 5: pattern_c, 7: pattern_a}
section_gain = {2: 0.28, 3: 0.36, 4: 0.34, 5: 0.46, 7: 0.16}
for s, pat in section_pattern.items():
    a, b = START[s], START[s + 1]
    nsteps = int((b - a) / eighth)
    for st in range(nsteps):
        ts = a + st * eighth
        if ts >= b - 0.05:
            break
        f = pat[st % len(pat)]
        tt = np.arange(int(0.30 * SR)) / SR
        note = harm_saw(f, tt, harmonics=7, rolloff=1.15, detune=0.002) * np.exp(-tt / 0.13)
        note += 0.5 * harm_saw(f * 2, tt, harmonics=5, rolloff=1.4) * np.exp(-tt / 0.09)
        g = section_gain[s] * (1.0 + 0.15 * (st % 4 == 0))
        if s == 5:
            g *= 0.55 + 0.45 * (st / max(1, nsteps))
        place(ts, note, gain=g * 0.22, pan=0.25 * np.sin(st * 0.9))

# ---------- 3) 太鼓节奏 ----------
def taiko(amp=0.5, f0=62.0, dur=0.55, noise=0.25):
    tt = np.arange(int(dur * SR)) / SR
    body = np.sin(2 * np.pi * (f0 * np.exp(-tt * 6.0) + 32.0) * tt) * np.exp(-tt / 0.11)
    body += 0.5 * np.sin(2 * np.pi * 108 * tt) * np.exp(-tt / 0.05)
    nz = lowpass_noise(len(tt), 14) * np.exp(-tt / 0.035) * noise
    return (body + nz) * amp


def drum_section(s, subdiv, amp, skip_every=0, fill_from=None):
    a, b = START[s], START[s + 1]
    step = 60.0 / BPM * subdiv
    n = int((b - a) / step)
    for i in range(n):
        ts = a + i * step
        if ts >= b - 0.08:
            break
        if skip_every and i % skip_every == 1:
            continue
        acc = 1.0 if i % 4 == 0 else 0.62
        if fill_from is not None and i >= fill_from:
            acc = 0.85 if i % 2 == 0 else 0.5
        place(ts, taiko(amp * acc), gain=0.5, pan=-0.15 if i % 2 else 0.15)


drum_section(2, 1.0, 0.42)                     # 镜03 龙尾：每拍
drum_section(3, 1.0, 0.52)                     # 镜04 地面火焰：每拍
drum_section(4, 0.5, 0.40, fill_from=10)       # 镜05 起飞：八分+后半加速
drum_section(5, 0.5, 0.58)                     # 镜06 空中火焰：八分强拍
# 镜07 命中重击（剑鸣之后）
sword_t = START[6] + 0.45
place(sword_t + 1.05, taiko(0.95, f0=52.0, dur=0.9, noise=0.45), gain=0.62)
place(sword_t + 2.1, taiko(0.6, f0=50.0), gain=0.5)
place(sword_t + 2.6, taiko(0.5, f0=48.0), gain=0.45)
# 镜08 远处缓慢鼓点
for ts in (START[7] + 0.4, START[7] + 2.4):
    place(ts, taiko(0.35, f0=48.0, dur=0.7, noise=0.15), gain=0.4)

# ---------- 4) 铜管/合唱和声垫（镜06 高潮） ----------
chords = [([146.83, 174.61, 220.0, 293.66], 120.0 * 1.5),   # Dm
          ([116.54, 146.83, 174.61, 233.08], 120.0 * 1.5),  # Bb
          ([98.0, 116.54, 146.83, 196.0], 120.0 * 1.5),     # Gm
          ([110.0, 138.59, 164.81, 220.0], 120.0 * 1.5)]    # A
a6, b6 = START[5], START[6]
tt6 = b6 - a6
for ci, (notes, _) in enumerate(chords):
    seg_a = a6 + ci * (tt6 / 4.0)
    seg_b = a6 + (ci + 1) * (tt6 / 4.0)
    tt = np.arange(int((seg_b - seg_a) * SR)) / SR
    pad = np.zeros_like(tt)
    for f in notes:
        pad += harm_saw(f, tt, harmonics=6, rolloff=1.25, detune=0.003)
        pad += harm_saw(f, tt, harmonics=5, rolloff=1.3, detune=-0.004)
    sw = np.minimum(1.0, np.minimum(tt / 0.25, (tt[-1] - tt + 1e-3) / 0.25))
    pad = pad * sw * (0.6 + 0.4 * tt / tt[-1])
    place(seg_a, pad, gain=0.085, pan=-0.2)
    place(seg_a, np.roll(pad, int(0.012 * SR)), gain=0.085, pan=0.2)

# ---------- 5) 火焰噼啪 / 风声 / 起飞呼啸 ----------
fire_env = np.zeros(N)
for s in (3, 5):
    fire_env += env_seg(START[s] + 0.05, START[s + 1] - 0.05, 0.4, 0.4)
crackle = lowpass_noise(N, 3) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 7.3 * t + 0.4 * np.sin(2 * np.pi * 0.7 * t))))
rumble = lowpass_noise(N, 400) * 8.0
L += (rumble + crackle * 0.10) * fire_env * 0.10
R += (np.roll(rumble, 137) + np.roll(crackle, 211) * 0.10) * fire_env * 0.10

wind_env = env_seg(0.0, START[2], 0.4, 0.4) * 0.6 + env_seg(START[7], TOTAL, 0.4, 0.4) * 0.8
wind = lowpass_noise(N, 220) * 6.0 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.16 * t))
L += wind * wind_env * 0.05
R += np.roll(wind, 323) * wind_env * 0.05

# 起飞呼啸（噪声 × 扫频载波）
for t0, dur, amp in ((START[4] + 0.1, 2.6, 0.14), (START[5] + 0.0, 2.0, 0.10)):
    tt = np.arange(int(dur * SR)) / SR
    sweep = 180.0 + 900.0 * (tt / dur) ** 1.6
    carrier = np.sin(2 * np.pi * np.cumsum(sweep) / SR)
    nz = rng.standard_normal(len(tt)) * 0.4 + carrier
    e = np.sin(np.pi * tt / dur) ** 1.3
    place(t0, nz * e, gain=amp, pan=-0.3)
    place(t0, np.roll(nz, 400) * e, gain=amp, pan=0.3)

# ---------- 6) 镜07 留白 + 剑鸣 + 冲击 ----------
# 留白：drone_gain_by_shot[6] 已设为 0.02；其他声部在镜07均停止
tt = np.arange(int(1.1 * SR)) / SR
shing = np.zeros_like(tt)
for i, f in enumerate((2093.0, 2637.0, 3136.0, 4186.0, 5274.0, 7040.0)):
    shing += np.sin(2 * np.pi * f * (1 + 0.002 * np.sin(2 * np.pi * 6.0 * tt)) * tt) * np.exp(-tt / (0.42 - 0.05 * i)) / (1 + i * 0.6)
shing += rng.standard_normal(len(tt)) * np.exp(-tt / 0.02) * 0.5
place(sword_t, shing, gain=0.30, pan=0.1)
place(sword_t, np.roll(shing, 90), gain=0.22, pan=-0.25)

# 命中后的短促弦乐重音
tts = np.arange(int(1.4 * SR)) / SR
stab = sum(harm_saw(f, tts, harmonics=6, rolloff=1.1) for f in (73.42, 110.0, 146.83, 174.61))
stab *= np.exp(-tts / 0.45)
place(sword_t + 1.05, stab, gain=0.11, pan=-0.1)
place(sword_t + 1.05, np.roll(stab, 220), gain=0.11, pan=0.2)

# 镜08 终曲弦乐长音（渐弱）
a8, b8 = START[7], TOTAL
tt8 = np.arange(int((b8 - a8 + 0.5) * SR)) / SR
chord8 = sum(harm_saw(f, tt8, harmonics=6, rolloff=1.25, detune=0.002) for f in (73.42, 110.0, 146.83, 174.61, 220.0))
chord8 *= np.sin(np.pi * np.minimum(1.0, tt8 / (b8 - a8 + 0.5))) * np.exp(-tt8 / 3.2)
place(a8, chord8, gain=0.085, pan=-0.15)
place(a8, np.roll(chord8, 350), gain=0.085, pan=0.15)

# ---------- 7) 混响 + 母带 ----------
def reverb(x, decay=0.55, wet=0.22):
    n_ir = int(1.0 * SR)
    tt = np.arange(n_ir) / SR
    ir = rng.standard_normal(n_ir) * np.exp(-tt / decay)
    ir[:int(0.012 * SR)] = 0
    ir /= np.sqrt(np.sum(ir ** 2))
    nfft = 1
    while nfft < len(x) + n_ir:
        nfft *= 2
    y = np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(ir, nfft), nfft)[:len(x)]
    return x * (1 - wet) + y * wet


L = reverb(L)
R = reverb(R)
# 轻微限幅与归一化
for buf in (L, R):
    np.tanh(buf * 1.6, out=buf)
peak = max(np.max(np.abs(L)), np.max(np.abs(R)), 1e-6)
L = L / peak * 0.88
R = R / peak * 0.88
# 首尾淡入淡出
fi = int(0.3 * SR)
fo = int(1.0 * SR)
L[:fi] *= np.linspace(0, 1, fi)
R[:fi] *= np.linspace(0, 1, fi)
L[-fo:] *= np.linspace(1, 0, fo)
R[-fo:] *= np.linspace(1, 0, fo)

stereo = np.stack([L, R], axis=1)
pcm = np.clip(stereo * 32767.0, -32768, 32767).astype("<i2")
with wave.open(OUT_WAV, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("saved", OUT_WAV, "duration=%.2fs" % TOTAL, "shots=", [round(d, 2) for d in durs])
