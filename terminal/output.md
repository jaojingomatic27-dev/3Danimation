## 2026-12-22 20:10 — 《骑士与西方红龙》分镜审核交付摘要

**本次交付**
- 8 张概念图：`image/storyboard/00_knight_design.png`（Q 版宝宝脸小骑士三视图）+ `01~07_*.png`（7 镜分镜概念图，qwen-image-3.0 文生图，2688×1536）
- 审核页：`image/storyboard/review.html`（浏览器直接打开；整页长图 `review_screenshot.png`，移动端首屏 `review_mobile.png`）
- 规格文档：`docs/STORYBOARD.md`（7 镜时间码 / 相机关键点 / 焦距 / 震动 / 动画 / 材质 / 灯光 / 审核清单）
- Blender 脚本：`code/dragon_knight_blender.py`（EEVEE，1280×720，24fps，720 帧 = 30s，程序化建模 + 关键帧动画 + 后台渲染 mp4）

**镜头时间线**
| 镜号 | 时间 | 内容 | 运镜 | 焦距 |
|---|---|---|---|---|
| 01 | 0–4.0s | 龙爪压顶 | 特写→仰拍广角 极速后拉 | 50→22→20mm |
| 02 | 4.0–8.0s | 单膝跪地举盾 | 中景低角度 缓慢推镜 | 50→62mm |
| 03 | 8.0–11.5s | 红龙蓄力亮喉 | 大特写 快速变焦 | 40→95mm |
| 04 | 11.5–16.0s | 扇形龙息顶盾 | 全景侧面 甩镜跟拍 | 32→28mm |
| 05 | 16.0–20.0s | 烧红盾→掀盾狂奔 | 近景主观 剧烈晃动 | 28mm |
| 06 | 20.0–26.0s | 踏尾腾空举剑 | 中全景 升格慢动作 环绕 | 35mm |
| 07 | 26.0–30.0s | 剑击逆鳞 定格切黑 | 大特写 渐黑 | 70→92mm |

**状态与注意**
- 本机未安装 Blender，脚本仅通过语法检查，尚未实机渲染；审核后先 `--stills` 出 3D 关键帧复核
- Artifact 在线发布不可用（无 claude.ai 登录），已改为本地 HTML 审核页
- 宝宝照片 `input/骑士/` 与 `input/红龙/` 未上传云端、未提交到公开仓库
- 已提交并推送：commit `6306d1b` v20261222-20

## 2026-12-22 20:25 — v2 改版交付摘要（《权力的游戏》写实风 · 四回合 · 40s · 8 镜）

**用户要求**
- 电视剧《权力的游戏》风格
- 骑士着装不变，但脸要写实，越像照片里的宝宝越好
- 四个回合：1 爪（特写）2 尾巴（中景）3 地面火焰（摄影机 360° 旋转）4 飞起来用火焰攻击（全景）
- 龙喷火时骑士在龙的对面举盾奋力挡住火焰
- 最后骑士挥剑重创红龙，红龙飞跑

**交付**
- 9 张概念图 `image/storyboard_v2/00~08_*.png`（00 定妆照、02 脸部特写用 1 张宝宝照片图生图，已获同意；其余文生图）
- 审核页 `image/storyboard_v2/review.html`（长图 `review_screenshot.png`，移动端 `review_mobile.png`）
- 规格 `docs/STORYBOARD.md`；脚本 `code/dragon_knight_blender.py`（v2，960 帧 40s，输出 `video/knight_and_red_dragon_v2.mp4`）

| 镜号 | 时间 | 内容 | 运镜 | 焦距 |
|---|---|---|---|---|
| 01 | 0–4.0s | 回合1 · 爪 | 特写→仰拍广角 极速后拉 | 60→30→26mm |
| 02 | 4.0–7.0s | 写实宝宝脸大特写 | 缓慢推镜 浅景深 | 85mm f/2.0 |
| 03 | 7.0–12.0s | 回合2 · 尾巴 | 中景低机位微推 | 45→50mm |
| 04 | 12.0–19.0s | 回合3 · 地面火焰 | 摄影机 360° 环绕一圈 | 28mm |
| 05 | 19.0–23.0s | 回合4 · 起飞 | 广角仰拍全景 | 22mm |
| 06 | 23.0–29.0s | 回合4 · 空中火焰 | 大远景全景 | 20→22mm |
| 07 | 29.0–34.5s | 骑士跃起挥剑重创 | 中景动作跟拍 | 35→40→35mm |
| 08 | 34.5–40.0s | 红龙飞跑 渐黑 | 大远景缓慢拉远 | 24→27mm |

