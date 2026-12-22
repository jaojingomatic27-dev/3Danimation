#!/usr/bin/env bash
# v2 分镜概念图：《权力的游戏》写实电视剧风格
# 骑士脸写实、尽量贴近照片中的宝宝（经用户同意，上传 1 张照片 IMG_20261107_111237.jpg 作图生图参考）
# 四回合打斗：1 爪（特写） 2 尾巴（中景） 3 地面火焰（360°环绕） 4 飞起火焰（全景）→ 挥剑重创 → 红龙飞跑
set -u
export BAILIAN_CALLER_TYPE=script
export BAILIAN_CALLER_NAME=claude-code
export NO_COLOR=1

OUT="C:/AI/3Danimation/image/storyboard_v2"
mkdir -p "$OUT"
PHOTO="C:/AI/3Danimation/input/骑士/IMG_20261107_111237.jpg"

STYLE="《权力的游戏》电视剧风格，写实电影剧照质感，暗黑奇幻中世纪，低饱和冷灰色调，阴郁浓雾与烟尘，飞散火星，电影级体积光，胶片颗粒，16:9宽银幕"
KNIGHT="写实风格的小个子中世纪骑士（幼童体型，圆嘟嘟脸颊、红润脸蛋、黑色短发刘海、又大又黑的圆眼睛），身穿做旧磨损的银灰色中世纪重装板甲带暗金色镶边，钢盔护面掀起露出整张脸，左臂举着满是划痕的塔盾（盾面金色飞马纹章），右手持中世纪长剑，身后破旧暗红色披风"
DRAGON="写实风格的西方红龙，体型如山：暗红色厚重鳞片带着伤痕与污渍、米黄色腹甲、巨大的橙红色蝙蝠翼膜、灰褐色弯角、金色竖瞳、四足黑色利爪、带背棘的长尾"
SCENE="焦黑的火山岩遗迹废墟，地面裂缝透出暗红熔岩微光，大雾弥漫，火星飞舞"
NEG="卡通、Q版、3D动画、皮克斯风格、插画、二次元、夸张比例、玩具感、文字、水印、logo、低质量、模糊、多余肢体、畸形"

gen() {
  local prefix="$1"
  local prompt="$2"
  echo "=== generate $prefix ==="
  if bl image generate --model qwen-image-3.0 --size 16:9 --watermark false --prompt-extend false \
      --negative-prompt "$NEG" --out-dir "$OUT" --out-prefix "$prefix" --prompt "$prompt"; then
    echo "OK $prefix"
  else
    echo "FAIL $prefix"
  fi
}

edit_photo() {
  local prefix="$1"
  local prompt="$2"
  echo "=== edit(from photo) $prefix ==="
  if bl image edit --model qwen-image-3.0 --image "$PHOTO" --size 16:9 --watermark false --prompt-extend false \
      --negative-prompt "$NEG" --out-dir "$OUT" --out-prefix "$prefix" --prompt "$prompt"; then
    echo "OK $prefix"
  else
    echo "FAIL $prefix"
  fi
}

# 00 角色定妆照：照片宝宝 -> 写实宝宝脸骑士（保持面部特征）
edit_photo "00_knight_portrait" "把照片中的宝宝变成一位中世纪重装小骑士，写实电影角色定妆照，务必保留照片中宝宝的面部特征与神态：圆嘟嘟的脸颊、红润脸蛋、黑色短发刘海、又大又黑的圆眼睛；身穿做旧磨损的银灰色中世纪板甲，暗金色镶边，肩甲胸甲布满划痕与污渍；钢盔护面掀起露出整张脸；身旁立着一面满是划痕的塔盾（金色飞马纹章），手扶中世纪长剑；身后破旧暗红披风。${STYLE}。${SCENE}。半身肖像构图，人物居中偏左，目光看向镜头。"

