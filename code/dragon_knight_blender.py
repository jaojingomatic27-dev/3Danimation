# -*- coding: utf-8 -*-
"""
《骑士与西方红龙》30 秒分镜动画 —— Blender 程序化建模 + 关键帧动画 + 批量无界面渲染脚本
==============================================================================
用法（安装 Blender 后，在任意终端运行）：

  # 1) 只渲染 7 张关键帧静帧（审核用，最快）
  "C:\\Program Files\\Blender Foundation\\Blender 5.x\\blender.exe" --background ^
      --python C:\\AI\\3Danimation\\code\\dragon_knight_blender.py -- --stills

  # 2) 快速预览整片（640x360，低采样）
  blender --background --python code\\dragon_knight_blender.py -- --preview

  # 3) 正式输出整片 mp4（1280x720, 24fps, 30s, EEVEE）
  blender --background --python code\\dragon_knight_blender.py

  # 4) 只渲染某几个镜头（输出 video/shot01.mp4 ...）
  blender --background --python code\\dragon_knight_blender.py -- --shots 01,06

  # 5) 仅构建场景并保存 .blend（可在 Blender 界面里打开微调）
  blender --background --python code\\dragon_knight_blender.py -- --no-render

可选参数：
  --preview         半分辨率 + 低采样
  --stills          渲染每个镜头的代表关键帧到 image/keyframes/
  --shots 01,04     只渲染指定镜头
  --cycles          改用 Cycles CPU（低采样+降噪，兼容无 GPU 环境，较慢）
  --out <路径>      指定输出 mp4 路径
  --no-render       只保存 data/knight_red_dragon.blend

时间线（24 fps，共 720 帧 = 30.0 s）：
  01  1- 96  4.0s  特写 -> 仰拍广角   极速后拉   龙爪砸地
  02  97-192 4.0s  中景 低角度       缓慢推镜   宝宝脸小骑士单膝跪地举盾
  03 193-276 3.5s  特写             快速变焦   红龙蓄力，咽喉亮起熔岩光芒
  04 277-384 4.5s  全景 侧面        甩镜跟拍   龙息扇形烈焰，骑士顶盾
  05 385-480 4.0s  近景 主观视角    剧烈晃动   盾牌烧红，骑士掀盾狂奔
  06 481-624 6.0s  中全景 升格慢动作 环绕运镜   龙尾横扫，骑士借力跃起举剑
  07 625-720 4.0s  大特写           定格切黑   剑尖撞击逆鳞，火星爆闪，渐黑

坐标约定：地面 Z=0；骑士站在原点附近，面朝 +X；红龙位于 +X 一侧（x≈4.2~10），面朝 -X。
"""
import bpy
import bmesh
import math
import random
import sys
import os
from mathutils import Vector, Euler, Quaternion

# ----------------------------------------------------------------------------
# 全局配置
# ----------------------------------------------------------------------------
ROOT_DIR = r"C:\AI\3Danimation"
IMG_KEY_DIR = os.path.join(ROOT_DIR, "image", "keyframes")
VIDEO_DIR = os.path.join(ROOT_DIR, "video")
DATA_DIR = os.path.join(ROOT_DIR, "data")
for d in (IMG_KEY_DIR, VIDEO_DIR, DATA_DIR):
    os.makedirs(d, exist_ok=True)

FPS = 24
FRAME_END = 720
RES_X, RES_Y = 1280, 720

SHOT_RANGES = {
    "01": (1, 96),
    "02": (97, 192),
    "03": (193, 276),
    "04": (277, 384),
    "05": (385, 480),
    "06": (481, 624),
    "07": (625, 720),
}
STILL_FRAMES = {"01": 40, "02": 160, "03": 262, "04": 330, "05": 432, "06": 590, "07": 640}
HIDE = 0.0001  # 用极小缩放“隐藏”物体（可关键帧动画，跨版本稳定）

# 命令行参数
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
# 基础工具
# ----------------------------------------------------------------------------
def pref(interp="BEZIER", handle="AUTO_CLAMPED"):
    """设置之后新建关键帧的默认插值与手柄类型。"""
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


def ease_in(x, p=2.0):
    return clamp(x) ** p


def sn(f, seed):
    """平滑伪随机噪声，范围约 [-1, 1]，用于镜头晃动。"""
    return (math.sin(f * 0.83 + seed) * 0.5
            + math.sin(f * 1.91 + seed * 1.7) * 0.3
            + math.sin(f * 3.37 + seed * 2.9) * 0.2)


def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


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


# 关键帧快捷函数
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
# 材质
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
        set_socket(bsdf, ("Subsurface Radius",), (0.15, 0.07, 0.04))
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
    """纯自发光材质，返回 (mat, emission_node)，可对 node.inputs['Strength'] 做关键帧。"""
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
    # ---- 角色：Q版宝宝脸小骑士 ----
    M["armor"] = principled("K_ArmorSteel", (0.62, 0.66, 0.72), metallic=1.0, roughness=0.24)
    add_noise_bump(M["armor"], scale=35.0, strength=0.12, distance=0.01)
    M["armor_dark"] = principled("K_ArmorDark", (0.28, 0.30, 0.34), metallic=1.0, roughness=0.35)
    M["trim"] = principled("K_GoldTrim", (0.86, 0.60, 0.20), metallic=1.0, roughness=0.22)
    M["skin"] = principled("K_Skin", (0.95, 0.70, 0.54), metallic=0.0, roughness=0.46, sss=0.12)
    M["blush"] = principled("K_Blush", (0.98, 0.52, 0.46), metallic=0.0, roughness=0.55)
    M["hair"] = principled("K_Hair", (0.035, 0.028, 0.024), metallic=0.0, roughness=0.38)
    M["eye_dark"] = principled("K_EyeDark", (0.012, 0.010, 0.008), metallic=0.0, roughness=0.06)
    M["eye_light"] = principled("K_EyeHighlight", (1.0, 1.0, 1.0), emission=(1, 1, 1), emission_strength=2.5)
    M["mouth"] = principled("K_Mouth", (0.32, 0.09, 0.08), metallic=0.0, roughness=0.6)
    M["cape"] = principled("K_CapeCrimson", (0.42, 0.045, 0.045), metallic=0.0, roughness=0.85)
    add_noise_bump(M["cape"], scale=18.0, strength=0.35, distance=0.02)
    M["shield"] = principled("K_ShieldSteel", (0.50, 0.45, 0.38), metallic=0.9, roughness=0.38,
                             emission=(1.0, 0.22, 0.03), emission_strength=0.0)
    add_noise_bump(M["shield"], scale=8.0, strength=0.35, distance=0.01)
    M["blade"] = principled("K_SwordBlade", (0.88, 0.90, 0.94), metallic=1.0, roughness=0.08)
    M["leather"] = principled("K_Leather", (0.11, 0.06, 0.035), metallic=0.0, roughness=0.75)

    # ---- 红龙 ----
    M["d_scale"] = principled("D_RedScale", (0.40, 0.040, 0.018), metallic=0.0, roughness=0.42)
    add_voronoi_bump(M["d_scale"], scale=16.0, strength=0.6, distance=0.07)
    M["d_belly"] = principled("D_BellyCream", (0.78, 0.60, 0.40), metallic=0.0, roughness=0.5)
    add_voronoi_bump(M["d_belly"], scale=22.0, strength=0.45, distance=0.05)
    M["d_wing"] = principled("D_WingMembrane", (0.52, 0.11, 0.035), metallic=0.0, roughness=0.55,
                             emission=(0.45, 0.08, 0.015), emission_strength=0.35)
    add_noise_bump(M["d_wing"], scale=6.0, strength=0.4, distance=0.04)
    M["d_horn"] = principled("D_Horn", (0.20, 0.15, 0.11), metallic=0.0, roughness=0.58)
    add_noise_bump(M["d_horn"], scale=12.0, strength=0.35, distance=0.02)
    M["d_claw"] = principled("D_Claw", (0.045, 0.040, 0.036), metallic=0.25, roughness=0.3)
    M["d_spike"] = principled("D_Spike", (0.28, 0.03, 0.02), metallic=0.0, roughness=0.45)
    M["d_tooth"] = principled("D_Tooth", (0.85, 0.80, 0.66), metallic=0.0, roughness=0.32)
    M["d_pupil"] = principled("D_Pupil", (0.01, 0.008, 0.005), metallic=0.0, roughness=0.1)
    M["d_eye"], M["_em_eye"] = emission_mat("D_EyeGold", (1.0, 0.55, 0.06), 7.0)
    M["d_glow"], M["_em_throat"] = emission_mat("D_ThroatLava", (1.0, 0.30, 0.03), 0.0)

    # ---- 场景 / 灯光特效 ----
    M["rock"] = principled("E_VolcanicRock", (0.035, 0.030, 0.027), metallic=0.0, roughness=0.92)
    add_noise_bump(M["rock"], scale=1.4, strength=0.95, distance=0.25, detail=6.0)
    add_voronoi_bump(M["rock"], scale=2.2, strength=0.45, distance=0.12)
    M["pillar"] = principled("E_StonePillar", (0.055, 0.048, 0.042), metallic=0.0, roughness=0.85)
    add_noise_bump(M["pillar"], scale=3.0, strength=0.7, distance=0.08)
    M["lava"], _ = emission_mat("E_LavaGlow", (1.0, 0.22, 0.02), 14.0)
    M["dust"] = principled("E_Dust", (0.22, 0.19, 0.17), metallic=0.0, roughness=1.0, alpha=0.42)
    M["smoke"] = principled("E_Smoke", (0.10, 0.10, 0.11), metallic=0.0, roughness=1.0, alpha=0.55)
    M["spark"], _ = emission_mat("FX_Spark", (1.0, 0.52, 0.10), 30.0)
    M["spark_hot"], _ = emission_mat("FX_SparkHot", (1.0, 0.82, 0.35), 60.0)
    M["fire_core"], M["_em_fire_core"] = emission_mat("FX_FireCore", (1.0, 0.86, 0.42), 0.0)
    M["fire_mid"], M["_em_fire_mid"] = emission_mat("FX_FireMid", (1.0, 0.36, 0.04), 0.0)
    M["fire_outer"], M["_em_fire_outer"] = emission_mat("FX_FireOuter", (0.95, 0.12, 0.015), 0.0)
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
    """在两点之间创建一根（锥形）骨/刺，p1 粗、p2 细。局部坐标。"""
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


