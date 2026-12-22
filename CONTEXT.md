# 3Danimation — 建模上下文（续接用）

> 用于在新会话里快速恢复 3D 建模项目背景。原对话记录不在本机，以下内容根据项目文件整理。

## 项目目标

生成/分析 3D 模型并输出 STL 文件（壁挂钩子、半圆管、带扎带槽半圆管、钩子挂载盒）。

## 已有模型与参数

| 文件 | 说明 / 关键尺寸 |
|------|----------------|
| `input/hook.stl` | 原始壁挂钩子模型，180×80×63 mm（X 范围约 80–260） |
| `data/half_pipe.stl` | 半圆管：外径 40、内径 35、长 50 mm（`generate_half_pipe.py`） |
| `data/half_pipe_slotted.stl` | 带扎带槽半圆管：内径 15、壁厚 6（外径 27）、长 60 mm；2 条槽宽 3、深 1 mm，距两端 10 mm（`generate_half_pipe_slotted.py`） |
| `data/hook_with_box.stl` | 钩子 + 挂载盒：盒 200×100×30 mm，XY 居中 (170,150)，底面 Z=63；底部卡槽 X 80–260、Y 152–178、深 8 mm（`generate_hook_box.py`） |

## 脚本

| 脚本 | 用途 |
|------|------|
| `code/analyze_hook.py` | 读取 hook.stl 的结构 / 包围盒 / 三角面统计 |
| `code/analyze_hook2.py` | hook.stl 详细几何截面分析（YZ 截面，mid_x=170） |
| `code/generate_half_pipe.py` | 生成半圆管 STL |
| `code/generate_half_pipe_slotted.py` | 生成带扎带槽半圆管 STL |
| `code/generate_hook_box.py` | 在 hook 顶部生成挂载盒 + 底部卡槽，合并输出 |
| `code/verify_hook_box.py` | 验证 hook_with_box.stl |

运行：`python code\<脚本名>.py`（依赖 Python 3 + numpy；STL 读写由脚本内 struct 自行实现）。

## 历史

- 原位于 `C:\AI\knowledge-base\3d`（2026-07-14 首次进入 knowledge-base 仓库）
- 2026-12-22 独立为 `C:\AI\3Danimation`，新建 GitHub 仓库：
  https://github.com/jaojingomatic27-dev/3Danimation
- 脚本绝对路径已统一更新为 `C:\AI\3Danimation\...`

## 续接方式

- 新会话直接从以下需求继续即可：调整尺寸参数、新增模型、验证 STL 等
- 相关参数集中在各生成脚本顶部的常量块中

## 动画分支：《骑士与西方红龙》（2026-12-22 起）

- 需求：根据 `input/红龙 骑士与西方红龙.txt` 生成关键帧/分镜图片、相机、材质；用户审核通过后安装 Blender 后台无界面批量渲染 mp4
- 角色设定：**Q 版宝宝脸小骑士**（来自 `input/骑士/` 宝宝照片特征，仅文字描述、未上传原图）vs **西方红龙**（参考 `input/红龙/0.png`）
- 规格文档：`docs/STORYBOARD.md`；审核页：`image/storyboard/review.html`（整页长图 `review_screenshot.png`）
- 概念图：`image/storyboard/00~07_*.png`（阿里云百炼 qwen-image-3.0 文生图，8 张）
- Blender 脚本：`code/dragon_knight_blender.py`（EEVEE，1280×720，24fps，720 帧 = 30s，7 镜；`--stills` 出关键帧静帧、`--preview` 快速预览、`--shots` 单镜、`--no-render` 只存 .blend、`--cycles` 备用）
- 状态：**等待用户审核分镜**；本机尚未安装 Blender，脚本尚未实机运行验证，审核后先跑 `--stills` 检查造型再修正
- 镜头时间线（v1）：01 1–96 龙爪压顶 / 02 97–192 单膝跪地 / 03 193–276 红龙蓄力 / 04 277–384 烈焰龙息 / 05 385–480 掀盾狂奔 / 06 481–624 踏尾腾空 / 07 625–720 逆鳞一击

### v2 改版（2026-12-22 20:20 起）：《权力的游戏》写实风 · 四回合 · 40s · 8 镜

