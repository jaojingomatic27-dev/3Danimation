#!/usr/bin/env bash
# 用阿里云百炼 wan3.0-video（reference-to-video 多主体参考）按分镜 + 三视图生成 8 个写实视频片段
# 参考图：Image 1 = 骑士三视图，Image 2 = 红龙三视图，Image 3 = 塔盾三视图
# 用法：bash code/gen_bailian_videos.sh [只生成某镜，如 02]
set -u
export BAILIAN_CALLER_TYPE=script
export BAILIAN_CALLER_NAME=claude-code
export NO_COLOR=1

OUT="C:/AI/3Danimation/video/bailian_v3d"
mkdir -p "$OUT"
IMG1="C:/AI/3Danimation/image/storyboard_v2/00_knight_turnaround.png"
IMG2="C:/AI/3Danimation/image/storyboard_v2/09_dragon_turnaround.png"
IMG3="C:/AI/3Danimation/image/storyboard_v2/11_shield_turnaround.png"

STYLE="《权力的游戏》写实电视剧质感，暗黑奇幻中世纪，低饱和冷灰与熔岩橙对比，浓雾烟尘与飞散火星，电影级体积光，胶片颗粒，写实材质。"
KNIGHT="Image 1 中的写实宝宝脸小骑士（圆脸、黑色短发刘海、做旧银灰板甲与暗金镶边、掀起的钢盔、破旧暗红披风、手持长剑）"
DRAGON="Image 2 中的西方红龙（暗红色厚重鳞片、米黄色腹甲、橙红色蝙蝠翼膜、灰褐色弯角、金色竖瞳、四足黑色利爪、带背棘的长尾）"
SHIELD="Image 3 中的塔盾（做旧暗色盾面、暗金包边、金色飞马纹章）"
SCENE="焦黑的火山岩遗迹废墟，地面裂缝透出暗红熔岩微光，大雾弥漫。"
NEG="卡通、Q版、3D动画、玩具感、低质量、模糊、畸形、多余肢体、改变角色长相、改变盾牌纹章、水印、文字、字幕"

gen() {
  local tag="$1"
  local dur="$2"
  local prompt="$3"
  local out="$OUT/shot${tag}.mp4"
  if [ -f "$out" ]; then echo "SKIP shot$tag (exists)"; return; fi
  echo "=== shot$tag (${dur}s) ==="
  if bl video ref --model wan3.0-video --prompt "$prompt" \
      --image "$IMG1" --image "$IMG2" --image "$IMG3" \
      --resolution 720P --ratio 16:9 --duration "$dur" --watermark false \
      --poll-interval 10 --download "$out"; then
    echo "OK shot$tag"
  else
    echo "FAIL shot$tag"
  fi
}