def oriented_box(name, p1, p2, wx, wy, mat, parent=None):
    p1 = Vector(p1)
    p2 = Vector(p2)
    d = p2 - p1
    L = max(d.length, 1e-5)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    ob = _finish(name, bm, mat, (0, 0, 0), (0, 0, 0), (wx, wy, L), parent, smooth=False)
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
# 场景搭建：环境
# ----------------------------------------------------------------------------
def build_environment(M):
    env = {}

    # 地面：略微起伏的火山岩地面
    def ground_z(x, y, u, v):
        base = 0.10 * math.sin(x * 0.45) * math.cos(y * 0.38) + 0.06 * math.sin(x * 1.1 + y * 0.7)
        flat = math.exp(-((x - 0.5) ** 2 / 18.0 + (y * y) / 12.0))  # 中央战斗区压平
        return base * (1.0 - 0.9 * flat)

    grid_mesh("Ground", (-24, 30), (-26, 26), 54, 52, ground_z, M["rock"])

    # 熔岩裂缝发光条（地面）
    lava_positions = [
        (1.6, 1.6, 2.2, 25), (3.4, -1.8, 2.8, -15), (5.6, 2.4, 3.0, 60),
        (7.2, -2.6, 2.4, 10), (-1.8, 2.6, 2.0, 70), (2.2, -3.2, 1.8, -40),
        (0.4, 3.4, 2.6, 80), (6.0, -4.2, 2.2, 150), (4.6, 4.0, 2.5, -60),
        (8.6, 1.2, 3.0, 100), (-3.2, -2.2, 2.0, 35), (9.8, -3.6, 2.6, -25),
    ]
    for i, (x, y, ln, ang) in enumerate(lava_positions):
        box("LavaCrack_%02d" % i, (x, y, 0.045), (ln, 0.05 + 0.03 * random.random(), 0.03),
            M["lava"], rot=(0, 0, math.radians(ang)))

    # 火山岩块
    rock_specs = []
    for i in range(18):
        ang = random.uniform(0, math.tau)
        rad = random.uniform(7.5, 19.0)
        x = 4.0 + rad * math.cos(ang)
        y = 1.0 + rad * math.sin(ang) * 0.85
        if -3.5 < y < 3.0 and -2.5 < x < 9.0:
            y += 5.0
        sx = random.uniform(0.7, 2.4)
        sy = random.uniform(0.6, 2.2)
        sz = random.uniform(0.5, 2.0)
        rock_specs.append((x, y, sz, sx, sy))
    for i, (x, y, sz, sx, sy) in enumerate(rock_specs):
        ico("Rock_%02d" % i, (x, y, sz * 0.42), (sx, sy, sz), M["rock"],
            rot=(random.uniform(-0.2, 0.2), random.uniform(-0.2, 0.2), random.uniform(0, math.tau)),
            subdiv=2, jitter=0.28, smooth=False)

    # 远景断柱遗迹
    pillars = [(1.2, 5.2, 3.4, 0.55), (3.8, 6.4, 4.6, 0.62), (6.6, 5.6, 3.0, 0.5),
               (-2.4, 4.4, 2.6, 0.5), (9.6, 7.0, 5.0, 0.7), (5.0, -8.5, 3.2, 0.55)]
    for i, (x, y, h, r) in enumerate(pillars):
        cone("Pillar_%02d" % i, (x, y, h / 2.0), r, r * 0.82, h, M["pillar"],
             rot=(random.uniform(-0.05, 0.05), random.uniform(-0.06, 0.06), 0), segs=10, smooth=False)
        ico("PillarTop_%02d" % i, (x, y, h + 0.06), (r * 0.95, r * 0.95, 0.22), M["pillar"],
            subdiv=1, jitter=0.3, smooth=False)

    # 共享小球网格（火星用）
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    spark_mesh = bpy.data.meshes.new("SparkMesh")
    bm.to_mesh(spark_mesh)
    bm.free()
    env["spark_mesh"] = spark_mesh

    # 飘浮火星
    sparks = []
    for i in range(55):
        x = random.uniform(-1.0, 11.0)
        y = random.uniform(-6.5, 4.5)
        z = random.uniform(0.2, 5.5)
        r = random.uniform(0.010, 0.026)
        ob = bpy.data.objects.new("AmbientSpark_%02d" % i, spark_mesh)
        ob.data.materials.append(M["spark"]) if len(ob.data.materials) == 0 else None
        bpy.context.scene.collection.objects.link(ob)
        ob.location = (x, y, z)
        ob.scale = (r, r, r)
        sparks.append((ob, x, y, z, r))
    env["sparks"] = sparks
    if len(spark_mesh.materials) == 0:
        spark_mesh.materials.append(M["spark"])
    return env


# ----------------------------------------------------------------------------
# 场景搭建：Q版宝宝脸小骑士
# ----------------------------------------------------------------------------
def build_knight(M):
    K = {}
    root = empty("KnightRoot", (0.35, 0, 0))
    K["root"] = root

    # ---- 腿（左右）----
    for side, tag in ((1, "L"), (-1, "R")):
        leg = empty("Leg" + tag, (0, 0.15 * side, 0.50), parent=root)
        sphere("Thigh" + tag, (0, 0, -0.12), (0.10, 0.095, 0.15), M["armor"], parent=leg)
        cone("Greave" + tag, (0.01, 0, -0.27), 0.09, 0.075, 0.26, M["armor"], parent=leg)
        sphere("Knee" + tag, (0.045, 0, -0.185), (0.10, 0.10, 0.09), M["trim"], parent=leg)
        sphere("Boot" + tag, (0.065, 0, -0.43), (0.16, 0.105, 0.085), M["armor_dark"], parent=leg)
        sphere("Toe" + tag, (0.17, 0, -0.44), (0.09, 0.09, 0.07), M["armor_dark"], parent=leg)
        K["leg" + tag] = leg

    # ---- 骨盆 / 躯干 ----
    sphere("Pelvis", (0, 0, 0.54), (0.19, 0.24, 0.13), M["armor_dark"], parent=root)
    cone("Belt", (0, 0, 0.585), 0.24, 0.24, 0.055, M["trim"], parent=root, scale=(0.85, 1.0, 1.0))
    sphere("Torso", (0, 0, 0.80), (0.23, 0.29, 0.27), M["armor"], parent=root)
    sphere("ChestPlate", (0.07, 0, 0.84), (0.19, 0.25, 0.20), M["armor"], parent=root)
    sphere("ChestCrest", (0.215, 0, 0.87), (0.05, 0.055, 0.09), M["trim"], parent=root)
    cone("Gorget", (0, 0, 1.01), 0.17, 0.15, 0.08, M["trim"], parent=root)
    for side in (1, -1):
        sphere("Pauldron_%d" % side, (0, 0.36 * side, 0.965), (0.16, 0.15, 0.12), M["armor"], parent=root)
        sphere("PauldronRim_%d" % side, (0, 0.37 * side, 0.915), (0.155, 0.145, 0.055), M["trim"], parent=root)

    # ---- 左臂 + 塔盾 ----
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
    # 盾徽：简化金色狮鹫纹章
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

    # ---- 右臂 + 长剑 ----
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

    # ---- 头部（含头盔、头发、五官）----
    head = empty("HeadPivot", (0, 0, 1.02), parent=root)
    cone("Neck", (0, 0, 0.02), 0.11, 0.11, 0.12, M["skin"], parent=head)
    sphere("Face", (0.01, 0, 0.29), (0.35, 0.36, 0.33), M["skin"], parent=head, segs=32, rings=20)
    sphere("HairCap", (-0.03, 0, 0.40), (0.36, 0.375, 0.28), M["hair"], parent=head, segs=32, rings=18)
    # 刘海
    fringe = [(-0.20, 0.50, 0.10, -18), (-0.10, 0.515, 0.115, -8), (0.0, 0.52, 0.12, 0),
              (0.10, 0.515, 0.115, 8), (0.20, 0.50, 0.10, 18)]
    for i, (y, z, h, tilt) in enumerate(fringe):
        sphere("Fringe_%d" % i, (0.305, y, z - h * 0.45), (0.065, 0.075, h),
               M["hair"], parent=head, rot=(math.radians(tilt), math.radians(12), 0))
    for side in (1, -1):
        sphere("Sideburn_%d" % side, (0.11, 0.335 * side, 0.33), (0.075, 0.05, 0.12),
               M["hair"], parent=head, rot=(0, 0, math.radians(-12 * side)))
        # 大眼睛（深色圆眼 + 高光）
        sphere("Eye_%d" % side, (0.330, 0.14 * side, 0.275), (0.038, 0.078, 0.088),
               M["eye_dark"], parent=head, rot=(0, 0, math.radians(12 * side)))
        sphere("EyeHi_%d" % side, (0.362, 0.118 * side, 0.305), (0.014, 0.024, 0.026),
               M["eye_light"], parent=head)
        # 眉毛（微微下压，表现坚定）
        box("Brow_%d" % side, (0.338, 0.145 * side, 0.385), (0.022, 0.10, 0.026), M["hair"],
            parent=head, rot=(math.radians(10 * side), 0, 0))
        # 红润脸颊
        sphere("Blush_%d" % side, (0.312, 0.215 * side, 0.175), (0.028, 0.078, 0.058),
               M["blush"], parent=head, rot=(0, 0, math.radians(-30 * side)))
        # 耳朵
        sphere("Ear_%d" % side, (0.0, 0.362 * side, 0.27), (0.04, 0.032, 0.07), M["skin"], parent=head)
    sphere("Nose", (0.358, 0, 0.225), (0.034, 0.042, 0.032), M["skin"], parent=head)
    sphere("Mouth", (0.350, 0, 0.135), (0.022, 0.052, 0.022), M["mouth"], parent=head)
    # 头盔（护面掀起，露出圆脸）
    sphere("HelmetDome", (-0.11, 0, 0.41), (0.37, 0.39, 0.33), M["armor"], parent=head, segs=32, rings=18)
    box("HelmetCrest", (-0.10, 0, 0.745), (0.34, 0.03, 0.07), M["trim"], parent=head)
    box("HelmetBrow", (0.265, 0, 0.60), (0.055, 0.56, 0.05), M["trim"], parent=head,
        rot=(0, math.radians(-40), 0))
    box("VisorRaised", (0.225, 0, 0.585), (0.10, 0.34, 0.045), M["armor"], parent=head,
        rot=(0, math.radians(-40), 0))
    K["head"] = head

    # ---- 披风（带褶皱的网格）----
    def cape_z(x, y, u, v):
        # u: 0..1 横向(y)，v: 0..1 从肩到下摆
        return 0.99 - v * 0.86 + 0.035 * math.sin(u * math.pi * 5.0 + v * 2.0) * v

    cape = grid_mesh("Cape", (-0.33, -0.16), (-0.27, 0.27), 12, 10,
                     lambda x, y, u, v: cape_z(x, y, u, v) - 0.30 * v * v, M["cape"], parent=root)
    # 把披风顶点按 v 向后( -X )弯曲，形成飘动感
    for vt in cape.data.vertices:
        v = clamp((0.99 - vt.co[2]) / 0.86)
        vt.co.x = vt.co.x - 0.42 * (v ** 1.5) + 0.03 * math.sin(vt.co[1] * 14.0 + v * 5.0) * v
    cape.data.update()
    K["cape"] = cape
    return K