- 用户要求：① 电视剧《权力的游戏》风格 ② 骑士着装不变但脸改写实、越像照片里的宝宝越好 ③ 四个回合：1 爪（特写）2 尾巴（中景）3 在地上用火焰（摄影机 360° 旋转）4 飞起来用火焰攻击（全景）④ 龙喷火时骑士要在龙的对面用盾牌奋力挡住 ⑤ 最后骑士挥剑重创红龙，红龙飞跑
- 用户同意上传 1 张宝宝照片 `input/骑士/IMG_20261107_111237.jpg` 到阿里云百炼做图生图参考（仅此 1 张，临时存储约 48h）→ 00 定妆照、02 脸部特写
- v2 概念图：`image/storyboard_v2/00~08_*.png`（9 张）；审核页 `image/storyboard_v2/review.html`（整页长图 `review_screenshot.png`）
- v2 规格：`docs/STORYBOARD.md`（40.0s / 960 帧 / 24fps，8 镜：01 回合1 爪 4.0s / 02 写实脸部特写 3.0s / 03 回合2 尾 5.0s / 04 回合3 地面火 360° 环绕 7.0s / 05 回合4 起飞 4.0s / 06 回合4 空中火全景 6.0s / 07 挥剑重创 5.5s / 08 红龙飞跑 5.5s）
- v2 Blender 脚本已覆盖写入 `code/dragon_knight_blender.py`（红龙根节点 DX=2.5 右移；`--stills` 输出 `image/keyframes/v2_shot*.png`；整片输出 `video/knight_and_red_dragon_v2.mp4`；.blend 存 `data/knight_red_dragon_v2.blend`）；仍**未实机运行**，装 Blender 后先 `--stills` 验证
- v2b/v2c 修订（20:45）：用户追加要求 → ① 多上传照片让骑士更写实 ② 先生成定妆三视图，其他动作镜头都根据三视图生成、动作自然 ③ **盾徽是一匹飞马（金色有翼骏马）**，不是狮鹫
  - 共上传 3 张宝宝照片（正面 111237 / 3/4 侧脸 111229 / 抬头 111240；qwen-image-3.0 每次最多 3 张参考图，4 张会报 HTTP 400 InvalidParameter）
  - `00_knight_turnaround.png` 定妆三视图（正/侧/背，灰棚）→ 镜 01、03–08 全部 `bl image edit --image turnaround` 生成，脸、盔甲、飞马盾徽一致；`00_knight_portrait.png`、`02_knight_face_closeup.png` 用 3 张照片直接生成
  - 脚本 `code/dragon_knight_blender.py` 内注释/文本已把“狮鹫”改为“飞马”（盾徽几何仍为简化金饰，如需更像飞马可在 Blender 里再雕）
- 状态更新（21:05）：**已安装 Blender 5.3.1 并实机运行**
  - Blender 路径 `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`（5.3.1）；`winget install BlenderFoundation.Blender`
  - 实机产出：`data/knight_red_dragon_v2.blend`（骑士+红龙程序化 3D 模型与动画）、`image/keyframes/v2_shot*.png`（8 张 3D 静帧）、`video/preview_knight_and_red_dragon_v2.mp4`（640×360 预览 40s）
  - Blender 5.x 视频输出需 `image_settings.media_type='VIDEO'` 再设 `file_format='FFMPEG'`（已修入脚本）
  - 实机 3D 为程序化低模卡通 previz（大头 Q 版骑士、圆胖红龙、球链火焰/尾巴），与概念图写实风格差距大；写实 3D 需外部高精度模型/贴图
  - 正式 1280×720 成片命令：`blender --background --python code\dragon_knight_blender.py` → `video/knight_and_red_dragon_v2.mp4`（未运行，约 0.2s/帧@640×360 预览，正式更慢）


## 写实 3D 素材与路线（2026-12-22 21:15）

- 新增三视图（均在 `image/storyboard_v2/`，本地 gitignore）：`09_dragon_turnaround.png`（参考 `input/红龙/0.png`）、`10_sword_turnaround.png`、`11_shield_turnaround.png`（参考角色三视图）
- 写实 3D 路线文档：`docs/REALISTIC_3D_PIPELINE.md`（路线 A：多视图图生3D + Blender 整理 + Cycles；路线 B：Blender 内精修现有程序化模型；路线 C：手工雕刻/照片建模）
- 硬件：RTX 2070 Max-Q 8GB、16GB 内存、1.5TB 磁盘；Blender 5.3.1 已装
- 等待用户选择路线（A 云服务需用户导出 FBX/GLB 或 API Key；A 本地开源可由我尝试安装 Hunyuan3D/TRELLIS；B 我可直接在 .blend 上做）


