#!/usr/bin/env python3
"""#4611 试做单：可复跑的逐帧渲染驱动（断点续渲 + 失败保护）。

- 只渲还没存在的帧（frame_%04d.png），被杀可续
- 每批最多 CHUNK 帧（一次 blender 调用），进度写 render_progress.log
- ⚠️ Blender 4.2 的 CLI **不支持** --use-persistent-data（会当成文件名，秒退）⇒ 不传该参数
- 空转保护：连续 N 批没产出新帧就退出（不无限重试）
"""
import os, subprocess, sys, time

OUT   = os.environ.get("OUT_DIR", "/workspace/output/work/trial-4611")
BLEND = os.path.join(OUT, "01_project", "char_skill.blend")
RD    = os.path.join(OUT, "04_render", "shot01")
TOTAL = int(os.environ.get("TOTAL_FRAMES", "360"))
CHUNK = int(os.environ.get("CHUNK_FRAMES", "30"))
MAX_RUN = int(os.environ.get("MAX_RUN_SECONDS", str(9 * 3600)))
LOG   = os.path.join(OUT, "render_progress.log")

os.makedirs(RD, exist_ok=True)

def log(msg):
    line = "[%s] %s" % (time.strftime("%Y-%m-%dT%H:%M:%S"), msg)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")
    print(line, flush=True)

def have(f):
    p = os.path.join(RD, "frame_%04d.png" % f)
    return os.path.exists(p) and os.path.getsize(p) > 1024

def missing():
    return [f for f in range(1, TOTAL + 1) if not have(f)]

def runs():
    out = []
    for f in missing():
        if out and out[-1][1] == f - 1:
            out[-1][1] = f
        else:
            out.append([f, f])
    return out

t0 = time.time()
stall = 0
log("driver start: total=%d have=%d chunk=%d blend=%s" % (TOTAL, sum(1 for f in range(1, TOTAL+1) if have(f)), CHUNK, BLEND))
while True:
    if time.time() - t0 > MAX_RUN:
        log("MAX_RUN_SECONDS reached, exit"); break
    rs = runs()
    if not rs:
        log("ALL FRAMES DONE (%d/%d)" % (sum(1 for f in range(1, TOTAL+1) if have(f)), TOTAL)); break
    a, b = rs[0]
    if b - a + 1 > CHUNK:
        b = a + CHUNK - 1
    before = sum(1 for f in range(1, TOTAL + 1) if have(f))
    log("rendering %d-%d (runs_left=%d, have=%d)" % (a, b, len(rs), before))
    cmd = ["blender", "-b", BLEND, "-s", str(a), "-e", str(b), "-a"]
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    out = p.stdout.decode("utf-8", "replace")
    tail = [l for l in out.splitlines() if l.strip()][-8:]
    for t in tail:
        log("  | " + t)
    after = sum(1 for f in range(1, TOTAL + 1) if have(f))
    log("progress: %d/%d (+%d)" % (after, TOTAL, after - before))
    if after == before:
        stall += 1
        log("STALL #%d: no new frames" % stall)
        if stall >= 3:
            log("ABORT: 3 consecutive stalls"); break
        time.sleep(20)
    else:
        stall = 0
log("driver exit")
