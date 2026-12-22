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
- 镜头时间线：01 1–96 龙爪压顶 / 02 97–192 单膝跪地 / 03 193–276 红龙蓄力 / 04 277–384 烈焰龙息 / 05 385–480 掀盾狂奔 / 06 481–624 踏尾腾空 / 07 625–720 逆鳞一击
