# PROJECT_LOG — C:\AI\3Danimation

## [2026-12-22 20:10] v20261222-20 《骑士与西方红龙》分镜概念图 + 相机/材质方案 + Blender 渲染脚本

- **输入命令**: "根据脚本 C:\AI\3Danimation\input\红龙 骑士与西方红龙.txt 生成 关键帧或者分镜图片、相机和材质；我审核通过后 下载blender 然后用 blender 批量运行、可在后台无界面运行，直接输出 mp4；骑士形象 见图片 input\骑士；红龙形象 见图片 input\红龙"
- **PROJECT_INDEX 变更**: 新增 `docs/`、`video/`、`terminal/` 目录说明；新增 Blender 脚本、文生图脚本、规格文档、8 张分镜概念图、审核页等条目
- **关键发现**:
  1. `input\骑士` 为 4 张宝宝照片 → 经确认采用 **Q 版宝宝脸小骑士** 设定；**未上传任何宝宝照片**，仅用文字描述形象特征调用文生图
  2. 生图走阿里云百炼 `bl image generate`（qwen-image-3.0，16:9，2688×1536，去水印），共 8 张：`00_knight_design` + `01~07` 分镜概念图；用户已同意（可能少量计费）
  3. `bl` 会话中自动从 2.20.0 升级到 2.26.0；Artifact 发布被拒（无 claude.ai 登录），改用本地 `image/storyboard/review.html`
  4. 本机尚未安装 Blender → `code/dragon_knight_blender.py` 仅通过 `py_compile` 语法检查，**未实机运行**；审核通过后装 Blender 先跑 `--stills` 验证
  5. 脚本设计：EEVEE / 1280×720 / 24fps / 720 帧 = 30.0s；7 镜与分镜脚本一一对应；程序化建模（骑士 ~55 部件、红龙 ~120 部件、环境/火焰/火花/碎石）+ 逐帧相机路径 + 材质自发光/灯光关键帧 + exposure 渐黑
- **生成/修改的文件**:
  | 文件 | 说明 |
  |------|------|
  | `code/dragon_knight_blender.py` | Blender 程序化建模 + 动画 + 后台渲染脚本（`--stills` / `--preview` / `--shots` / `--no-render` / `--cycles` / `--out`） |
  | `code/gen_storyboard_images.sh` | `bl image generate` 批量生成 8 张概念图 |
  | `code/make_storyboard_thumbs.py` | 概念图 → `image/storyboard/web/*.jpg` 缩略图 |
  | `code/screenshot_review.py` | Playwright 截取审核页长图 + 移动端首屏，检查横向溢出 |
  | `image/storyboard/00_knight_design.png` ~ `07_strike_sparks.png` | 8 张分镜/设定概念图 |
  | `image/storyboard/web/*.jpg` | 8 张网页缩略图 |
  | `image/storyboard/review.html` | 本地分镜审核页（火山暗色主题，时间轴 + 7 镜卡片 + 材质/灯光总表 + 审核清单） |
  | `image/storyboard/review_screenshot.png` / `review_mobile.png` | 审核页长图 / 移动端截图 |
  | `docs/STORYBOARD.md` | 分镜/相机/材质/灯光规格表 + 运行步骤 + 审核确认项 |
  | `CONTEXT.md` | 新增“动画分支”续接上下文 |
  | `PROJECT_INDEX.md` | 新增文件与目录条目 |
  | `PROJECT_LOG.md` | 本条目 |
  | `terminal/output.md` | 上一轮“AI+Blender 动画问答”落盘（未提交状态一并纳入） |

## [2026-12-22 19:45] 新增续接上下文 CONTEXT.md

- **输入命令**: "我现在要在C:\AI\3Danimation 里继续之前关于3d建模的的对话"（`claude -c` 提示 No conversation found）
- **PROJECT_INDEX 变更**: 新增 `CONTEXT.md`
- **关键发现**:
  1. 本机 `~/.claude/projects` 下没有旧的 3D 建模会话（原对话不在本机）
  2. `claude -c` 只能继续当前文件夹已有会话；新文件夹首次需运行 `claude`
  3. 根据现有脚本与 `PROJECT_INDEX.md` 整理模型参数与历史到 `CONTEXT.md`
- **生成/修改的文件**:
  | 文件 | 说明 |
  |------|------|
  | `CONTEXT.md` | 建模上下文摘要（模型尺寸/脚本/历史/续接方式） |
  | `PROJECT_INDEX.md` | 新增 CONTEXT.md 条目 |
  | `PROJECT_LOG.md` | 本条目 |

## [2026-12-22 19:35] 从 knowledge-base 独立为项目

- **输入命令**: "C:\AI\knowledge-base\3d 把这个文件夹里的内容和项目 单独独立出一个项目 项目文件夹 C:\AI\3Danimation ..."
- **PROJECT_INDEX 变更**: 标注项目根目录与 GitHub 地址；新增 `CLAUDE.md`、`PROJECT_LOG.md` 条目
- **关键发现**:
  1. 原 `C:\AI\knowledge-base\3d` 独立为 `C:\AI\3Danimation`
  2. 6 个 Python 脚本中的 `C:\AI\knowledge-base\3d` 绝对路径更新为 `C:\AI\3Danimation`
  3. 新建独立 git 仓库并推送 GitHub `jaojingomatic27-dev/3Danimation`（PUBLIC）
- **生成/修改的文件**:
  | 文件 | 说明 |
  |------|------|
  | `code/*.py` | 绝对路径更新 |
  | `CLAUDE.md` | 新建项目规则 |
  | `PROJECT_INDEX.md` | 更新根目录与文件条目 |
  | `PROJECT_LOG.md` | 本条目 |
  | `.gitignore` | 新建 |
