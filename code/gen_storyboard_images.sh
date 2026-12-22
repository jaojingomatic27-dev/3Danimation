#!/usr/bin/env bash
# 用阿里云百炼 qwen-image-3.0 文生图生成《骑士与西方红龙》分镜概念图
# 不读取、不上传任何宝宝照片，仅使用文字描述的 Q 版宝宝脸小骑士形象
set -u
export BAILIAN_CALLER_TYPE=script
export BAILIAN_CALLER_NAME=claude-code
export NO_COLOR=1

OUT="C:/AI/3Danimation/image/storyboard"
mkdir -p "$OUT"

STYLE="3D动画电影概念图，皮克斯风格，精致CG渲染，电影级构图与体积光，宽银幕画幅，焦黑玄武岩灰与熔岩橙红对比色调，浓雾与飞散火星"
KNIGHT="Q版宝宝脸小骑士：圆嘟嘟的脸颊、红润脸蛋、黑色短发刘海、又大又圆的深色眼睛、认真坚定的表情，头盔护面掀起露出圆脸，身穿银灰色带金色镶边的重装板甲，左臂举着满是划痕的塔盾（盾面有金色狮鹫纹章），右手持长剑，身后破旧红色披风"
DRAGON="体型如山的西方红龙：深红色厚重鳞片、米黄色腹部鳞甲、巨大的橙红色蝙蝠翼膜、头顶向后弯曲的灰褐色长角、金色竖瞳、四足黑色利爪、带背棘的长尾"
SCENE="焦黑的火山岩遗迹，地面裂缝透出熔岩微光，大雾弥漫，空气中火星飞舞"
NEG="真人照片、写实摄影、血腥、恐怖、低质量、模糊、水印、文字、logo、多余肢体、畸形"

gen() {
  local prefix="$1"
  local prompt="$2"
  echo "=== generating $prefix ==="
  if bl image generate --model qwen-image-3.0 --size 16:9 --watermark false --prompt-extend false \
      --negative-prompt "$NEG" --out-dir "$OUT" --out-prefix "$prefix" --prompt "$prompt"; then
    echo "OK $prefix"
  else
    echo "FAIL $prefix"
  fi
}

gen "00_knight_design" "角色设定图，正视图、侧视图、背视图三视图排列，白色简洁背景：${KNIGHT}。${STYLE}。完整全身，比例一致。"

gen "01_dragon_claw_slam" "${STYLE}。${SCENE}。镜头从地面特写极速后拉至仰拍广角：一只巨石般巨大的红色龙爪重重砸在龟裂的火山岩地面，碎石被震得跳起四散飞溅，遮天蔽日的巨龙阴影笼罩画面；前景下方，${KNIGHT}渺小地举起塔盾挡在身前。强烈的压迫感与广角透视。"

gen "02_knight_kneel" "${STYLE}。${SCENE}。中景低角度，镜头缓慢推近：${KNIGHT}单膝跪地，左手举起塔盾护在身前，右手反握长剑，黑亮的大眼睛坚定地直视前方，披风在风中翻飞。"

gen "03_dragon_charge" "${STYLE}。${SCENE}。大特写，快速变焦：${DRAGON}的头部与修长脖颈特写，咽喉和胸腔鳞片缝隙间亮起刺眼的熔岩橙红光芒，像喷气引擎蓄力般发光，金色竖瞳猛然收缩锁定前方，龙口微张露出利齿。"

gen "04_fire_breath" "${STYLE}。${SCENE}。全景侧面视角，甩镜跟拍：${DRAGON}张开巨口喷出扇形烈焰龙息，熊熊火海瞬间吞没地面；画面一侧${KNIGHT}双脚死死顶住地面举起塔盾，火焰顺着盾牌边缘向两侧炸开，盾面被映得通红。"

gen "05_shield_charge" "${STYLE}。${SCENE}。近景主观视角，画面倾斜带剧烈晃动感：烧得通红的塔盾表面占据画面大半，盾牌猛地被掀开，浓烟中${KNIGHT}压低身体向前狂奔冲出，战靴踩碎焦土，火星与浓烟在身后翻涌。"

gen "06_tail_leap" "${STYLE}。${SCENE}。中全景，升格慢动作，环绕运镜：${DRAGON}甩动巨大的长尾横扫，${KNIGHT}顺势踩上龙尾借力腾空跃起，在空中双手高举长剑过顶，剑尖对准巨龙颈部的逆鳞，披风与火星在慢动作中飞舞。"

gen "07_strike_sparks" "${STYLE}。${SCENE}。大特写，定格瞬间：长剑剑尖狠狠撞击巨龙颈部的红色鳞片，爆出耀眼的金色火星与冲击波；${DRAGON}吃痛仰天长啸，张开巨口，画面被火光映亮，四周边缘渐暗切黑。"

echo "=== all done ==="
ls -la "$OUT"
