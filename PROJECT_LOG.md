# PROJECT_LOG — C:\AI\3Danimation

## [2026-12-22 20:50] v20261222-20c 多图参考 + 定妆三视图 → 动作镜头；盾徽改为金色飞马

- **输入命令**（用户追加）: "可以多上传几张照片 让骑士的形象更写实"；"可以先生成一个类似定妆照 人物三视图 然后其他动作都根据这个三视图 动作要自然"；"盾上的徽章是一匹飞马"
- **PROJECT_INDEX 变更**: 新增 `gen_storyboard_v2b_edits.sh`、`gen_storyboard_v2c_turnaround.sh`、`gen_storyboard_v2c_actions.sh` 与 `00_knight_turnaround.png` 等条目；标注 `image/storyboard_v2/` 为本地 gitignore
- **关键发现**:
  1. qwen-image-3.0 `bl image edit` 单次最多 3 张参考图（传 4 张报 HTTP 400 InvalidParameter）→ 选用 111237 正面 / 111229 3/4 侧脸 / 111240 抬头 3 张
  2. 新流程：3 张照片 → `00_knight_turnaround.png` 定妆三视图（正/侧/背） + `00_knight_portrait.png` 定妆照 + `02_knight_face_closeup.png` 脸部特写（3 图参考版面部相似度明显更高：单眼皮、婴儿肥脸颊）
  3. 镜 01、03–08 共 7 张动作镜头全部 `bl image edit --image 00_knight_turnaround.png` 生成：同一张宝宝脸、同一套做旧板甲、盾徽金色飞马、动作自然（屈膝压重心、弓步顶盾、跃起劈砍、背对镜头仰望等）
  4. 盾徽由“狮鹫”改为“飞马（金色有翼骏马）”：v2 所有提示词、`code/dragon_knight_blender.py` 文本、`docs/STORYBOARD.md`、`image/storyboard_v2/review.html` 同步替换（v1 历史文件保留）
  5. 审核页 `image/storyboard_v2/review.html` 增加定妆三视图卡片与一致性流程说明；重新截图（整页 1280×13798，移动端 scrollWidth=390）
  6. 公开仓库仅提交代码/文档，`image/storyboard_v2/`（含照片图生图人脸）留在本地
- **生成/修改的文件**:
  | 文件 | 说明 |
  |------|------|
  | `code/gen_storyboard_v2b_edits.sh` | 3 张照片 → 定妆照 + 脸部特写 |
  | `code/gen_storyboard_v2c_turnaround.sh` | 3 张照片 → 定妆三视图 |
  | `code/gen_storyboard_v2c_actions.sh` | 三视图 → 7 张动作镜头（动作自然） |
  | `image/storyboard_v2/*.png`（本地） | 10 张终版概念图（含 `00_knight_turnaround.png`）+ 更新缩略图 / 审核页截图 |
  | `image/storyboard_v2/review.html` | 角色设定区改为三视图 + 定妆照 + 脸部特写；飞马盾徽 |
  | `code/dragon_knight_blender.py` / `docs/STORYBOARD.md` | 飞马盾徽文本同步；流程说明 |
  | `CONTEXT.md` / `PROJECT_INDEX.md` / `terminal/output.md` | 续接上下文与索引更新 |

## [2026-12-22 20:25] v20261222-20b v2 改版：《权力的游戏》写实风 · 写实宝宝脸 · 四回合打斗 · 8 镜 40s

- **输入命令**（用户粘贴）: "电视剧 权力的游戏 风格；骑士着装可以 但骑士的脸要写实风格 越像照片中人物越好；打斗要四个回合 龙分别用 1.爪（特写）2.尾巴（中景）3.在地上用火焰（摄影机360度旋转）4.飞起来用火焰攻击（这时候要用全景）；最后骑士挥出宝剑杀伤红龙 红龙飞跑；红龙用烈焰攻击时 骑士要在龙的对面用盾牌奋力挡住火焰。"
- **PROJECT_INDEX 变更**: 新增 `image/storyboard_v2/`、`code/gen_storyboard_v2_images.sh` 及 9 张 v2 概念图 / 审核页条目；更新 `code/dragon_knight_blender.py` 说明为 v2
- **关键发现**:
  1. 骑士脸写实贴近照片 → 经用户确认，上传 1 张照片 `input/骑士/IMG_20261107_111237.jpg` 到阿里云百炼做 `bl image edit` 图生图参考，生成 `00_knight_portrait` 与 `02_knight_face_closeup`，宝宝面部特征保留度高
  2. 其余 7 张用 `bl image generate` 文生图（GOT 风格统一提示词）；共 9 张 2688×1536
  3. Artifact 在线发布不可用（无 claude.ai 登录）→ 本地审核页 `image/storyboard_v2/review.html`
  4. v2 时间线：40.0s / 960 帧 @24fps；8 镜：01 回合1 爪 4.0s / 02 写实脸部特写 3.0s / 03 回合2 尾 5.0s / 04 回合3 地面火 360° 环绕 7.0s / 05 回合4 起飞 4.0s / 06 回合4 空中火全景 6.0s / 07 挥剑重创 5.5s / 08 红龙飞跑 5.5s
  5. Blender 脚本重写：红龙根节点 DX=2.5 右移；写实五官（眼白/虹膜/瞳孔/高光/眼睑/厚眉/唇/肉感脸颊/烟灰）；相机 DOF（f/2.0 脸部特写）；360° 环绕轨道（中心 (4.9,0)，R=9.8m，绕到龙后自动升高）；地面/空中两套龙息；龙尾击盾火花、剑击火花 + 黑血、伤口余烬；仅 `py_compile` 通过，**仍未实机运行**
  6. 公开仓库提交仍排除 `input/`；`image/storyboard_v2/` 含照片图生图人脸，已加入 `.gitignore` 仅本地保存（自动推送被拦截后改为只提交代码/文档）
- **生成/修改的文件**:
  | 文件 | 说明 |
  |------|------|
  | `code/gen_storyboard_v2_images.sh` | v2 概念图批量生成（2 张图生图 + 7 张文生图） |
  | `code/dragon_knight_blender.py` | 重写为 v2（8 镜 960 帧 40s；输出 `video/knight_and_red_dragon_v2.mp4`、`data/knight_red_dragon_v2.blend`、`image/keyframes/v2_shot*.png`） |
  | `code/make_storyboard_thumbs.py` | 同时处理 storyboard 与 storyboard_v2 |
  | `code/screenshot_review.py` | 参数化子目录（默认 storyboard_v2） |
  | `image/storyboard_v2/00_knight_portrait.png` ~ `08_dragon_flees_wide.png` | 9 张 v2 概念图 |
  | `image/storyboard_v2/web/*.jpg` | 9 张网页缩略图 |
  | `image/storyboard_v2/review.html` | v2 分镜审核页（铁灰+古铜金+熔岩橙主题；四回合条 + 8 镜卡片 + 材质/灯光表） |
  | `image/storyboard_v2/review_screenshot.png` / `review_mobile.png` | 审核页长图 / 移动端首屏（scrollWidth=390 无横向溢出） |
  | `docs/STORYBOARD.md` | 重写为 v2 规格表 |
  | `CONTEXT.md` / `PROJECT_INDEX.md` | 新增 v2 上下文与条目 |
  | `terminal/output.md` | 追加 v2 交付摘要 |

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
