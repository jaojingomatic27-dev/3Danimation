## 2026-12-22 20:05 — AI 大模型 + Blender 动画问答

### 1. 大模型调用 Blender 做动画是真的

大模型（Claude、GPT 等）本身不渲染动画，而是当"导演/程序员"，Blender 当"执行器"。常见三种实现：

| 方式 | 原理 | 适合 |
|------|------|------|
| 脚本模式 | LLM 写 Python（`bpy` 库）→ `blender --background --python make.py` 无界面执行，设关键帧、相机、材质，输出 mp4 / PNG 序列 | 批量、可复现、无人值守（最常用） |
| MCP / 插件模式 | Blender 装 MCP 插件（如 blender-mcp），开本地 socket；Claude 通过 MCP 工具实时建模型、设关键帧、截图回传让模型"看" | 交互式、边聊边改 |
| AI 生成模型 → Blender | 文/图生 3D（Tripo、Meshy、混元3D、TRELLIS 等）出模型，再导入 Blender 做骨骼/关键帧 | 角色、复杂物体 |

注意区分：Sora / 可灵 / 万相 / Veo 这类"AI 视频大模型"是直接生成视频，不经过 Blender。

### 2. 账号 / 费用 / 开源

- **不需要账号**：blender.org 下载即用，可离线运行
- **免费**：个人、商用均免费
- **开源**：是，GPL v2+ 许可证，源码公开
- 可选付费项：Blender Studio 订阅（教程/资产）、第三方 AI 服务（Meshy/Tripo 等有免费额度 + 付费档）

### 3. 本机现状

- 本机未安装 Blender（PATH、Program Files、Local Programs 均未找到）
- 免费安装：`winget install BlenderFoundation.Blender` 或官网下载
- 项目现状：已有 hook.stl、half_pipe、half_pipe_slotted、hook_with_box.stl，纯 Python 生成 STL 路线
