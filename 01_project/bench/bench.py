#!/usr/bin/env python3
"""实测不同渲染设置的单帧耗时（干净 CPU，帧 100）。"""
import bpy, os, sys, time, json
OUT="/workspace/output/work/trial-4611"
BLEND=os.path.join(OUT,"01_project","char_skill.blend")
cfgs=[(1920,1080,16),(1920,1080,8),(1280,720,16),(1920,1080,4)]
res=[]
for x,y,s in cfgs:
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc=bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = x,y
    sc.cycles.samples=s
    sc.cycles.use_denoising=True
    sc.frame_set(100)
    sc.render.filepath="/workspace/output/work/trial-4611/bench/frame_%04d"%100
    t=time.time()
    bpy.ops.render.render(write_still=True)
    dt=time.time()-t
    size=os.path.getsize(sc.render.filepath+".png") if os.path.exists(sc.render.filepath+".png") else 0
    res.append({"res":"%dx%d"%(x,y),"samples":s,"seconds":round(dt,1),"png_bytes":size})
    print("BENCH %dx%d samples=%d -> %.1f s  png=%d B" % (x,y,s,dt,size), flush=True)
    try: os.remove(sc.render.filepath+".png")
    except OSError: pass
print("JSON "+json.dumps(res))
