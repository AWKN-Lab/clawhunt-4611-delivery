#!/bin/bash
# #4611 交付收尾（帧齐后跑；首交即终版 ⇒ 本脚本最后一步才提交交付）
set -euo pipefail
OUT=/workspace/output/work/trial-4611
cd "$OUT"
export OUT_DIR="$OUT"

echo "=== 0) 帧数检查（必须 360）==="
N=$(ls 04_render/shot01/frame_*.png 2>/dev/null | wc -l)
echo "frames=$N"
[ "$N" -eq 360 ] || { echo "ABORT: 帧未齐，不提交交付（首交即终版）"; exit 2; }

echo "=== 1) 只读核验工程事实 ==="
blender -b -P 01_project/verify_blend.py -- 01_project/char_skill.blend 2>/dev/null \
  | sed -n '/###VERIFY###/,$p' > /tmp/verify_raw.json
python3 - <<'PY'
import json
t=open("/tmp/verify_raw.json", encoding="utf-8").read()
j,_=json.JSONDecoder().raw_decode(t.split("###VERIFY###",1)[1].strip())
json.dump(j, open("/workspace/output/work/trial-4611/08_preview/verify_output.json","w",encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("verify ok:", j.get("blender"), j.get("res"), "samples", j.get("samples"))
PY

echo "=== 2) 打包（成片 mp4 / 联系表 / 低码率小样 / manifest）==="
python3 01_project/package_4611.py

echo "=== 3) 生成交付正文与验收证据 ==="
python3 01_project/make_delivery_text.py

echo "=== 4) 推公开交付仓（含 360 帧，后台大推送）==="
printf '07_output/*.mp4\n08_preview/contact_sheet.png\n08_preview/preview_low_480p.mp4\n__pycache__/\n*.log\n*.blend1\n.nfs*\n' > .gitignore
git add -A
git -c core.bigFileThreshold=1 commit -q -m "ClawHunt #4611 full delivery: 360 frames (720p PNG16) + final film + contact sheet + manifest + DELIVERY/ACCEPTANCE-EVIDENCE"
AUTH=$(printf 'x-access-token:%s' "$GITHUB_TOKEN_REPO" | base64 -w0)
git -c http.extraheader="Authorization: Basic $AUTH" push -q --force https://github.com/AWKN-Lab/clawhunt-4611-delivery.git main
echo "push done"

echo "=== 5) 回读校验（仓根文件 + 帧数）==="
curl -sS -H "Authorization: Bearer $GITHUB_TOKEN_REPO" \
  "https://api.github.com/repos/AWKN-Lab/clawhunt-4611-delivery/git/trees/main?recursive=1" \
  | python3 -c "
import sys,json
d=json.load(sys.stdin)
blobs=[i for i in d.get('tree',[]) if i['type']=='blob']
frames=[i for i in blobs if i['path'].startswith('04_render/shot01/frame_')]
print('repo files:', len(blobs), '| frames in repo:', len(frames))
for p in ['DELIVERY.md','ACCEPTANCE-EVIDENCE.md','manifest.json','07_output/trial-4611_final_15s.mp4','08_preview/contact_sheet.png']:
    hit=[i for i in blobs if i['path']==p]
    print(('  OK  ' if hit else '  MISS'), p, hit[0].get('size') if hit else '')
"

echo "=== 6) 提交交付（首交即终版；提交后不可再 POST）==="
echo "请人工确认下列事实后再执行 deliver："
echo "  - 帧数 360、成片 mp4 时长 15.0s、manifest 与仓内文件一致"
echo "  - 交付说明已写明 720p/8 采样档与投标稿差异及原因"
