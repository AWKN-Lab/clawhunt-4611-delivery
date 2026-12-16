#!/usr/bin/env python3
"""#4611：把交付用的最终渲染设定写进工程（分辨率/采样/自适应/钳位/降噪/色彩管理/输出路径）。

用法：blender -b -P apply_render_settings.py
写完存盘，保证「交付的逐帧图」与「工程里保存的渲染设置」逐项一致、可一键复现。
"""
import bpy, os, json, sys

OUT   = os.environ.get("OUT_DIR", "/workspace/output/work/trial-4611")
BLEND = os.path.join(OUT, "01_project", "char_skill.blend")
SAMPLES   = int(os.environ.get("SAMPLES", "16"))
ADAPTIVE  = float(os.environ.get("ADAPTIVE_THRESHOLD", "0.1"))
CLAMP     = float(os.environ.get("CLAMP_INDIRECT", "10"))
RES_X     = int(os.environ.get("RES_X", "1920"))
RES_Y     = int(os.environ.get("RES_Y", "1080"))

bpy.ops.wm.open_mainfile(filepath=BLEND)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = ADAPTIVE
sc.cycles.adaptive_min_samples = 4
sc.cycles.sample_clamp_indirect = CLAMP
sc.cycles.use_denoising = True
sc.cycles.denoiser = "OPENIMAGEDENOISE"
sc.render.resolution_x, sc.render.resolution_y = RES_X, RES_Y
sc.render.resolution_percentage = 100
sc.render.fps = 24
sc.view_settings.view_transform = "AgX"
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.render.image_settings.color_depth = "16"
sc.render.filepath = "//../04_render/shot01/frame_"
sc.frame_start, sc.frame_end = 1, 360
bpy.ops.wm.save_mainfile()
print("=== APPLY_OK samples=%d adaptive=%.3f clamp=%s res=%dx%d path=%s ===" %
      (SAMPLES, ADAPTIVE, CLAMP, RES_X, RES_Y, sc.render.filepath))
print("=== RESOLVED=%s ===" % bpy.path.abspath(sc.render.filepath))
