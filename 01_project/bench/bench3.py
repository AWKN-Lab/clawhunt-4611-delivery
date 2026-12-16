#!/usr/bin/env python3
"""基准 B：720p 与自适应采样档（帧 100），结果写 bench_result_b.json。"""
import bpy, os, json, time
OUT="/workspace/output/work/trial-4611"
BLEND=os.path.join(OUT,"01_project","char_skill.blend")
cfgs=[((1280,720),16,0.05),((1280,720),8,0.05),((1600,900),8,0.05)]
res=[]
for (rx,ry),s,thr in cfgs:
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc=bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    sc.cycles.samples=s
    sc.cycles.use_adaptive_sampling=True
    sc.cycles.adaptive_threshold=thr
    sc.cycles.adaptive_min_samples=4
    sc.cycles.sample_clamp_indirect=10
    sc.cycles.use_denoising=True
    sc.frame_set(100)
    sc.render.filepath=os.path.join(OUT,"bench","f100_%dx%d_s%d"%(rx,ry,s))
    t=time.time(); bpy.ops.render.render(write_still=True); dt=time.time()-t
    p=sc.render.filepath+".png"
    size=os.path.getsize(p) if os.path.exists(p) else 0
    res.append({"res":"%dx%d"%(rx,ry),"samples":s,"adaptive":thr,"seconds":round(dt,1),
                "png_bytes":size,"est_360_h":round(dt*360/3600,2)})
    print("BENCH3 %dx%d s=%d thr=%.2f -> %.1f s (360 = %.2f h)"%(rx,ry,s,thr,dt,dt*360/3600), flush=True)
    json.dump(res, open(os.path.join(OUT,"bench_result_b.json"),"w"), indent=1)
print("DONE3")
