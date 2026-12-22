#!/usr/bin/env bash
# v2c 第 2 步：以角色定妆三视图为唯一角色参考，生成全部动作镜头（人物一致 + 动作自然）
# 输出：image/storyboard_v2/photo_ref/01,03,04,05,06,07,08_*.png
set -u
export BAILIAN_CALLER_TYPE=script
export BAILIAN_CALLER_NAME=claude-code
export NO_COLOR=1

OUT="C:/AI/3Danimation/image/storyboard_v2/photo_ref"
mkdir -p "$OUT"
TURN="C:/AI/3Danimation/image/storyboard_v2/photo_ref/00_knight_turnaround.png"

NEG="卡通、Q版、3D动画、皮克斯风格、插画、二次元、夸张比例、玩具感、文字、水印、logo、低质量、模糊、多余肢体、畸形、僵硬姿势、关节扭转错误、改变角色长相、改变盔甲或盾牌纹章、缺少盾牌或长剑"

STYLE="《权力的游戏》电视剧风格，写实电影剧照质感，暗黑奇幻中世纪，低饱和冷灰色调，阴郁浓雾与烟尘，飞散火星，电影级体积光，胶片颗粒，16:9宽银幕"
SCENE="焦黑的火山岩遗迹废墟，地面裂缝透出暗红熔岩微光，大雾弥漫，火星飞舞"
KNIGHT="严格保持参考图中写实宝宝脸小骑士的同一角色形象（相同的圆脸宝宝面容、黑色短发刘海、做旧银灰板甲与暗金镶边、掀起的钢盔、金色飞马纹章（一匹展开双翼的骏马）塔盾、中世纪长剑、破旧暗红披风）"
NAT="人物动作自然舒展、符合人体力学与重心转移，有蓄势与跟随动作，披风、头发与火星随动作自然飘动，不要僵硬摆拍"
DRAGON="写实风格的西方红龙，体型如山：暗红色厚重鳞片带伤痕污渍、米黄色腹甲、巨大的橙红色蝙蝠翼膜、灰褐色弯角、金色竖瞳、四足黑色利爪、带背棘的长尾"

edit1() {
  local prefix="$1"
  local prompt="$2"
  echo "=== edit(turnaround ref) $prefix ==="
  if bl image edit --model qwen-image-3.0 --image "$TURN" --size 16:9 --watermark false --prompt-extend false \
      --negative-prompt "$NEG" --out-dir "$OUT" --out-prefix "$prefix" --prompt "$prompt"; then
    echo "OK $prefix"
  else
    echo "FAIL $prefix"
  fi
}

edit1 "01_round1_claw_closeup" "${KNIGHT}。${STYLE}。${SCENE}。电影大特写镜头：一只巨石般巨大的暗红色龙爪从画面右上方重重砸在焦黑火山岩地面，岩石碎裂崩飞、尘土与火星四溅，巨大阴影笼罩画面；画面左下角，小骑士举着塔盾屈膝侧身、重心后压抵御冲击波，披风与刘海被气浪掀向身后。${NAT}。"

edit1 "03_round2_tail_medium" "${KNIGHT}。${STYLE}。${SCENE}。电影中景镜头：${DRAGON}的巨尾如攻城锤般横扫而过，小骑士双脚前后开立、身体前倾压低重心、双臂交叉死死举起塔盾硬挡，龙尾砸在盾牌上爆出一团火星，骑士被巨力震得向后滑退、脚下扬起尘土，披风被风压扯向身后。${NAT}。"

edit1 "04_round3_ground_fire" "${KNIGHT}。${STYLE}。${SCENE}。电影中远景低机位镜头：${DRAGON}四足伏在地面，张开巨口喷出汹涌的锥形烈焰；站在红龙正对面的小骑士把塔盾死死插在身前，弓步沉腰、肩膀顶住盾背奋力顶住火焰，火焰撞击盾面后向两侧与上方炸开，盾牌被烧得通红发光，地面被火海铺满。${NAT}。"

edit1 "05_round4_takeoff_wide" "${KNIGHT}。${STYLE}。${SCENE}。广角仰拍全景：${DRAGON}展开巨大的橙红色翼膜奋力振翅腾空而起，翼下卷起滚滚烟尘与火星，庞大身躯遮住阴暗的天空；画面下方地面上，小骑士举着塔盾微微后仰、抬头仰望空中的红龙，披风被翼风掀起。${NAT}。"

edit1 "06_round4_aerial_fire_wide" "${KNIGHT}。${STYLE}。${SCENE}。大远景全景：${DRAGON}高飞在浓烟密布的天空中，从口中喷下瀑布般的炽热烈焰直冲地面；地面上小骑士站在红龙正下方，双腿分开稳扎马步、将烧得通红的塔盾举过头顶奋力挡住冲天火焰，火焰如瀑布般沿盾牌四周炸开、铺满地面，火光映亮整片废墟。${NAT}。"

edit1 "07_knight_sword_strike" "${KNIGHT}。${STYLE}。${SCENE}。电影中景动作镜头，定格瞬间：小骑士腾空跃起，身体舒展、腰部发力带动双臂挥动中世纪长剑划出一道银色弧光，剑刃狠狠劈入红龙颈侧的暗红鳞片，鳞片碎裂，灼热火星与黑色龙血迸溅；红龙吃痛仰头张开巨口咆哮，双翼半张；披风在身后剧烈翻卷。${NAT}。"

edit1 "08_dragon_flees_wide" "${KNIGHT}。${STYLE}。${SCENE}。大远景全景：受伤的红龙振翅高飞，颈侧伤口冒着烟与火星，拖着受伤的躯体向远处阴云密布、浓烟滚滚的群山飞去；前景焦黑山坡上，小骑士背对镜头自然站立、双肩微沉，盾牌与盔甲冒着青烟，长剑剑尖拄地，抬头目送红龙飞走，披风在风中轻轻摆动。${NAT}。"

echo "=== done ==="
ls -la "$OUT"
