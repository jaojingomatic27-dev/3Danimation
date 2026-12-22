#!/usr/bin/env bash
# 写实 3D 建模素材：红龙三视图、长剑三视图、塔盾三视图
# 红龙：以 input/红龙/0.png 为参考图生图；剑/盾：以角色定妆三视图 00_knight_turnaround.png 为参考图生图
set -u
export BAILIAN_CALLER_TYPE=script
export BAILIAN_CALLER_NAME=claude-code
export NO_COLOR=1

OUT="C:/AI/3Danimation/image/storyboard_v2"
DRAGON_REF="C:/AI/3Danimation/input/红龙/0.png"
TURN="C:/AI/3Danimation/image/storyboard_v2/00_knight_turnaround.png"

NEG="卡通、Q版、3D动画、皮克斯风格、插画、二次元、夸张比例、玩具感、文字、水印、logo、低质量、模糊、畸形、多余肢体、多余的头、多余的翅膀、多出的腿、画面裁切"

edit() {
  local ref="$1"
  local prefix="$2"
  local prompt="$3"
  echo "=== edit($ref) $prefix ==="
  if bl image edit --model qwen-image-3.0 --image "$ref" --size 16:9 --watermark false --prompt-extend false \
      --negative-prompt "$NEG" --out-dir "$OUT" --out-prefix "$prefix" --prompt "$prompt"; then
    echo "OK $prefix"
  else
    echo "FAIL $prefix"
  fi
}

# 09 红龙三视图
edit "$DRAGON_REF" "09_dragon_turnaround" "参考这张西方红龙的形象特征（暗红色厚重鳞片、米黄色腹甲、橙红色蝙蝠翼膜、灰褐色向后弯曲的龙角、金色竖瞳、四足黑色利爪、带背棘的长尾），绘制一张《权力的游戏》写实电影风格的【红龙角色定妆三视图】：同一头红龙从左到右并排展示 正视图、侧面视图、背视图，全身完整入画（包含双翼与长尾），三个视图形体比例与鳞片细节完全一致；四足稳稳站在简洁的灰色摄影棚地面上，双翼半展以便看清翼膜、翼骨与翼爪结构，长尾自然拖在身后；单色简洁灰色背景；写实厚重的鳞片纹理、伤痕、焦痕与污渍，真实爬行动物质感，电影级柔和布光，低饱和冷灰色调，16:9宽银幕。"

# 10 长剑三视图
edit "$TURN" "10_sword_turnaround" "参考这张角色三视图中的中世纪长剑，单独绘制这把长剑的《权力的游戏》写实风格【武器设定三视图】：同一把长剑并排展示 剑身正面、剑身侧面（厚度）、剑柄与护手细节（或俯视）三个视图，竖直或水平整齐排列在简洁的灰色摄影棚背景上；做旧钢制直刃长剑，剑身有使用划痕、刃口细小缺口与磨痕，十字形护手带做旧暗金装饰，黑色皮革缠绕剑柄，圆形暗金剑首；写实金属材质与磨损细节，柔和摄影棚布光，低饱和冷灰色调，16:9宽银幕。"

# 11 塔盾三视图
edit "$TURN" "11_shield_turnaround" "参考这张角色三视图中的塔盾，单独绘制这面塔盾的《权力的游戏》写实风格【装备设定三视图】：同一面塔盾并排展示 正面、侧面（显示厚度与轻微弧度）、背面（木纹、皮革固定带与把手）三个视图，整齐排列在简洁的灰色摄影棚背景上；做旧磨损的暗色金属盾面，铆钉加固的暗金包边，盾面中央是金色飞马纹章（一匹展开双翼、前蹄腾空的骏马）；表面有刀痕、灼烧痕迹与污渍；写实金属与木质材质细节，柔和摄影棚布光，低饱和冷灰色调，16:9宽银幕。"

echo "=== done ==="
ls -la "$OUT" | grep -E "09_|10_|11_"
