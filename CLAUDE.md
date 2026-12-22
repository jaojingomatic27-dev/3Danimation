# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

> 本文件是独立项目 `C:\AI\3Danimation` 的项目规则，补充全局 `C:\Users\Jing\.claude\CLAUDE.md`，不得与其冲突。

## 项目用途

生成和分析 3D 模型文件（STL 格式）：壁挂钩子、半圆管、钩子挂载盒等。

## 目录结构

| 目录 | 用途 |
|------|------|
| `input/` | 原始输入模型（`hook.stl`） |
| `code/` | Python 生成与分析脚本 |
| `data/` | 生成的 STL 输出 |
| `image/` | 渲染预览图（预留） |

## 常用命令

```powershell
python code\generate_half_pipe.py           # 生成半圆管 STL
python code\generate_half_pipe_slotted.py   # 生成带扎带槽半圆管 STL
python code\generate_hook_box.py            # 生成钩子+挂载盒组合 STL
python code\verify_hook_box.py              # 验证组合 STL
python code\analyze_hook.py                 # 分析 hook.stl 结构
python code\analyze_hook2.py                # hook.stl 详细几何截面分析
```

## 约定

- 脚本使用绝对路径 `C:\AI\3Danimation\...`
- 新增脚本放 `code/`，输出 STL 放 `data/`，原始模型放 `input/`
- 新增/删除文件后更新 `PROJECT_INDEX.md`；重要操作后更新 `PROJECT_LOG.md`
