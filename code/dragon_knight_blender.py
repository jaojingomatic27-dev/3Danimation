# -*- coding: utf-8 -*-
"""
《骑士与西方红龙》v2 —— 《权力的游戏》写实暗黑风格 · 四回合打斗 · 30→40 秒
==============================================================================
v2 改动（2026-12-22）：
  * 风格改为《权力的游戏》电视剧质感：低饱和冷灰 + 熔岩暖橙、浓雾烟尘、写实比例五官
  * 骑士脸改为写实幼童脸（眼白/虹膜/瞳孔/高光、厚眉、嘴唇、脸颊肉感、少腮红）
  * 打斗改为四回合：
      回合 1  龙爪  —— 特写（镜 01）
      回合 2  龙尾  —— 中景（镜 03）
      回合 3  地面喷火，摄影机 360° 环绕一圈（镜 04）
      回合 4  飞起空中喷火 —— 全景（镜 05 起飞 + 镜 06 空中火焰）
  * 红龙用烈焰攻击时，骑士都在龙的对面举塔盾奋力挡住火焰（镜 04 / 镜 06）
  * 结尾：骑士跃起挥剑重创红龙（镜 07）→ 红龙带伤飞跑（镜 08）
  * 另加镜 02：骑士写实脸部大特写（展示“越像照片越好”的脸）

用法（安装 Blender 后，在任意终端运行）：
  # 1) 只渲染 8 张关键帧静帧（审核用，最快）
  blender --background --python code\\dragon_knight_blender.py -- --stills

  # 2) 快速预览整片（640x360，低采样）
  blender --background --python code\\dragon_knight_blender.py -- --preview

  # 3) 正式输出整片 mp4（1280x720, 24fps, 40s, EEVEE）
  blender --background --python code\\dragon_knight_blender.py

  # 4) 只渲染某几个镜头  /  5) 只构建并保存 .blend
  blender --background --python code\\dragon_knight_blender.py -- --shots 04,07
  blender --background --python code\\dragon_knight_blender.py -- --no-render

参数：--preview 半分辨率低采样 | --stills 静帧 | --shots 01,04 | --cycles CPU |
      --out <mp4路径> | --no-render 只保存 data/knight_red_dragon.blend

时间线（24 fps，共 960 帧 = 40.0 s）：
  01   1- 96  4.0s  回合1 龙爪        特写 -> 仰拍广角 极速后拉
  02  97-168  3.0s  骑士脸部特写      写实宝宝脸大特写，缓慢推镜
  03 169-288  5.0s  回合2 龙尾        中景，尾巴砸盾，骑士被震退
  04 289-456  7.0s  回合3 地面火焰    摄影机 360° 环绕一圈，龙对面举盾硬挡
  05 457-552  4.0s  回合4 起飞        广角仰拍全景，展翼腾空
  06 553-696  6.0s  回合4 空中火焰    大远景全景，空中喷焰，骑士举盾挡住
  07 697-828  5.5s  骑士反击          中景动作，跃起挥剑重创红龙
  08 829-960  5.5s  红龙飞跑          大远景全景，带伤飞向远山，渐黑

坐标：地面 Z=0；红龙根节点在 (DX,0,0)，DX=2.5（局部坐标沿用 v1，整体右移 2.5m）。
"""
import bpy
import bmesh
import math
import random
import sys
import os
from mathutils import Vector, Euler, Quaternion

# ----------------------------------------------------------------------------
ROOT_DIR = r"C:\AI\3Danimation"
IMG_KEY_DIR = os.path.join(ROOT_DIR, "image", "keyframes")
VIDEO_DIR = os.path.join(ROOT_DIR, "video")
DATA_DIR = os.path.join(ROOT_DIR, "data")
for d in (IMG_KEY_DIR, VIDEO_DIR, DATA_DIR):
    os.makedirs(d, exist_ok=True)

FPS = 24
FRAME_END = 960
RES_X, RES_Y = 1280, 720
DX = 2.5  # 红龙整体 X 偏移

SHOT_RANGES = {
    "01": (1, 96),
    "02": (97, 168),
    "03": (169, 288),
    "04": (289, 456),
    "05": (457, 552),
    "06": (553, 696),
    "07": (697, 828),
    "08": (829, 960),
}
STILL_FRAMES = {"01": 30, "02": 130, "03": 232, "04": 430, "05": 508, "06": 630, "07": 764, "08": 905}
HIDE = 0.0001

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIEW = "--preview" in ARGV
STILLS = "--stills" in ARGV
NO_RENDER = "--no-render" in ARGV
USE_CYCLES = "--cycles" in ARGV
SHOT_FILTER = None
OUT_PATH = None
for i, a in enumerate(ARGV):
    if a == "--shots" and i + 1 < len(ARGV):
        SHOT_FILTER = [s.strip().zfill(2) for s in ARGV[i + 1].split(",") if s.strip()]
    if a == "--out" and i + 1 < len(ARGV):
        OUT_PATH = ARGV[i + 1]

random.seed(7)

# ----------------------------------------------------------------------------
def pref(interp="BEZIER", handle="AUTO_CLAMPED"):
    e = bpy.context.preferences.edit
    e.keyframe_new_interpolation_type = interp
    e.keyframe_new_handle_type = handle


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(x):
    x = clamp(x)
    return x * x * (3.0 - 2.0 * x)


def ease_out(x, p=2.0):
    x = clamp(x)
    return 1.0 - (1.0 - x) ** p


def sn(f, seed):
    return (math.sin(f * 0.83 + seed) * 0.5
            + math.sin(f * 1.91 + seed * 1.7) * 0.3
            + math.sin(f * 3.37 + seed * 2.9) * 0.2)


def set_socket(node, names, value):
    if isinstance(names, str):
        names = (names,)
    for n in names:
        if n in node.inputs:
            try:
                node.inputs[n].default_value = value
                return True
            except Exception:
                pass
    return False


def kloc(ob, f, loc):
    ob.location = loc
    ob.keyframe_insert("location", frame=f)


def krot(ob, f, rot):
    ob.rotation_euler = Euler(rot)
    ob.keyframe_insert("rotation_euler", frame=f)


def kscale(ob, f, s):
    ob.scale = s if isinstance(s, (tuple, list)) else (s, s, s)
    ob.keyframe_insert("scale", frame=f)


# ----------------------------------------------------------------------------
# 材质（《权力的游戏》暗调写实：低饱和、做旧磨损、熔岩暖橙）
# ----------------------------------------------------------------------------
def _new_mat(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    return mat, mat.node_tree, mat.node_tree.nodes.get("Principled BSDF")


def principled(name, color, metallic=0.0, roughness=0.5, emission=None,
               emission_strength=0.0, alpha=1.0, sss=0.0):
    mat, nt, bsdf = _new_mat(name)
    set_socket(bsdf, ("Base Color",), (color[0], color[1], color[2], 1.0))
    set_socket(bsdf, ("Metallic",), metallic)
    set_socket(bsdf, ("Roughness",), roughness)
    if emission is not None:
        set_socket(bsdf, ("Emission Color", "Emission"), (emission[0], emission[1], emission[2], 1.0))
        set_socket(bsdf, ("Emission Strength",), emission_strength)
    if sss > 0:
        set_socket(bsdf, ("Subsurface Weight", "Subsurface"), sss)
        set_socket(bsdf, ("Subsurface Radius",), (0.12, 0.05, 0.03))
    if alpha < 1.0:
        set_socket(bsdf, ("Alpha",), alpha)
        try:
            mat.surface_render_method = "BLENDED"
        except Exception:
            try:
                mat.blend_method = "BLEND"
            except Exception:
                pass
    return mat


def emission_mat(name, color, strength):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (color[0], color[1], color[2], 1.0)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat, em


def add_noise_bump(mat, scale=20.0, strength=0.3, distance=0.02, detail=4.0, roughness=0.5):
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf is None:
        return mat
    tex = nt.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = scale
    tex.inputs["Detail"].default_value = detail
    tex.inputs["Roughness"].default_value = roughness
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = distance
    nt.links.new(tex.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def add_voronoi_bump(mat, scale=20.0, strength=0.4, distance=0.03):
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf is None:
        return mat
    tex = nt.nodes.new("ShaderNodeTexVoronoi")
    try:
        tex.feature = "F1"
    except Exception:
        pass
    tex.inputs["Scale"].default_value = scale
    try:
        tex.inputs["Randomness"].default_value = 1.0
    except Exception:
        pass
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = distance
    out_name = "Distance" if "Distance" in tex.outputs else tex.outputs[0].name
    nt.links.new(tex.outputs[out_name], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def build_materials():
    M = {}
    # ---- 骑士（做旧磨损、低饱和写实）----
    M["armor"] = principled("K_ArmorSteel", (0.44, 0.46, 0.50), metallic=1.0, roughness=0.38)
    add_noise_bump(M["armor"], scale=11.0, strength=0.30, distance=0.015)
    add_voronoi_bump(M["armor"], scale=40.0, strength=0.15, distance=0.006)
    M["armor_dark"] = principled("K_ArmorDark", (0.15, 0.15, 0.17), metallic=1.0, roughness=0.50)
    add_noise_bump(M["armor_dark"], scale=14.0, strength=0.25, distance=0.01)
    M["trim"] = principled("K_AntiqueGold", (0.52, 0.36, 0.13), metallic=0.9, roughness=0.38)
    M["skin"] = principled("K_Skin", (0.82, 0.60, 0.47), metallic=0.0, roughness=0.50, sss=0.15)
    M["blush"] = principled("K_Blush", (0.72, 0.42, 0.36), metallic=0.0, roughness=0.60)
    M["hair"] = principled("K_Hair", (0.022, 0.018, 0.015), metallic=0.0, roughness=0.45)
    M["eye_white"] = principled("K_EyeSclera", (0.78, 0.75, 0.70), metallic=0.0, roughness=0.12)
    M["iris"] = principled("K_EyeIris", (0.14, 0.075, 0.03), metallic=0.0, roughness=0.10)
    M["pupil"] = principled("K_EyePupil", (0.006, 0.005, 0.004), metallic=0.0, roughness=0.05)
    M["eye_light"] = principled("K_EyeHighlight", (1.0, 0.96, 0.9), emission=(1, 0.95, 0.88), emission_strength=0.8)
    M["lips"] = principled("K_Lips", (0.55, 0.27, 0.24), metallic=0.0, roughness=0.50)
    M["mouth"] = principled("K_Mouth", (0.10, 0.035, 0.03), metallic=0.0, roughness=0.6)
    M["grime"] = principled("K_Grime", (0.18, 0.14, 0.11), metallic=0.0, roughness=0.85)
    M["cape"] = principled("K_CapeCrimson", (0.24, 0.028, 0.026), metallic=0.0, roughness=0.90)
    add_noise_bump(M["cape"], scale=18.0, strength=0.4, distance=0.02)
    M["shield"] = principled("K_ShieldSteel", (0.33, 0.30, 0.26), metallic=0.85, roughness=0.46,
                             emission=(1.0, 0.20, 0.025), emission_strength=0.0)
    add_noise_bump(M["shield"], scale=9.0, strength=0.45, distance=0.012)
    M["blade"] = principled("K_SwordBlade", (0.74, 0.76, 0.80), metallic=1.0, roughness=0.18)
    add_noise_bump(M["blade"], scale=25.0, strength=0.12, distance=0.004)
    M["leather"] = principled("K_Leather", (0.08, 0.045, 0.028), metallic=0.0, roughness=0.80)

    # ---- 红龙（暗红、带伤痕污渍）----
    M["d_scale"] = principled("D_RedScale", (0.30, 0.032, 0.016), metallic=0.0, roughness=0.48)
    add_voronoi_bump(M["d_scale"], scale=14.0, strength=0.72, distance=0.085)
    add_noise_bump(M["d_scale"], scale=3.5, strength=0.35, distance=0.05, detail=6.0)
    M["d_belly"] = principled("D_BellyCream", (0.60, 0.46, 0.30), metallic=0.0, roughness=0.55)
    add_voronoi_bump(M["d_belly"], scale=22.0, strength=0.5, distance=0.05)
    M["d_wing"] = principled("D_WingMembrane", (0.38, 0.08, 0.028), metallic=0.0, roughness=0.60,
                             emission=(0.40, 0.07, 0.012), emission_strength=0.25)
    add_noise_bump(M["d_wing"], scale=5.0, strength=0.5, distance=0.05)
    M["d_horn"] = principled("D_Horn", (0.16, 0.12, 0.09), metallic=0.0, roughness=0.60)
    add_noise_bump(M["d_horn"], scale=12.0, strength=0.4, distance=0.02)
    M["d_claw"] = principled("D_Claw", (0.035, 0.03, 0.027), metallic=0.15, roughness=0.40)
    M["d_spike"] = principled("D_Spike", (0.20, 0.025, 0.015), metallic=0.0, roughness=0.50)
    M["d_tooth"] = principled("D_Tooth", (0.72, 0.67, 0.55), metallic=0.0, roughness=0.40)
    M["d_pupil"] = principled("D_Pupil", (0.01, 0.008, 0.005), metallic=0.0, roughness=0.1)
    M["d_eye"], M["_em_eye"] = emission_mat("D_EyeGold", (1.0, 0.50, 0.05), 6.0)
    M["d_glow"], M["_em_throat"] = emission_mat("D_ThroatLava", (1.0, 0.26, 0.025), 0.0)
    M["blood"] = principled("D_Blood", (0.045, 0.004, 0.004), metallic=0.0, roughness=0.12)

    # ---- 场景 / 特效 ----
    M["rock"] = principled("E_VolcanicRock", (0.028, 0.025, 0.023), metallic=0.0, roughness=0.94)
    add_noise_bump(M["rock"], scale=1.4, strength=0.95, distance=0.25, detail=6.0)
    add_voronoi_bump(M["rock"], scale=2.2, strength=0.45, distance=0.12)
    M["pillar"] = principled("E_StonePillar", (0.045, 0.040, 0.036), metallic=0.0, roughness=0.90)
    add_noise_bump(M["pillar"], scale=3.0, strength=0.7, distance=0.08)
    M["lava"], _ = emission_mat("E_LavaGlow", (1.0, 0.18, 0.02), 8.0)
    M["dust"] = principled("E_Dust", (0.42, 0.39, 0.36), metallic=0.0, roughness=1.0, alpha=0.30)
    M["smoke"] = principled("E_Smoke", (0.13, 0.13, 0.14), metallic=0.0, roughness=1.0, alpha=0.45)
    M["spark"], _ = emission_mat("FX_Spark", (1.0, 0.45, 0.08), 9.0)
    M["spark_hot"], _ = emission_mat("FX_SparkHot", (1.0, 0.80, 0.32), 22.0)
    M["fire_core"], M["_em_fire_core"] = emission_mat("FX_FireCore", (1.0, 0.60, 0.20), 0.0)
    M["fire_mid"], M["_em_fire_mid"] = emission_mat("FX_FireMid", (0.95, 0.26, 0.02), 0.0)
    M["fire_outer"], M["_em_fire_outer"] = emission_mat("FX_FireOuter", (0.55, 0.05, 0.008), 0.0)
    return M


# ----------------------------------------------------------------------------
# 网格辅助
# ----------------------------------------------------------------------------
def _finish(name, bm, mat, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1),
            parent=None, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    if mat is not None:
        me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = Euler(rot)
    ob.scale = scale
    if parent is not None:
        ob.parent = parent
    return ob


def sphere(name, loc, scale, mat, parent=None, rot=(0, 0, 0), segs=24, rings=14, smooth=True):
    bm = bmesh.new()
    try:
        bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    except TypeError:
        bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, diameter=1.0)
    return _finish(name, bm, mat, loc, rot, scale, parent, smooth)


def ico(name, loc, scale, mat, parent=None, rot=(0, 0, 0), subdiv=2, jitter=0.0, smooth=False):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    if jitter > 0:
        for v in bm.verts:
            k = 1.0 + random.uniform(-jitter, jitter)
            v.co = v.co * k
    return _finish(name, bm, mat, loc, rot, scale, parent, smooth)


def cone(name, loc, r1, r2, depth, mat, parent=None, rot=(0, 0, 0), scale=(1, 1, 1),
         segs=16, smooth=True):
    bm = bmesh.new()
    try:
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=segs,
                              radius1=r1, radius2=r2, depth=depth)
    except TypeError:
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=segs,
                              diameter1=r1 * 2, diameter2=r2 * 2, depth=depth)
    return _finish(name, bm, mat, loc, rot, scale, parent, smooth)


