#!/usr/bin/env python3
"""#4611 同帧渲染核对：从交付工程重渲第 72 帧，与交付的 frame_0072.png 逐字节比对。

证明：交付的逐帧图就是工程按交付设定渲出来的（可复现），不是另处生成。
"""
import bpy, hashlib, json, os, time

OUT = os.environ.get("OUT_DIR", "/workspace/output/work/trial-4611")
BLEND = os.path.join(OUT, "01_project", "char_skill.blend")
CC = os.path.join(OUT, "08_preview", "crosscheck")
os.makedirs(CC, exist_ok=True)
FRAME = 72

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for c in iter(lambda: fh.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

delivered = os.path.join(OUT, "04_render", "shot01", "frame_%04d.png" % FRAME)
bpy.ops.wm.open_mainfile(filepath=BLEND)
sc = bpy.context.scene
settings = {
    "blender": bpy.app.version_string, "engine": sc.render.engine, "device": sc.cycles.device,
    "samples": sc.cycles.samples, "adaptive_threshold": getattr(sc.cycles, "adaptive_threshold", None),
    "adaptive": getattr(sc.cycles, "use_adaptive_sampling", None),
    "clamp_indirect": getattr(sc.cycles, "sample_clamp_indirect", None),
    "denoise": sc.cycles.use_denoising, "denoiser": sc.cycles.denoiser,
    "res": [sc.render.resolution_x, sc.render.resolution_y], "fps": sc.render.fps,
    "frames": [sc.frame_start, sc.frame_end], "view_transform": sc.view_settings.view_transform,
    "png_bit_depth": sc.render.image_settings.color_depth,
    "output_path_in_blend": sc.render.filepath,
}
sc.frame_set(FRAME)
sc.render.filepath = os.path.join(CC, "frame_%04d" % FRAME)
t = time.time()
bpy.ops.render.render(write_still=True)
dt = time.time() - t
rerendered = sc.render.filepath + ".png"
out = {
    "frame": FRAME,
    "settings_read_from_delivered_blend": settings,
    "delivered_file": delivered, "delivered_sha256": sha(delivered),
    "delivered_bytes": os.path.getsize(delivered),
    "rerendered_file": rerendered, "rerendered_sha256": sha(rerendered),
    "rerendered_bytes": os.path.getsize(rerendered),
    "byte_identical": sha(delivered) == sha(rerendered),
    "rerender_seconds": round(dt, 1),
}
json.dump(out, open(os.path.join(OUT, "08_preview", "render_crosscheck.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("###CROSSCHECK###", json.dumps(out, ensure_ascii=False))
