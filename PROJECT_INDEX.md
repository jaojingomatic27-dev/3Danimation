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
| `image/` | 渲染预览图（`image/storyboard/` 分镜概念图与审核页；`image/keyframes/` Blender 关键帧静帧） |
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
| `input/骑士/*.jpg` | 骑士形象参考（4 张宝宝照片，仅作特征参考，不上传） |
| `code/dragon_knight_blender.py` | **《骑士与西方红龙》Blender 程序化建模 + 关键帧动画 + 批量无界面渲染脚本**（7 镜 720 帧 / 30s / 24fps） |
| `code/gen_storyboard_images.sh` | 百炼 qwen-image-3.0 文生图生成 8 张分镜概念图（bl image generate） |
| `code/make_storyboard_thumbs.py` | 概念图压缩为网页缩略图（`image/storyboard/web/*.jpg`） |
| `code/screenshot_review.py` | Playwright 给审核页截图（本地检查 / 长图） |
| `docs/STORYBOARD.md` | 分镜 / 相机 / 材质 / 灯光规格表 + 审核清单 |
| `image/storyboard/00_knight_design.png` | Q 版宝宝脸小骑士三视图设定（文生图） |
| `image/storyboard/01~07_*.png` | 7 个镜头分镜概念图（2688×1536） |
| `image/storyboard/web/*.jpg` | 网页用缩略图（8 张） |
| `image/storyboard/review.html` | 分镜审核页（本地可直接浏览器打开） |
| `image/storyboard/review_screenshot.png` / `review_mobile.png` | 审核页整页长图 / 移动端首屏截图 |
| `video/` | 动画输出目录（`knight_and_red_dragon.mp4` 等） |
| `CLAUDE.md` | 项目专用规则 |
| `CONTEXT.md` | 建模上下文（续接用摘要） |
| `PROJECT_LOG.md` | 项目日志 |
| `terminal/output.md` | 长回复落盘记录 |
