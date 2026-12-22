#!/usr/bin/env bash
# v2b：经用户同意，上传 3 张宝宝照片（正面 / 3/4 侧脸 / 抬头）作为多图参考（qwen-image-3.0 最多支持 3 张参考图），让写实宝宝脸骑士的形象更贴近、更写实
# 输出到 image/storyboard_v2/photo_ref/ ，审核对比后再决定是否替换主图
set -u
export BAILIAN_CALLER_TYPE=script
export BAILIAN_CALLER_NAME=claude-code
export NO_COLOR=1

OUT="C:/AI/3Danimation/image/storyboard_v2/photo_ref"
mkdir -p "$OUT"
P1="C:/AI/3Danimation/input/骑士/IMG_20261107_111237.jpg"   # 正面直视镜头
P2="C:/AI/3Danimation/input/骑士/IMG_20261107_111229.jpg"   # 3/4 侧脸微笑
P3="C:/AI/3Danimation/input/骑士/IMG_20261107_111240.jpg"   # 低头抬眼
P4="C:/AI/3Danimation/input/骑士/IMG_20261107_110757.jpg"   # 仰躺闭眼

NEG="卡通、Q版、3D动画、皮克斯风格、插画、二次元、夸张比例、玩具感、文字、水印、logo、低质量、模糊、多余肢体、畸形、改变五官比例"
STYLE="《权力的游戏》电视剧风格，写实电影剧照质感，暗黑奇幻中世纪，低饱和冷灰色调，阴郁浓雾与烟尘，飞散火星，电影级体积光，胶片颗粒，16:9宽银幕"
SCENE="焦黑的火山岩遗迹废墟，地面裂缝透出暗红熔岩微光，大雾弥漫，火星飞舞"

edit4() {
  local prefix="$1"
  local prompt="$2"
  echo "=== edit4 $prefix ==="
  if bl image edit --model qwen-image-3.0 --image "$P1" --image "$P2" --image "$P3" \
      --size 16:9 --watermark false --prompt-extend false --negative-prompt "$NEG" \
      --out-dir "$OUT" --out-prefix "$prefix" --prompt "$prompt"; then
    echo "OK $prefix"
  else
    echo "FAIL $prefix"
  fi
}

edit4 "00_knight_portrait" "参考这 3 张照片中同一个宝宝的面部特征（圆脸、饱满的脸颊、单眼皮黑眼睛、小鼻子、小嘴、黑色短发刘海），把他塑造成一位中世纪重装小骑士：写实电影角色定妆照，写实人像摄影质感，保留真实皮肤纹理、婴儿肥与神态；身穿做旧磨损的银灰色中世纪板甲，暗金色镶边，肩甲胸甲布满划痕与污渍；钢盔护面掀起露出整张脸；身旁立着一面满是划痕的塔盾（金色飞马纹章（一匹展开双翼的骏马）），手扶中世纪长剑；身后破旧暗红披风。${STYLE}。${SCENE}。半身肖像构图，人物居中偏左，目光看向镜头，面部细节清晰。"

edit4 "02_knight_face_closeup" "参考这 3 张照片中同一个宝宝的面部特征，把他塑造成中世纪重装小骑士的写实电影大特写：真实婴儿皮肤纹理、圆脸、饱满脸颊、单眼皮黑眼睛、小鼻子、小嘴、黑色短发刘海，面部写实还原照片中的宝宝本人；眼神坚定，脸颊沾着少许烟灰；头戴掀起护面的做旧钢盔，钢盔与肩甲反射着火橙色光；浅景深，暗调低饱和，背景是虚化的战场火光与飞散火星，画面左侧一道剑气般冷光。${STYLE}。近景胸部以上特写。"

echo "=== done ==="
ls -la "$OUT"