## 百炼写实视频成片 + BGM（2026-12-22 21:40）

- 用 `bl video ref --model wan3.0-video`（reference-to-video 多主体参考）按分镜 + 三视图生成写实视频：Image 1 = `00_knight_turnaround.png`（骑士）、Image 2 = `09_dragon_turnaround.png`（红龙）、Image 3 = `11_shield_turnaround.png`（塔盾）
- 8 个片段在 `video/bailian_v3d/shot01~08.mp4`（1280×720 30fps h264+aac，时长 4.04/3.02/5.04/7.04/4.04/6.04/5.04/5.04s，共 39.3s）；shot08 首次失败后重试成功；脚本 `code/gen_bailian_videos.sh`（含 09 道具空镜备用，未生成）
- 写实效果极佳（宝宝脸写实还原、飞马盾徽、四回合打斗、360° 环绕、空中瀑布烈焰、跃起劈砍、红龙飞向群山）
- 占位 BGM：`code/make_bgm_placeholder.py` 合成 `video/bgm_placeholder.wav`（原创无版权，低音 drone + 心跳 + 弦乐 ostinato + 太鼓 + 火焰噼啪 + 呼啸 + 高潮合唱 + 镜07 留白 0.45s→剑鸣→重击 + 渐弱收尾）
- 成片：`video/knight_red_dragon_bailian_v2.mp4`（39.27s，56.6MB，1280×720，混入 BGM 与原声 0.40）；`code/assemble_bailian_video.py` 支持 `--bgm <mp3>` 换音乐
- BGM 推荐文档：`docs/BGM_RECOMMENDATIONS.md`（Cue Sheet + Scott Buckley/Kevin MacLeod/YouTube Audio Library 等免版权曲目 + AI 音乐提示词 + SFX 建议）
- `video/bailian_v3d/`、`video/*.wav`、`video/*.mp4` 已 gitignore


## Douyin 版：Legionnaire 高潮 BGM + 发布文案（2026-12-22 21:55）

- 按用户要求下载 Scott Buckley《Legionnaire》（官网 mp3：https://www.scottbuckley.com.au/wp-content/audio/sb_legionnaire.mp3 ，3:04，CC-BY 4.0）到 `assets/music/`（gitignore）
- 响度分析后截取高潮段 137.6s–176.9s（39.3s，含结尾收束），淡入 0.6s / 淡出 2.2s / loudnorm -14 LUFS → `video/bgm_legionnaire_climax.wav`
- 重新混音：`python code/assemble_bailian_video.py --bgm video/bgm_legionnaire_climax.wav --orig-gain 0.15 --out .../knight_red_dragon_bailian_v2_legionnaire.mp4`（新增 --out 参数；原声 0.15 + BGM）
- 成片：`video/knight_red_dragon_bailian_v2_legionnaire.mp4`（39.27s，56.6MB，1280×720，音频均值 -16.2dB 峰值 -4.0dB）
- 署名（CC-BY 4.0 必填）：`'Legionnaire (Original)' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au`
- 抖音文案：`docs/DOUYIN_POST.md`（标题、描述 A/B/C、置顶评论、话题标签、AI 生成标识、肖像隐私、合集规划）


## 抖音 9:16 竖版高燃快切（2026-12-22 22:00）

- `code/make_vertical_fastcut.py`：从 `video/bailian_v3d/shot01~08.mp4` 取 14 段精选镜头（每段 0.8–1.4s，按主体选裁切中心 cx 520–640，crop 405×720 → 1080×1920 lanczos，30fps），最后一段定格 0.7s 淡出，总长 14.94s
- 叠加文字（Pillow 生成 PNG，ffmpeg overlay，msyhbd.ttc/msyh.ttc）：片头「宝宝骑士 VS 西方红龙 / 四回合·权游风写实短片」（0.08–2.35s）、常驻「AI 生成」角标、片尾「宝宝骑士与西方红龙」+ BGM CC-BY 署名 + 「画面由 AI 生成·剧本分镜原创」（11.6s–结尾）
- BGM：Legionnaire 161.9s 起 14.94s（高潮+收尾），淡入 0.35s / 淡出 1.5s / loudnorm -14 LUFS / 44.1kHz；实测平均 -16.6dB 峰值 -5.5dB
- 输出：`video/knight_red_dragon_douyin_vertical_15s.mp4`（1080×1920，30fps，14.94s，16.9MB）；抽帧拼图 `video/vertical/check/vertical_sheet.jpg`
