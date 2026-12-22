#!/usr/bin/env bash
# 修正长剑三视图：上一版右侧“剑柄细节”错误地生成了双向剑柄（护手上下各一根柄+两个剑首）
# 本脚本重新生成，明确：① 整剑正视图 ② 整剑侧视图 ③ 仅剑首+剑柄+护手的特写（护手下方只露出短短一截剑身）
set -u
export BAILIAN_CALLER_TYPE=script
export BAILIAN_CALLER_NAME=claude-code
export NO_COLOR=1

OUT="C:/AI/3Danimation/image/storyboard_v2/fix"
mkdir -p "$OUT"
TURN="C:/AI/3Danimation/image/storyboard_v2/00_knight_turnaround.png"

NEG="卡通、Q版、3D动画、插画、玩具感、文字、水印、logo、低质量、模糊、畸形、两根剑柄、双头剑柄、两个剑首、护手下方出现剑柄或护手、剑身缺失、多余零件、画面裁切到剑身中段、修改护手造型"

PROMPT="参考这张角色三视图中的中世纪长剑，单独绘制这把长剑的《权力的游戏》写实风格【武器设定图】，画面从左到右并排三个视图，简洁灰色摄影棚背景：①【整剑正视图】一把完整的中世纪长剑竖直放置、剑尖朝下：最上方是圆形暗金剑首，其下是黑色皮革缠绕的剑柄，再下是水平的做旧暗金十字护手，护手下方是完整的做旧钢制直刃剑身（中央有血槽），剑尖朝下收于画面底部；②【整剑侧视图】同一把长剑从侧面看的完整形态：剑身呈很薄的刃面厚度，剑柄与护手呈侧影，剑尖朝下，与正视图高度一致；③【剑首剑柄护手放大特写】只放大这一把剑的圆形剑首、缠皮剑柄和十字护手三个部分：剑首在顶部且只出现一次，剑柄在剑首与护手之间，十字护手在下方，护手下面只露出一小截向下延伸并出画的钢制剑身根部（不是剑柄，也没有第二个剑首）。三个视图是同一把剑，材质、护手造型、缠皮纹理、剑身长度比例完全一致；做旧钢制剑身有使用划痕、刃口细小缺口与磨痕，护手为做旧暗金材质带雕纹；写实金属材质与磨损细节，柔和摄影棚布光，低饱和冷灰色调，16:9宽银幕。"

echo "=== edit(sword fix) 10_sword_turnaround ==="
if bl image edit --model qwen-image-3.0 --image "$TURN" --size 16:9 --watermark false --prompt-extend false \
    --negative-prompt "$NEG" --out-dir "$OUT" --out-prefix "10_sword_turnaround" --prompt "$PROMPT"; then
  echo "OK 10_sword_turnaround"
else
  echo "FAIL 10_sword_turnaround"
fi
ls -la "$OUT"