def box(name, loc, scale, mat, parent=None, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    return _finish(name, bm, mat, loc, rot, scale, parent, smooth=False)


def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    ob = bpy.data.objects.new(name, None)
    ob.empty_display_size = 0.2
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = Euler(rot)
    if parent is not None:
        ob.parent = parent
    return ob


def bone(name, p1, p2, r1, r2, mat, parent=None, segs=10, smooth=True):
    p1 = Vector(p1)
    p2 = Vector(p2)
    d = p2 - p1
    L = max(d.length, 1e-5)
    bm = bmesh.new()
    try:
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=segs,
                              radius1=r1, radius2=r2, depth=L)
    except TypeError:
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=segs,
                              diameter1=r1 * 2, diameter2=r2 * 2, depth=L)
    ob = _finish(name, bm, mat, (0, 0, 0), (0, 0, 0), (1, 1, 1), parent, smooth)
    ob.location = (p1 + p2) / 2.0
    ob.rotation_euler = d.to_track_quat("Z", "Y").to_euler("XYZ")
    return ob


def grid_mesh(name, x_range, y_range, nx, ny, zfunc, mat, parent=None):
    verts = []
    faces = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u = i / nx
            v = j / ny
            x = x_range[0] + (x_range[1] - x_range[0]) * u
            y = y_range[0] + (y_range[1] - y_range[0]) * v
            verts.append((x, y, zfunc(x, y, u, v)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            b = a + 1
            c = a + (nx + 1) + 1
            d = a + (nx + 1)
            faces.append((a, b, c, d))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    if mat is not None:
        me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if parent is not None:
        ob.parent = parent
    return ob


# ----------------------------------------------------------------------------
# 环境
# ----------------------------------------------------------------------------
ORBIT_C = (4.9, 0.0)     # 镜04 360° 环绕中心（XY）
ORBIT_R = 9.8


def build_environment(M):
    env = {}

    def ground_z(x, y, u, v):
        base = 0.10 * math.sin(x * 0.45) * math.cos(y * 0.38) + 0.06 * math.sin(x * 1.1 + y * 0.7)
        flat = math.exp(-((x - 1.5) ** 2 / 22.0 + (y * y) / 14.0))
        flat2 = math.exp(-((x - 7.0) ** 2 / 30.0 + (y * y) / 16.0))
        return base * (1.0 - 0.9 * max(flat, flat2))

    grid_mesh("Ground", (-26, 32), (-28, 28), 58, 56, ground_z, M["rock"])

    lava_positions = [
        (2.6, 2.2, 2.2, 25), (4.0, -2.2, 2.8, -15), (7.6, 2.6, 3.0, 60),
        (9.6, -3.0, 2.4, 10), (-2.0, 3.0, 2.0, 70), (3.0, -4.0, 1.8, -40),
        (0.8, 4.2, 2.6, 80), (8.2, -4.8, 2.2, 150), (5.6, 4.6, 2.5, -60),
        (11.0, 2.4, 3.0, 100), (-3.6, -2.6, 2.0, 35), (12.2, -4.2, 2.6, -25),
        (6.2, -1.4, 1.6, 20), (3.4, 1.2, 1.5, -30), (1.2, -1.2, 1.4, 45),
    ]
    for i, (x, y, ln, ang) in enumerate(lava_positions):
        box("LavaCrack_%02d" % i, (x, y, 0.045), (ln, 0.05 + 0.03 * random.random(), 0.03),
            M["lava"], rot=(0, 0, math.radians(ang)))

    # 火山岩块（避开 360° 环绕镜头走廊：中心 (4.9,0) 半径 7.4~12.2 之间不放）
    rock_specs = []
    for i in range(20):
        for _try in range(8):
            ang = random.uniform(0, math.tau)
            rad = random.uniform(8.0, 20.0)
            x = 4.0 + rad * math.cos(ang)
            y = 1.0 + rad * math.sin(ang) * 0.85
            if -4.0 < y < 3.2 and -3.0 < x < 10.0:
                continue
            d = math.hypot(x - ORBIT_C[0], y - ORBIT_C[1])
            if 7.4 < d < 12.2:
                continue
            break
        sx = random.uniform(0.7, 2.4)
        sy = random.uniform(0.6, 2.2)
        sz = random.uniform(0.5, 2.0)
        rock_specs.append((x, y, sz, sx, sy))
    for i, (x, y, sz, sx, sy) in enumerate(rock_specs):
        ico("Rock_%02d" % i, (x, y, sz * 0.42), (sx, sy, sz), M["rock"],
            rot=(random.uniform(-0.2, 0.2), random.uniform(-0.2, 0.2), random.uniform(0, math.tau)),
            subdiv=2, jitter=0.28, smooth=False)

    # 远景断柱（全部在环绕半径 12.2 以外）
    pillars = [(-4.5, 8.0, 3.4, 0.55), (0.0, 12.0, 4.6, 0.62), (4.2, 13.0, 3.2, 0.5),
               (9.8, 11.5, 5.0, 0.7), (-6.5, -3.0, 2.8, 0.5), (14.5, 8.5, 4.2, 0.62),
               (7.2, -13.0, 3.4, 0.55), (16.0, -4.0, 3.0, 0.5)]
    for i, (x, y, h, r) in enumerate(pillars):
        cone("Pillar_%02d" % i, (x, y, h / 2.0), r, r * 0.82, h, M["pillar"],
             rot=(random.uniform(-0.05, 0.05), random.uniform(-0.06, 0.06), 0), segs=10, smooth=False)
        ico("PillarTop_%02d" % i, (x, y, h + 0.06), (r * 0.95, r * 0.95, 0.22), M["pillar"],
            subdiv=1, jitter=0.3, smooth=False)

    # 共享小球网格（火星/血滴用）
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    spark_mesh = bpy.data.meshes.new("SparkMesh")
    bm.to_mesh(spark_mesh)
    bm.free()
    env["spark_mesh"] = spark_mesh

    # 漂浮火星
    sparks = []
    for i in range(38):
        x = random.uniform(-1.5, 13.0)
        y = random.uniform(-7.5, 5.5)
        z = random.uniform(0.2, 6.5)
        r = random.uniform(0.006, 0.016)
        ob = bpy.data.objects.new("AmbientSpark_%02d" % i, spark_mesh)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = (x, y, z)
        ob.scale = (r, r, r)
        sparks.append((ob, x, y, z, r))
    env["sparks"] = sparks
    if len(spark_mesh.materials) == 0:
        spark_mesh.materials.append(M["spark"])
    return env


# ----------------------------------------------------------------------------
# Q版宝宝脸小骑士（v2：写实五官——眼白/虹膜/瞳孔/高光、厚眉、嘴唇、肉感脸颊、烟灰）
# ----------------------------------------------------------------------------
def build_knight(M):
    K = {}
    root = empty("KnightRoot", (0, 0, 0))
    K["root"] = root

    for side, tag in ((1, "L"), (-1, "R")):
        leg = empty("Leg" + tag, (0, 0.15 * side, 0.50), parent=root)
        sphere("Thigh" + tag, (0, 0, -0.12), (0.10, 0.095, 0.15), M["armor"], parent=leg)
        cone("Greave" + tag, (0.01, 0, -0.27), 0.09, 0.075, 0.26, M["armor"], parent=leg)
        sphere("Knee" + tag, (0.045, 0, -0.185), (0.10, 0.10, 0.09), M["trim"], parent=leg)
        sphere("Boot" + tag, (0.065, 0, -0.43), (0.16, 0.105, 0.085), M["armor_dark"], parent=leg)
        sphere("Toe" + tag, (0.17, 0, -0.44), (0.09, 0.09, 0.07), M["armor_dark"], parent=leg)
        K["leg" + tag] = leg

    sphere("Pelvis", (0, 0, 0.54), (0.19, 0.24, 0.13), M["armor_dark"], parent=root)
    cone("Belt", (0, 0, 0.585), 0.24, 0.24, 0.055, M["trim"], parent=root, scale=(0.85, 1.0, 1.0))
    sphere("Torso", (0, 0, 0.80), (0.23, 0.29, 0.27), M["armor"], parent=root)
    sphere("ChestPlate", (0.07, 0, 0.84), (0.19, 0.25, 0.20), M["armor"], parent=root)
    sphere("ChestCrest", (0.215, 0, 0.87), (0.05, 0.055, 0.09), M["trim"], parent=root)
    cone("Gorget", (0, 0, 1.01), 0.17, 0.15, 0.08, M["trim"], parent=root)
    for side in (1, -1):
        sphere("Pauldron_%d" % side, (0, 0.36 * side, 0.965), (0.16, 0.15, 0.12), M["armor"], parent=root)
        sphere("PauldronRim_%d" % side, (0, 0.37 * side, 0.915), (0.155, 0.145, 0.055), M["trim"], parent=root)

    # 左臂 + 塔盾
    armL = empty("ArmL", (0, 0.35, 0.93), parent=root)
    cone("UpperArmL", (0, 0.04, -0.12), 0.075, 0.065, 0.24, M["armor"], parent=armL)
    sphere("ElbowL", (0, 0.05, -0.25), (0.08, 0.08, 0.075), M["armor"], parent=armL)
    cone("ForearmL", (0.03, 0.07, -0.36), 0.07, 0.06, 0.22, M["armor"], parent=armL)
    sphere("GauntletL", (0.06, 0.08, -0.49), (0.09, 0.09, 0.095), M["armor_dark"], parent=armL)
    shield = empty("ShieldPivot", (0.10, 0.08, -0.50), parent=armL)
    box("ShieldFace", (0.035, 0.0, 0.04), (0.035, 0.60, 0.88), M["shield"], parent=shield)
    box("ShieldTrimTop", (0.05, 0, 0.49), (0.045, 0.63, 0.055), M["trim"], parent=shield)
    box("ShieldTrimBot", (0.05, 0, -0.41), (0.045, 0.63, 0.055), M["trim"], parent=shield)
    box("ShieldTrimL", (0.05, 0.305, 0.04), (0.045, 0.055, 0.85), M["trim"], parent=shield)
    box("ShieldTrimR", (0.05, -0.305, 0.04), (0.045, 0.055, 0.85), M["trim"], parent=shield)
    sphere("EmblemBody", (0.062, 0, 0.08), (0.016, 0.085, 0.15), M["trim"], parent=shield)
    sphere("EmblemHead", (0.062, 0.0, 0.25), (0.016, 0.06, 0.06), M["trim"], parent=shield)
    sphere("EmblemWingL", (0.062, 0.11, 0.17), (0.014, 0.13, 0.035), M["trim"], parent=shield,
           rot=(math.radians(32), 0, 0))
    sphere("EmblemWingR", (0.062, -0.11, 0.17), (0.014, 0.13, 0.035), M["trim"], parent=shield,
           rot=(math.radians(-32), 0, 0))
    sphere("EmblemTail", (0.062, 0.03, -0.10), (0.014, 0.035, 0.10), M["trim"], parent=shield,
           rot=(math.radians(-20), 0, 0))
    K["armL"] = armL
    K["shield"] = shield

    # 右臂 + 长剑
    armR = empty("ArmR", (0, -0.35, 0.93), parent=root)
    cone("UpperArmR", (0, -0.04, -0.12), 0.075, 0.065, 0.24, M["armor"], parent=armR)
    sphere("ElbowR", (0, -0.05, -0.25), (0.08, 0.08, 0.075), M["armor"], parent=armR)
    cone("ForearmR", (0.03, -0.07, -0.36), 0.07, 0.06, 0.22, M["armor"], parent=armR)
    sphere("GauntletR", (0.06, -0.08, -0.49), (0.09, 0.09, 0.095), M["armor_dark"], parent=armR)
    sword = empty("SwordPivot", (0.07, -0.08, -0.51), parent=armR)
    cone("SwordGrip", (0, 0, 0), 0.028, 0.028, 0.20, M["leather"], parent=sword)
    sphere("SwordPommel", (0, 0, -0.115), (0.045, 0.045, 0.045), M["trim"], parent=sword)
    box("SwordGuard", (0, 0, 0.105), (0.06, 0.26, 0.04), M["trim"], parent=sword)
    box("SwordBlade", (0, 0, 0.54), (0.024, 0.066, 0.84), M["blade"], parent=sword)
    cone("SwordTip", (0, 0, 1.03), 0.046, 0.002, 0.17, M["blade"], parent=sword,
         rot=(0, 0, math.radians(45)), segs=4, smooth=False)
    K["armR"] = armR
    K["sword"] = sword

    # ---- 头部（写实宝宝脸）----
    head = empty("HeadPivot", (0, 0, 1.02), parent=root)
    cone("Neck", (0, 0, 0.02), 0.11, 0.11, 0.12, M["skin"], parent=head)
    sphere("Face", (0.01, 0, 0.29), (0.35, 0.36, 0.33), M["skin"], parent=head, segs=36, rings=24)
    # 肉感脸颊
    for side in (1, -1):
        sphere("Cheek_%d" % side, (0.20, 0.15 * side, 0.19), (0.115, 0.115, 0.105),
               M["skin"], parent=head, rot=(0, 0, math.radians(-18 * side)))
        sphere("Blush_%d" % side, (0.286, 0.20 * side, 0.18), (0.020, 0.060, 0.045),
               M["blush"], parent=head, rot=(0, 0, math.radians(-28 * side)))
    # 头发
    sphere("HairCap", (-0.03, 0, 0.40), (0.36, 0.375, 0.28), M["hair"], parent=head, segs=32, rings=18)
    fringe = [(-0.24, 0.50, 0.085, -22), (-0.16, 0.512, 0.105, -12), (-0.08, 0.52, 0.115, -6),
              (0.0, 0.523, 0.12, 0), (0.08, 0.52, 0.112, 6), (0.16, 0.512, 0.10, 12), (0.24, 0.50, 0.085, 22)]
    for i, (y, z, h, tilt) in enumerate(fringe):
        sphere("Fringe_%d" % i, (0.300, y, z - h * 0.34), (0.05, 0.062, h * 0.72),
               M["hair"], parent=head, rot=(math.radians(tilt), math.radians(12), 0))
    for side in (1, -1):
        sphere("Sideburn_%d" % side, (0.11, 0.335 * side, 0.33), (0.075, 0.05, 0.12),
               M["hair"], parent=head, rot=(0, 0, math.radians(-12 * side)))
        # 写实眼睛：眼白 + 虹膜 + 瞳孔 + 高光
        sphere("Sclera_%d" % side, (0.326, 0.14 * side, 0.272), (0.036, 0.080, 0.084),
               M["eye_white"], parent=head, rot=(0, 0, math.radians(10 * side)))
        sphere("Iris_%d" % side, (0.350, 0.132 * side, 0.270), (0.020, 0.052, 0.060),
               M["iris"], parent=head)
        sphere("Pupil_%d" % side, (0.365, 0.130 * side, 0.270), (0.012, 0.026, 0.032),
               M["pupil"], parent=head)
        sphere("EyeGlint_%d" % side, (0.374, 0.116 * side, 0.293), (0.004, 0.007, 0.008),
               M["eye_light"], parent=head)
        # 厚眉（内低外高，坚定）
        sphere("Brow_%d" % side, (0.335, 0.148 * side, 0.378), (0.022, 0.062, 0.019),
               M["hair"], parent=head, rot=(math.radians(16 * side), math.radians(-6), 0))
        sphere("Ear_%d" % side, (0.0, 0.362 * side, 0.27), (0.04, 0.032, 0.07), M["skin"], parent=head)
    # 鼻、唇
    sphere("NoseBridge", (0.335, 0, 0.275), (0.03, 0.026, 0.05), M["skin"], parent=head)
    sphere("NoseTip", (0.356, 0, 0.225), (0.036, 0.044, 0.032), M["skin"], parent=head)
    sphere("LidUp", (0.352, 0, 0.145), (0.022, 0.056, 0.015), M["lips"], parent=head)
    sphere("LidLow", (0.348, 0, 0.121), (0.022, 0.048, 0.017), M["lips"], parent=head)
    sphere("MouthLine", (0.352, 0, 0.134), (0.018, 0.047, 0.006), M["mouth"], parent=head)
    # 烟灰污渍
    for i, (x, y, z, sx, sy, sz, rz) in enumerate([(0.302, 0.235, 0.235, 0.008, 0.030, 0.014, 35),
                                                   (0.268, -0.19, 0.17, 0.008, 0.026, 0.012, -30),
                                                   (0.312, -0.255, 0.30, 0.006, 0.022, 0.010, -50)]):
        sphere("Grime_%d" % i, (x, y, z), (sx, sy, sz), M["grime"], parent=head, rot=(0, 0, math.radians(rz)))
    # 钢盔（护面掀起）
    sphere("HelmetDome", (-0.11, 0, 0.41), (0.37, 0.39, 0.33), M["armor"], parent=head, segs=32, rings=18)
    box("HelmetRidge", (-0.10, 0, 0.745), (0.34, 0.028, 0.065), M["trim"], parent=head)
    box("HelmetBrow", (0.265, 0, 0.60), (0.055, 0.56, 0.05), M["trim"], parent=head,
        rot=(0, math.radians(-40), 0))
    box("VisorRaised", (0.225, 0, 0.585), (0.10, 0.34, 0.045), M["armor"], parent=head,
        rot=(0, math.radians(-40), 0))
    K["head"] = head

    # 披风
    def cape_z(x, y, u, v):
        return 0.99 - v * 0.86 + 0.035 * math.sin(u * math.pi * 5.0 + v * 2.0) * v

    cape = grid_mesh("Cape", (-0.33, -0.16), (-0.27, 0.27), 12, 10,
                     lambda x, y, u, v: cape_z(x, y, u, v) - 0.30 * v * v, M["cape"], parent=root)
    for vt in cape.data.vertices:
        v = clamp((0.99 - vt.co[2]) / 0.86)
        vt.co.x = vt.co.x - 0.42 * (v ** 1.5) + 0.03 * math.sin(vt.co[1] * 14.0 + v * 5.0) * v
    cape.data.update()
    K["cape"] = cape
    return K


# ----------------------------------------------------------------------------
# 西方红龙（根节点在 (DX,0,0)，局部坐标沿用 v1）
# ----------------------------------------------------------------------------
def build_dragon(M):
    D = {}
    root = empty("DragonRoot", (DX, 0, 0))
    D["root"] = root

    sphere("D_Torso", (7.3, 0, 3.30), (3.0, 1.62, 1.70), M["d_scale"], parent=root, segs=32, rings=20)
    sphere("D_Chest", (5.0, 0, 3.50), (1.68, 1.46, 1.56), M["d_scale"], parent=root, segs=32, rings=20)
    sphere("D_Hips", (9.4, 0, 3.15), (1.55, 1.45, 1.45), M["d_scale"], parent=root)
    sphere("D_BellyChest", (5.5, 0, 2.78), (1.62, 1.18, 1.05), M["d_belly"], parent=root)
    sphere("D_BellyTorso", (7.7, 0, 2.35), (2.05, 1.34, 0.86), M["d_belly"], parent=root)

    spikes = [(5.2, 4.92, 0.42), (5.9, 5.08, 0.5), (6.55, 5.14, 0.56), (7.2, 5.16, 0.58),
              (7.85, 5.10, 0.54), (8.5, 4.98, 0.48), (9.1, 4.78, 0.42), (9.7, 4.45, 0.36)]
    for i, (x, z, h) in enumerate(spikes):
        cone("D_Spine_%02d" % i, (x, 0, z), 0.17, 0.008, h, M["d_spike"], parent=root,
             rot=(0, math.radians(22), 0), segs=8)

    neck = empty("NeckPivot", (4.75, 0, 3.55), parent=root)
    neck_spheres = [(-0.20, 3.82, 0.96, 0.95), (-0.50, 4.26, 0.84, 0.85), (-0.66, 4.70, 0.74, 0.75),
                    (-0.62, 5.10, 0.66, 0.66)]
    for i, (wx, wz, r, sz) in enumerate(neck_spheres):
        sphere("D_Neck_%d" % i, (wx, 0, wz - 3.55), (r * 1.0, r, sz), M["d_scale"], parent=neck)
    sphere("D_NeckBelly", (-0.36, 0, 4.35 - 3.55), (0.62, 0.82, 0.95), M["d_belly"], parent=neck)
    sphere("D_ThroatGlow", (-0.62, -0.30, 4.62 - 3.55), (0.46, 0.42, 0.72), M["d_glow"], parent=neck)
    sphere("D_ThroatGlow2", (-0.36, -0.32, 4.12 - 3.55), (0.50, 0.40, 0.45), M["d_glow"], parent=neck)
    for i, (wx, wz) in enumerate([(4.32, 5.02), (4.45, 4.62), (4.72, 4.22)]):
        cone("D_NeckSpine_%d" % i, (wx, 0, wz - 3.55), 0.13, 0.008, 0.42, M["d_spike"], parent=neck,
             rot=(0, math.radians(-28), 0), segs=8)
    D["neck"] = neck

    head = empty("HeadPivot", (-0.50, 0, 1.90), parent=neck)
    sphere("D_Head", (0, 0, 0), (1.02, 0.64, 0.62), M["d_scale"], parent=head, segs=32, rings=18)
    sphere("D_Snout", (-0.74, 0, -0.14), (0.64, 0.46, 0.36), M["d_scale"], parent=head)
    sphere("D_NoseBridge", (-0.48, 0, 0.10), (0.52, 0.42, 0.32), M["d_scale"], parent=head)
    cone("D_Nostril_0", (-1.30, 0.18, -0.02), 0.05, 0.03, 0.1, M["d_horn"], parent=head,
         rot=(0, math.radians(-90), 0), segs=8)
    cone("D_Nostril_1", (-1.30, -0.18, -0.02), 0.05, 0.03, 0.1, M["d_horn"], parent=head,
         rot=(0, math.radians(-90), 0), segs=8)
    sphere("D_MouthGlow", (-0.80, 0, -0.34), (0.42, 0.28, 0.20), M["d_glow"], parent=head)

    jaw = empty("JawPivot", (-0.28, 0, -0.26), parent=head)
    sphere("D_Jaw", (-0.52, 0, -0.10), (0.60, 0.37, 0.16), M["d_scale"], parent=jaw)
    sphere("D_JawInside", (-0.52, 0, 0.0), (0.45, 0.27, 0.08), M["d_glow"], parent=jaw)
    for i, y in enumerate((-0.24, -0.10, 0.10, 0.24)):
        cone("D_ToothLow_%d" % i, (-0.55 - i * 0.12, y, 0.07), 0.05, 0.005, 0.20, M["d_tooth"],
             parent=jaw, rot=(0, 0, 0), segs=6)
    D["jaw"] = jaw

    for i, y in enumerate((-0.28, -0.13, 0.13, 0.28)):
        cone("D_ToothUp_%d" % i, (-0.96 - (i % 2) * 0.14, y, -0.42), 0.06, 0.006, 0.24, M["d_tooth"],
             parent=head, rot=(math.radians(180), 0, 0), segs=6)
    for side in (1, -1):
        sphere("D_Eye_%d" % side, (-0.24, 0.50 * side, 0.18), (0.115, 0.115, 0.115),
               M["d_eye"], parent=head)
        sphere("D_Pupil_%d" % side, (-0.275, 0.60 * side, 0.18), (0.045, 0.018, 0.085),
               M["d_pupil"], parent=head)
        bone("D_Brow_%d" % side, (0.05, 0.34 * side, 0.36), (-0.42, 0.44 * side, 0.36), 0.13, 0.02,
             M["d_horn"], parent=head, segs=8)
        bone("D_HornA1_%d" % side, (0.22, 0.36 * side, 0.36), (0.88, 0.52 * side, 0.95), 0.18, 0.10,
             M["d_horn"], parent=head, segs=10)
        bone("D_HornA2_%d" % side, (0.88, 0.52 * side, 0.95), (1.62, 0.62 * side, 1.28), 0.10, 0.015,
             M["d_horn"], parent=head, segs=10)
        bone("D_HornB1_%d" % side, (0.32, 0.55 * side, 0.12), (0.95, 0.82 * side, 0.36), 0.09, 0.05,
             M["d_horn"], parent=head, segs=8)
        bone("D_HornB2_%d" % side, (0.95, 0.82 * side, 0.36), (1.42, 0.92 * side, 0.42), 0.05, 0.01,
             M["d_horn"], parent=head, segs=8)
        bone("D_Cheek1_%d" % side, (0.0, 0.55 * side, 0.0), (0.68, 0.98 * side, -0.22), 0.08, 0.012,
             M["d_spike"], parent=head, segs=8)
        bone("D_Cheek2_%d" % side, (-0.06, 0.54 * side, -0.16), (0.52, 0.92 * side, -0.48), 0.07, 0.012,
             M["d_spike"], parent=head, segs=8)
    D["head"] = head

    leg_defs = [("FL", 4.95, 1.15), ("FR", 4.95, -1.15), ("HL", 9.35, 1.25), ("HR", 9.35, -1.25)]
    D["legs"] = {}
    for tag, lx, ly in leg_defs:
        leg = empty("LegD_" + tag, (lx, ly, 2.85), parent=root)
        sphere("D_Thigh_" + tag, (0.15, 0.0, -0.35), (0.55, 0.50, 0.85), M["d_scale"], parent=leg)
        sphere("D_Knee_" + tag, (0.10, 0.0, -1.05), (0.42, 0.40, 0.42), M["d_scale"], parent=leg)
        cone("D_Shin_" + tag, (0.04, 0.0, -1.75), 0.30, 0.26, 1.5, M["d_scale"], parent=leg, segs=14)
        sphere("D_Foot_" + tag, (-0.06, 0.0, -2.50), (0.56, 0.50, 0.30), M["d_scale"], parent=leg)
        for j, cy in enumerate((-0.30, -0.10, 0.10, 0.30)):
            cone("D_Claw_%s_%d" % (tag, j), (-0.56, cy, -2.55), 0.11, 0.008, 0.58, M["d_claw"],
                 parent=leg, rot=(0, math.radians(-80), 0), segs=8)
        D["legs"][tag] = leg

    def build_wing(side):
        s = Vector((6.15, 1.10 * side, 4.55))
        e = Vector((6.55, 2.70 * side, 7.00))
        w = Vector((6.90, 4.40 * side, 7.55))
        f1 = Vector((5.20, 5.00 * side, 6.30))
        f2 = Vector((6.60, 5.60 * side, 4.90))
        f3 = Vector((8.60, 4.80 * side, 4.60))
        t = Vector((9.60, 1.50 * side, 3.60))
        piv = empty("WingPivot_%d" % side, s, parent=root)
        pts = [s, e, w, f1, f2, f3, t]
        local = [(p - s) for p in pts]
        me = bpy.data.meshes.new("D_WingMesh_%d" % side)
        me.from_pydata([tuple(p) for p in local], [], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5), (0, 5, 6)])
        me.update()
        for p in me.polygons:
            p.use_smooth = True
        me.materials.append(M["d_wing"])
        wob = bpy.data.objects.new("D_Wing_%d" % side, me)
        bpy.context.scene.collection.objects.link(wob)
        wob.parent = piv
        for i, (a, b, r1, r2) in enumerate([(s, e, 0.22, 0.14), (e, w, 0.14, 0.10),
                                           (w, f1, 0.10, 0.02), (w, f2, 0.10, 0.02),
                                           (w, f3, 0.10, 0.02), (e, t, 0.12, 0.04)]):
            bone("D_WingBone_%d_%d" % (side, i), a - s, b - s, r1, r2, M["d_spike"], parent=piv, segs=8)
        bone("D_WingClaw_%d" % side, (w - s), (w - s) + Vector((0.05, 0.25 * side, -0.45)), 0.09, 0.01,
             M["d_claw"], parent=piv, segs=8)
        return piv

    D["wingL"] = build_wing(1)
    D["wingR"] = build_wing(-1)

    tail = empty("TailPivot", (9.8, 0, 2.75), parent=root)
    lx = [0.50, 1.25, 2.00, 2.75, 3.45, 4.10, 4.70, 5.25, 5.75, 6.20, 6.60, 6.95]
    ly = [0.0, 0.02, 0.04, 0.03, -0.02, -0.08, -0.10, -0.06, 0.02, 0.10, 0.18, 0.22]
    lz = [0.35, 0.22, 0.05, -0.15, -0.50, -0.95, -1.45, -1.90, -2.25, -2.45, -2.55, -2.60]
    rr = [0.80, 0.72, 0.63, 0.55, 0.47, 0.40, 0.33, 0.27, 0.21, 0.16, 0.12, 0.08]
    for i in range(len(lx)):
        sphere("D_Tail_%02d" % i, (lx[i], ly[i], lz[i]), (rr[i] * 1.25, rr[i], rr[i]), M["d_scale"], parent=tail)
        if i >= 1:
            cone("D_TailSpike_%02d" % i, (lx[i], ly[i], lz[i] + rr[i] * 0.95), rr[i] * 0.36, 0.008,
                 rr[i] * 1.7, M["d_spike"], parent=tail, rot=(0, math.radians(18), 0), segs=8)
    D["tail"] = tail
    return D