# 01 回合1 龙爪（特写→极速后拉仰拍广角）4s
P01="${STYLE}${SCENE}动作电影镜头：${DRAGON}的巨大龙爪从画面上方重重砸在焦黑火山岩地面上，岩石碎裂崩飞，尘土与火星四溅，巨大阴影笼罩画面；镜头从龙爪特写极速向后拉远成仰拍广角；画面左下角${KNIGHT}双手举起${SHIELD}屈膝侧身、重心后压抵御冲击波，披风与刘海被气浪掀向身后。压迫感强烈，动作自然。"
# 02 脸部写实大特写（缓慢推镜）3s
P02="${STYLE}电影大特写镜头：${KNIGHT}的写实脸部特写，钢盔护面掀起，圆脸、黑色短发刘海、单眼皮黑眼睛、脸颊沾着烟灰，眼神坚定地注视前方；战场火光映在钢盔与肩甲上，火星从脸侧飘过；浅景深，镜头缓慢推近，面部皮肤纹理真实，表情自然。"
# 03 回合2 龙尾（中景）5s
P03="${STYLE}${SCENE}电影中景低机位镜头：${DRAGON}的巨大长尾如攻城锤般从右侧横扫而来，${KNIGHT}双脚前后开立、压低重心、双臂交叉举起${SHIELD}硬挡，龙尾狠狠砸在盾牌上爆出一团火星，骑士被巨力震得向后滑退、脚下扬起尘土，披风被风压扯向身后；镜头随撞击轻微震动。"
# 04 回合3 地面火焰 + 摄影机 360° 环绕 7s
P04="${STYLE}${SCENE}电影中远景镜头：${DRAGON}四足伏在地面张开巨口喷出汹涌的锥形烈焰，站在红龙正对面的${KNIGHT}把${SHIELD}死死顶在身前，弓步沉腰、肩膀顶住盾背奋力顶住火焰，火焰撞击盾面后向两侧与上方炸开，盾牌被烧得通红发光，地面被火海铺满；摄影机围着骑士与红龙匀速 360 度环绕旋转一整圈。"
# 05 回合4 起飞（广角仰拍全景）4s
P05="${STYLE}${SCENE}广角仰拍全景镜头：${DRAGON}展开巨大的橙红色翼膜奋力振翅腾空而起，翼下卷起滚滚烟尘与火星，庞大身躯遮住阴暗天空；画面下方地面上，${KNIGHT}举着${SHIELD}微微后仰、抬头仰望空中的红龙，披风被翼风掀起。"
# 06 回合4 空中火焰攻击（大远景全景）6s
P06="${STYLE}${SCENE}大远景全景镜头：${DRAGON}高飞在浓烟密布的天空中，从口中喷下瀑布般的炽热烈焰直冲地面；地面上${KNIGHT}站在红龙正下方，双腿分开稳扎马步，将烧得通红的${SHIELD}举过头顶奋力挡住冲天火焰，火焰如瀑布般沿盾牌四周炸开铺满地面，火光映亮整片废墟；镜头缓慢推近。"
# 07 骑士挥剑重创红龙（中景动作跟拍）5s
P07="${STYLE}${SCENE}电影中景动作镜头：${KNIGHT}冲刺后腾空跃起，双手挥动中世纪长剑划出一道银色弧光，剑刃狠狠劈入${DRAGON}颈侧的暗红鳞片，鳞片碎裂，灼热火星与黑色龙血迸溅；红龙吃痛仰头张开巨口咆哮，双翼半张，披风在骑士身后剧烈翻卷；跟拍镜头在命中瞬间轻微震动。"
# 08 红龙飞跑（大远景，渐黑）5s
P08="${STYLE}${SCENE}大远景全景镜头：受伤的${DRAGON}振翅高飞，颈侧伤口冒着烟与火星，向远处阴云密布、浓烟滚滚的群山飞去；前景焦黑山坡上，${KNIGHT}背对镜头自然站立、双肩微沉，${SHIELD}与盔甲冒着青烟，长剑剑尖拄地，抬头目送红龙飞走，披风在风中轻轻摆动；镜头缓慢拉远，画面渐暗淡出。"
# 09 盾与剑特写空镜（备用转场，3s）
P09="${STYLE}道具特写镜头：做旧磨损的塔盾与中世纪长剑并排斜靠在焦黑火山岩上，盾面金色飞马纹章清晰，${SHIELD}表面有刀痕与灼烧痕迹，暗金包边铆钉，火星缓缓飘过，浓烟流动，镜头极缓慢推近。"

ONLY="${1:-}"
run() {
  local tag="$1" dur="$2" prompt="$3"
  if [ -n "$ONLY" ] && [ "$ONLY" != "$tag" ]; then return; fi
  gen "$tag" "$dur" "$prompt"
}

run 01 4 "$P01"
run 02 3 "$P02"
run 03 5 "$P03"
run 04 7 "$P04"
run 05 4 "$P05"
run 06 6 "$P06"
run 07 5 "$P07"
run 08 5 "$P08"
run 09 3 "$P09"

echo "=== done ==="
ls -la "$OUT"
