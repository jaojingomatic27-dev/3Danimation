# 写实 3D 制作路线 —— 《骑士与西方红龙》

> 目标：把 `image/storyboard_v2/` 中的写实概念图 / 三视图变成**写实 3D 资产**并渲染写实动画。
> 现有资产：
> - `00_knight_turnaround.png` 骑士三视图（正/侧/背，写实宝宝脸）
> - `09_dragon_turnaround.png` 红龙三视图（正/侧/背，四足双翼，双翼半展）
> - `10_sword_turnaround.png` 长剑三视图（正面/侧面/剑柄细节）
> - `11_shield_turnaround.png` 塔盾三视图（正面金色飞马/侧面/背面木纹与皮带）
> - `01~08_*.png` 八镜动作概念图；`code/dragon_knight_blender.py` 已有完整 8 镜时间线、相机、灯光动画（960 帧 / 40s）
> - 本机：Blender 5.3.1 ｜ RTX 2070 Max-Q 8GB 显存 ｜ 16 GB 内存 ｜ 1.5 TB 空闲磁盘

---

## 0. 先搞清楚：为什么现在的 3D 不写实

写实感 = **高精度几何（雕刻/扫描级细节）** + **PBR 贴图（BaseColor / Normal / Roughness / Metallic）** + **写实光照（HDRI / 面积光）** + **路径追踪渲染（Cycles）** + **后期**。

我们当前的 `dragon_knight_blender.py` 用的是“球体/锥体拼装 + 纯参数化材质”，几何上限就是卡通手办，所以实机渲染是 previz 质感。
**三视图是 2D 参考图，不能直接变 3D 网格**——中间必须经过“图 → 3D”这一步。

---

## 1. 三条路线对比

| 路线 | 做法 | 写实度 | 成本 / 时间 | 适合 |
|------|------|--------|-------------|------|
| **A. AI 图生 3D + Blender 整理（推荐）** | 用三视图喂给多视图图生 3D 工具 → 导出带 PBR 贴图的 FBX/GLB → Blender 清理、绑定、动画、Cycles 渲染 | ★★★★☆（贴图写实，几何需修） | 低；云服务有免费额度/按次付费，单个资产几分钟 | 快速拿到可用的写实角色、龙、盾、剑 |
| **B. 纯 Blender 精修现有程序化模型** | 不换模型，升级 PBR 贴图 + 置换细分 + 毛发粒子 + Cycles 渲染 | ★★☆☆☆（上限：精致手办） | 零外部成本，几小时～几天 | 不想注册外部服务、先提升质感 |
| **C. 手工雕刻 / 照片建模（最高质量）** | ZBrush/Blender 雕刻红龙并拓扑烘焙；骑士脸用 Character Creator 4 + Headshot 2 或摄影测量照片建模 | ★★★★★ | 高，需要专业美术人力 / 软件订阅 | 最终成片级写实 |

**建议：A 为主 + B 兜底**。先用现成的三视图跑图生 3D（尤其红龙、盾、剑效果通常很好），骑士的脸单独处理。

---

## 2. 路线 A 详细步骤

### 第 1 步：图生 3D（多视图模式）
把三视图图片上传到支持 **Multi-view / 多视图** 的图生 3D 服务：

| 工具 | 类型 | 说明 |
|------|------|------|
| **Tripo3D**（tripo3d.ai） | 云服务 | 支持多视图图片输入、PBR 贴图输出、可自动绑定骨骼，导出 FBX/GLB/OBJ；有免费额度 + 订阅 |
| **Meshy**（meshy.ai） | 云服务 | Image to 3D 支持多视图、PBR 贴图、自动 LOD |
| **腾讯混元 3D**（3d.hunyuan.tencent.com） | 云 + 开源 | 混元3D 支持多视图/多图生 3D；开源版 Hunyuan3D 可本地跑 |
| **Rodin / Hyper3D** | 云服务 | 高精度多视图生成，偏雕刻级几何 |
| **TRELLIS / TRELLIS.2**（微软开源） | 本地开源 | 多视图条件生成 3D，需 Python + CUDA；8GB 显存偏紧，可降分辨率 |
| **Hunyuan3D 2.x / 3.x 开源版** | 本地开源 | 有 mini 版本，8GB 显存可尝试低配；下载数 GB 模型权重 |

操作要点：
1. 每个资产用对应的三视图：骑士→`00_knight_turnaround.png`，红龙→`09_dragon_turnaround.png`，盾→`11_shield_turnaround.png`，剑→`10_sword_turnaround.png`（剑/盾也可裁成单视图输入，更干净）。
2. 选 **多视图 / Multi-view**，按“正面=front、侧面=side、背面=back”标注（有些工具自动识别排列顺序）。
3. 打开 PBR 贴图输出（BaseColor + Normal + Roughness/Metallic），导出 **FBX 或 GLB**（带贴图）。
4. 红龙先试：结构规则（四足+双翼+尾），多视图生成成功率高；骑士的宝宝脸最难，生成后需检查五官相似度。