# ----------------------------------------------------------------------------
# 灯光 / 世界 / 相机
# ----------------------------------------------------------------------------
def new_light(name, ltype, loc, energy, color, size=1.0, target=None):
    ld = bpy.data.lights.new(name, ltype)
    ld.energy = energy
    ld.color = color
    try:
        if ltype == "POINT":
            ld.shadow_soft_size = size
        elif ltype == "AREA":
            ld.size = size
        elif ltype == "SUN":
            ld.angle = math.radians(3.0)
    except Exception:
        pass
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    if target is not None:
        d = Vector(target) - Vector(loc)
        ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler("XYZ")
    return ob


def build_world_and_lights():
    scene = bpy.context.scene
    L = {}

    world = bpy.data.worlds.new("DragonWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.014, 0.018, 0.028, 1.0)
    bg.inputs["Strength"].default_value = 0.65
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    try:
        vol = nt.nodes.new("ShaderNodeVolumeScatter")
        vol.inputs["Color"].default_value = (0.50, 0.50, 0.53, 1.0)
        vol.inputs["Density"].default_value = 0.0025
        vol.inputs["Anisotropy"].default_value = 0.5
        nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    except Exception:
        pass

    L["key"] = new_light("L_KeyCool", "SUN", (-4, -6, 9), 4.2, (0.64, 0.72, 0.86), target=(4, 0, 1.5))
    L["fill"] = new_light("L_FillBlue", "AREA", (-5.0, -6.0, 5.0), 2800, (0.52, 0.64, 0.82), size=6.0, target=(1.5, 0, 1.2))
    L["rim"] = new_light("L_RimOrange", "AREA", (11.5, 4.0, 6.5), 1800, (1.0, 0.38, 0.10), size=4.0, target=(5.5, 0, 2.0))
    L["lava"] = new_light("L_GroundLava", "POINT", (11.0, -1.5, 0.8), 450, (1.0, 0.28, 0.05), size=1.2)
    L["throat"] = new_light("L_Throat", "POINT", (6.35, -0.85, 4.55), 0, (1.0, 0.32, 0.05), size=0.7)
    L["mouth"] = new_light("L_Mouth", "POINT", (5.60, -0.25, 5.10), 0, (1.0, 0.38, 0.06), size=0.5)
    L["fire1"] = new_light("L_Fire1", "POINT", (4.3, 0.0, 3.0), 0, (1.0, 0.40, 0.08), size=1.0)
    L["fire2"] = new_light("L_Fire2", "POINT", (2.4, -0.5, 1.3), 0, (1.0, 0.38, 0.07), size=0.8)
    L["fire3"] = new_light("L_Fire3Air", "POINT", (4.8, -1.2, 6.4), 0, (1.0, 0.42, 0.10), size=2.0)
    L["flight"] = new_light("L_FlightCool", "POINT", (9.5, -4.0, 9.5), 0, (0.60, 0.70, 0.90), size=3.0)
    L["strike"] = new_light("L_Strike", "POINT", (5.95, -1.10, 3.80), 0, (1.0, 0.72, 0.30), size=0.4)
    L["tail"] = new_light("L_TailHit", "POINT", (5.85, 0.15, 1.0), 0, (1.0, 0.60, 0.25), size=0.3)
    L["run"] = new_light("L_RunRim", "POINT", (3.4, -1.3, 1.9), 0, (1.0, 0.48, 0.20), size=0.6)
    L["face"] = new_light("L_FaceKey", "POINT", (2.6, -1.4, 1.6), 0, (1.0, 0.93, 0.86), size=0.9)
    return L


def build_camera():
    cam_data = bpy.data.cameras.new("MainCam")
    cam_data.sensor_width = 36.0
    cam_data.clip_start = 0.05
    cam_data.clip_end = 500.0
    try:
        cam_data.dof.use_dof = True
        cam_data.dof.aperture_fstop = 5.6
        cam_data.dof.focus_distance = 5.0
    except Exception:
        pass
    cam = bpy.data.objects.new("MainCam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    cam.rotation_mode = "XYZ"
    bpy.context.scene.camera = cam
    return cam


# ----------------------------------------------------------------------------
# 节点动画
# ----------------------------------------------------------------------------
def anim_emission(node, keys):
    pref("BEZIER")
    sock = node.inputs["Strength"]
    for f, v in keys:
        sock.default_value = v
        sock.keyframe_insert("default_value", frame=f)


def anim_light_energy(light_ob, keys):
    pref("BEZIER")
    for f, v in keys:
        light_ob.data.energy = v
        light_ob.data.keyframe_insert("energy", frame=f)


def anim_mat_emission_strength(mat, keys):
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is None or "Emission Strength" not in bsdf.inputs:
        return
    sock = bsdf.inputs["Emission Strength"]
    pref("BEZIER")
    for f, v in keys:
        sock.default_value = v
        sock.keyframe_insert("default_value", frame=f)


# ----------------------------------------------------------------------------
# 特效
# ----------------------------------------------------------------------------
def build_fire_fx(M, prefix, mouth, hit, n_main, main_r0, main_r1, n_splash, splash_scale,
                  ground_fires=None, seed=0):
    """沿 mouth -> hit 路径生成一串火焰球 + 两侧/四周炸开 + 地面火舌。默认隐藏。"""
    rnd = random.Random(seed)
    fx = []
    mouth = Vector(mouth)
    hit = Vector(hit)

    def add_blob(name, mat, pos, scale):
        ob = sphere(name, pos, (HIDE, HIDE, HIDE), mat, segs=12, rings=8)
        fx.append({"ob": ob, "pos": Vector(pos), "scale": scale, "name": name})
        return ob

    for i in range(n_main):
        t = (i + 0.5) / n_main * 0.94
        pos = mouth.lerp(hit, t)
        pos.z += 0.35 * math.sin(t * math.pi) - 0.15 * (1 - t)
        rad = main_r0 + (main_r1 - main_r0) * (t ** 1.25)
        jx = rnd.uniform(-0.25, 0.25)
        jy = rnd.uniform(-0.35, 0.35) * (0.5 + t)
        jz = rnd.uniform(-0.2, 0.2)
        mat = M["fire_mid"] if i % 3 else M["fire_outer"]
        add_blob("%s_Fire_%02d" % (prefix, i), mat, (pos.x + jx, pos.y + jy, pos.z + jz),
                 (rad * 1.45, rad, rad * 1.15))
        add_blob("%s_Core_%02d" % (prefix, i), M["fire_core"], (pos.x + jx, pos.y + jy, pos.z + jz),
                 (rad * 0.82, rad * 0.52, rad * 0.58))
    # 命中点四周炸开（ring）
    for i in range(n_splash):
        ang = (i / float(n_splash)) * math.tau + rnd.uniform(-0.2, 0.2)
        t = rnd.uniform(0.6, 1.0)
        pos = Vector((hit.x - 0.15 * t + rnd.uniform(-0.15, 0.15),
                      hit.y + math.sin(ang) * splash_scale[1] * t,
                      max(0.3, hit.z - 0.25 + math.cos(ang) * splash_scale[2] * t * 0.8 + rnd.uniform(-0.1, 0.2))))
        rad = 0.22 + 0.30 * t
        add_blob("%s_Splash_%02d" % (prefix, i), M["fire_outer"] if i % 2 else M["fire_mid"],
                 pos, (rad, rad * 0.9, rad * 1.2))
    # 地面火舌
    if ground_fires:
        for i, (x, y, r) in enumerate(ground_fires):
            add_blob("%s_Ground_%02d" % (prefix, i), M["fire_outer"] if i % 2 else M["fire_mid"],
                     (x, y, 0.35 + r * 0.45), (r, r, r * 1.35))
    return fx


def build_impact_rocks(M):
    """镜 01：龙爪落点 (6.95, 1.15) 被震飞的小碎石。"""
    rocks = []
    impact_f = 14
    cx, cy = 6.95, 1.15
    for i in range(22):
        ang = random.uniform(0, math.tau)
        rad = random.uniform(0.2, 1.5)
        x = cx + rad * math.cos(ang)
        y = cy + rad * math.sin(ang) * 0.85
        s = random.uniform(0.05, 0.14)
        ob = ico("ImpactRock_%02d" % i, (x, y, s * 0.6), (s * 1.2, s, s * 0.9), M["rock"],
                 subdiv=1, jitter=0.25, smooth=False)
        rocks.append({"ob": ob, "x": x, "y": y, "s": s, "jump": random.uniform(0.45, 1.35),
                      "dirx": math.cos(ang) * random.uniform(0.15, 0.65),
                      "diry": math.sin(ang) * random.uniform(0.15, 0.65),
                      "spin": (random.uniform(-6, 6), random.uniform(-6, 6), random.uniform(-6, 6)),
                      "f": impact_f})
    return rocks


def build_dust_puffs(M):
    puffs = []
    # 镜01 龙爪落点烟尘
    for i in range(9):
        ang = random.uniform(0, math.tau)
        x = 6.95 + math.cos(ang) * random.uniform(0.5, 1.4)
        y = 1.55 + abs(math.sin(ang)) * random.uniform(0.4, 1.3)
        r = random.uniform(0.35, 0.65)
        ob = ico("DustClaw_%d" % i, (x, y, r * 0.45), (HIDE, HIDE, HIDE), M["dust"],
                 subdiv=2, jitter=0.3, smooth=True)
        puffs.append({"ob": ob, "x": x, "y": y, "z": r * 0.45, "r": r, "group": "claw"})
    # 镜05 起飞翼下烟尘
    for i in range(10):
        x = random.uniform(7.0, 10.5)
        y = random.uniform(-4.0, 4.0)
        r = random.uniform(0.7, 1.3)
        ob = ico("DustTakeoff_%d" % i, (x, y, 0.3), (HIDE, HIDE, HIDE), M["dust"],
                 subdiv=2, jitter=0.3, smooth=True)
        puffs.append({"ob": ob, "x": x, "y": y, "z": 0.3, "r": r, "group": "takeoff"})
    # 镜06 空中火焰落地烟尘
    for i in range(8):
        ang = random.uniform(0, math.tau)
        rad = random.uniform(1.2, 3.0)
        x = 1.9 + math.cos(ang) * rad
        y = 0.2 + math.sin(ang) * rad
        r = random.uniform(0.5, 1.0)
        ob = ico("SmokeAerial_%d" % i, (x, y, 0.4), (HIDE, HIDE, HIDE), M["smoke"],
                 subdiv=2, jitter=0.3, smooth=True)
        puffs.append({"ob": ob, "x": x, "y": y, "z": 0.4, "r": r, "group": "aerial"})
    # 镜07 落地烟尘
    for i in range(6):
        x = 4.3 + random.uniform(-0.8, 0.8)
        y = -0.4 + random.uniform(-0.8, 0.8)
        r = random.uniform(0.4, 0.7)
        ob = ico("DustLand_%d" % i, (x, y, 0.3), (HIDE, HIDE, HIDE), M["dust"],
                 subdiv=2, jitter=0.3, smooth=True)
        puffs.append({"ob": ob, "x": x, "y": y, "z": 0.3, "r": r, "group": "land"})
    return puffs


def build_sparks(env, M):
    """火星：剑击爆闪 + 龙尾击盾火花 + 龙血滴 + 镜08 伤口余烬。"""
    mesh = env["spark_mesh"]
    hot_mesh = mesh.copy()
    hot_mesh.name = "SparkHotMesh"
    hot_mesh.materials.clear()
    hot_mesh.materials.append(M["spark_hot"])
    cold_mesh = mesh.copy()
    cold_mesh.name = "SparkColdMesh"
    cold_mesh.materials.clear()
    cold_mesh.materials.append(M["spark"])
    blood_mesh = mesh.copy()
    blood_mesh.name = "BloodMesh"
    blood_mesh.materials.clear()
    blood_mesh.materials.append(M["blood"])

    def make_burst(prefix, P, count, m, speed_rng, size_rng, life_rng, dir_bias, seed=0):
        rnd = random.Random(seed)
        out = []
        P = Vector(P)
        for i in range(count):
            ob = bpy.data.objects.new("%s_%02d" % (prefix, i), m)
            bpy.context.scene.collection.objects.link(ob)
            ob.location = P
            ob.scale = (HIDE, HIDE, HIDE)
            d = Vector((rnd.uniform(-1, 1) + dir_bias[0], rnd.uniform(-1, 0.3) + dir_bias[1],
                        rnd.uniform(-0.3, 1.0) + dir_bias[2]))
            if d.length < 1e-4:
                d = Vector((0, -1, 0.4))
            d.normalize()
            out.append({"ob": ob, "dir": d, "speed": rnd.uniform(*speed_rng),
                        "size": rnd.uniform(*size_rng), "life": rnd.uniform(*life_rng), "P": P})
        return out

    # 镜07 剑击火花（金白高亮）
    burst_sword = make_burst("SwordSpark", (6.00, -0.84, 3.72), 64, hot_mesh,
                             (1.2, 4.8), (0.010, 0.028), (16, 40), (0.0, -0.4, 0.3), seed=11)
    # 镜07 黑色龙血飞溅
    burst_blood = make_burst("DragonBlood", (6.00, -0.84, 3.72), 22, blood_mesh,
                             (1.0, 3.2), (0.03, 0.075), (20, 34), (-0.3, -0.5, 0.1), seed=12)
    # 镜03 龙尾击盾火花
    burst_tail = make_burst("TailSpark", (5.85, 0.30, 0.92), 40, cold_mesh,
                            (1.0, 3.2), (0.008, 0.020), (12, 26), (0.6, -0.3, 0.4), seed=13)
    return {"sword": burst_sword, "blood": burst_blood, "tail": burst_tail, "ember_mesh": cold_mesh}


# ----------------------------------------------------------------------------
# 相机关键帧
# ----------------------------------------------------------------------------
def anim_camera(cam, cam_data):
    pref("LINEAR")

    def cam_key(f, loc, tgt, lens, roll_deg=0.0, fstop=5.6):
        loc = Vector(loc)
        tgt = Vector(tgt)
        d = tgt - loc
        q = d.to_track_quat("-Z", "Y")
        if roll_deg:
            q = q @ Quaternion((0, 0, 1), math.radians(roll_deg))
        eul = q.to_euler("XYZ", cam.rotation_euler)
        cam.location = loc
        cam.rotation_euler = eul
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam_data.lens = lens
        cam_data.keyframe_insert("lens", frame=f)
        try:
            cam_data.dof.focus_distance = max(0.3, d.length)
            cam_data.dof.keyframe_insert("focus_distance", frame=f)
            cam_data.dof.aperture_fstop = fstop
            cam_data.dof.keyframe_insert("aperture_fstop", frame=f)
        except Exception:
            pass

    # ---------- 镜 01：回合1 龙爪（特写 -> 极速后拉） ----------
    def cam01(f):
        if f <= 10:
            t = smooth(f / 10.0)
            loc = Vector((7.55, 2.05, 0.65)).lerp(Vector((7.30, 1.75, 0.58)), t)
            tgt = Vector((6.95, 1.15, 0.45))
            lens = 60.0
        elif f <= 34:
            t = smooth((f - 10) / 24.0)
            loc = Vector((7.30, 1.75, 0.58)).lerp(Vector((5.60, -2.20, 0.60)), t)
            tgt = Vector((6.95, 1.15, 0.45)).lerp(Vector((6.30, 0.70, 1.20)), t)
            lens = 60.0 + (30.0 - 60.0) * t
        else:
            t = ease_out((f - 34) / 62.0, 2.0)
            loc = Vector((5.60, -2.20, 0.60)).lerp(Vector((4.40, -4.60, 0.50)), t)
            tgt = Vector((6.30, 0.70, 1.20)).lerp(Vector((5.80, 0.50, 1.90)), t)
            lens = 30.0 + (26.0 - 30.0) * t
        if f < 14:
            amp = 0.010 + 0.018 * smooth((f - 5) / 9.0)
        else:
            amp = 0.10 * math.exp(-(f - 14) / 9.0) + 0.010
        loc = loc + Vector((sn(f, 1.3), sn(f, 4.1), sn(f, 7.7))) * amp
        roll = sn(f, 9.2) * amp * 45.0
        return loc, tgt, lens, roll, 4.0

    # ---------- 镜 02：骑士写实脸部大特写 ----------
    def cam02(f):
        t = smooth((f - 97) / 71.0)
        loc = Vector((3.00, -0.95, 1.48)).lerp(Vector((2.35, -0.72, 1.42)), t)
        tgt = Vector((0.30, 0.0, 1.30)).lerp(Vector((0.32, 0.0, 1.31)), t)
        lens = 85.0
        amp = 0.003
        loc = loc + Vector((sn(f, 2.1), sn(f, 5.3), sn(f, 8.9))) * amp
        roll = sn(f, 3.3) * 0.25
        return loc, tgt, lens, roll, 4.0

    # ---------- 镜 03：回合2 龙尾（中景） ----------
    def cam03(f):
        if f <= 225:
            t = smooth((f - 169) / 56.0)
            loc = Vector((3.35, -5.70, 1.58)).lerp(Vector((3.60, -5.50, 1.52)), t)
            tgt = Vector((6.15, 0.15, 1.08)).lerp(Vector((6.20, 0.15, 1.08)), t)
            lens = 45.0 + 3.0 * t
        else:
            t = smooth((f - 225) / 63.0)
            loc = Vector((3.60, -5.50, 1.52)).lerp(Vector((3.80, -5.30, 1.46)), t)
            tgt = Vector((6.20, 0.15, 1.08)).lerp(Vector((6.10, 0.15, 1.05)), t)
            lens = 48.0 + 2.0 * t
        if f < 225:
            amp = 0.006
        else:
            amp = 0.07 * math.exp(-(f - 225) / 10.0) + 0.008
        loc = loc + Vector((sn(f, 4.7), sn(f, 2.3), sn(f, 8.1))) * amp
        roll = sn(f, 6.6) * amp * 50.0
        return loc, tgt, lens, roll, 4.0

    # ---------- 镜 04：回合3 地面火焰，摄影机 360° 环绕 ----------
    def cam04(f):
        u = clamp((f - 289) / 167.0)
        ang = math.radians(-90.0 + 360.0 * u)
        cx, cy = ORBIT_C
        z = 2.30 + 1.90 * (max(0.0, math.cos(ang)) ** 2) + 0.25 * math.sin(2.0 * ang)
        loc = Vector((cx + ORBIT_R * math.cos(ang), cy + ORBIT_R * math.sin(ang), z))
        tgt = Vector((cx, cy, 2.35))
        lens = 28.0
        amp = 0.018 + 0.010 * smooth((f - 300) / 10.0)
        loc = loc + Vector((sn(f, 4.7), sn(f, 2.3), sn(f, 8.1))) * amp
        roll = sn(f, 6.6) * amp * 40.0
        return loc, tgt, lens, roll, 5.6

    # ---------- 镜 05：回合4 起飞（广角仰拍全景） ----------
    def cam05(f):
        t = smooth((f - 457) / 95.0)
        loc = Vector((0.50, -10.5, 0.75)).lerp(Vector((0.90, -11.5, 0.95)), t)
        tgt = Vector((6.60, 0.0, 2.80)).lerp(Vector((6.90, 0.0, 5.40)), t)
        lens = 22.0
        amp = 0.010 + 0.022 * smooth((f - 468) / 8.0) * (1.0 - smooth((f - 530) / 20.0))
        loc = loc + Vector((sn(f, 3.2), sn(f, 5.4), sn(f, 7.9))) * amp
        roll = sn(f, 2.8) * amp * 35.0
        return loc, tgt, lens, roll, 5.6

    # ---------- 镜 06：回合4 空中火焰（大远景全景） ----------
    def cam06(f):
        t = smooth((f - 553) / 143.0)
        loc = Vector((2.00, -23.0, 3.20)).lerp(Vector((3.00, -21.0, 2.80)), t)
        tgt = Vector((5.20, 0.0, 6.30)).lerp(Vector((5.00, 0.0, 5.80)), t)
        lens = 20.0 + 2.0 * t
        amp = 0.006 + 0.014 * smooth((f - 588) / 8.0)
        loc = loc + Vector((sn(f, 2.4), sn(f, 5.1), sn(f, 7.6))) * amp
        roll = sn(f, 3.9) * amp * 30.0
        return loc, tgt, lens, roll, 5.6

    # ---------- 镜 07：骑士跳斩红龙（中景动作跟拍） ----------
    def cam07(f):
        keys = [(697, (1.90, -7.90, 1.90), (3.40, 0.0, 1.45), 28.0),
                (735, (2.10, -7.80, 1.95), (4.00, 0.0, 1.60), 28.0),
                (752, (2.65, -7.60, 2.40), (5.00, 0.0, 2.45), 30.0),
                (766, (2.95, -7.40, 2.72), (5.50, 0.0, 2.90), 32.0),
                (785, (2.85, -7.60, 2.25), (5.00, 0.0, 2.35), 30.0),
                (828, (2.50, -7.90, 1.90), (4.80, 0.0, 2.00), 28.0)]
        if f <= keys[0][0]:
            k = keys[0]
            loc, tgt, lens = Vector(k[1]), Vector(k[2]), k[3]
        elif f >= keys[-1][0]:
            k = keys[-1]
            loc, tgt, lens = Vector(k[1]), Vector(k[2]), k[3]
        else:
            loc = tgt = None
            lens = 35.0
            for i in range(len(keys) - 1):
                a, b = keys[i], keys[i + 1]
                if a[0] <= f <= b[0]:
                    t = smooth((f - a[0]) / float(b[0] - a[0]))
                    loc = Vector(a[1]).lerp(Vector(b[1]), t)
                    tgt = Vector(a[2]).lerp(Vector(b[2]), t)
                    lens = a[3] + (b[3] - a[3]) * t
                    break
        if f < 766:
            amp = 0.012
        else:
            amp = 0.07 * math.exp(-(f - 766) / 10.0) + 0.014
        loc = loc + Vector((sn(f, 3.1), sn(f, 5.7), sn(f, 8.3))) * amp
        tgt = tgt + Vector((sn(f, 1.4), sn(f, 4.8), sn(f, 7.2))) * amp * 0.5
        roll = sn(f, 6.2) * amp * 70.0
        return loc, tgt, lens, roll, 4.0

    # ---------- 镜 08：红龙飞跑（大远景） ----------
    def cam08(f):
        t = smooth((f - 829) / 131.0)
        loc = Vector((-0.80, -2.50, 1.45)).lerp(Vector((-1.40, -3.40, 1.70)), t)
        tgt = Vector((11.0, 3.0, 3.20)).lerp(Vector((16.0, 5.5, 6.00)), t)
        lens = 22.0 + 4.0 * t
        amp = 0.008
        loc = loc + Vector((sn(f, 1.9), sn(f, 4.3), sn(f, 7.1))) * amp
        roll = sn(f, 2.7) * 0.3
        return loc, tgt, lens, roll, 5.6

    funcs = {"01": cam01, "02": cam02, "03": cam03, "04": cam04,
             "05": cam05, "06": cam06, "07": cam07, "08": cam08}
    for f in range(1, FRAME_END + 1):
        for tag, (a, b) in SHOT_RANGES.items():
            if a <= f <= b:
                loc, tgt, lens, roll, fstop = funcs[tag](f)
                cam_key(f, loc, tgt, lens, roll, fstop)
                break


# ----------------------------------------------------------------------------
# 动画：红龙
# ----------------------------------------------------------------------------
def anim_dragon(D, M, L):
    neck, head, jaw, tail, root = D["neck"], D["head"], D["jaw"], D["tail"], D["root"]
    wl, wr = D["wingL"], D["wingR"]

    # ---------- 根节点：地面站立 -> 起飞 -> 悬停 -> 落地受击 -> 飞跑 ----------
    pref("BEZIER")
    kloc(root, 1, (DX, 0, 0))
    kloc(root, 456, (DX, 0, 0))
    kloc(root, 480, (3.0, 0, 1.2))
    kloc(root, 510, (3.6, 0, 4.2))
    kloc(root, 552, (4.5, 0, 6.8))
    kloc(root, 553, (4.5, 0, 6.8))
    kloc(root, 600, (4.9, 0, 7.15))
    kloc(root, 650, (4.8, 0, 7.25))
    kloc(root, 696, (4.9, 0, 7.1))
    kloc(root, 697, (DX, 0, 0))
    kloc(root, 764, (DX, 0, 0))
    kloc(root, 770, (DX - 0.55, 0, 0.05))
    kloc(root, 790, (DX - 0.75, 0, 0.0))
    kloc(root, 828, (DX - 0.90, 0, 0))
    kloc(root, 829, (4.2, 0, 1.8))
    kloc(root, 870, (8.5, 1.5, 7.0))
    kloc(root, 915, (15.5, 4.0, 11.5))
    kloc(root, 960, (25.0, 7.5, 15.5))

    krot(root, 1, (0, 0, 0))
    krot(root, 456, (0, 0, 0))
    krot(root, 480, (0, 0.30, 0.04))
    krot(root, 552, (0, 0.18, 0.0))
    krot(root, 553, (0, 0.18, 0.0))
    krot(root, 600, (0, 0.05, 0.03))
    krot(root, 696, (0, 0.02, -0.02))
    krot(root, 697, (0, 0, 0))
    krot(root, 764, (0, 0, 0))
    krot(root, 772, (0, 0.12, 0.08))
    krot(root, 800, (0, 0.10, 0.05))
    krot(root, 828, (0, 0.08, 0.03))
    krot(root, 829, (0, 0.15, 0))
    krot(root, 870, (0, 0.32, 0.10))
    krot(root, 960, (0, 0.34, 0.18))

    # ---------- 颈部 ----------
    krot(neck, 1, (0, 0.03, 0))
    krot(neck, 96, (0, 0.02, 0))
    krot(neck, 97, (0, 0.0, 0))
    krot(neck, 168, (0, 0.0, 0))
    krot(neck, 169, (0, 0.0, 0))
    krot(neck, 230, (0, 0.04, 0))
    krot(neck, 288, (0, 0.02, 0))
    krot(neck, 289, (0, -0.02, 0))
    krot(neck, 300, (0, -0.22, 0))
    krot(neck, 440, (0, -0.21, 0))
    krot(neck, 456, (0, -0.20, 0))
    krot(neck, 457, (0, -0.05, 0))
    krot(neck, 500, (0, 0.02, 0))
    krot(neck, 552, (0, 0.05, 0))
    krot(neck, 553, (0, 0.05, 0))
    krot(neck, 570, (0, -0.05, 0))
    krot(neck, 590, (0, -0.20, 0))
    krot(neck, 680, (0, -0.20, 0))
    krot(neck, 696, (0, -0.18, 0))
    krot(neck, 697, (0, 0.0, 0))
    krot(neck, 740, (0, -0.10, 0))
    krot(neck, 760, (0, -0.16, 0))
    krot(neck, 771, (0, 0.14, 0))
    krot(neck, 800, (0, 0.18, 0))
    krot(neck, 828, (0, 0.15, 0))
    krot(neck, 829, (0, 0.05, 0))
    krot(neck, 870, (0, 0.10, 0))
    krot(neck, 960, (0, 0.12, 0))

    # ---------- 头部 ----------
    krot(head, 1, (0, 0.02, 0))
    krot(head, 168, (0, 0.0, 0))
    krot(head, 230, (0, 0.05, 0))
    krot(head, 288, (0, 0.02, 0))
    krot(head, 289, (0, 0.0, 0))
    krot(head, 300, (0, -0.12, 0))
    krot(head, 456, (0, -0.10, 0))
    krot(head, 457, (0, 0.0, 0))
    krot(head, 552, (0, 0.04, 0))
    krot(head, 553, (0, 0.04, 0))
    krot(head, 590, (0, -0.10, 0))
    krot(head, 696, (0, -0.10, 0))
    krot(head, 697, (0, 0.0, 0))
    krot(head, 760, (0, -0.15, 0))
    krot(head, 776, (0, 0.28, 0))
    krot(head, 810, (0, 0.34, 0))
    krot(head, 828, (0, 0.28, 0))
    krot(head, 829, (0, 0.08, 0))
    krot(head, 900, (0, 0.15, 0))
    krot(head, 960, (0, 0.18, 0))

    # ---------- 下颌 ----------
    krot(jaw, 1, (0, 0.04, 0))
    krot(jaw, 168, (0, 0.06, 0))
    krot(jaw, 225, (0, 0.12, 0))
    krot(jaw, 288, (0, 0.10, 0))
    krot(jaw, 289, (0, 0.30, 0))
    krot(jaw, 296, (0, 0.72, 0))
    krot(jaw, 456, (0, 0.68, 0))
    krot(jaw, 457, (0, 0.15, 0))
    krot(jaw, 552, (0, 0.10, 0))
    krot(jaw, 553, (0, 0.10, 0))
    krot(jaw, 575, (0, 0.45, 0))
    krot(jaw, 590, (0, 0.72, 0))
    krot(jaw, 690, (0, 0.68, 0))
    krot(jaw, 696, (0, 0.50, 0))
    krot(jaw, 697, (0, 0.20, 0))
    krot(jaw, 760, (0, 0.25, 0))
    krot(jaw, 771, (0, 0.66, 0))
    krot(jaw, 810, (0, 0.72, 0))
    krot(jaw, 828, (0, 0.55, 0))
    krot(jaw, 829, (0, 0.35, 0))
    krot(jaw, 900, (0, 0.30, 0))
    krot(jaw, 960, (0, 0.25, 0))

    # ---------- 双翼扇动 ----------
    def flap_range(f0, f1, period, base, amp, phase=0.0, step=2):
        for f in range(f0, f1 + 1, step):
            w = 2.0 * math.pi * (f - f0) / period + phase
            a = base + amp * math.sin(w)
            krot(wl, f, (a, 0, 0))
            krot(wr, f, (-a, 0, 0))

    # 地面呼吸（1–456, 697–828）
    for f in range(1, 457, 24):
        a = 0.10 + 0.05 * math.sin(f * 0.05)
        krot(wl, f, (a, 0, 0))
        krot(wr, f, (-a, 0, 0))
    krot(wl, 456, (0.14, 0, 0))
    krot(wr, 456, (-0.14, 0, 0))
    flap_range(457, 552, 16.0, 0.10, 0.55)
    flap_range(553, 696, 20.0, 0.15, 0.35)
    for f in range(697, 829, 24):
        a = 0.10 + 0.05 * math.sin(f * 0.05 + 1.0)
        krot(wl, f, (a, 0, 0))
        krot(wr, f, (-a, 0, 0))
    krot(wl, 764, (0.12, 0, 0))
    krot(wr, 764, (-0.12, 0, 0))
    krot(wl, 774, (0.46, 0, 0))     # 受击展翼
    krot(wr, 774, (-0.46, 0, 0))
    krot(wl, 828, (0.25, 0, 0))
    krot(wr, 828, (-0.25, 0, 0))
    flap_range(829, 960, 14.0, 0.12, 0.50)

    # ---------- 尾巴 ----------
    pref("BEZIER")
    krot(tail, 1, (0, 0, 0))
    krot(tail, 168, (0, 0, 0))
    krot(tail, 169, (0, -0.03, math.radians(110)))
    krot(tail, 225, (0, -0.09, math.radians(176)))
    krot(tail, 288, (0, -0.10, math.radians(196)))
    krot(tail, 460, (0, -0.10, math.radians(196)))
    krot(tail, 530, (0, 0, math.radians(0)))
    krot(tail, 960, (0, 0, math.radians(0)))

    # ---------- 左前爪（镜 01 抬起 -> 砸地） ----------
    claw = D["legs"]["FL"]
    krot(claw, 1, (0, math.radians(34), 0))
    kloc(claw, 1, (4.95, 1.15, 3.25))
    krot(claw, 12, (0, math.radians(40), 0))
    kloc(claw, 12, (4.95, 1.15, 3.40))
    krot(claw, 14, (0, math.radians(-2), 0))
    kloc(claw, 14, (4.95, 1.15, 2.83))
    krot(claw, 17, (0, math.radians(2), 0))
    kloc(claw, 17, (4.95, 1.15, 2.88))
    krot(claw, 22, (0, 0, 0))
    kloc(claw, 22, (4.95, 1.15, 2.85))
    krot(claw, 96, (0, 0, 0))
    kloc(claw, 96, (4.95, 1.15, 2.85))

    # ---------- 发光与灯光 ----------
    anim_emission(M["_em_throat"], [
        (1, 0.0), (292, 0.0), (302, 32.0), (440, 26.0), (456, 10.0),
        (553, 10.0), (580, 12.0), (592, 34.0), (680, 30.0), (692, 12.0),
        (697, 4.0), (760, 4.0), (772, 16.0), (828, 14.0),
        (829, 6.0), (900, 4.0), (960, 2.0),
    ])
    anim_emission(M["_em_eye"], [
        (1, 6.0), (169, 6.0), (225, 12.0), (289, 10.0), (302, 20.0), (456, 16.0),
        (553, 10.0), (590, 22.0), (696, 16.0), (697, 8.0), (760, 10.0),
        (776, 30.0), (828, 24.0), (829, 14.0), (960, 8.0),
    ])
    anim_emission(M["_em_fire_core"], [(1, 0.0), (293, 0.0), (299, 6.0), (446, 5.6), (453, 0.0),
                                       (584, 0.0), (590, 6.0), (688, 5.6), (694, 0.0), (960, 0.0)])
    anim_emission(M["_em_fire_mid"], [(1, 0.0), (293, 0.0), (299, 4.0), (446, 3.7), (453, 0.0),
                                      (584, 0.0), (590, 4.0), (688, 3.7), (694, 0.0), (960, 0.0)])
    anim_emission(M["_em_fire_outer"], [(1, 0.0), (293, 0.0), (299, 2.0), (446, 1.8), (453, 0.0),
                                        (584, 0.0), (590, 2.0), (688, 1.8), (694, 0.0), (960, 0.0)])

    anim_light_energy(L["throat"], [
        (1, 0.0), (292, 0.0), (302, 500.0), (440, 400.0), (456, 120.0),
        (553, 0.0), (588, 0.0), (592, 550.0), (692, 450.0), (696, 0.0),
        (760, 0.0), (772, 350.0), (828, 280.0), (829, 0.0), (960, 0.0),
    ])
    anim_light_energy(L["mouth"], [
        (1, 0.0), (294, 0.0), (302, 800.0), (446, 700.0), (453, 0.0),
        (584, 0.0), (592, 1000.0), (688, 850.0), (694, 0.0),
        (760, 0.0), (772, 500.0), (828, 380.0), (829, 0.0), (960, 0.0),
    ])
    anim_light_energy(L["fire1"], [
        (1, 0.0), (294, 0.0), (300, 600.0), (320, 1400.0), (380, 1100.0), (440, 1300.0),
        (448, 600.0), (454, 0.0), (960, 0.0),
    ])
    anim_light_energy(L["fire2"], [
        (1, 0.0), (296, 0.0), (304, 400.0), (330, 800.0), (400, 650.0),
        (448, 320.0), (454, 0.0), (960, 0.0),
    ])
    anim_light_energy(L["fire3"], [
        (1, 0.0), (584, 0.0), (592, 1600.0), (630, 2400.0), (680, 2000.0), (692, 700.0), (696, 0.0),
        (960, 0.0),
    ])
    anim_light_energy(L["flight"], [
        (1, 0.0), (455, 0.0), (470, 4000.0), (552, 4000.0), (553, 4600.0), (696, 4600.0),
        (697, 0.0), (828, 0.0), (840, 5200.0), (960, 2600.0),
    ])
    # 镜02 脸部补光（仅特写镜头开启）
    anim_light_energy(L["face"], [
        (1, 0.0), (96, 0.0), (97, 220.0), (168, 220.0), (169, 0.0), (960, 0.0),
    ])


# ----------------------------------------------------------------------------
# 动画：骑士
# ----------------------------------------------------------------------------
def anim_knight(K, M):
    root, armL, armR, sword, head = K["root"], K["armL"], K["armR"], K["sword"], K["head"]
    legL, legR = K["legL"], K["legR"]

    # 盾牌受热发光：镜04 逐渐烧红 -> 镜06 举盾挡空中火焰 峰值 -> 镜07/08 冷却
    anim_mat_emission_strength(M["shield"], [
        (1, 0.0), (300, 0.0), (340, 6.0), (440, 14.0), (456, 17.0),
        (553, 17.0), (600, 20.0), (660, 24.0), (696, 16.0),
        (697, 16.0), (800, 5.0), (960, 3.0),
    ])

    # ---------- 镜 01：回合1 龙爪，举盾被震 ----------
    pref("BEZIER")
    kloc(root, 1, (5.0, 0.45, -0.03))
    krot(root, 1, (0.0, 0.06, math.radians(-12)))
    krot(armL, 1, (-0.15, -1.15, 0.10))
    krot(armR, 1, (-0.10, 0.30, 0.0))
    krot(sword, 1, (0.15, 0.0, 0.0))
    krot(head, 1, (0.0, -0.24, 0.0))
    krot(legL, 1, (0, 0, 0))
    krot(legR, 1, (0, 0, 0))
    kloc(root, 13, (5.0, 0.45, -0.03))
    kloc(root, 16, (4.86, 0.45, -0.11))
    kloc(root, 23, (4.90, 0.45, -0.04))
    kloc(root, 96, (4.90, 0.45, -0.04))
    krot(armL, 13, (-0.15, -1.15, 0.10))
    krot(armL, 17, (-0.20, -1.28, 0.12))
    krot(armL, 30, (-0.15, -1.16, 0.10))
    krot(armL, 96, (-0.15, -1.16, 0.10))
    krot(armR, 96, (-0.10, 0.30, 0.0))
    krot(sword, 96, (0.15, 0.0, 0.0))
    krot(head, 96, (0.0, -0.24, 0.0))
    krot(legL, 96, (0, 0, 0))
    krot(legR, 96, (0, 0, 0))

    # ---------- 镜 02：骑士脸部写实特写（站定，呼吸，微微转头） ----------
    kloc(root, 97, (0.0, 0.0, 0.0))
    krot(root, 97, (0.0, 0.02, 0.0))
    krot(legL, 97, (0, 0, 0))
    krot(legR, 97, (0, 0, 0))
    krot(armL, 97, (-0.12, 0.15, 0.25))
    krot(armR, 97, (-0.05, -0.15, 0.0))
    krot(sword, 97, (0.05, 0.0, 0.05))
    krot(head, 97, (0.0, -0.06, 0.03))
    krot(head, 115, (0.01, -0.04, 0.0))
    krot(head, 135, (0.0, -0.08, -0.035))
    krot(head, 150, (0.0, -0.05, 0.01))
    krot(head, 168, (0.0, -0.11, 0.0))
    for i, f in enumerate(range(97, 169, 12)):
        kloc(root, f, (0.0, 0.0, 0.006 if i % 2 else 0.0))
    krot(armL, 168, (-0.12, 0.15, 0.25))
    krot(armR, 168, (-0.05, -0.15, 0.0))
    krot(sword, 168, (0.05, 0.0, 0.05))

    # ---------- 镜 03：回合2 龙尾，硬挡被震退 ----------
    kloc(root, 169, (5.45, 0.15, -0.10))
    krot(root, 169, (0.0, 0.22, 0.0))
    krot(legL, 169, (0.0, -0.30, 0.0))
    krot(legR, 169, (0.0, 0.50, 0.0))
    krot(armL, 169, (-0.35, -1.38, 0.16))
    krot(armR, 169, (0.22, 0.62, 0.0))
    krot(sword, 169, (0.15, 0.35, 0.0))
    krot(head, 169, (0.0, -0.10, 0.0))
    kloc(root, 224, (5.45, 0.15, -0.10))
    krot(root, 224, (0.0, 0.22, 0.0))
    krot(armL, 224, (-0.35, -1.38, 0.16))
    # 撞击瞬间
    kloc(root, 228, (5.18, 0.15, -0.08))
    krot(root, 228, (0.0, 0.05, 0.0))
    krot(armL, 228, (-0.38, -1.52, 0.18))
    krot(head, 228, (0.0, 0.06, 0.0))
    kloc(root, 240, (4.86, 0.15, -0.13))
    krot(root, 240, (0.0, 0.26, 0.0))
    krot(armL, 240, (-0.34, -1.36, 0.15))
    krot(head, 240, (0.0, -0.12, 0.0))
    kloc(root, 258, (4.90, 0.15, -0.10))
    kloc(root, 288, (4.92, 0.15, -0.11))
    krot(root, 288, (0.0, 0.20, 0.0))
    krot(armL, 288, (-0.35, -1.38, 0.16))
    krot(armR, 288, (0.22, 0.62, 0.0))
    krot(sword, 288, (0.15, 0.35, 0.0))
    krot(head, 288, (0.0, -0.10, 0.0))
    krot(legL, 288, (0.0, -0.30, 0.0))
    krot(legR, 288, (0.0, 0.50, 0.0))

    # ---------- 镜 04：回合3 地面火焰，在龙的对面顶盾（被火焰推得后滑 + 抖动） ----------
    krot(root, 289, (0.0, 0.20, 0.0))
    kloc(root, 289, (1.62, 0.0, -0.12))
    krot(legL, 289, (0.0, -0.30, 0.0))
    krot(legR, 289, (0.0, 0.50, 0.0))
    krot(armL, 289, (-0.35, -1.38, 0.16))
    krot(armR, 289, (0.22, 0.62, 0.0))
    krot(sword, 289, (0.15, 0.35, 0.0))
    krot(head, 289, (0.0, -0.10, 0.0))
    for f in range(300, 457, 5):
        u = (f - 300) / 156.0
        push = -0.22 * smooth(u)
        kloc(root, f, (1.62 + push + 0.018 * math.sin(f * 2.3), 0.0,
                       -0.12 - 0.03 * smooth(u) + 0.012 * math.sin(f * 1.7)))
        krot(armL, f, (-0.35, -1.38 + 0.03 * math.sin(f * 1.9), 0.16))
    kloc(root, 456, (1.40, 0.0, -0.15))
    krot(root, 456, (0.0, 0.17, 0.0))
    krot(legL, 456, (0.0, -0.30, 0.0))
    krot(legR, 456, (0.0, 0.50, 0.0))
    krot(armL, 456, (-0.35, -1.36, 0.16))
    krot(armR, 456, (0.22, 0.62, 0.0))
    krot(sword, 456, (0.15, 0.35, 0.0))
    krot(head, 456, (0.0, -0.10, 0.0))

    # ---------- 镜 05：回合4 起飞，骑士仰望、盾牌半举 ----------
    kloc(root, 457, (1.55, 0.0, -0.03))
    krot(root, 457, (0.0, -0.10, 0.0))
    krot(legL, 457, (0.0, -0.15, 0.0))
    krot(legR, 457, (0.0, 0.25, 0.0))
    krot(armL, 457, (-0.15, -0.65, 0.20))
    krot(armR, 457, (0.05, 0.25, 0.0))
    krot(sword, 457, (0.15, 0.20, 0.0))
    krot(head, 457, (0.0, -0.50, 0.0))
    kloc(root, 480, (1.35, 0.0, -0.06))
    kloc(root, 510, (1.45, 0.0, -0.03))
    kloc(root, 552, (1.45, 0.0, -0.03))
    krot(head, 552, (0.0, -0.60, 0.0))
    krot(armL, 474, (-0.12, -0.95, 0.22))
    krot(armL, 552, (-0.12, -0.85, 0.22))
    krot(root, 552, (0.0, -0.14, 0.0))
    krot(legL, 552, (0.0, -0.15, 0.0))
    krot(legR, 552, (0.0, 0.25, 0.0))
    krot(armR, 552, (0.05, 0.25, 0.0))
    krot(sword, 552, (0.15, 0.20, 0.0))

    # ---------- 镜 06：回合4 空中火焰，将烧红的塔盾举过头顶奋力挡住 ----------
    kloc(root, 553, (1.50, 0.0, -0.16))
    krot(root, 553, (0.0, -0.08, 0.0))
    krot(legL, 553, (0.0, -0.35, 0.0))
    krot(legR, 553, (0.0, 0.55, 0.0))
    krot(armL, 553, (-0.10, -2.45, 0.15))
    krot(armR, 553, (0.20, 0.50, 0.0))
    krot(sword, 553, (0.15, 0.30, 0.0))
    krot(head, 553, (0.0, 0.10, 0.0))
    for f in range(586, 697, 4):
        kloc(root, f, (1.50 + 0.015 * math.sin(f * 2.1), 0.0,
                       -0.16 - 0.03 * smooth((f - 586) / 100.0) + 0.012 * math.sin(f * 1.6)))
        krot(armL, f, (-0.10 + 0.02 * math.sin(f * 1.7), -2.45 + 0.03 * math.sin(f * 1.3), 0.15))
    kloc(root, 696, (1.46, 0.0, -0.19))
    krot(root, 696, (0.0, -0.06, 0.0))
    krot(legL, 696, (0.0, -0.35, 0.0))
    krot(legR, 696, (0.0, 0.55, 0.0))
    krot(armL, 696, (-0.10, -2.43, 0.15))
    krot(armR, 696, (0.20, 0.50, 0.0))
    krot(sword, 696, (0.15, 0.30, 0.0))
    krot(head, 696, (0.0, 0.10, 0.0))

    # ---------- 镜 07：冲刺 -> 跃起 -> 挥剑重创红龙 -> 落地 ----------
    pref("BEZIER")
    # 冲刺 f697-735
    for f in range(697, 736, 2):
        u = (f - 697) / 38.0
        kx = 2.00 + 1.30 * (u ** 1.3)
        cyc = 2.0 * math.pi * (f - 697) / 10.0
        bob = 0.05 * abs(math.sin(cyc))
        kloc(root, f, (kx, 0.0, bob))
        krot(root, f, (0.0, 0.28, 0.0))
        sw = 0.7 * math.sin(cyc)
        krot(legL, f, (0.0, -sw - 0.1, 0.0))
        krot(legR, f, (0.0, sw - 0.1, 0.0))
        krot(armR, f, (0.0, 0.3 + sw * 0.4 - 0.5 * u, 0.0))
        krot(sword, f, (0.1, 0.25, 0.0))
        krot(armL, f, (0.1 + 0.2 * u, -0.9 + 0.3 * u, 0.35))
        krot(head, f, (0.0, -0.10, 0.0))
    # 跃起举剑 f735-752
    krot(armR, 735, (0.0, -0.2, 0.0))
    kloc(root, 735, (3.30, 0.0, 0.03))
    krot(root, 735, (0.0, 0.25, 0.0))
    kloc(root, 744, (3.90, -0.10, 1.15))
    krot(root, 744, (0.0, 0.10, math.radians(-6)))
    krot(armR, 744, (0.05, -1.5, 0.0))
    krot(sword, 744, (-0.1, -0.15, 0.0))
    krot(legL, 744, (0.0, -0.6, 0.0))
    krot(legR, 744, (0.0, 0.5, 0.0))
    kloc(root, 752, (4.55, -0.20, 2.45))
    krot(root, 752, (0.0, -0.05, math.radians(-14)))
    krot(armR, 752, (0.05, -2.65, 0.0))
    krot(sword, 752, (-0.15, -0.22, 0.0))
    krot(armL, 752, (0.35, 0.15, 0.85))
    krot(legL, 752, (0.0, -0.85, 0.0))
    krot(legR, 752, (0.0, 0.75, 0.0))
    krot(head, 752, (0.0, 0.05, 0.0))
    # 劈砍 arc f758-766
    for f, ar, swr, rz in [(758, -2.1, -0.05, -17), (762, -1.4, 0.35, -19), (765, -0.75, 0.95, -21)]:
        t = (f - 752) / 14.0
        kloc(root, f, (4.55 + 0.60 * t, -0.20 - 0.15 * t, 2.45 + 0.60 * ease_out(t, 1.3)))
        krot(root, f, (0.0, -0.05 - 0.10 * t, math.radians(rz)))
        krot(armR, f, (0.05, ar, 0.0))
        krot(sword, f, (-0.15, swr, 0.0))
        krot(head, f, (0.0, 0.10, 0.0))
        krot(armL, f, (0.35, 0.25, 0.85))
    # 命中定格 f766
    kloc(root, 766, (5.15, -0.35, 3.05))
    krot(root, 766, (0.0, -0.16, math.radians(-22)))
    krot(armR, 766, (0.05, -0.55, 0.0))
    krot(sword, 766, (0.18, 1.15, 0.0))
    krot(armL, 766, (0.38, 0.30, 0.85))
    krot(legL, 766, (0.0, -0.7, 0.0))
    krot(legR, 766, (0.0, 0.6, 0.0))
    krot(head, 766, (0.0, 0.10, 0.0))
    # 落地 f766-800
    kloc(root, 774, (4.90, -0.40, 2.20))
    krot(root, 774, (0.0, 0.05, math.radians(-12)))
    krot(armR, 774, (0.05, -0.35, 0.0))
    krot(sword, 774, (0.15, 0.55, 0.0))
    kloc(root, 786, (4.35, -0.42, 0.70))
    krot(root, 786, (0.0, 0.18, math.radians(-4)))
    krot(legL, 786, (0.0, -0.45, 0.0))
    krot(legR, 786, (0.0, 0.40, 0.0))
    kloc(root, 796, (4.22, -0.42, -0.16))
    krot(root, 796, (0.0, 0.24, 0.0))
    krot(armR, 796, (0.10, 0.10, 0.0))
    krot(sword, 796, (0.15, 0.35, 0.0))
    krot(armL, 796, (-0.15, -0.55, 0.28))
    krot(head, 796, (0.0, -0.20, 0.0))
    kloc(root, 808, (4.25, -0.42, -0.10))
    kloc(root, 828, (4.28, -0.42, -0.06))
    krot(root, 828, (0.0, 0.10, 0.0))
    krot(legL, 828, (0.0, -0.25, 0.0))
    krot(legR, 828, (0.0, 0.30, 0.0))
    krot(armR, 828, (0.10, 0.15, 0.0))
    krot(sword, 828, (0.15, 0.30, 0.0))
    krot(armL, 828, (-0.15, -0.35, 0.28))
    krot(head, 828, (0.0, -0.30, 0.0))

    # ---------- 镜 08：红龙飞跑，骑士立剑仰望，渐暗 ----------
    kloc(root, 829, (4.28, -0.42, -0.05))
    krot(root, 829, (0.0, 0.04, 0.0))
    krot(legL, 829, (0.0, -0.10, 0.0))
    krot(legR, 829, (0.0, 0.15, 0.0))
    krot(armR, 829, (0.10, 0.15, 0.0))
    krot(sword, 829, (0.20, 0.15, 0.0))
    krot(armL, 829, (-0.12, 0.20, 0.25))
    krot(head, 829, (0.0, -0.42, 0.0))
    for i, f in enumerate(range(840, 961, 20)):
        kloc(root, f, (4.28, -0.42, -0.05 + (0.012 if i % 2 else 0.0)))
        krot(head, f, (0.0, -0.42 - 0.03 * math.sin(f * 0.05), 0.0))
    kloc(root, 960, (4.28, -0.42, -0.04))
    krot(root, 960, (0.0, 0.04, 0.0))


# ----------------------------------------------------------------------------
# 动画：特效
# ----------------------------------------------------------------------------
def anim_fx(M, env, L, fire_ground, fire_air, rocks, puffs, bursts):
    # ---------- 镜 01：落石跳起 ----------
    pref("BEZIER")
    for r in rocks:
        ob = r["ob"]
        f0 = r["f"]
        x, y, s = r["x"], r["y"], r["s"]
        z0 = s * 0.55
        kloc(ob, 1, (x, y, z0))
        krot(ob, 1, (0, 0, 0))
        kloc(ob, f0, (x, y, z0))
        t_up = random.uniform(5, 9)
        t_land = t_up + random.uniform(8, 13)
        kloc(ob, f0 + t_up, (x + r["dirx"] * 0.6, y + r["diry"] * 0.6, z0 + r["jump"]))
        krot(ob, f0 + t_up, (r["spin"][0] * 0.35, r["spin"][1] * 0.35, r["spin"][2] * 0.35))
        kloc(ob, f0 + t_land, (x + r["dirx"], y + r["diry"], z0 + 0.02))
        krot(ob, f0 + t_land, (r["spin"][0] * 0.7, r["spin"][1] * 0.7, r["spin"][2] * 0.7))
        kloc(ob, f0 + t_land + 4, (x + r["dirx"] * 1.12, y + r["diry"] * 1.12, z0 + r["jump"] * 0.18))
        kloc(ob, f0 + t_land + 8, (x + r["dirx"] * 1.2, y + r["diry"] * 1.2, z0 + 0.02))
        krot(ob, f0 + t_land + 8, (r["spin"][0], r["spin"][1], r["spin"][2]))
        kloc(ob, 96, (x + r["dirx"] * 1.2, y + r["diry"] * 1.2, z0 + 0.02))

    # ---------- 烟尘团 ----------
    for p in puffs:
        ob = p["ob"]
        if True:
            # v2.1：EEVEE 5.3 下尘雾球呈不透明低模团块，直接隐藏保持画面干净
            kscale(ob, 1, HIDE)
            kscale(ob, 960, HIDE)
            continue
        g = p["group"]
        if g == "claw":
            kscale(ob, 1, HIDE)
            kscale(ob, 13, HIDE)
            kloc(ob, 13, (p["x"], p["y"], 0.15))
            kscale(ob, 30, p["r"] * 1.25)
            kloc(ob, 30, (p["x"], p["y"], 0.45))
            kscale(ob, 60, p["r"] * 1.9)
            kloc(ob, 60, (p["x"], p["y"], 0.95))
            kscale(ob, 96, HIDE)
        elif g == "takeoff":
            kscale(ob, 1, HIDE)
            kscale(ob, 466, HIDE)
            kloc(ob, 466, (p["x"], p["y"], 0.2))
            kscale(ob, 490, p["r"])
            kloc(ob, 490, (p["x"] - 0.4, p["y"], 0.45))
            kscale(ob, 530, p["r"] * 1.8)
            kloc(ob, 530, (p["x"] - 1.4, p["y"], 1.2))
            kscale(ob, 552, p["r"] * 2.0)
            kscale(ob, 553, HIDE)
            kscale(ob, 960, HIDE)
        elif g == "aerial":
            kscale(ob, 1, HIDE)
            kscale(ob, 590, HIDE)
            kloc(ob, 590, (p["x"], p["y"], 0.3))
            kscale(ob, 606, p["r"])
            kloc(ob, 606, (p["x"], p["y"], 0.6))
            kscale(ob, 670, p["r"] * 1.7)
            kloc(ob, 670, (p["x"], p["y"], 1.4))
            kscale(ob, 696, p["r"] * 1.9)
            kscale(ob, 697, HIDE)
            kscale(ob, 960, HIDE)
        elif g == "land":
            kscale(ob, 1, HIDE)
            kscale(ob, 793, HIDE)
            kloc(ob, 793, (p["x"], p["y"], 0.2))
            kscale(ob, 802, p["r"])
            kloc(ob, 802, (p["x"], p["y"], 0.35))
            kscale(ob, 828, p["r"] * 1.4)
            kloc(ob, 828, (p["x"], p["y"], 0.7))
            kscale(ob, 829, HIDE)
            kscale(ob, 960, HIDE)

    # ---------- 火焰（镜04 地面龙息 / 镜06 空中龙息） ----------
    def anim_fire_set(fx, f_ign0, rate, f_burn_end, f_collapse):
        for i, b in enumerate(fx):
            ob = b["ob"]
            sc = b["scale"]
            pos = b["pos"]
            kscale(ob, 1, HIDE)
            kscale(ob, f_ign0 - 2, HIDE)
            kloc(ob, f_ign0 - 2, pos)
            nm = b["name"]
            idx = int(nm.split("_")[-1])
            if "Splash" in nm or "Ground" in nm:
                f_ign = f_ign0 + 3 + int(idx * rate * 0.6)
            else:
                f_ign = f_ign0 + int(idx * rate * 0.5)
            f_ign = min(f_ign, f_ign0 + 14)
            kscale(ob, f_ign, HIDE)
            kscale(ob, f_ign + 4, sc)
            f = f_ign + 12
            seed = i * 1.7
            while f < f_burn_end:
                k = 1.0 + 0.16 * math.sin(f * 1.3 + seed) + 0.08 * math.sin(f * 2.7 + seed * 2.0)
                kscale(ob, f, (sc[0] * k, sc[1] * k, sc[2] * (1.0 + 0.2 * math.sin(f * 1.9 + seed))))
                f += 6
            kscale(ob, f_burn_end, sc)
            kscale(ob, f_collapse - 1, (sc[0] * 0.6, sc[1] * 0.6, sc[2] * 0.6))
            kscale(ob, f_collapse, HIDE)
            kscale(ob, 960, HIDE)

    anim_fire_set(fire_ground, 296, 0.8, 446, 453)
    anim_fire_set(fire_air, 586, 0.7, 688, 694)

    # ---------- 火花 / 血滴 ----------
    def anim_burst(objs, f0, gravity=3.2, time_scale=2.2):
        pref("BEZIER")
        for s in objs:
            ob = s["ob"]
            d, speed, size, life, P = s["dir"], s["speed"], s["size"], s["life"], s["P"]
            kscale(ob, 1, HIDE)
            kscale(ob, f0 - 1, HIDE)
            kloc(ob, f0 - 1, P)
            kscale(ob, f0, size)
            kloc(ob, f0, P)
            for k_t in (0.25, 0.5, 0.75, 1.0):
                dt = k_t * (life / 24.0) * time_scale
                pos = P + d * speed * dt + Vector((0, 0, -0.5 * gravity * dt * dt))
                kloc(ob, f0 + life * k_t, pos)
                kscale(ob, f0 + life * k_t, size * (1.0 - 0.75 * k_t))
            kscale(ob, f0 + life + 1, HIDE)
            kscale(ob, 960, HIDE)

    anim_burst(bursts["sword"], 766, gravity=3.2)
    anim_burst(bursts["blood"], 766, gravity=5.5, time_scale=2.4)
    anim_burst(bursts["tail"], 224, gravity=3.5, time_scale=1.8)

    # ---------- 灯光 ----------
    anim_light_energy(L["strike"], [
        (1, 0.0), (765, 0.0), (767, 8000.0), (770, 4200.0), (775, 1600.0),
        (784, 350.0), (800, 100.0), (828, 60.0), (829, 0.0), (960, 0.0),
    ])
    anim_light_energy(L["tail"], [
        (1, 0.0), (223, 0.0), (225, 1800.0), (228, 900.0), (234, 200.0), (242, 0.0), (960, 0.0),
    ])
    anim_light_energy(L["run"], [
        (1, 0.0), (696, 0.0), (700, 450.0), (752, 500.0), (766, 300.0), (796, 0.0), (960, 0.0),
    ])
    anim_light_energy(L["rim"], [
        (1, 1800.0), (456, 1800.0), (457, 1400.0), (696, 1400.0), (697, 1800.0),
        (828, 1800.0), (829, 250.0), (845, 0.0), (960, 0.0),
    ])

    # ---------- 环境火星：缓慢上升 + 闪烁 ----------
    pref("BEZIER")
    for i, (ob, x, y, z, r) in enumerate(env["sparks"]):
        dx, dy = random.uniform(-0.4, 0.4), random.uniform(-0.4, 0.4)
        dz = random.uniform(0.8, 2.0)
        kloc(ob, 1, (x, y, z))
        kloc(ob, 960, (x + dx, y + dy, z + dz))
        f = 1
        while f < 960:
            k = random.uniform(0.55, 1.35)
            kscale(ob, f, (r * k, r * k, r * k))
            f += random.randint(30, 70)

    # ---------- 镜 08：红龙伤口拖出的余烬（跟随飞行路径） ----------
    ember_mesh = bursts["ember_mesh"]
    path = [(829, (5.0, -0.35, 2.6)), (870, (9.3, 1.2, 7.8)), (915, (16.2, 3.7, 12.2)), (960, (25.6, 7.2, 16.2))]
    for i in range(12):
        ob = bpy.data.objects.new("FleeEmber_%02d" % i, ember_mesh)
        bpy.context.scene.collection.objects.link(ob)
        off = Vector((random.uniform(-0.25, 0.25), random.uniform(-0.5, 0.3), random.uniform(-0.5, 0.2)))
        sz = random.uniform(0.03, 0.075)
        kscale(ob, 1, HIDE)
        kscale(ob, 828, HIDE)
        for f, pnt in path:
            kloc(ob, f, (pnt[0] + off.x, pnt[1] + off.y + 0.1 * math.sin(f * 0.1 + i), pnt[2] + off.z))
        kscale(ob, 832, sz)
        for f in range(850, 961, 22):
            k = random.uniform(0.5, 1.3)
            kscale(ob, f, sz * k)
        kscale(ob, 958, sz * 0.5)
        kscale(ob, 960, HIDE)


def anim_exposure():
    vs = bpy.context.scene.view_settings
    pref("BEZIER")
    try:
        vs.exposure = -9.0
        vs.keyframe_insert("exposure", frame=1)
        vs.exposure = 0.0
        vs.keyframe_insert("exposure", frame=10)
        vs.exposure = 0.0
        vs.keyframe_insert("exposure", frame=938)
        vs.exposure = -9.0
        vs.keyframe_insert("exposure", frame=956)
        vs.exposure = -9.0
        vs.keyframe_insert("exposure", frame=960)
    except Exception as exc:
        print("[WARN] exposure keyframe not supported:", exc)


# ----------------------------------------------------------------------------
# 场景初始化 / 渲染
# ----------------------------------------------------------------------------
def setup_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.render.fps_base = 1.0
    scene.frame_start = 1
    scene.frame_end = FRAME_END
    scene.frame_current = 1
    scene.render.resolution_x = RES_X
    scene.render.resolution_y = RES_Y
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.render.use_file_extension = True
    scene.render.image_settings.color_mode = "RGB"

    if USE_CYCLES:
        scene.render.engine = "CYCLES"
        try:
            scene.cycles.samples = 16 if PREVIEW else 48
            scene.cycles.use_denoising = True
            scene.cycles.device = "CPU"
        except Exception:
            pass
    else:
        ok = False
        for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
            try:
                scene.render.engine = eng
                ok = True
                break
            except Exception:
                continue
        if not ok:
            scene.render.engine = "CYCLES"
        try:
            ee = scene.eevee
            for attr, val in (("taa_render_samples", 6 if PREVIEW else 16),
                              ("use_shadows", True),
                              ("use_volumetric_shadows", True),
                              ("volumetric_samples", 16),
                              ("use_gtao", True),
                              ("use_raytracing", False),
                              ("use_soft_shadows", True)):
                if hasattr(ee, attr):
                    try:
                        setattr(ee, attr, val)
                    except Exception:
                        pass
        except Exception:
            pass

    vs = scene.view_settings
    for vt in ("AgX", "Filmic", "Standard"):
        try:
            vs.view_transform = vt
            break
        except Exception:
            continue
    for look in ("AgX - Medium High Contrast", "Medium High Contrast", "AgX - High Contrast"):
        try:
            vs.look = look
            break
        except Exception:
            continue
    try:
        vs.exposure = 0.0
        vs.gamma = 1.0
    except Exception:
        pass

    if PREVIEW:
        scene.render.resolution_percentage = 50
    return scene


def render_stills(scene):
    print("=== STILLS: 关键帧静帧 ===")
    try:
        scene.render.image_settings.media_type = "IMAGE"   # Blender 5.x
    except Exception:
        pass
    scene.render.image_settings.file_format = "PNG"
    for tag in sorted(SHOT_RANGES.keys()):
        if SHOT_FILTER and tag not in SHOT_FILTER:
            continue
        f = STILL_FRAMES[tag]
        scene.frame_set(f)
        out = os.path.join(IMG_KEY_DIR, "v2_shot%s_f%03d.png" % (tag, f))
        scene.render.filepath = out
        print("[STILL] shot%s frame %d -> %s" % (tag, f, out))
        bpy.ops.render.render(write_still=True)
    print("=== STILLS done ===")


def render_video(scene):
    print("=== VIDEO render ===")
    try:
        scene.render.image_settings.media_type = "VIDEO"   # Blender 5.x 需要先切到视频媒体类型
    except Exception:
        pass
    scene.render.image_settings.file_format = "FFMPEG"
    try:
        scene.render.ffmpeg.format = "MPEG4"
        scene.render.ffmpeg.codec = "H264"
        scene.render.ffmpeg.constant_rate_factor = "HIGH"
        scene.render.ffmpeg.ffmpeg_preset = "GOOD"
        scene.render.ffmpeg.audio_codec = "NONE"
        scene.render.ffmpeg.gopsize = 12
    except Exception as exc:
        print("[WARN] ffmpeg settings:", exc)

    if SHOT_FILTER:
        for tag in SHOT_FILTER:
            a, b = SHOT_RANGES[tag]
            scene.frame_start = a
            scene.frame_end = b
            out = OUT_PATH if (OUT_PATH and len(SHOT_FILTER) == 1) else os.path.join(
                VIDEO_DIR, "%s%s_shots%s.mp4" % ("preview_" if PREVIEW else "", "v2", tag))
            scene.render.filepath = out
            print("[SHOT %s] frames %d-%d -> %s" % (tag, a, b, out))
            bpy.ops.render.render(animation=True)
    else:
        scene.frame_start = 1
        scene.frame_end = FRAME_END
        out = OUT_PATH or os.path.join(VIDEO_DIR, "preview_knight_and_red_dragon_v2.mp4" if PREVIEW
                                       else "knight_and_red_dragon_v2.mp4")
        scene.render.filepath = out
        print("[FULL] frames 1-%d -> %s" % (FRAME_END, out))
        bpy.ops.render.render(animation=True)
    print("=== VIDEO done ===")


# ----------------------------------------------------------------------------
def main():
    scene = setup_scene()
    print("[INFO] Blender %s | engine=%s | v2 GOT-style 4-round cut" % (bpy.app.version_string, scene.render.engine))

    M = build_materials()
    env = build_environment(M)
    K = build_knight(M)
    D = build_dragon(M)
    L = build_world_and_lights()
    cam = build_camera()

    # 镜04 地面龙息：龙口 (6.05,0,5.30) -> 盾面 (2.08,0.20,0.95)
    fire_ground = build_fire_fx(
        M, "G", mouth=(6.05, 0.0, 5.30), hit=(2.08, 0.20, 0.95),
        n_main=16, main_r0=0.20, main_r1=0.62, n_splash=8, splash_scale=(1.0, 1.7, 0.75),
        ground_fires=[(2.9, 1.3, 0.7), (2.5, -1.4, 0.65), (1.9, 1.9, 0.7), (1.7, -2.0, 0.65),
                      (3.6, 0.6, 0.55), (3.7, -0.7, 0.55), (1.3, 2.4, 0.6), (1.2, -2.5, 0.6),
                      (4.6, 0.2, 0.65), (4.4, -1.2, 0.6)],
        seed=31)
    # 镜06 空中龙息：空中龙口 (8.05,0,12.1) -> 举起的盾面 (1.75,0.35,1.35)
    fire_air = build_fire_fx(
        M, "A", mouth=(8.05, 0.0, 12.10), hit=(1.75, 0.35, 1.35),
        n_main=18, main_r0=0.22, main_r1=0.78, n_splash=8, splash_scale=(1.0, 2.0, 0.8),
        ground_fires=[(2.9, 1.4, 0.7), (2.6, -1.5, 0.65), (1.8, 2.2, 0.7), (1.6, -2.2, 0.65),
                      (3.8, 0.5, 0.55), (3.6, -0.9, 0.55), (0.9, 2.8, 0.6), (0.8, -2.9, 0.6)],
        seed=47)

    rocks = build_impact_rocks(M)
    puffs = build_dust_puffs(M)
    bursts = build_sparks(env, M)

    anim_camera(cam, cam.data)
    anim_dragon(D, M, L)
    anim_knight(K, M)
    anim_fx(M, env, L, fire_ground, fire_air, rocks, puffs, bursts)
    anim_exposure()

    blend_path = os.path.join(DATA_DIR, "knight_red_dragon_v2.blend")
    try:
        scene.frame_set(1)
        bpy.ops.wm.save_as_mainfile(filepath=blend_path)
        print("[INFO] saved:", blend_path)
    except Exception as exc:
        print("[WARN] save blend failed:", exc)

    if NO_RENDER:
        print("[INFO] --no-render，跳过渲染")
        return
    if STILLS:
        render_stills(scene)
    else:
        render_video(scene)


if __name__ == "__main__":
    main()
