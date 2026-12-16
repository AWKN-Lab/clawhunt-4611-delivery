#!/usr/bin/env python3
"""#4611 试做单：可复跑的逐帧渲染驱动（断点续渲）。

- 只渲还没存在的帧（frame_%04d.png），被杀可续
- 连续缺失段合并成一次 blender 调用（--use-persistent-data 提速）
- 进度写 render_progress.log
"""
import os, subprocess, sys, time

OUT   = os.environ.get("OUT_DIR", "/workspace/output/work/trial-4611")
BLEND = os.path.join(OUT, "01_project", "char_skill.blend")
RD    = os.path.join(OUT, "04_render", "shot01")
TOTAL = int(os.environ.get("TOTAL_FRAMES", "360"))
LOG   = os.path.join(OUT, "render_progress.log")
MAX_RUN = int(os.environ.get("MAX_RUN_SECONDS", str(8 * 3600)))

os.makedirs(RD, exist_ok=True)

def log(msg):
    line = "[%s] %s" % (time.strftime("%Y-%m-%dT%H:%M:%S"), msg)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")
    print(line, flush=True)

def have(f):
    p = os.path.join(RD, "frame_%04d.png" % f)
    return os.path.exists(p) and os.path.getsize(p) > 1024

def runs():
    miss = [f for f in range(1, TOTAL + 1) if not have(f)]
    out = []
    for f in miss:
        if out and out[-1][1] == f - 1:
            out[-1][1] = f
        else:
            out.append([f, f])
    return out

t0 = time.time()
log("render driver start: blend=%s total=%d have=%d" % (BLEND, TOTAL, sum(1 for f in range(1, TOTAL+1) if have(f))))
while True:
    if time.time() - t0 > MAX_RUN:
        log("MAX_RUN_SECONDS reached, exit"); break
    rs = runs()
    if not rs:
        log("ALL FRAMES DONE (%d)" % TOTAL); break
    a, b = rs[0]
    log("rendering %d-%d (missing runs=%d)" % (a, b, len(rs)))
    cmd = ["blender", "-b", BLEND, "--use-persistent-data", "-s", str(a), "-e", str(b), "-a"]
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    tail = p.stdout.decode("utf-8", "replace").splitlines()[-12:]
    for t in tail:
        log("  | " + t)
    done = sum(1 for f in range(1, TOTAL + 1) if have(f))
    log("progress after chunk: %d/%d" % (done, TOTAL))
log("driver exit")