# 01 回合1：龙爪（特写）
gen "01_round1_claw_closeup" "${STYLE}。${SCENE}。大特写镜头：一只巨石般巨大的暗红色龙爪从画面右上方重重砸在焦黑火山岩地面，岩石碎裂崩飞、尘土与火星四溅，巨大阴影笼罩画面；画面左下角可见${KNIGHT}举着塔盾被冲击波震得后仰。强烈压迫感。"

# 02 骑士写实脸部特写（照片宝宝面部，保持特征）
edit_photo "02_knight_face_closeup" "电影大特写镜头：把照片中的宝宝变成中世纪重装小骑士，面部写实还原照片中宝宝的长相与神态（圆嘟嘟的脸颊、红润脸蛋、黑色短发刘海、又大又黑的圆眼睛），眼神坚定，脸颊沾着少许烟灰；头戴掀起护面的做旧钢盔，钢盔与肩甲反射着火橙色的光；《权力的游戏》电视剧剧照风格，写实摄影，浅景深，暗调低饱和，背景是虚化的战场火光与飞散火星，画面左侧有一道剑气般的冷光。近景胸部以上特写。"

# 03 回合2：龙尾（中景）
gen "03_round2_tail_medium" "${STYLE}。${SCENE}。中景镜头：${DRAGON}的巨尾如攻城锤般横扫而过，${KNIGHT}双脚蹬地、双臂交叉死死举起塔盾硬挡，龙尾砸在盾牌上爆出一团火星，骑士被巨力震得向后滑退，尘土与火星四溅；背景是红龙庞大身躯与浓雾。"

# 04 回合3：地面火焰，龙对面举盾硬挡（对应 360° 环绕镜头中的一帧）
gen "04_round3_ground_fire" "${STYLE}。${SCENE}。中远景低机位镜头：${DRAGON}四足伏在地面，张开巨口喷出汹涌的锥形烈焰；站在红龙正对面的${KNIGHT}把塔盾死死插在身前，矮身奋力顶住火焰，火焰撞击盾面后向两侧与上方炸开，盾牌被烧得通红发光，地面被火海铺满。"

# 05 回合4：起飞（全景仰拍）
gen "05_round4_takeoff_wide" "${STYLE}。${SCENE}。广角仰拍全景：${DRAGON}展开巨大的橙红色翼膜奋力振翅腾空而起，翼下卷起滚滚烟尘与火星，庞大身躯遮住阴暗的天空；画面下方地面上，${KNIGHT}举着塔盾仰望空中的红龙。"

# 06 回合4：空中火焰攻击（全景）
gen "06_round4_aerial_fire_wide" "${STYLE}。${SCENE}。大远景全景：${DRAGON}高飞在浓烟密布的天空中，从口中喷下瀑布般的炽热烈焰直冲地面；地面上${KNIGHT}站在红龙正下方，将烧得通红的塔盾举过头顶奋力挡住冲天火焰，火焰如瀑布般沿盾牌四周炸开、铺满地面，火光映亮整片废墟。"

# 07 骑士挥剑重创红龙
gen "07_knight_sword_strike" "${STYLE}。${SCENE}。中景动作镜头，定格瞬间：${KNIGHT}高高跃起，双手挥动中世纪长剑划出一道银色弧光，剑刃狠狠劈入红龙颈侧的暗红鳞片，鳞片碎裂，灼热火星与黑色龙血迸溅；红龙吃痛仰头张开巨口咆哮，双翼半张，火光映红画面。"

# 08 红龙飞跑
gen "08_dragon_flees_wide" "${STYLE}。${SCENE}。大远景全景：受伤的红龙振翅高飞，颈侧伤口冒着烟与火星，拖着受伤的躯体向远处阴云密布、浓烟滚滚的群山飞去；前景焦黑山坡上，${KNIGHT}背对镜头站着，盾牌与盔甲冒着青烟，长剑拄地，目送红龙飞走。"

echo "=== all v2 images done ==="
ls -la "$OUT"
