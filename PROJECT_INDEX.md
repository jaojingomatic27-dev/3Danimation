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
| `input/骑士/*.jpg` | 骑士形象参考（4 张宝宝照片；v2 经同意仅上传 `IMG_20261107_111237.jpg` 1 张做图生图参考；未提交到公开仓库） |
| `code/dragon_knight_blender.py` | **《骑士与西方红龙》v2 Blender 脚本**（GOT 写实风、写实宝宝脸五官、四回合 8 镜 960 帧 / 40s / 24fps；v1 见 git 历史） |
| `code/gen_storyboard_images.sh` | v1 百炼 qwen-image-3.0 文生图生成 8 张分镜概念图（bl image generate） |
| `code/make_storyboard_thumbs.py` | 概念图压缩为网页缩略图（`image/storyboard/web/*.jpg`） |
| `code/screenshot_review.py` | Playwright 给审核页截图（本地检查 / 长图） |
| `docs/STORYBOARD.md` | 分镜 / 相机 / 材质 / 灯光规格表 + 审核清单 |
| `code/gen_storyboard_v2_images.sh` | v2 百炼 qwen-image-3.0 文生图/图生图：9 张 GOT 写实概念图（00 与 02 以宝宝照片为参考，经用户同意上传 1 张） |
| `image/storyboard_v2/00_knight_portrait.png` | v2 角色定妆照：写实宝宝脸小骑士（图生图） |
| `image/storyboard_v2/01~08_*.png` | v2 八镜概念图：回合1 爪 / 脸部特写 / 回合2 尾 / 回合3 地面火 / 回合4 起飞 / 回合4 空中火 / 挥剑重创 / 红龙飞跑 |
| `image/storyboard_v2/web/*.jpg` | v2 网页缩略图（9 张） |
| `image/storyboard_v2/review.html` | **v2 分镜审核页（浏览器直接打开）** |
| `image/storyboard_v2/review_screenshot.png` / `review_mobile.png` | v2 审核页整页长图 / 移动端首屏 |
| `image/storyboard/00_knight_design.png` | Q 版宝宝脸小骑士三视图设定（v1 文生图） |
| `image/storyboard/01~07_*.png` | 7 个镜头分镜概念图（2688×1536） |
| `image/storyboard/web/*.jpg` | 网页用缩略图（8 张） |
| `image/storyboard/review.html` | 分镜审核页（本地可直接浏览器打开） |
| `image/storyboard/review_screenshot.png` / `review_mobile.png` | 审核页整页长图 / 移动端首屏截图 |
| `video/` | 动画输出目录（`knight_and_red_dragon.mp4` 等） |
| `CLAUDE.md` | 项目专用规则 |
| `CONTEXT.md` | 建模上下文（续接用摘要） |
| `PROJECT_LOG.md` | 项目日志 |
| `terminal/output.md` | 长回复落盘记录 |
