#!/bin/bash
cd /workspace/output/work/trial-4611
printf '07_output/*.mp4\n08_preview/contact_sheet.png\n08_preview/preview_low_480p.mp4\n__pycache__/\n*.log\n*.blend1\n.nfs*\n' > .gitignore
git add -A
git -c core.bigFileThreshold=1 commit -q -m "ClawHunt #4611 full delivery: 360 frames (1280x720 PNG16) + 15s final film + contact sheet + cross-check + manifest + DELIVERY/ACCEPTANCE-EVIDENCE"
AUTH=$(printf 'x-access-token:%s' "$GITHUB_TOKEN_REPO" | base64 -w0)
git -c http.extraheader="Authorization: Basic $AUTH" push -q --force https://github.com/AWKN-Lab/clawhunt-4611-delivery.git main
echo "PUSH_EXIT=$?"
git rev-parse HEAD > /workspace/output/work/trial-4611/.pushed_commit
