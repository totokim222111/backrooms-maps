cd "$(dirname "$0")/.."; B=${BLENDER:-blender}
for a in "room 384" "door 384" "corr 256" "slab 256" "hall 112"; do "$B" -b -P bake.py -- $a 24 2>&1 | grep -E "BAKED|DONE|Error|Traceback"; done
