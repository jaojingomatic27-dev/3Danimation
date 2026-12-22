#!/usr/bin/env bash
# v2c 第 1 步：上传全部 4 张宝宝照片做参考，先生成写实角色定妆三视图（正/侧/背）
# 输出：image/storyboard_v2/photo_ref/00_knight_turnaround.png
set -u
export BAILIAN_CALLER_TYPE=script
export BAILIAN_CALLER_NAME=claude-code
export NO_COLOR=1

OUT="C:/AI/3Danimation/image/storyboard_v2/photo_ref"
mkdir -p "$OUT"
P1="C:/AI/3Danimation/input/骑士/IMG_20261107_111237.jpg"
P2="C:/AI/3Danimation/input/骑士/IMG_20261107_111229.jpg"
P3="C:/AI/3Danimation/input/骑士/IMG_20261107_111240.jpg"
P4="C:/AI/3Danimation/input/骑士/IMG_20261107_110757.jpg"

NEG="卡通、Q版、3D动画、皮克斯风格、插画、二次元、夸张比例、玩具感、文字、水印、logo、低质量、模糊、多余肢体、畸形、改变五官比例、画面裁切到脚部以下"

PROMPT="参考这 3 张照片中同一个宝宝的面部特征（圆脸、饱满婴儿肥脸颊、单眼皮黑眼睛、小鼻子、小嘴、黑色短发刘海），把他塑造成一位中世纪重装小骑士，并绘制一张《权力的游戏》写实电影风格的【角色定妆三视图】：同一角色从左到右并排展示 正视图、侧面视图、背视图，全身完整入画、头顶到脚尖都在画面内，三个视图身高比例完全一致，站在简洁的灰色摄影棚背景前；角色为写实宝宝脸（真实婴儿皮肤纹理与神态），身穿做旧磨损的银灰色中世纪重装板甲、暗金色镶边、肩甲胸甲带划痕与污渍，钢盔护面掀起，正视图左臂立着满是划痕的塔盾（金色飞马纹章（一匹展开双翼的骏马））、右手握中世纪长剑，身披破旧暗红披风；披风与布料自然垂坠；写实摄影质感，柔和电影布光，低饱和冷灰色调，16:9宽银幕。"

echo "=== edit4 00_knight_turnaround ==="
if bl image edit --model qwen-image-3.0 --image "$P1" --image "$P2" --image "$P3" \
    --size 16:9 --watermark false --prompt-extend false --negative-prompt "$NEG" \
    --out-dir "$OUT" --out-prefix "00_knight_turnaround" --prompt "$PROMPT"; then
  echo "OK 00_knight_turnaround"
else
  echo "FAIL 00_knight_turnaround"
fi
ls -la "$OUT"
