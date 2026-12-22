# 3D — 项目索引

> 项目根目录：`C:\AI\3Danimation`
> GitHub: https://github.com/jaojingomatic27-dev/3Danimation

生成各种 3D 模型文件（STL 等格式）。

## 目录结构

| 目录 | 说明 |
|------|------|
| `input/` | 原始输入模型（`hook.stl`）与动画素材（分镜脚本 txt、红龙参考图、骑士参考照片） |
| `code/` | 生成脚本 / Blender 动画脚本 |
| `data/` | 输出 STL 文件 / .blend 工程 |
| `image/` | 渲染预览图（`image/storyboard/` v1 概念图与审核页；`image/storyboard_v2/` v2 GOT 写实分镜概念图与审核页；`image/keyframes/` Blender 关键帧静帧） |
| `video/` | 动画输出 mp4 |
| `docs/` | 规格文档（分镜/相机/材质） |
| `terminal/` | 长输出落盘 |

## 文件清单

| 文件 | 说明 |
|------|------|
| `code/generate_half_pipe.py` | 半圆管 STL 生成器 |
| `code/generate_half_pipe_slotted.py` | 带扎带槽半圆管 STL 生成器 |
| `data/half_pipe.stl` | 半圆管 STL（OD=40mm, ID=35mm, L=50mm） |
| `data/half_pipe_slotted.stl` | 带扎带槽半圆管 STL（ID=15mm, wall=6mm, L=60mm） |
| `input/hook.stl` | 原始壁挂钩子模型（180×80×63mm） |
| `data/hook_with_box.stl` | 钩子+挂载盒子组合（200×100×30mm 盒子，底部开槽卡在钩子顶部） |
| `code/analyze_hook.py` | hook.stl 结构分析脚本 |
| `code/analyze_hook2.py` | hook.stl 详细几何截面分析脚本 |
| `code/generate_hook_box.py` | 钩子+盒子组合 STL 生成器 |
| `code/verify_hook_box.py` | hook_with_box.stl 验证脚本 |
| `input/红龙 骑士与西方红龙.txt` | 30 秒分镜脚本（7 镜） |
| `input/红龙/0.png` | 西方红龙形象参考图 |
| `input/骑士/*.jpg` | 骑士形象参考（4 张宝宝照片；v2 经用户同意上传其中 3 张：正面 111237 / 3/4 侧脸 111229 / 抬头 111240 做图生图参考；未提交到公开仓库） |
| `code/dragon_knight_blender.py` | **《骑士与西方红龙》v2 Blender 脚本**（GOT 写实风、写实宝宝脸五官、四回合 8 镜 960 帧 / 40s / 24fps；v1 见 git 历史） |
| `code/gen_storyboard_images.sh` | v1 百炼 qwen-image-3.0 文生图生成 8 张分镜概念图（bl image generate） |
| `code/make_storyboard_thumbs.py` | 概念图压缩为网页缩略图（`image/storyboard/web/*.jpg`） |
| `code/screenshot_review.py` | Playwright 给审核页截图（本地检查 / 长图） |
| `docs/STORYBOARD.md` | 分镜 / 相机 / 材质 / 灯光规格表 + 审核清单 |
| `docs/REALISTIC_3D_PIPELINE.md` | **写实 3D 制作路线**（三视图→图生3D→Blender 绑定/材质→Cycles 渲染；三条路线 + 最小落地计划） |
| `docs/DOUYIN_POST.md` | **抖音发布文案**：标题备选、描述文案、话题标签、Scott Buckley 署名格式、AI 标识与合规提醒、合集规划 |
| `docs/BGM_RECOMMENDATIONS.md` | **背景音乐推荐**：按镜头的配乐提示表 + 免版权曲目（Scott Buckley / Kevin MacLeod 等）+ AI 生成配乐提示词 + 换 BGM 方法 |
| `code/gen_bailian_videos.sh` | 百炼 `bl video ref`（wan3.0-video）按分镜 + 三视图生成 8 个视频片段（+09 道具空镜） |
| `code/make_bgm_placeholder.py` | 合成 39s 原创占位 BGM（无版权风险，镜07 留白+剑鸣）→ `video/bgm_placeholder.wav` |
| `code/assemble_bailian_video.py` | 拼接 8 片段 + 混入 BGM → `video/knight_red_dragon_bailian_v2.mp4`（`--bgm`/`--orig-gain`/`--out`） |
| `code/make_vertical_fastcut.py` | **抖音 9:16 竖版高燃快切**：14 段裁切快切 + 标题/片尾/AI 生成角标（Pillow）+ Legionnaire 高潮收尾 BGM → `video/knight_red_dragon_douyin_vertical_15s.mp4` |
| `code/gen_storyboard_v2_images.sh` | v2 初版概念图脚本（9 张，00/02 用 1 张宝宝照片图生图；已由 v2c 取代） |
| `code/gen_storyboard_v2b_edits.sh` | v2b：3 张宝宝照片多图参考 → 定妆照 `00_knight_portrait.png` + 脸部特写 `02_knight_face_closeup.png` |
| `code/gen_storyboard_v2c_turnaround.sh` | v2c 第 1 步：3 张照片 → 写实角色定妆三视图 `00_knight_turnaround.png`（正/侧/背） |
| `code/gen_storyboard_v2c_actions.sh` | v2c 第 2 步：以三视图为唯一角色参考，生成镜 01、03–08 全部动作镜头（人物一致 + 动作自然） |
| `code/gen_assets_3views.sh` | 写实 3D 素材：参考 `input/红龙/0.png` 生成红龙三视图，参考角色三视图生成长剑、塔盾三视图 |
| `image/storyboard_v2/00_knight_turnaround.png` | **v2 角色定妆三视图**（正/侧/背，3 张宝宝照片图生图；动作镜头的角色参考基准） |
| `image/storyboard_v2/00_knight_portrait.png` | v2 角色定妆照：写实宝宝脸小骑士（3 张照片参考，盾徽金色飞马） |
| `image/storyboard_v2/01~08_*.png` | v2 八镜概念图（均以定妆三视图为角色参考生成；盾徽金色飞马）：回合1 爪 / 脸部特写 / 回合2 尾 / 回合3 地面火 / 回合4 起飞 / 回合4 空中火 / 挥剑重创 / 红龙飞跑 |
| `image/storyboard_v2/09_dragon_turnaround.png` | **红龙三视图**（参考 `input/红龙/0.png`，正/侧/背） |
| `image/storyboard_v2/10_sword_turnaround.png` | **长剑三视图**（正面 / 侧面 / 剑柄细节） |
| `image/storyboard_v2/11_shield_turnaround.png` | **塔盾三视图**（正面金色飞马 / 侧面 / 背面木纹皮带） |
| `image/storyboard_v2/web/*.jpg` | v2 网页缩略图（13 张） |
| `image/storyboard_v2/review.html` | **v2 分镜审核页（浏览器直接打开）** |
| `image/storyboard_v2/review_screenshot.png` / `review_mobile.png` | v2 审核页整页长图 / 移动端首屏 |
| `image/storyboard/` | v1：Q 版宝宝脸小骑士三视图设定与 7 镜概念图、审核页（30s） |
| `image/storyboard_v2/`（本地，已 gitignore） | v2：GOT 写实风 10 张概念图（含定妆三视图）、审核页 `review.html`、整页长图 `review_screenshot.png` |
| `image/storyboard/01~07_*.png` | 7 个镜头分镜概念图（2688×1536） |
| `image/storyboard/web/*.jpg` | 网页用缩略图（8 张） |
| `image/storyboard/review.html` | 分镜审核页（本地可直接浏览器打开） |
| `image/storyboard/review_screenshot.png` / `review_mobile.png` | 审核页整页长图 / 移动端首屏截图 |
| `video/` | 视频输出目录：`knight_red_dragon_douyin_vertical_15s.mp4`（**9:16 竖版高燃快切 14.94s**）、`knight_red_dragon_bailian_v2_legionnaire.mp4`（**写实成片 39s，BGM=Scott Buckley《Legionnaire》高潮段**）、`knight_red_dragon_bailian_v2.mp4`（占位 BGM 版）、`bgm_legionnaire_climax.wav`、`bailian_v3d/shot01~08.mp4` 原始片段、`bgm_placeholder.wav`、`preview_knight_and_red_dragon_v2.mp4`（Blender previz） |
| `image/keyframes/` | Blender 3D 关键帧静帧（`v2_shot01_f030.png` … `v2_shot08_f905.png`） |
| `data/knight_red_dragon_v2.blend` | Blender 5.3.1 生成的 v2 工程（骑士+红龙 3D 模型与动画） |
| `CLAUDE.md` | 项目专用规则 |
| `CONTEXT.md` | 建模上下文（续接用摘要） |
| `PROJECT_LOG.md` | 项目日志 |
| `terminal/output.md` | 长回复落盘记录 |