# ----------------------------------------------------------------------------
# 场景搭建：西方红龙
# ----------------------------------------------------------------------------
def build_dragon(M):
    D = {}
    root = empty("DragonRoot", (0, 0, 0))
    D["root"] = root

    # ---- 躯干 ----
    sphere("D_Torso", (7.3, 0, 3.30), (3.0, 1.62, 1.70), M["d_scale"], parent=root, segs=32, rings=20)
    sphere("D_Chest", (5.0, 0, 3.50), (1.68, 1.46, 1.56), M["d_scale"], parent=root, segs=32, rings=20)
    sphere("D_Hips", (9.4, 0, 3.15), (1.55, 1.45, 1.45), M["d_scale"], parent=root)
    sphere("D_BellyChest", (5.5, 0, 2.78), (1.62, 1.18, 1.05), M["d_belly"], parent=root)
    sphere("D_BellyTorso", (7.7, 0, 2.35), (2.05, 1.34, 0.86), M["d_belly"], parent=root)

    # ---- 背棘 ----
    spikes = [(5.2, 4.92, 0.42), (5.9, 5.08, 0.5), (6.55, 5.14, 0.56), (7.2, 5.16, 0.58),
              (7.85, 5.10, 0.54), (8.5, 4.98, 0.48), (9.1, 4.78, 0.42), (9.7, 4.45, 0.36)]
    for i, (x, z, h) in enumerate(spikes):
        cone("D_Spine_%02d" % i, (x, 0, z), 0.17, 0.008, h, M["d_spike"], parent=root,
             rot=(0, math.radians(22), 0), segs=8)

    # ---- 颈部 ----
    neck = empty("NeckPivot", (4.75, 0, 3.55), parent=root)
    # 颈部球体（局部坐标 = 世界 - pivot）
    neck_spheres = [(-0.20, 3.82, 0.96, 0.95), (-0.50, 4.26, 0.84, 0.85), (-0.66, 4.70, 0.74, 0.75),
                    (-0.62, 5.10, 0.66, 0.66)]
    for i, (wx, wz, r, sz) in enumerate(neck_spheres):
        sphere("D_Neck_%d" % i, (wx, 0, wz - 3.55), (r * 1.0, r, sz), M["d_scale"], parent=neck)
    # 颈部腹甲
    sphere("D_NeckBelly", (-0.36, 0, 4.35 - 3.55), (0.62, 0.82, 0.95), M["d_belly"], parent=neck)
    # 喉部熔岩发光核心（蓄力时点亮）
    sphere("D_ThroatGlow", (-0.62, -0.30, 4.62 - 3.55), (0.46, 0.42, 0.72), M["d_glow"], parent=neck)
    sphere("D_ThroatGlow2", (-0.36, -0.32, 4.12 - 3.55), (0.50, 0.40, 0.45), M["d_glow"], parent=neck)
    # 颈背小棘
    for i, (wx, wz) in enumerate([(4.32, 5.02), (4.45, 4.62), (4.72, 4.22)]):
        cone("D_NeckSpine_%d" % i, (wx, 0, wz - 3.55), 0.13, 0.008, 0.42, M["d_spike"], parent=neck,
             rot=(0, math.radians(-28), 0), segs=8)
    D["neck"] = neck

    # ---- 头部 ----
    head = empty("HeadPivot", (4.25, 0, 5.45), parent=neck)
    # 注意：head 是 neck 的子级，局部坐标 = 世界 - (4.25,0,5.45) - neck局部偏移
    # 为简单起见，head 在 neck 局部坐标中： (4.25-4.75, 0, 5.45-3.55) = (-0.5, 0, 1.9)
    head.location = (-0.50, 0, 1.90)
    sphere("D_Head", (0, 0, 0), (1.02, 0.64, 0.62), M["d_scale"], parent=head, segs=32, rings=18)
    sphere("D_Snout", (-0.74, 0, -0.14), (0.64, 0.46, 0.36), M["d_scale"], parent=head)
    sphere("D_NoseBridge", (-0.48, 0, 0.10), (0.52, 0.42, 0.32), M["d_scale"], parent=head)
    cone("D_Nostril_0", (-1.30, 0.18, -0.02), 0.05, 0.03, 0.1, M["d_horn"], parent=head,
         rot=(0, math.radians(-90), 0), segs=8)
    cone("D_Nostril_1", (-1.30, -0.18, -0.02), 0.05, 0.03, 0.1, M["d_horn"], parent=head,
         rot=(0, math.radians(-90), 0), segs=8)
    # 口腔内部发光（蓄力/喷火）
    sphere("D_MouthGlow", (-0.80, 0, -0.34), (0.42, 0.28, 0.20), M["d_glow"], parent=head)

    # 下颌（可开合）
    jaw = empty("JawPivot", (-0.28, 0, -0.26), parent=head)
    sphere("D_Jaw", (-0.52, 0, -0.10), (0.60, 0.37, 0.16), M["d_scale"], parent=jaw)
    sphere("D_JawInside", (-0.52, 0, 0.0), (0.45, 0.27, 0.08), M["d_glow"], parent=jaw)
    for i, y in enumerate((-0.24, -0.10, 0.10, 0.24)):
        cone("D_ToothLow_%d" % i, (-0.55 - i * 0.12, y, 0.07), 0.05, 0.005, 0.20, M["d_tooth"],
             parent=jaw, rot=(0, 0, 0), segs=6)
    D["jaw"] = jaw

    # 上排牙
    for i, y in enumerate((-0.28, -0.13, 0.13, 0.28)):
        cone("D_ToothUp_%d" % i, (-0.96 - (i % 2) * 0.14, y, -0.42), 0.06, 0.006, 0.24, M["d_tooth"],
             parent=head, rot=(math.radians(180), 0, 0), segs=6)
    # 眼睛 + 竖瞳
    for side in (1, -1):
        sphere("D_Eye_%d" % side, (-0.24, 0.50 * side, 0.18), (0.115, 0.115, 0.115),
               M["d_eye"], parent=head)
        sphere("D_Pupil_%d" % side, (-0.275, 0.60 * side, 0.18), (0.045, 0.018, 0.085),
               M["d_pupil"], parent=head)
        # 眉骨
        bone("D_Brow_%d" % side, (0.05, 0.34 * side, 0.36), (-0.42, 0.44 * side, 0.36), 0.13, 0.02,
             M["d_horn"], parent=head, segs=8)
        # 主龙角（两段）
        bone("D_HornA1_%d" % side, (0.22, 0.36 * side, 0.36), (0.88, 0.52 * side, 0.95), 0.18, 0.10,
             M["d_horn"], parent=head, segs=10)
        bone("D_HornA2_%d" % side, (0.88, 0.52 * side, 0.95), (1.62, 0.62 * side, 1.28), 0.10, 0.015,
             M["d_horn"], parent=head, segs=10)
        # 副角
        bone("D_HornB1_%d" % side, (0.32, 0.55 * side, 0.12), (0.95, 0.82 * side, 0.36), 0.09, 0.05,
             M["d_horn"], parent=head, segs=8)
        bone("D_HornB2_%d" % side, (0.95, 0.82 * side, 0.36), (1.42, 0.92 * side, 0.42), 0.05, 0.01,
             M["d_horn"], parent=head, segs=8)
        # 颊刺
        bone("D_Cheek1_%d" % side, (0.0, 0.55 * side, 0.0), (0.68, 0.98 * side, -0.22), 0.08, 0.012,
             M["d_spike"], parent=head, segs=8)
        bone("D_Cheek2_%d" % side, (-0.06, 0.54 * side, -0.16), (0.52, 0.92 * side, -0.48), 0.07, 0.012,
             M["d_spike"], parent=head, segs=8)
    D["head"] = head

    # ---- 四肢 ----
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

    # ---- 双翼 ----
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
        # 翼骨
        for i, (a, b, r1, r2) in enumerate([(s, e, 0.22, 0.14), (e, w, 0.14, 0.10),
                                           (w, f1, 0.10, 0.02), (w, f2, 0.10, 0.02),
                                           (w, f3, 0.10, 0.02), (e, t, 0.12, 0.04)]):
            bone("D_WingBone_%d_%d" % (side, i), a - s, b - s, r1, r2, M["d_spike"], parent=piv, segs=8)
        # 翼爪
        bone("D_WingClaw_%d" % side, (w - s), (w - s) + Vector((0.05, 0.25 * side, -0.45)), 0.09, 0.01,
             M["d_claw"], parent=piv, segs=8)
        return piv

    D["wingL"] = build_wing(1)
    D["wingR"] = build_wing(-1)

    # ---- 尾巴（可旋转横扫）----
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
# 场景搭建：灯光 / 世界 / 相机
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

    # ---- 世界：暗蓝灰夜空 + 体积雾 ----
    world = bpy.data.worlds.new("DragonWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.012, 0.016, 0.026, 1.0)
    bg.inputs["Strength"].default_value = 0.35
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    try:
        vol = nt.nodes.new("ShaderNodeVolumeScatter")
        vol.inputs["Color"].default_value = (0.55, 0.52, 0.55, 1.0)
        vol.inputs["Density"].default_value = 0.008
        vol.inputs["Anisotropy"].default_value = 0.45
        nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    except Exception:
        pass

    # ---- 灯光 ----
    L["key"] = new_light("L_KeyCool", "SUN", (-4, -6, 9), 1.1, (0.55, 0.68, 1.0), target=(3, 0, 1.5))
    L["fill"] = new_light("L_FillBlue", "AREA", (-4.0, -5.5, 4.5), 900, (0.45, 0.62, 1.0), size=5.0, target=(0.5, 0, 1.2))
    L["rim"] = new_light("L_RimOrange", "AREA", (9.5, 4.0, 6.5), 3500, (1.0, 0.42, 0.12), size=4.0, target=(3.0, 0, 2.0))
    L["lava"] = new_light("L_GroundLava", "POINT", (8.5, -1.5, 0.8), 1500, (1.0, 0.32, 0.07), size=1.2)
    L["throat"] = new_light("L_Throat", "POINT", (3.85, -0.85, 4.55), 0, (1.0, 0.35, 0.05), size=0.7)
    L["mouth"] = new_light("L_Mouth", "POINT", (3.10, -0.25, 5.10), 0, (1.0, 0.40, 0.06), size=0.5)
    L["fire1"] = new_light("L_Fire1", "POINT", (2.3, 0.0, 3.0), 0, (1.0, 0.42, 0.08), size=1.0)
    L["fire2"] = new_light("L_Fire2", "POINT", (0.9, -0.5, 1.3), 0, (1.0, 0.40, 0.07), size=0.8)
    L["strike"] = new_light("L_Strike", "POINT", (4.15, -0.75, 5.10), 0, (1.0, 0.72, 0.30), size=0.4)
    L["run"] = new_light("L_RunRim", "POINT", (2.0, -1.2, 1.6), 400, (1.0, 0.50, 0.20), size=0.6)
    return L


def build_camera():
    cam_data = bpy.data.cameras.new("MainCam")
    cam_data.sensor_width = 36.0
    cam_data.clip_start = 0.05
    cam_data.clip_end = 400.0
    cam = bpy.data.objects.new("MainCam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    cam.rotation_mode = "XYZ"
    bpy.context.scene.camera = cam
    return cam


# ----------------------------------------------------------------------------
# 材质节点动画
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
    sock = None
    for n in ("Emission Strength",):
        if n in bsdf.inputs:
            sock = bsdf.inputs[n]
            break
    if sock is None:
        return
    pref("BEZIER")
    for f, v in keys:
        sock.default_value = v
        sock.keyframe_insert("default_value", frame=f)


# ----------------------------------------------------------------------------
# 特效：龙息火焰 / 落石 / 烟尘 / 火花
# ----------------------------------------------------------------------------
def build_fire_fx(M):
    """龙息：沿嘴部到盾牌路径的一串火球 + 盾牌两侧炸开 + 地面火。全部默认隐藏(scale=0)。"""
    fx = []
    mouth = Vector((3.55, 0.0, 5.30))
    hit = Vector((0.55, 0.0, 1.05))

    def add_blob(name, mat, pos, scale):
        ob = sphere(name, pos, (HIDE, HIDE, HIDE), mat, segs=12, rings=8)
        fx.append({"ob": ob, "pos": Vector(pos), "scale": scale})
        return ob

    # 主火柱：14 个火球
    for i in range(14):
        t = (i + 0.5) / 14.0
        pos = mouth.lerp(hit, t)
        pos.z += 0.35 * math.sin(t * math.pi) - 0.15 * (1 - t)
        rad = 0.25 + 1.15 * (t ** 1.25)
        jitter = (random.uniform(-0.25, 0.25), random.uniform(-0.35, 0.35) * (0.5 + t), random.uniform(-0.2, 0.2))
        mat = M["fire_mid"] if i % 3 else M["fire_outer"]
        add_blob("Fire_%02d" % i, mat, (pos.x + jitter[0], pos.y + jitter[1], pos.z + jitter[2]),
                 (rad * 1.5, rad, rad * 1.15))
        # 内芯
        add_blob("FireCore_%02d" % i, M["fire_core"], (pos.x + jitter[0], pos.y + jitter[1], pos.z + jitter[2]),
                 (rad * 0.85, rad * 0.55, rad * 0.6))
    # 盾牌两侧炸开
    for side in (1, -1):
        for i in range(5):
            t = (i + 0.5) / 5.0
            pos = Vector((hit.x - 0.15 - 0.25 * t, side * (0.45 + 1.9 * t), hit.z - 0.15 + 0.55 * math.sin(t * math.pi) + 0.2 * t))
            rad = 0.35 + 0.45 * t
            add_blob("FireSplash_%d_%d" % (side, i), M["fire_outer"] if i % 2 else M["fire_mid"],
                     pos, (rad, rad * 0.9, rad * 1.2))
    # 地面火舌
    for i, (x, y, r) in enumerate([(2.6, 1.2, 0.7), (2.2, -1.3, 0.65), (1.5, 1.8, 0.7), (1.3, -1.9, 0.65),
                                   (3.1, 0.5, 0.5), (3.2, -0.6, 0.5), (0.9, 2.3, 0.6), (0.8, -2.4, 0.6)]):
        add_blob("FireGround_%02d" % i, M["fire_outer"] if i % 2 else M["fire_mid"],
                 (x, y, 0.35 + r * 0.45), (r, r, r * 1.35))
    return fx


def build_impact_rocks(M):
    """镜头 01：龙爪砸地时被震飞的小碎石（从地面跳起再落下）。"""
    rocks = []
    impact_f = 14
    for i in range(22):
        ang = random.uniform(0, math.tau)
        rad = random.uniform(0.2, 1.5)
        x = 4.95 + rad * math.cos(ang)
        y = 0.95 + rad * math.sin(ang) * 0.85
        s = random.uniform(0.05, 0.14)
        ob = ico("ImpactRock_%02d" % i, (x, y, s * 0.6), (s * 1.2, s, s * 0.9), M["rock"],
                 subdiv=1, jitter=0.25, smooth=False)
        jump = random.uniform(0.45, 1.35)
        scatter = random.uniform(0.15, 0.65)
        dirx = math.cos(ang) * scatter
        diry = math.sin(ang) * scatter
        spin = (random.uniform(-6, 6), random.uniform(-6, 6), random.uniform(-6, 6))
        rocks.append({"ob": ob, "x": x, "y": y, "s": s, "jump": jump, "dirx": dirx, "diry": diry,
                      "spin": spin, "f": impact_f})
    return rocks


def build_dust_puffs(M):
    """烟尘团（盾牌冲击、奔跑、龙尾扫过）。默认隐藏。"""
    puffs = []
    # 镜01 龙爪落点烟尘
    for i in range(9):
        ang = random.uniform(0, math.tau)
        x = 4.95 + math.cos(ang) * random.uniform(0.4, 1.2)
        y = 0.95 + math.sin(ang) * random.uniform(0.4, 1.2) * 0.8
        r = random.uniform(0.5, 0.95)
        ob = ico("DustClaw_%d" % i, (x, y, r * 0.45), (HIDE, HIDE, HIDE), M["dust"],
                 subdiv=2, jitter=0.3, smooth=True)
        puffs.append({"ob": ob, "x": x, "y": y, "z": r * 0.45, "r": r, "group": "claw"})
    # 镜05 奔跑烟尘（6 个跟随骑士 x 位置）
    for i in range(8):
        x = -0.1 + i * 0.36
        r = random.uniform(0.35, 0.6)
        ob = ico("DustRun_%d" % i, (x, random.uniform(-0.25, 0.25), r * 0.5), (HIDE, HIDE, HIDE), M["smoke"],
                 subdiv=2, jitter=0.3, smooth=True)
        puffs.append({"ob": ob, "x": x, "y": 0.0, "z": r * 0.45, "r": r, "group": "run"})
    return puffs


def build_sparks(env, M):
    """火星：环境漂浮 + 镜07 剑击爆闪。"""
    mesh = env["spark_mesh"]
    # 剑击火花对象
    burst = []
    P = Vector((4.25, -0.52, 5.06))
    for i in range(72):
        ob = bpy.data.objects.new("BurstSpark_%02d" % i, mesh)
        ob.data.materials.clear() if i == 0 else None
        bpy.context.scene.collection.objects.link(ob)
        ob.location = P
        ob.scale = (HIDE, HIDE, HIDE)
        if M["spark_hot"].name not in [m.name for m in mesh.materials]:
            mesh.materials.append(M["spark_hot"])
        # 速度方向：主要朝 -Y(镜头侧) / +Z / 四周
        d = Vector((random.uniform(-1.0, 1.0), random.uniform(-1.0, 0.15), random.uniform(-0.25, 1.0)))
        if d.length < 1e-4:
            d = Vector((0, -1, 0.4))
        d.normalize()
        speed = random.uniform(1.2, 4.8)
        size = random.uniform(0.012, 0.034)
        burst.append({"ob": ob, "dir": d, "speed": speed, "size": size,
                      "life": random.uniform(16, 40)})
    return burst


# ----------------------------------------------------------------------------
# 动画编排
# ----------------------------------------------------------------------------
def anim_camera(cam, cam_data):
    pref("LINEAR")

    def cam_key(f, loc, tgt, lens, roll_deg=0.0):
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

    # ---------- 镜 01：特写 -> 仰拍广角，极速后拉 ----------
    def cam01(f):
        # 关键点
        if f <= 10:
            t = smooth(f / 10.0)
            loc = Vector((5.70, 0.95, 0.62)).lerp(Vector((5.45, 0.72, 0.55)), t)
            tgt = Vector((4.95, 0.90, 0.42))
            lens = 50.0
        elif f <= 36:
            t = smooth((f - 10) / 26.0)
            loc = Vector((5.45, 0.72, 0.55)).lerp(Vector((1.60, -4.60, 0.50)), t)
            tgt = Vector((4.95, 0.90, 0.42)).lerp(Vector((3.90, 0.50, 1.50)), t)
            lens = 50.0 + (22.0 - 50.0) * t
        else:
            t = ease_out((f - 36) / 60.0, 2.0)
            loc = Vector((1.60, -4.60, 0.50)).lerp(Vector((0.75, -6.60, 0.42)), t)
            tgt = Vector((3.90, 0.50, 1.50)).lerp(Vector((3.20, 0.30, 2.50)), t)
            lens = 22.0 + (20.0 - 22.0) * t
        # 震动：撞击瞬间最强，之后衰减
        if f < 14:
            amp = 0.012 + 0.02 * smooth((f - 5) / 9.0)
        else:
            amp = 0.115 * math.exp(-(f - 14) / 9.0) + 0.012
        loc = loc + Vector((sn(f, 1.3), sn(f, 4.1), sn(f, 7.7))) * amp
        roll = sn(f, 9.2) * amp * 45.0
        return loc, tgt, lens, roll

    # ---------- 镜 02：中景低角度，缓慢推镜 ----------
    def cam02(f):
        t = smooth((f - 97) / 95.0)
        loc = Vector((1.95, -3.05, 0.60)).lerp(Vector((1.42, -2.38, 0.66)), t)
        tgt = Vector((0.05, 0.0, 0.98)).lerp(Vector((0.02, 0.0, 1.05)), t)
        lens = 50.0 + 12.0 * t
        amp = 0.007
        loc = loc + Vector((sn(f, 2.1), sn(f, 5.3), sn(f, 8.9))) * amp
        roll = sn(f, 3.3) * 0.35
        return loc, tgt, lens, roll

    # ---------- 镜 03：特写，快速变焦 ----------
    def cam03(f):
        if f <= 209:
            t = smooth((f - 193) / 16.0)
            loc = Vector((2.05, -1.45, 5.02)).lerp(Vector((2.45, -1.10, 5.18)), t)
            tgt = Vector((4.10, 0.0, 5.15)).lerp(Vector((4.20, 0.0, 5.42)), t)
            lens = 40.0 + 55.0 * t
        elif f <= 250:
            t = smooth((f - 209) / 41.0)
            loc = Vector((2.45, -1.10, 5.18)).lerp(Vector((2.55, -1.02, 5.20)), t)
            tgt = Vector((4.20, 0.0, 5.42)).lerp(Vector((4.20, 0.0, 5.45)), t)
            lens = 95.0
        else:
            t = smooth((f - 250) / 26.0)
            loc = Vector((2.55, -1.02, 5.20)).lerp(Vector((2.35, -1.12, 5.16)), t)
            tgt = Vector((4.20, 0.0, 5.45)).lerp(Vector((4.15, 0.0, 5.40)), t)
            lens = 95.0 - 7.0 * t
        amp = 0.004 + 0.028 * smooth((f - 235) / 41.0)
        loc = loc + Vector((sn(f, 1.7), sn(f, 3.9), sn(f, 6.1))) * amp
        roll = sn(f, 5.5) * amp * 40.0
        return loc, tgt, lens, roll

    # ---------- 镜 04：全景侧面，甩镜跟拍 ----------
    def cam04(f):
        if f <= 281:
            t = smooth((f - 277) / 4.0)
            loc = Vector((5.60, -13.5, 3.30)).lerp(Vector((5.00, -13.4, 3.20)), t)
            tgt = Vector((5.00, 0.0, 3.20)).lerp(Vector((4.20, 0.0, 2.90)), t)
            lens = 32.0 - 2.0 * t
        elif f <= 292:
            t = (f - 281) / 11.0
            loc = Vector((5.00, -13.4, 3.20)).lerp(Vector((2.40, -12.6, 2.60)), t)
            tgt = Vector((4.20, 0.0, 2.90)).lerp(Vector((2.20, 0.0, 1.50)), t)
            lens = 30.0 - 2.0 * t
        elif f <= 335:
            t = smooth((f - 292) / 43.0)
            loc = Vector((2.40, -12.6, 2.60)).lerp(Vector((2.30, -12.4, 2.55)), t)
            tgt = Vector((2.20, 0.0, 1.50)).lerp(Vector((2.10, 0.0, 1.55)), t)
            lens = 28.0
        else:
            t = smooth((f - 335) / 49.0)
            loc = Vector((2.30, -12.4, 2.55)).lerp(Vector((2.10, -12.0, 2.50)), t)
            tgt = Vector((2.10, 0.0, 1.55)).lerp(Vector((1.90, 0.0, 1.60)), t)
            lens = 28.0
        amp = 0.018 + 0.045 * smooth((f - 288) / 10.0) * (1.0 - 0.5 * smooth((f - 350) / 34.0))
        loc = loc + Vector((sn(f, 4.7), sn(f, 2.3), sn(f, 8.1))) * amp
        roll = sn(f, 6.6) * amp * 55.0
        return loc, tgt, lens, roll

    # ---------- 镜 05：近景主观视角，剧烈晃动，跟拍 ----------
    def knight_run_x(f):
        if f <= 410:
            return 0.05
        u = clamp((f - 410) / 70.0)
        return 0.05 + 2.60 * (u ** 1.55)

    def cam05(f):
        kx = knight_run_x(f)
        cam_x = kx + 1.48
        cam_y = -1.86 + 0.12 * math.sin(f * 0.11)
        cam_z = 1.02 + 0.03 * math.sin(f * 1.31)
        loc = Vector((cam_x, cam_y, cam_z))
        tgt = Vector((kx + 0.08, 0.0, 0.95 + 0.06 * math.sin(f * 0.7)))
        # 剧烈晃动：烧盾时震颤，掀盾瞬间最大，奔跑时持续颠簸
        if f < 406:
            amp = 0.022
        elif f < 416:
            amp = 0.06
        else:
            amp = 0.038 + 0.014 * math.sin(f * 1.9)
        loc = loc + Vector((sn(f, 1.1), sn(f, 3.7), sn(f, 6.3))) * amp
        tgt = tgt + Vector((sn(f, 2.2), 0.0, sn(f, 5.9))) * amp * 0.4
        roll = 6.0 + sn(f, 8.4) * 4.5 + 2.0 * math.sin(f * 0.8)
        lens = 27.0 + 1.5 * math.sin(f * 0.3)
        return loc, tgt, lens, roll

    # ---------- 镜 06：中全景，升格慢动作，环绕运镜 ----------
    def cam06(f):
        t = (f - 481) / 143.0
        s = smooth(t)
        center = Vector((3.00, 0.0, 1.00)).lerp(Vector((3.72, -0.12, 3.90)), s)
        radius = 5.9 + (4.7 - 5.9) * s
        ang = math.radians(-108.0 + 100.0 * s)
        cam_z = 1.55 + 1.95 * s + 0.25 * math.sin(s * math.pi)
        loc = Vector((center.x + radius * math.cos(ang), center.y + radius * math.sin(ang), cam_z))
        tgt = center + Vector((0.0, 0.0, 0.15 * math.sin(s * math.pi)))
        lens = 35.0
        amp = 0.010
        loc = loc + Vector((sn(f, 1.9), sn(f, 4.3), sn(f, 7.1))) * amp
        roll = sn(f, 2.7) * 0.5
        return loc, tgt, lens, roll

    # ---------- 镜 07：大特写，定格 -> 切黑 ----------
    def cam07(f):
        if f <= 655:
            t = smooth((f - 625) / 30.0)
            loc = Vector((3.30, -1.60, 5.28)).lerp(Vector((3.45, -1.38, 5.22)), t)
            tgt = Vector((4.22, -0.52, 5.06)).lerp(Vector((4.25, -0.50, 5.05)), t)
            lens = 70.0 + 15.0 * t
        else:
            t = smooth((f - 655) / 65.0)
            loc = Vector((3.45, -1.38, 5.22)).lerp(Vector((3.55, -1.25, 5.20)), t)
            tgt = Vector((4.25, -0.50, 5.05)).lerp(Vector((4.25, -0.50, 5.08)), t)
            lens = 85.0 + 7.0 * t
        if f < 630:
            amp = 0.004
        elif f < 668:
            amp = 0.085 * math.exp(-(f - 630) / 10.0) + 0.020
        else:
            amp = 0.008
        loc = loc + Vector((sn(f, 3.1), sn(f, 5.7), sn(f, 8.3))) * amp
        tgt = tgt + Vector((sn(f, 1.4), sn(f, 4.8), sn(f, 7.2))) * amp * 0.5
        roll = sn(f, 6.2) * amp * 80.0
        return loc, tgt, lens, roll

    funcs = {"01": cam01, "02": cam02, "03": cam03, "04": cam04, "05": cam05, "06": cam06, "07": cam07}
    for f in range(1, FRAME_END + 1):
        for tag, (a, b) in SHOT_RANGES.items():
            if a <= f <= b:
                loc, tgt, lens, roll = funcs[tag](f)
                cam_key(f, loc, tgt, lens, roll)
                break


def anim_dragon(D, M, L):
    """红龙：蓄力、喷火、甩尾、被击中时仰天长啸。"""
    neck, head, jaw, tail = D["neck"], D["head"], D["jaw"], D["tail"]
    bend = D["wingL"]
    bendR = D["wingR"]

    # ---- 全局姿态关键帧（按镜头分段；跨镜头跳切自然发生）----
    pref("BEZIER")
    # 颈部
    krot(neck, 1, (0, 0.03, 0))
    krot(neck, 96, (0, 0.02, 0))
    krot(neck, 193, (0, 0.0, 0))
    krot(neck, 228, (0, 0.06, 0))          # 镜03 深吸气后仰
    krot(neck, 272, (0, 0.17, 0))
    krot(neck, 277, (0, -0.02, 0))
    krot(neck, 285, (0, -0.22, 0))         # 镜04 猛地前探喷火
    krot(neck, 370, (0, -0.21, 0))
    krot(neck, 384, (0, -0.20, 0))
    krot(neck, 481, (0, -0.02, 0))
    krot(neck, 540, (0, -0.08, 0))
    krot(neck, 624, (0, -0.10, 0))
    krot(neck, 628, (0, 0.02, 0))
    krot(neck, 642, (0, 0.16, 0))          # 镜07 吃痛后仰
    krot(neck, 675, (0, 0.20, 0))
    krot(neck, 720, (0, 0.17, 0))

    # 头部
    krot(head, 1, (0, -0.05, 0))
    krot(head, 193, (0, -0.02, 0))
    krot(head, 230, (0, -0.10, 0))
    krot(head, 272, (0, -0.04, 0))
    krot(head, 277, (0, -0.02, 0))
    krot(head, 285, (0, -0.12, 0))         # 喷火时压低
    krot(head, 384, (0, -0.10, 0))
    krot(head, 481, (0, 0.02, 0))
    krot(head, 540, (0, 0.06, 0))
    krot(head, 624, (0, 0.02, 0))
    krot(head, 632, (0, 0.0, 0))
    krot(head, 650, (0, 0.34, 0))          # 仰头长啸
    krot(head, 680, (0, 0.42, 0))
    krot(head, 720, (0, 0.36, 0))

    # 下颌
    krot(jaw, 1, (0, 0.04, 0))
    krot(jaw, 193, (0, 0.0, 0))
    krot(jaw, 205, (0, 0.08, 0))
    krot(jaw, 245, (0, 0.28, 0))           # 蓄力张口
    krot(jaw, 272, (0, 0.42, 0))
    krot(jaw, 277, (0, 0.46, 0))
    krot(jaw, 284, (0, 0.72, 0))           # 喷火大张
    krot(jaw, 384, (0, 0.68, 0))
    krot(jaw, 481, (0, 0.10, 0))
    krot(jaw, 624, (0, 0.06, 0))
    krot(jaw, 640, (0, 0.20, 0))
    krot(jaw, 660, (0, 0.66, 0))           # 长啸
    krot(jaw, 700, (0, 0.60, 0))
    krot(jaw, 720, (0, 0.50, 0))

    # 双翼：轻微呼吸扇动 + 各镜头姿态
    for i, f in enumerate(range(1, FRAME_END + 1, 24)):
        s = math.sin(f * 0.05) * 0.07
        krot(bend, f, (0.10 + s, 0, 0))
        krot(bendR, f, (-0.10 - s, 0, 0))
    krot(bend, 193, (0.18, 0, 0))
    krot(bendR, 193, (-0.18, 0, 0))
    krot(bend, 272, (0.34, 0, 0))
    krot(bendR, 272, (-0.34, 0, 0))
    krot(bend, 481, (0.24, 0, 0))
    krot(bendR, 481, (-0.24, 0, 0))
    krot(bend, 650, (0.42, 0, 0))
    krot(bendR, 650, (-0.42, 0, 0))

    # 尾巴：平时收在身后，镜 06 横扫
    pref("BEZIER")
    krot(tail, 1, (0, 0, 0))
    krot(tail, 480, (0, 0, 0))
    krot(tail, 481, (0, 0, math.radians(148)))
    krot(tail, 512, (0, 0, math.radians(178)))
    krot(tail, 565, (0, 0, math.radians(189)))
    krot(tail, 624, (0, 0, math.radians(196)))
    krot(tail, 625, (0, 0, 0))
    krot(tail, 720, (0, 0, 0))

    # 左前爪（镜 01 抬起 -> 砸下）
    claw = D["legs"]["FL"]
    pref("BEZIER")
    krot(claw, 1, (0, math.radians(34), 0))
    kloc(claw, 1, (4.95, 1.15, 3.25))
    krot(claw, 12, (0, math.radians(40), 0))
    kloc(claw, 12, (4.95, 1.15, 3.40))
    krot(claw, 14, (0, math.radians(-2), 0))      # 砸地
    kloc(claw, 14, (4.95, 1.15, 2.83))
    krot(claw, 17, (0, math.radians(2), 0))
    kloc(claw, 17, (4.95, 1.15, 2.88))
    krot(claw, 22, (0, 0, 0))
    kloc(claw, 22, (4.95, 1.15, 2.85))
    krot(claw, 96, (0, 0, 0))
    kloc(claw, 96, (4.95, 1.15, 2.85))
    # 其他镜头保持站立，镜06 龙身微转
    db = D["root"]
    krot(db, 1, (0, 0, 0))
    krot(db, 480, (0, 0, 0))
    krot(db, 481, (0, 0, math.radians(-6)))
    krot(db, 624, (0, 0, math.radians(8)))
    krot(db, 625, (0, 0, 0))
    krot(db, 720, (0, 0, 0))

    # ---- 发光与灯光动画 ----
    # 咽喉熔岩：镜03 蓄力亮起 -> 镜04 喷火 -> 熄灭；镜07 再亮
    anim_emission(M["_em_throat"], [
        (1, 0.0), (195, 0.0), (215, 3.0), (245, 14.0), (272, 34.0),
        (300, 34.0), (330, 22.0), (375, 16.0), (392, 2.0), (400, 0.0),
        (625, 0.0), (645, 10.0), (670, 22.0), (720, 16.0),
    ])
    anim_emission(M["_em_eye"], [
        (1, 6.0), (200, 6.0), (250, 16.0), (300, 24.0), (384, 16.0),
        (385, 8.0), (625, 10.0), (650, 30.0), (720, 22.0),
    ])
    anim_light_energy(L["throat"], [
        (1, 0.0), (195, 0.0), (230, 30.0), (272, 900.0), (300, 1200.0),
        (340, 500.0), (384, 250.0), (392, 0.0), (625, 0.0), (650, 350.0), (720, 200.0),
    ])
    anim_light_energy(L["mouth"], [
        (1, 0.0), (250, 0.0), (282, 200.0), (290, 1500.0), (380, 1400.0),
        (392, 0.0), (632, 0.0), (642, 250.0), (700, 100.0), (720, 60.0),
    ])
    # 火焰核心发光强度（配合点火/熄灭）
    anim_emission(M["_em_fire_core"], [(1, 0.0), (288, 0.0), (294, 55.0), (380, 50.0), (390, 0.0), (720, 0.0)])
    anim_emission(M["_em_fire_mid"], [(1, 0.0), (288, 0.0), (294, 26.0), (380, 24.0), (390, 0.0), (720, 0.0)])
    anim_emission(M["_em_fire_outer"], [(1, 0.0), (288, 0.0), (294, 10.0), (380, 9.0), (390, 0.0), (720, 0.0)])


def anim_knight(K, M):
    """Q版小骑士：7 个镜头全部姿态、盾牌受热发光、奔跑、奔跑->踏尾->跃起举剑。"""
    root, armL, armR, sword, head = K["root"], K["armL"], K["armR"], K["sword"], K["head"]
    legL, legR, shield = K["legL"], K["legR"], K["shield"]

    # ---------- 盾牌受热发光 ----------
    anim_mat_emission_strength(M["shield"], [
        (1, 0.0), (290, 0.0), (330, 3.0), (380, 13.0), (398, 20.0),
        (420, 12.0), (460, 4.0), (480, 0.0), (720, 0.0),
    ])

    # ---------- 镜 01：站立举盾面向龙爪 ----------
    pref("BEZIER")
    kloc(root, 1, (0.35, 0.0, -0.03))
    krot(root, 1, (0.0, 0.06, math.radians(-6)))
    krot(armL, 1, (-0.15, -1.15, 0.10))
    krot(armR, 1, (-0.10, 0.30, 0.0))
    krot(sword, 1, (0.15, 0.0, 0.0))
    krot(head, 1, (0.0, -0.24, 0.0))
    krot(legL, 1, (0, 0, 0))
    krot(legR, 1, (0, 0, 0))
    # 龙爪砸地瞬间（f14）整个人被震得下沉、盾牌上抬
    kloc(root, 13, (0.35, 0.0, -0.03))
    kloc(root, 16, (0.33, 0.0, -0.10))
    kloc(root, 22, (0.34, 0.0, -0.04))
    kloc(root, 96, (0.34, 0.0, -0.04))
    krot(armL, 13, (-0.15, -1.15, 0.10))
    krot(armL, 17, (-0.20, -1.28, 0.12))
    krot(armL, 30, (-0.15, -1.16, 0.10))
    krot(armL, 96, (-0.15, -1.16, 0.10))
    krot(armR, 96, (-0.10, 0.30, 0.0))
    krot(sword, 96, (0.15, 0.0, 0.0))
    krot(head, 96, (0.0, -0.24, 0.0))
    krot(legL, 96, (0, 0, 0))
    krot(legR, 96, (0, 0, 0))

    # ---------- 镜 02：单膝跪地，左手举盾，右手反握长剑 ----------
    kscale(shield, 97, 1.0)
    kloc(root, 97, (0.0, 0.0, -0.24))
    krot(root, 97, (0.0, 0.12, 0.0))
    krot(legL, 97, (0.0, -0.18, 0.0))
    krot(legR, 97, (0.0, 1.08, 0.0))
    krot(armL, 97, (-0.30, -1.28, 0.16))
    krot(armR, 97, (0.12, 0.55, 0.0))
    krot(sword, 97, (0.20, 2.72, 0.0))
    krot(head, 97, (0.0, -0.30, 0.0))
    # 轻微呼吸/颤抖
    for i, f in enumerate((120, 144, 168, 192)):
        dz = -0.24 + (0.012 if i % 2 else 0.0)
        kloc(root, f, (0.0, 0.0, dz))
        krot(armL, f, (-0.30, -1.28 + (0.025 if i % 2 else 0.0), 0.16))
        krot(head, f, (0.0, -0.30 + (0.02 if i % 2 else 0.0), 0.0))
    kloc(root, 192, (0.0, 0.0, -0.23))
    krot(legL, 192, (0.0, -0.18, 0.0))
    krot(legR, 192, (0.0, 1.08, 0.0))
    krot(armR, 192, (0.12, 0.55, 0.0))
    krot(sword, 192, (0.20, 2.72, 0.0))

    # ---------- 镜 04：顶盾硬抗龙息（被火焰推得往后滑） ----------
    krot(root, 277, (0.0, 0.20, 0.0))
    kloc(root, 277, (0.04, 0.0, -0.12))
    krot(legL, 277, (0.0, -0.30, 0.0))
    krot(legR, 277, (0.0, 0.50, 0.0))
    krot(armL, 277, (-0.35, -1.38, 0.16))
    krot(armR, 277, (0.22, 0.62, 0.0))
    krot(sword, 277, (0.15, 0.35, 0.0))
    krot(head, 277, (0.0, -0.10, 0.0))
    # 火焰冲击抖动（每 5 帧一个微偏移）
    base = Vector((0.04, 0.0, -0.12))
    for f in range(290, 385, 5):
        u = (f - 290) / 94.0
        push = -0.10 * smooth(u)
        jitter = 0.02 * math.sin(f * 2.3)
        kloc(root, f, (base.x + push + jitter, 0.0, base.z - 0.02 * smooth(u) + 0.012 * math.sin(f * 1.7)))
    kloc(root, 384, (base.x - 0.11, 0.0, base.z - 0.02))
    krot(legL, 384, (0.0, -0.30, 0.0))
    krot(legR, 384, (0.0, 0.50, 0.0))
    krot(armL, 384, (-0.35, -1.34, 0.16))
    krot(armR, 384, (0.22, 0.62, 0.0))
    krot(sword, 384, (0.15, 0.35, 0.0))
    krot(head, 384, (0.0, -0.10, 0.0))
    krot(root, 384, (0.0, 0.16, 0.0))

    # ---------- 镜 05：盾牌烧红 -> 猛掀盾牌 -> 借烟冲刺 ----------
    # 起势：顶着烧红的盾
    kloc(root, 385, (-0.05, 0.0, -0.08))
    krot(root, 385, (0.0, 0.26, 0.0))
    krot(legL, 385, (0.0, -0.35, 0.0))
    krot(legR, 385, (0.0, 0.45, 0.0))
    krot(armL, 385, (-0.30, -1.42, 0.12))
    krot(armR, 385, (0.20, 0.55, 0.0))
    krot(sword, 385, (0.15, 0.30, 0.0))
    krot(head, 385, (0.0, -0.08, 0.0))
    # 掀盾瞬间
    krot(armL, 403, (-0.30, -1.42, 0.12))
    krot(armL, 408, (-0.35, -0.95, 0.85))     # 盾牌向外掀开
    krot(armL, 414, (-0.20, -0.20, 1.35))
    krot(armL, 424, (0.15, 0.85, 0.45))       # 甩到身侧后方
    krot(armR, 403, (0.20, 0.55, 0.0))
    krot(armR, 414, (-0.10, -0.35, 0.0))
    krot(sword, 414, (0.10, 0.25, 0.0))
    krot(root, 403, (0.0, 0.26, 0.0))

    # 奔跑：f410-480，解析关键帧（每 2 帧）
    pref("BEZIER")
    phase0 = 410.0
    for f in range(408, 481, 2):
        kx = -0.05 + 2.70 * (clamp((f - 410) / 70.0) ** 1.55)
        cyc = 2.0 * math.pi * (f - phase0) / 12.0
        bob = 0.085 * abs(math.sin(cyc))
        kloc(root, f, (kx, 0.0, -0.10 + bob))
        krot(root, f, (0.0, 0.30, 0.0))
        swing = 0.85 * math.sin(cyc)
        krot(legL, f, (0.0, -swing - 0.1, 0.0))
        krot(legR, f, (0.0, swing - 0.1, 0.0))
        krot(armR, f, (-0.05, swing * 0.65 - 0.15, 0.0))
        krot(sword, f, (0.10, 0.28, 0.0))
        krot(armL, f, (0.15 + swing * 0.25, 0.85, 0.45))
        krot(head, f, (0.0, -0.06, 0.0))
    # 镜06 开始时平滑衔接

    # ---------- 镜 06：踏尾借力 -> 慢动作腾空举剑 ----------
    f_a, f_b, f_c = 481, 505, 512
    pref("BEZIER")
    # A：助跑收势（f481-505）
    for f in range(481, f_b + 1, 2):
        t = (f - 481) / float(f_b - 481)
        s = smooth(t)
        kx = 2.65 + 0.42 * s
        kz = 0.02 + 0.05 * abs(math.sin(t * math.pi * 2))
        kloc(root, f, (kx, 0.0, kz))
        krot(root, f, (0.0, 0.30 - 0.22 * s, 0.0))
        krot(legL, f, (0.0, -0.55 * s - 0.15, 0.0))
        krot(legR, f, (0.0, 0.55 * s + 0.15, 0.0))
        krot(armR, f, (0.0, 0.55 - 1.4 * s, 0.0))
        krot(sword, f, (0.10, 0.25, 0.0))
        krot(armL, f, (0.15, 0.95 - 0.3 * s, 0.40))
        krot(head, f, (0.0, -0.10, 0.0))
    # B：踩上龙尾（f505-512）
    for f in range(f_b, f_c + 1, 1):
        t = (f - f_b) / float(f_c - f_b)
        s = smooth(t)
        kloc(root, f, (3.07 + 0.14 * s, 0.0, 0.05 + 0.27 * s))
        krot(root, f, (0.0, 0.08, 0.0))
        krot(legL, f, (0.0, -0.70, 0.0))
        krot(legR, f, (0.0, 0.70, 0.0))
        krot(armL, f, (0.15, 0.65, 0.40))
    # C：慢动作腾空（f512-624）：先拔高、再前刺蓄势
    for f in range(f_c, 625, 2):
        t = clamp((f - f_c) / float(624 - f_c))
        s = smooth(t)
        kz = 0.32 + 3.85 * (1.0 - (1.0 - t) ** 2.2)          # 慢动作上升（先快后缓）
        kx = 3.21 + 0.30 * ease_out(t, 1.8)
        ky = -0.02 - 0.26 * s
        kloc(root, f, (kx, ky, kz))
        krot(root, f, (0.0, 0.18 - 0.30 * s, math.radians(-18.0 * s)))   # 腾空中后仰举剑
        # 右臂从收势 -> 过顶高举
        arm_up = -1.4 + (-1.25 + 1.4) * s   # 约 -2.65 rad：手臂过顶
        krot(armR, f, (0.05, arm_up, 0.0))
        krot(sword, f, (0.10 - 0.25 * s, -0.22 * s, 0.0))
        # 左臂：盾牌收在身侧
        krot(armL, f, (0.15 + 0.3 * s, 0.65 - 1.6 * s, 0.40))
        # 双腿：一收一伸
        krot(legL, f, (0.0, -0.70 - 0.25 * s, 0.0))
        krot(legR, f, (0.0, 0.70 + 0.25 * s, 0.0))
        # 头：紧盯龙颈
        krot(head, f, (0.0, 0.05 + 0.20 * s, 0.0))
    # 行末精确收尾
    kloc(root, 624, (3.51, -0.28, 4.17))
    krot(root, 624, (0.0, -0.12, math.radians(-18.0)))
    krot(armR, 624, (0.05, -2.65, 0.0))
    krot(sword, 624, (-0.15, -0.22, 0.0))
    krot(armL, 624, (0.45, -0.95, 0.40))
    krot(legL, 624, (0.0, -0.95, 0.0))
    krot(legR, 624, (0.0, 0.95, 0.0))
    krot(head, 624, (0.0, 0.25, 0.0))

    # ---------- 镜 07：隐藏本体骑士（改用特写 HeroSword 代替剑） ----------
    pref("CONSTANT")
    kscale(root, 1, 1.0)
    kscale(root, 624, 1.0)
    kscale(root, 625, HIDE)
    kscale(root, 720, HIDE)


def anim_fx(M, env, L, fire_fx, rocks, puffs, burst):
    # ---------- 镜 01：落石跳起 ----------
    pref("BEZIER")
    for r in rocks:
        ob = r["ob"]
        f0 = r["f"]
        x, y, s = r["x"], r["y"], r["s"]
        z0 = s * 0.55
        # 落地静止
        kloc(ob, 1, (x, y, z0))
        krot(ob, 1, (0, 0, 0))
        kscale(ob, 1, 1.0)
        kloc(ob, f0, (x, y, z0))                       # 砸地前还在地上
        # 腾空顶点
        t_up = random.uniform(5, 9)
        t_land = t_up + random.uniform(8, 13)
        kloc(ob, f0 + t_up, (x + r["dirx"] * 0.6, y + r["diry"] * 0.6, z0 + r["jump"]))
        krot(ob, f0 + t_up, (r["spin"][0] * 0.35, r["spin"][1] * 0.35, r["spin"][2] * 0.35))
        kloc(ob, f0 + t_land, (x + r["dirx"], y + r["diry"], z0 + 0.02))
        krot(ob, f0 + t_land, (r["spin"][0] * 0.7, r["spin"][1] * 0.7, r["spin"][2] * 0.7))
        # 小弹跳
        kloc(ob, f0 + t_land + 4, (x + r["dirx"] * 1.12, y + r["diry"] * 1.12, z0 + r["jump"] * 0.18))
        kloc(ob, f0 + t_land + 8, (x + r["dirx"] * 1.2, y + r["diry"] * 1.2, z0 + 0.02))
        krot(ob, f0 + t_land + 8, (r["spin"][0], r["spin"][1], r["spin"][2]))
        kloc(ob, 96, (x + r["dirx"] * 1.2, y + r["diry"] * 1.2, z0 + 0.02))

    # ---------- 烟尘团 ----------
    for p in puffs:
        ob = p["ob"]
        if p["group"] == "claw":
            kscale(ob, 1, HIDE)
            kscale(ob, 13, HIDE)
            kloc(ob, 13, (p["x"], p["y"], 0.15))
            kscale(ob, 30, p["r"] * 1.25)
            kloc(ob, 30, (p["x"], p["y"], 0.45))
            kscale(ob, 60, p["r"] * 1.9)
            kloc(ob, 60, (p["x"], p["y"], 0.95))
            kscale(ob, 96, HIDE)
        else:  # run 烟尘（镜05 奔跑时身后冒烟）
            f_show = 412 + int((p["x"] + 0.1) / 0.36 * 2.0)
            kscale(ob, 1, HIDE)
            kscale(ob, 404, HIDE)
            kscale(ob, 420, p["r"])
            kloc(ob, 420, (p["x"] + 0.1, p["y"], 0.35))
            kscale(ob, 470, p["r"] * 1.6)
            kloc(ob, 470, (p["x"] + 0.1, p["y"], 0.85))
            kscale(ob, 480, p["r"] * 1.9)
            kscale(ob, 481, HIDE)
            kscale(ob, 720, HIDE)

    # ---------- 龙息火焰（镜 04） ----------
    pref("BEZIER")
    for i, b in enumerate(fire_fx):
        ob = b["ob"]
        sc = b["scale"]
        pos = b["pos"]
        kscale(ob, 1, HIDE)
        kscale(ob, 287, HIDE)
        kloc(ob, 287, pos)
        # 依次数火：火柱先点、地面火后点
        if ob.name.startswith("Fire_"):
            idx = int(ob.name.split("_")[1])
            f_ign = 288 + int(idx * 0.55)
        elif ob.name.startswith("FireCore"):
            idx = int(ob.name.split("_")[1])
            f_ign = 288 + int(idx * 0.55)
        elif ob.name.startswith("FireSplash"):
            f_ign = 294 + random.randint(0, 6)
        else:
            f_ign = 292 + random.randint(0, 10)
        kscale(ob, f_ign, HIDE)
        kscale(ob, f_ign + 4, sc)
        # 持续燃烧期间的抖动
        f = f_ign + 16
        seed = i * 1.7
        while f < 380:
            k = 1.0 + 0.16 * math.sin(f * 1.3 + seed) + 0.08 * math.sin(f * 2.7 + seed * 2.0)
            kscale(ob, f, (sc[0] * k, sc[1] * k, sc[2] * (1.0 + 0.2 * math.sin(f * 1.9 + seed))))
            f += 6
        # 收火
        kscale(ob, 380, sc)
        kscale(ob, 383, (sc[0] * 0.6, sc[1] * 0.6, sc[2] * 0.6))
        kscale(ob, 386, HIDE)
        kscale(ob, 720, HIDE)

    # 火焰照明
    anim_light_energy(L["fire1"], [
        (1, 0.0), (288, 0.0), (294, 900.0), (310, 2600.0), (330, 1900.0), (350, 2500.0),
        (370, 1800.0), (383, 900.0), (390, 0.0), (720, 0.0),
    ])
    anim_light_energy(L["fire2"], [
        (1, 0.0), (290, 0.0), (298, 600.0), (315, 1500.0), (340, 1100.0),
        (370, 1000.0), (383, 500.0), (390, 0.0), (720, 0.0),
    ])
    # 镜05 奔跑暖光
    anim_light_energy(L["run"], [
        (1, 0.0), (384, 0.0), (390, 500.0), (406, 650.0), (430, 400.0), (480, 300.0),
        (481, 0.0), (720, 0.0),
    ])

    # ---------- 镜 07：剑击火花爆闪 ----------
    pref("BEZIER")
    P = Vector((4.25, -0.52, 5.06))
    for i, s in enumerate(burst):
        ob = s["ob"]
        d, speed, size, life = s["dir"], s["speed"], s["size"], s["life"]
        f0 = 630
        kscale(ob, 1, HIDE)
        kscale(ob, f0 - 1, HIDE)
        kloc(ob, f0 - 1, P)
        kscale(ob, f0, size)
        kloc(ob, f0, P)
        # 抛物线：t=0..1，初速 v，重力 g
        g = 3.2
        for k_t in (0.25, 0.5, 0.75, 1.0):
            dt = k_t * (life / 24.0) * 2.2
            pos = P + d * speed * dt + Vector((0, 0, -0.5 * g * dt * dt))
            kloc(ob, f0 + life * k_t, pos)
            kscale(ob, f0 + life * k_t, size * (1.0 - 0.75 * k_t))
        kscale(ob, f0 + life + 1, HIDE)
        kscale(ob, 720, HIDE)

    # 爆闪灯
    anim_light_energy(L["strike"], [
        (1, 0.0), (629, 0.0), (631, 9000.0), (634, 4500.0), (638, 1800.0),
        (646, 400.0), (660, 120.0), (700, 60.0), (720, 30.0),
    ])

    # ---------- 环境火星：缓慢上升 + 闪烁 ----------
    pref("BEZIER")
    for i, (ob, x, y, z, r) in enumerate(env["sparks"]):
        dx, dy = random.uniform(-0.4, 0.4), random.uniform(-0.4, 0.4)
        dz = random.uniform(0.8, 2.0)
        kloc(ob, 1, (x, y, z))
        kloc(ob, 720, (x + dx, y + dy, z + dz))
        f = 1
        while f < 720:
            k = random.uniform(0.55, 1.35)
            kscale(ob, f, (r * k, r * k, r * k))
            f += random.randint(30, 70)


def anim_exposure():
    """镜 07 结尾曝光渐暗 -> 切黑；镜 01 起始轻微淡入。"""
    vs = bpy.context.scene.view_settings
    pref("BEZIER")
    try:
        vs.exposure = 0.0
        vs.keyframe_insert("exposure", frame=1)
        vs.exposure = 0.0
        vs.keyframe_insert("exposure", frame=696)
        vs.exposure = -9.0
        vs.keyframe_insert("exposure", frame=716)
        vs.exposure = -9.0
        vs.keyframe_insert("exposure", frame=720)
    except Exception as exc:
        print("[WARN] exposure keyframe not supported:", exc)


# ----------------------------------------------------------------------------
# 场景初始化 / 渲染设置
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

    # 渲染引擎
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
            for attr, val in (("taa_render_samples", 8 if PREVIEW else 32),
                              ("use_shadows", True),
                              ("use_volumetric_shadows", True),
                              ("volumetric_samples", 32),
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

    # 色彩管理
    vs = scene.view_settings
    for vt in ("AgX", "Filmic", "Standard"):
        try:
            vs.view_transform = vt
            break
        except Exception:
            continue
    try:
        vs.look = "AgX - Medium High Contrast"
    except Exception:
        pass

    if PREVIEW:
        scene.render.resolution_percentage = 50
    return scene


def render_stills(scene):
    print("=== STILLS: 关键帧静帧 ===")
    scene.render.image_settings.file_format = "PNG"
    for tag in sorted(SHOT_RANGES.keys()):
        if SHOT_FILTER and tag not in SHOT_FILTER:
            continue
        f = STILL_FRAMES[tag]
        scene.frame_set(f)
        out = os.path.join(IMG_KEY_DIR, "shot%s_f%03d.png" % (tag, f))
        scene.render.filepath = out
        print("[STILL] shot%s frame %d -> %s" % (tag, f, out))
        bpy.ops.render.render(write_still=True)
    print("=== STILLS done ===")


def render_video(scene):
    print("=== VIDEO render ===")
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
                VIDEO_DIR, "%sshot%s.mp4" % ("preview_" if PREVIEW else "", tag))
            scene.render.filepath = out
            print("[SHOT %s] frames %d-%d -> %s" % (tag, a, b, out))
            bpy.ops.render.render(animation=True)
    else:
        scene.frame_start = 1
        scene.frame_end = FRAME_END
        out = OUT_PATH or os.path.join(VIDEO_DIR, "preview_knight_and_red_dragon.mp4" if PREVIEW
                                       else "knight_and_red_dragon.mp4")
        scene.render.filepath = out
        print("[FULL] frames 1-%d -> %s" % (FRAME_END, out))
        bpy.ops.render.render(animation=True)
    print("=== VIDEO done ===")


# ----------------------------------------------------------------------------
# 主流程
# ----------------------------------------------------------------------------
def main():
    scene = setup_scene()
    print("[INFO] Blender %s | engine=%s" % (bpy.app.version_string, scene.render.engine))

    M = build_materials()
    env = build_environment(M)
    K = build_knight(M)
    D = build_dragon(M)
    L = build_world_and_lights()
    cam = build_camera()
    fire_fx = build_fire_fx(M)
    rocks = build_impact_rocks(M)
    puffs = build_dust_puffs(M)
    burst = build_sparks(env, M)

    # 镜 07 特写用“英雄之剑”（替代骑士手中的剑，剑尖精确命中龙颈逆鳞）
    P_hit = Vector((4.25, -0.52, 5.06))
    dir_v = Vector((P_hit.x - 2.95, P_hit.y + 1.25, P_hit.z - 4.55))
    dir_v.normalize()
    hilt = P_hit - dir_v * 1.02
    hero = empty("HeroSwordPivot", (0, 0, 0))
    oriented_box("HeroBlade", dir_v * 0.18, dir_v * 0.88, 0.085, 0.05, M["blade"], parent=hero)
    cone("HeroTip", dir_v * 0.88, 0.055, 0.002, 0.16, M["blade"], parent=hero,
         rot=(0, 0, math.radians(45)), segs=4, smooth=False)
    # 上面的局部坐标以剑尖为原点：把 hero 放到 hilt
    cone("HeroGuard", (0, 0, 0), 0.09, 0.09, 0.045, M["trim"], parent=hero, segs=8)
    hero.location = hilt
    K["hero"] = hero
    pref("CONSTANT")
    kscale(hero, 1, HIDE)
    kscale(hero, 624, HIDE)
    kscale(hero, 625, 1.0)
    kscale(hero, 720, 1.0)
    pref("BEZIER")
    # 剑尖开始略靠外，f632 刺入 0.12m
    kloc(hero, 625, hilt)
    kloc(hero, 630, hilt)
    kloc(hero, 633, hilt + dir_v * 0.12)
    kloc(hero, 640, hilt + dir_v * 0.13)
    # 轻微震动
    for f in range(634, 660, 3):
        kloc(hero, f, hilt + dir_v * 0.12 + Vector((sn(f, 1.0), sn(f, 2.0), sn(f, 3.0))) * 0.012)
    kloc(hero, 720, hilt + dir_v * 0.12)

    anim_camera(cam, cam.data)
    anim_dragon(D, M, L)
    anim_knight(K, M)
    anim_fx(M, env, L, fire_fx, rocks, puffs, burst)
    anim_exposure()

    # 保存 .blend 便于在 Blender 界面微调
    blend_path = os.path.join(DATA_DIR, "knight_red_dragon.blend")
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
