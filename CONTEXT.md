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