### 第 2 步：导入 Blender 5.3.1 整理
1. `文件 → 导入 → FBX/glTF`，统一单位：骑士高约 1.7 m，红龙体长约 12 m、翼展约 14 m（与现有场景比例对齐）。
2. 清理网格：Voxel Remesh 或 Decimate 控制面数（骑士 2–8 万面，红龙 5–15 万面），检查法线、UV、非流形。
3. 连接 PBR 节点：BaseColor → Principled；Normal Map（法线贴图）→ Normal；Roughness/Metallic 贴图 → 对应输入；金属部分保持 Metallic=1。
4. **骨骼绑定**（动画必需）：
   - 红龙：四足 + 双翼 + 颈部多节 + 下颌 + 尾巴链 → 手搭 FK 链或用 Rigify 四足骨架；尾巴/颈部用多段骨骼驱动。
   - 骑士：人形骨架 → Mixamo 自动绑定（上传 FBX 自动给骨骼）或 Rigify 人形 + 手动权重；重甲可刚性权重（每块甲 100% 绑定到一根骨）。
   - 盾/剑直接父级绑定到左手/右手骨骼。
   - 云工具（Tripo 等）支持自动绑定输出的，可直接拿到带骨骼 FBX，省去这步。
5. **复用现有镜头/时间线**：`code/dragon_knight_blender.py` 里的 8 镜相机路径、关键帧时间点（960 帧 / 40s / 24fps）、灯光动画都可以保留；把 `build_knight()` / `build_dragon()` / `build_fire_fx()` 的程序化几何换成导入模型 + 骨骼关键帧即可。

### 第 3 步：材质与特效升级（写实关键）
- 皮肤：Principled 次表面散射（Subsurface Weight 0.15–0.3、Radius 偏红）；宝宝脸纹理可用照片投影贴图（仅本地处理）。
- 鳞片：法线贴图 + 轻微置换（Displacement），
- 铠甲/盾/剑：金属度贴图 + 磨损粗糙度贴图（划痕、烧灼、污渍），可叠加 ambientCG / Poly Haven 的免费 CC0 扫描材质做细节。
- 火焰/烟/火星：图生 3D 不生成特效。继续用现有火焰球（升级为**体积着色器**，Principled Volume + Noise 动画）或 Blender **Mantaflow 流体** / OpenVDB 烟雾缓存；后期用合成器加 Glow/Glare、镜头光晕、颗粒。
- 披风：布料模拟（Cloth）或骨骼链。

### 第 4 步：写实渲染（Cycles）
1. 引擎切换 `CYCLES`，设备 GPU Compute（NVIDIA OptiX/CUDA），8GB 显存建议：
   - 720p，采样 64–128 + OpenImageDenoise 降噪；开启自适应采样
   - 贴图分辨率 2K（4K 对 8GB 显存偏紧）
2. 光照：HDRI 环境（阴天/火山） + 大面光轮廓 + 火焰点光；开启体积雾（低密度 0.002–0.01）。
3. 色彩：AgX + Medium High Contrast；合成器加轻微 Glare + 暗角 + 胶片颗粒。
4. 输出：`video/knight_and_red_dragon_real3d.mp4`（1280×720 或 1920×1080，24fps，40s）。

---

## 3. 路线 B：先把现有 Blender 场景做“更写实”的快速招
如果暂时不想用外部服务，我可以直接在当前 `.blend` 上做：
- 骑士 / 红龙网格加 Subdivision + Displace 置换（用噪声/细胞纹理做出鳞片凹凸起伏）
- 用程序化 PBR 节点替换单色材质（金属磨损边缘、鳞片粗糙度变化、布料法线），加上 ambientCG 贴图映射
- 披风、龙鬃加毛发粒子 / 曲线
- 渲染换 **Cycles** + HDRI + 体积光，材质立刻上一个档次（但几何仍是拼装模型，最终是“精致手办”而非影视写实）

---

## 4. 本项目的最小落地计划

| 步骤 | 内容 | 产出 | 谁来做 |
|------|------|------|--------|
| 1 | 用 `09_dragon_turnaround` 跑图生 3D（多视图 + PBR） | 红龙 FBX/GLB | 用户注册云服务，或我协助本地开源模型 |
| 2 | 用 `10_sword_turnaround`、`11_shield_turnaround` 生成盾、剑 | 盾/剑模型 | 同上 |
| 3 | 用 `00_knight_turnaround` 生成骑士（脸可能需照片贴图微调） | 骑士模型 | 同上 |
| 4 | 导入 Blender，统一比例、材质、骨骼 | `.blend` 资产库 | 我可以做 |
| 5 | 套用现有 8 镜时间线，绑定驱动动画 | 动画场景 | 我可以做 |
| 6 | Cycles GPU 渲染 720p/1080p mp4 | 写实成片 | 我可以做 |

**需要你决定/提供的：**
- 选路线 A（图生 3D）还是先做路线 B（Blender 内精修）？
- 路线 A 若用云服务：你注册 Tripo3D / Meshy / 混元 3D 等，把导出的 FBX/GLB 放到 `C:\AI\3Danimation\assets\`（或提供 API Key），我来导入、绑定、套镜头、渲染。
- 路线 A 若用本地开源：我可以尝试安装 Hunyuan3D / TRELLIS（需下载数 GB），但 RTX 2070 8GB 显存可能需降配、出图慢。
- 骑士写实宝宝脸：若要求高相似度，建议本地用照片做纹理投影或 Character Creator Headshot（不上传云端）。
