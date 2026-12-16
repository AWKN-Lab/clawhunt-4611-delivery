#!/usr/bin/env python3
"""#4611 交付包：生成 05_edit 剪辑工程（Blender VSE，15 秒时间线）。

用法：blender -b -P make_edit_project.py
从 01_project/char_skill.blend 复制一份，把 04_render/shot01 的 PNG 序列
作为 Image Strip 放进 VSE（24 fps，1–360 帧），存成 05_edit/char_skill_edit.blend。
不改原工程。
"""
import bpy, os, shutil, sys

OUT = os.environ.get("OUT_DIR", "/workspace/output/work/trial-4611")
SRC = os.path.join(OUT, "01_project", "char_skill.blend")
DST = os.path.join(OUT, "05_edit", "char_skill_edit.blend")
os.makedirs(os.path.dirname(DST), exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
sc.name = "EDIT_15s"
sc.render.fps = 24
sc.frame_start = 1
sc.frame_end = 360

if not sc.sequence_editor:
    sc.sequence_editor_create()
se = sc.sequence_editor
strip = se.sequences.new_image(name="shot01", filepath=os.path.join(OUT, "04_render", "shot01", "frame_0001.png"),
                               channel=1, frame_start=1)
for i in range(2, 361):
    strip.elements.append("frame_%04d.png" % i)
strip.frame_final_duration = 360
strip.colorspace_settings.name = "sRGB"

bpy.ops.wm.save_as_mainfile(filepath=DST)
print("=== EDIT_PROJECT=%s ===" % DST)
print("=== STRIPS=%d ELEMENTS=%d ===" % (len(se.sequences), len(strip.elements)))
print("=== TIMELINE=%d-%d @%dfps ===" % (sc.frame_start, sc.frame_end, sc.render.fps))