**注意**：Blender 仍未实机运行；宝宝照片仅上传 1 张到百炼（经同意），未提交公开仓库。

## 2026-12-22 20:50 — v2c 多图参考 + 定妆三视图流程（盾徽改为金色飞马）

- 经用户同意上传 3 张宝宝照片（正面 / 3/4 侧脸 / 抬头；qwen-image-3.0 单次最多 3 张参考图）
- 先生成 `00_knight_turnaround.png` 写实角色定妆三视图（正/侧/背）
- 镜 01、03–08 全部动作镜头以三视图为唯一角色参考生成（同一张宝宝脸、同一套盔甲、动作自然）
- `00_knight_portrait.png`、`02_knight_face_closeup.png` 用 3 张照片直接生成，面部更贴近照片宝宝
- 盾徽由狮鹫改为**金色飞马（有翼骏马）**，概念图/文档/审核页/Blender 脚本文本同步更新
- 审核页：`image/storyboard_v2/review.html`；`image/storyboard_v2/` 已 gitignore（仅本地）

## 2026-12-22 21:05 — 安装 Blender 5.3.1，首次实机渲染 v2 关键帧与预览动画

- `winget install BlenderFoundation.Blender` → `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`（5.3.1）
- 脚本实机构建：骑士 + 红龙程序化 3D 模型 → `data/knight_red_dragon_v2.blend`
- 8 张 3D 关键帧静帧：`image/keyframes/v2_shot01_f030.png` … `v2_shot08_f905.png`（拼图 `sheet_v2.jpg`）
- 预览动画：`video/preview_knight_and_red_dragon_v2.mp4`（640×360，960 帧 40s，约 0.2s/帧）
- 修复：Blender 5.x 视频输出需 `media_type='VIDEO'`；碎石缩放 bug；灯光/雾/火焰过曝/尘雾球/镜02·03·07·08 相机
- 实机风格为程序化低模卡通 previz，与概念图写实风格差距大；正式 1280×720 mp4 尚未渲染

## 2026-12-22 21:15 — 红龙/长剑/塔盾三视图 + 写实 3D 路线

- 红龙三视图 `09_dragon_turnaround.png`（参考 input/红龙/0.png）
- 长剑三视图 `10_sword_turnaround.png`、塔盾三视图 `11_shield_turnaround.png`（参考角色三视图，盾面金色飞马）
- 审核页新增「写实 3D 建模素材 · 三视图」板块
- 写实 3D 指南：`docs/REALISTIC_3D_PIPELINE.md`（A 多视图图生3D→Blender绑定→Cycles；B Blender 内精修；C 手工雕刻/照片建模）

## 2026-12-22 21:40 — 百炼 wan3.0-video 写实成片 + 背景音乐推荐

- 参考图：骑士三视图 / 红龙三视图 / 塔盾三视图（Image 1/2/3）+ 分镜提示词，`bl video ref --model wan3.0-video` 生成 8 镜写实片段（1280×720，4+3+5+7+4+6+5+5s ≈ 39s）
- 成片：`video/knight_red_dragon_bailian_v2.mp4`（39.27s，含占位 BGM `video/bgm_placeholder.wav`）
- 原始片段：`video/bailian_v3d/shot01~08.mp4`；抽帧拼图 `video/bailian_v3d/check/final_sheet.jpg`
- BGM 推荐：`docs/BGM_RECOMMENDATIONS.md`（Cue Sheet + 免版权曲目 Scott Buckley / Kevin MacLeod 等 + AI 配乐提示词 + 换 BGM 命令）

## 2026-12-22 21:55 — Legionnaire 高潮 BGM + 抖音发布文案

- BGM：Scott Buckley《Legionnaire》高潮段 137.6–176.9s（39.3s，CC-BY 4.0）→ `video/bgm_legionnaire_climax.wav`
- 成片：`video/knight_red_dragon_bailian_v2_legionnaire.mp4`（39.27s，原声 0.15 + BGM）
- 署名：`'Legionnaire (Original)' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au`
- 抖音标题/文案/标签/AI 标识/合规：`docs/DOUYIN_POST.md`

## 2026-12-22 22:00 — 抖音 9:16 竖版高燃快切

- 成片：`video/knight_red_dragon_douyin_vertical_15s.mp4`（1080×1920，14.94s，16.9MB）
- 14 段快切（0.8–1.4s/段，按主体裁切）+ 片头标题 + 常驻「AI 生成」角标 + 片尾署名（CC-BY）
- BGM：Legionnaire 161.9s 起 14.94s（高潮+收尾），-14 LUFS
- 脚本：`code/make_vertical_fastcut.py`
