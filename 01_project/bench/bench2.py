#!/usr/bin/env python3
"""实测单帧耗时（帧 100，干净 CPU）：1920x1080 @ 16/8/4 采样 + OIDN。结果写 bench_result.json。"""
import bpy, os, json, time
OUT="/workspace/output/work/trial-4611"
BLEND=os.path.join(OUT,"01_project","char_skill.blend")
os.makedirs(os.path.join(OUT,"bench"), exist_ok=True)
res=[]
for s in (16, 8, 4):
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc=bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    sc.cycles.samples=s
    sc.cycles.use_denoising=True
    sc.frame_set(100)
    sc.render.filepath=os.path.join(OUT,"bench","f100_s%d"%s)
    t=time.time()
    bpy.ops.render.render(write_still=True)
    dt=time.time()-t
    p=sc.render.filepath+".png"
    size=os.path.getsize(p) if os.path.exists(p) else 0
    res.append({"res":"1920x1080","samples":s,"seconds":round(dt,1),"png_bytes":size,
                "est_360_frames_h":round(dt*360/3600,2)})
    print("BENCH 1080p samples=%d -> %.1f s (360 frames = %.2f h) png=%d" % (s,dt,dt*360/3600,size), flush=True)
    json.dump(res, open(os.path.join(OUT,"bench_result.json"),"w"), indent=1)
print("DONE")
