#!/usr/bin/env python3
"""只读核验交付工程里的事实（不修改任何文件）。

用法：
  blender -b -P verify_blend.py -- [blend路径]
默认核验同级目录的 char_skill.blend。
"""
import bpy, sys, os, json

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
here = os.path.dirname(os.path.abspath(__file__))
path = argv[0] if argv else os.path.join(here, "char_skill.blend")
bpy.ops.wm.open_mainfile(filepath=path)
sc = bpy.context.scene
arms = [o for o in sc.objects if o.type == "ARMATURE"]
out = {
    "blend": path,
    "blender": bpy.app.version_string,
    "engine": sc.render.engine,
    "device": sc.cycles.device,
    "samples": sc.cycles.samples,
    "denoise": sc.cycles.use_denoising,
    "denoiser": sc.cycles.denoiser,
    "res": [sc.render.resolution_x, sc.render.resolution_y],
    "fps": sc.render.fps,
    "frames": [sc.frame_start, sc.frame_end],
    "view_transform": sc.view_settings.view_transform,
    "png_color_depth": sc.render.image_settings.color_depth,
    "render_filepath": sc.render.filepath,
    "armatures": [a.name for a in arms],
    "bone_count": len(arms[0].data.bones) if arms else 0,
    "bones": sorted(b.name for b in arms[0].data.bones) if arms else [],
    "pose_rotation_modes": sorted({b.rotation_mode for b in arms[0].pose.bones}) if arms else [],
    "pose_bone_rotation_modes": {b.name: b.rotation_mode for b in arms[0].pose.bones} if arms else {},
    "animated_pose_bones": sorted({fc.data_path.split('"')[1] for fc in arms[0].animation_data.action.fcurves
                                    if '"' in fc.data_path}) if arms and arms[0].animation_data and arms[0].animation_data.action else [],
    "meshes": [(o.name, len(o.data.vertices)) for o in sc.objects if o.type == "MESH"],
    "empties": [o.name for o in sc.objects if o.type == "EMPTY"],
    "constraints": [(o.name, c.type,
                     getattr(c, "target", None).name if getattr(c, "target", None) else None,
                     getattr(c, "subtarget", None))
                    for o in sc.objects for c in o.constraints],
    "parents": [(o.name, o.parent.name if o.parent else None) for o in sc.objects],
    "particles": [(o.name, [(p.name, p.settings.count, p.settings.frame_start, p.settings.frame_end,
                             p.settings.lifetime, p.settings.radius_scale, p.settings.factor_random,
                             p.settings.emit_from, p.seed)
                            for p in o.particle_systems])
                  for o in sc.objects
                  if getattr(o, "particle_systems", None) and len(o.particle_systems)],
    "object_drivers": [(o.name, d.data_path, d.driver.expression)
                       for o in sc.objects if o.animation_data for d in o.animation_data.drivers],
    "material_drivers": [(m.name, d.data_path, d.driver.expression)
                          for m in bpy.data.materials
                          if m.node_tree and m.node_tree.animation_data
                          for d in m.node_tree.animation_data.drivers],
    "custom_props": {o.name: {k: o[k] for k in o.keys()} for o in sc.objects if o.keys()},
}
# 姿态是否真的在动：取第 N 帧求值后的蒙皮网格顶点，与第 1 帧（静止）比较最大位移
def _mesh_positions(frame):
    """返回世界坐标下的顶点位置（乘 matrix_world），保证量出的是米。"""
    sc.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    obj = bpy.data.objects.get("char_hero_body")
    if obj is None:
        return None
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    mw = ev.matrix_world
    pos = [tuple(mw @ v.co) for v in me.vertices]
    ev.to_mesh_clear()
    return pos

try:
    p1 = _mesh_positions(1)
    pN = _mesh_positions(out["frames"][1] // 2)
    if p1 and pN:
        maxdev = max((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2
                     for a, b in zip(p1, pN)) ** 0.5
        out["pose_eval"] = {"rest_frame": 1, "pose_frame": out["frames"][1] // 2,
                            "max_vertex_displacement_m": round(maxdev, 6),
                            "verts_compared": len(p1)}
except Exception as exc:
    out["pose_eval"] = {"error": "%s: %s" % (type(exc).__name__, exc)}

print("###VERIFY###")
print(json.dumps(out, ensure_ascii=False, indent=1, default=str))
