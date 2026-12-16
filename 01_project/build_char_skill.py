#!/usr/bin/env python3
"""人物技能特效 试做单构建脚本（#4611）——可复跑。

用法（交付设定即脚本默认值，无需额外环境变量）：
  OUT_DIR=<空目录> blender -b -P 01_project/build_char_skill.py
环境变量（可选，默认已等于交付设定）：
  OUT_DIR / RES_X / RES_Y / SAMPLES / FRAME / DURATION
输出：
  01_project/char_skill.blend        原生工程（渲染输出路径已存进工程）
  01_project/build_char_skill.py     本脚本副本（交付树内自包含，可复跑）
  01_project/verify_blend.py         事实核验脚本（只读打开同级 .blend）
  04_render/shot01/frame_%04d.png    逐帧 PNG 16 位
本脚本只从零搭建，不导入成品模型/成品 .blend，不联网下载素材，不依赖付费插件。
"""
import bpy, os, sys, time, math, shutil

OUT = os.environ.get("OUT_DIR", os.path.abspath("."))
RES_X = int(os.environ.get("RES_X", "1920"))
RES_Y = int(os.environ.get("RES_Y", "1080"))
SAMPLES = int(os.environ.get("SAMPLES", "16"))      # 交付设定：16 采样 + 降噪
FRAME = int(os.environ.get("FRAME", "72"))          # 交付设定：挥砍峰值帧（也是交付证据帧）
FPS = 24
DUR = int(os.environ.get("DURATION", "360"))        # 15 秒 @24fps

t0 = time.time()
for d in ("01_project", "02_assets", "03_cache", "04_render", "08_preview"):
    os.makedirs(os.path.join(OUT, d), exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = RES_X, RES_Y
sc.render.resolution_percentage = 100
sc.render.fps = FPS
sc.unit_settings.system = "METRIC"
sc.unit_settings.scale_length = 1.0
sc.view_settings.view_transform = "AgX"
sc.view_settings.exposure = -0.8
sc.frame_start, sc.frame_end = 1, DUR

# 客户文档要求逐帧图交 PNG 16 位（或 EXR）
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.render.image_settings.color_depth = "16"
sc.render.image_settings.compression = 15
# 输出路径必须在存盘之前设好，否则买家打开工程直接渲染会落到 /tmp/
sc.render.filepath = os.path.join(OUT, "04_render", "shot01", "frame_")

# ---- 地面与灯光（先地面，角色后建，避免被遮挡） ------------------
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
floor = bpy.context.object; floor.name = "ground_arena"
fmat = bpy.data.materials.new("M_floor"); floor.data.materials.append(fmat)
fmat.use_nodes = True
fb = fmat.node_tree.nodes["Principled BSDF"]
fb.inputs["Base Color"].default_value = (0.05, 0.05, 0.07, 1.0)
fb.inputs["Roughness"].default_value = 0.7

# ---- 角色骨架（12 根骨，清掉默认 Bone） --------------------------
bpy.ops.object.armature_add(location=(0, 0, 0))
arm = bpy.context.object; arm.name = "rig_hero"
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="EDIT")
eb = arm.data.edit_bones
for _b in list(eb):
    if _b.name == "Bone":
        eb.remove(_b)
root = eb.new("root"); root.head = (0, 0, 0); root.tail = (0, 0, 0.3)
spine = eb.new("spine"); spine.head = (0, 0, 0.3); spine.tail = (0, 0, 0.9); spine.parent = root
chest = eb.new("chest"); chest.head = (0, 0, 0.9); chest.tail = (0, 0, 1.25); chest.parent = spine
head = eb.new("head"); head.head = (0, 0, 1.25); head.tail = (0, 0, 1.45); head.parent = chest
l_up = eb.new("upper_arm.L"); l_up.head = (0.18, 0, 1.18); l_up.tail = (0.42, 0, 1.18); l_up.parent = chest
l_lo = eb.new("forearm.L"); l_lo.head = (0.42, 0, 1.18); l_lo.tail = (0.62, 0, 1.18); l_lo.parent = l_up
r_up = eb.new("upper_arm.R"); r_up.head = (-0.18, 0, 1.18); r_up.tail = (-0.42, 0, 1.18); r_up.parent = chest
r_lo = eb.new("forearm.R"); r_lo.head = (-0.42, 0, 1.18); r_lo.tail = (-0.62, 0, 1.18); r_lo.parent = r_up
l_leg = eb.new("thigh.L"); l_leg.head = (0.09, 0, 0.88); l_leg.tail = (0.09, 0, 0.48); l_leg.parent = spine
l_sh = eb.new("shin.L"); l_sh.head = (0.09, 0, 0.48); l_sh.tail = (0.09, 0, 0.08); l_sh.parent = l_leg
r_leg = eb.new("thigh.R"); r_leg.head = (-0.09, 0, 0.88); r_leg.tail = (-0.09, 0, 0.48); r_leg.parent = spine
r_sh = eb.new("shin.R"); r_sh.head = (-0.09, 0, 0.48); r_sh.tail = (-0.09, 0, 0.08); r_sh.parent = r_leg
bpy.ops.object.mode_set(mode="POSE")
pb = arm.pose.bones
# 关键：pose 骨默认是 QUATERNION，rotation_euler 关键帧在四元数模式下是死通道。
# 必须显式改成 XYZ，否则「动作」写了但实际不生效。
for b in pb:
    b.rotation_mode = "XYZ"
# 肩（绕 X）：起手 → 蓄力 → 挥砍 → 回气 → 收势
for f, rx in ((1, 0.0), (36, -0.55), (72, -1.15), (120, -0.75), (180, -1.15), (240, -0.35), (300, -0.1), (360, 0.0)):
    pb["upper_arm.L"].rotation_euler = (rx, 0, 0); pb["upper_arm.L"].keyframe_insert("rotation_euler", frame=f)
    pb["upper_arm.R"].rotation_euler = (-rx, 0, 0); pb["upper_arm.R"].keyframe_insert("rotation_euler", frame=f)
# 肘（绕 Y）：屈伸，配合肩形成挥砍
for f, ry in ((1, 0.0), (36, 0.35), (72, 1.25), (120, 0.8), (180, 1.25), (240, 0.4), (300, 0.1), (360, 0.0)):
    pb["forearm.L"].rotation_euler = (0, ry, 0); pb["forearm.L"].keyframe_insert("rotation_euler", frame=f)
    pb["forearm.R"].rotation_euler = (0, -ry, 0); pb["forearm.R"].keyframe_insert("rotation_euler", frame=f)
# 躯干微转，让动作不是纯上臂摆动
for f, rz in ((1, 0.0), (72, -0.18), (180, 0.18), (300, 0.0)):
    pb["chest"].rotation_euler = (0, 0, rz); pb["chest"].keyframe_insert("rotation_euler", frame=f)
bpy.ops.object.mode_set(mode="OBJECT")

# ---- 角色体块：沿骨段摆位，段与段相接，避免悬空断口 --------------
parts = []
def blob(name, loc, scale):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=1.0, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale
    return o
parts.append(blob("body_chest", (0, 0, 1.05), (0.17, 0.11, 0.24)))
parts.append(blob("body_hips", (0, 0, 0.85), (0.15, 0.11, 0.13)))
parts.append(blob("body_head", (0, 0, 1.34), (0.105, 0.10, 0.12)))
# 肩关节球：把躯干与上臂接起来
parts.append(blob("shoulder.L", (0.145, 0, 1.18), (0.085, 0.075, 0.075)))
parts.append(blob("shoulder.R", (-0.145, 0, 1.18), (0.085, 0.075, 0.075)))
# 上臂沿 X 覆盖 0.17–0.44，前臂沿 X 覆盖 0.40–0.63（与骨段一致且互相重叠）
parts.append(blob("arm_up.L", (0.305, 0, 1.18), (0.135, 0.055, 0.055)))
parts.append(blob("arm_lo.L", (0.515, 0, 1.18), (0.115, 0.05, 0.05)))
parts.append(blob("arm_up.R", (-0.305, 0, 1.18), (0.135, 0.055, 0.055)))
parts.append(blob("arm_lo.R", (-0.515, 0, 1.18), (0.115, 0.05, 0.05)))
# 腿沿 Z，与髋/膝相接
parts.append(blob("leg_thigh.L", (0.09, 0, 0.68), (0.07, 0.07, 0.22)))
parts.append(blob("leg_shin.L", (0.09, 0, 0.24), (0.058, 0.058, 0.24)))
parts.append(blob("leg_thigh.R", (-0.09, 0, 0.68), (0.07, 0.07, 0.22)))
parts.append(blob("leg_shin.R", (-0.09, 0, 0.24), (0.058, 0.058, 0.24)))

bpy.ops.object.select_all(action="DESELECT")
for p in parts: p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
char = bpy.context.object; char.name = "char_hero_body"
# 合并后对象会继承首个体的非等比缩放与位移；不 Apply 就让局部坐标 ≠ 世界坐标
# （评审实测：顶点位移会被放大 4.8 倍）。这里把变换烘进网格，局部=世界，量出来的才是米。
bpy.ops.object.transform_apply(location=True, scale=True)
cmat = bpy.data.materials.new("M_char"); char.data.materials.append(cmat)
cmat.use_nodes = True
cb = cmat.node_tree.nodes["Principled BSDF"]
cb.inputs["Base Color"].default_value = (0.22, 0.25, 0.32, 1.0)
cb.inputs["Roughness"].default_value = 0.5

# ---- 骨骼蒙皮：自动权重 ---------------------------------------
bpy.ops.object.select_all(action="DESELECT")
char.select_set(True); arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type="ARMATURE_AUTO")
arm.data.pose_position = "POSE"

# ---- 技能挂点：手骨上的空物体 ---------------------------------
bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0.62, 0, 1.18))
sock = bpy.context.object; sock.name = "skill_socket_hand.L"
sock.empty_display_size = 0.12
con = sock.constraints.new("CHILD_OF")
con.target = arm; con.subtarget = "forearm.L"; con.influence = 1.0

# ---- 技能特效：发光节点 + 驱动器触发逻辑 ------------------------
bpy.ops.object.empty_add(type="CIRCLE", radius=0.25, location=(0.62, 0, 1.18))
ctrl = bpy.context.object; ctrl.name = "skill_trigger_ctrl"
ctrl["cast_power"] = 1.0
try:
    ctrl.id_properties_ui("cast_power").update(min=0.0, max=3.0, soft_min=0.0, soft_max=3.0)
except Exception as exc:
    print("=== CUSTOM_PROP_UI_SKIPPED: %s ===" % exc)

bpy.ops.mesh.primitive_torus_add(major_radius=0.22, minor_radius=0.018,
                                 major_segments=48, minor_segments=10,
                                 location=(0.62, 0, 1.18), rotation=(0, 0.6, 0))
arc = bpy.context.object; arc.name = "skill_arc"
emat = bpy.data.materials.new("M_skill")
arc.data.materials.append(emat)
emat.use_nodes = True
en = emat.node_tree.nodes; el = emat.node_tree.links
eout = en["Material Output"]
ee = en.new("ShaderNodeEmission")
ee.inputs["Color"].default_value = (0.42, 0.78, 1.0, 1.0)
ee.name = "SKILL_EMISSION"
el.new(ee.outputs["Emission"], eout.inputs["Surface"])

drv = arc.driver_add("scale", 0).driver
dv = drv.variables.new(); dv.name = "p"; dv.type = "SINGLE_PROP"
dv.targets[0].id = ctrl; dv.targets[0].data_path = '["cast_power"]'
drv.expression = "0.2 + p * 0.8"
drv2 = ee.inputs["Strength"].driver_add("default_value").driver
dv2 = drv2.variables.new(); dv2.name = "p"; dv2.type = "SINGLE_PROP"
dv2.targets[0].id = ctrl; dv2.targets[0].data_path = '["cast_power"]'
drv2.expression = "p * 12.0"
for f, v in ((1, 0.05), (36, 0.2), (72, 1.0), (120, 0.7), (180, 1.0), (300, 0.05)):
    ctrl["cast_power"] = v
    ctrl.keyframe_insert(data_path='["cast_power"]', frame=f)

# 弧光与挂点刚性相连
bpy.ops.object.select_all(action="DESELECT")
arc.select_set(True); sock.select_set(True)
bpy.context.view_layer.objects.active = arc
arc.parent = sock
arc.matrix_parent_inverse = sock.matrix_world.inverted()

# ---- 粒子火花：Blender 4.2 属性名（size→radius_scale, seed 在 ps 上）----
skipped = []
def setp(obj, attr, val):
    try:
        setattr(obj, attr, val)
        return True
    except Exception as exc:
        skipped.append("%s=%s (%s)" % (attr, val, type(exc).__name__))
        return False
bpy.ops.mesh.primitive_plane_add(size=0.25, location=(0.62, 0, 1.18))
emit = bpy.context.object; emit.name = "skill_emitter"
bpy.ops.object.particle_system_add()
ps = emit.particle_systems[-1]
setp(ps, "seed", 7)
setp(ps.settings, "count", 160)
setp(ps.settings, "lifetime", 20)
setp(ps.settings, "frame_start", 36)
setp(ps.settings, "frame_end", 300)
setp(ps.settings, "radius_scale", 0.12)
setp(ps.settings, "size_random", 0.5)
setp(ps.settings, "factor_random", 0.5)
setp(ps.settings, "normal_factor", 0.85)
setp(ps.settings, "emit_from", "VERT")
setp(ps.settings, "use_rotation_instance", True)
setp(ps.settings, "rotation_factor_random", 0.6)
setp(ps.settings, "physics_type", "NEWTON")
setp(ps.settings, "mass", 0.02)
setp(ps.settings, "display_size", 0.12)
setp(ps.settings, "render_type", "HALO")
# 火花不该掉到地面以下：关重力（4.2 用 effector_weights.gravity）、给一点初速
try:
    ps.settings.effector_weights.gravity = 0.0
except Exception as exc:
    print("=== GRAVITY_OFF_SKIPPED: %s ===" % exc)
# 发射器挂到技能挂点，跟着手骨走
emit.parent = sock
emit.matrix_parent_inverse = sock.matrix_world.inverted()
# 火花用与刀光同一条发光材质链，火星才会发亮而不是灰色点
emit.data.materials.append(emat)
# 只藏发射器本体（那块小平面），粒子本身照常渲染
try:
    emit.show_instancer_for_render = False
except Exception as exc:
    print("=== INSTANCER_HIDE_SKIPPED: %s ===" % exc)
print("=== PARTICLE_SETTINGS_SKIPPED: %s ===" % (skipped if skipped else "NONE"))

# ---- 灯光与相机 -----------------------------------------------
bpy.ops.object.light_add(type="AREA", location=(2.5, -3.0, 3.2))
key = bpy.context.object; key.name = "key_skill"
key.data.energy = 80; key.data.size = 2.0
key.rotation_euler = (math.radians(60), 0, math.radians(35))
bpy.ops.object.light_add(type="POINT", location=(0.62, 0, 1.18))
skill_light = bpy.context.object; skill_light.name = "light_skill_point"
skill_light.data.energy = 30; skill_light.data.shadow_soft_size = 0.15
bpy.ops.object.camera_add(location=(2.1, -2.7, 1.55))
cam = bpy.context.object; cam.name = "cam_shot01"
cam.data.lens = 40
sc.camera = cam
cam.location = (2.1, -2.7, 1.55); cam.keyframe_insert("location", frame=1)
cam.location = (1.6, -2.1, 1.5); cam.keyframe_insert("location", frame=DUR)
cam.rotation_euler = (math.radians(78), 0, math.radians(40)); cam.keyframe_insert("rotation_euler", frame=1)
sc.timeline_markers.new("shot01_skill_cast", frame=1)

# ---- 交付树自包含：脚本副本 + 事实核验脚本 ----------------------
try:
    here = os.path.dirname(os.path.abspath(__file__))
    shutil.copy(os.path.abspath(__file__), os.path.join(OUT, "01_project", "build_char_skill.py"))
    src_verify = os.path.join(here, "verify_blend.py")
    shutil.copy(src_verify, os.path.join(OUT, "01_project", "verify_blend.py"))
    print("=== DELIVERY_TREE_SCRIPTS: copied ===")
except Exception as exc:
    print("=== DELIVERY_TREE_SCRIPTS_SKIPPED: %s ===" % exc)

VERIFY_SRC = """#!/usr/bin/env python3
\"\"\"只读核验交付工程里的事实（不修改任何文件）。

用法：blender -b -P verify_blend.py -- [blend路径]
默认核验同级目录的 char_skill.blend。
\"\"\"
import bpy, sys, os, json
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
here = os.path.dirname(os.path.abspath(__file__))
path = argv[0] if argv else os.path.join(here, "char_skill.blend")
bpy.ops.wm.open_mainfile(filepath=path)
sc = bpy.context.scene
arms = [o for o in sc.objects if o.type == "ARMATURE"]
meshes = [(o.name, len(o.data.vertices)) for o in sc.objects if o.type == "MESH"]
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
    "meshes": meshes,
    "empties": [o.name for o in sc.objects if o.type == "EMPTY"],
    "constraints": [(o.name, c.type, getattr(c, "target", None).name if getattr(c, "target", None) else None, getattr(c, "subtarget", None))
                    for o in sc.objects for c in o.constraints],
    "parents": [(o.name, o.parent.name if o.parent else None) for o in sc.objects],
    "particles": [(o.name, [(p.name, p.settings.count, p.settings.frame_start, p.settings.frame_end,
                             p.settings.lifetime, p.settings.radius_scale, p.settings.factor_random,
                             p.settings.emit_from, p.seed) for p in o.particle_systems])
                  for o in sc.objects if getattr(o, "particle_systems", None) and len(o.particle_systems)],
    "object_drivers": [(o.name, d.data_path, d.driver.expression) for o in sc.objects
                        if o.animation_data for d in o.animation_data.drivers],
    "material_drivers": [(m.name, d.data_path, d.driver.expression) for m in bpy.data.materials
                          if m.node_tree and m.node_tree.animation_data
                          for d in m.node_tree.animation_data.drivers],
    "custom_props": {o.name: {k: o[k] for k in o.keys()} for o in sc.objects if o.keys()},
}
print("###VERIFY###")
print(json.dumps(out, ensure_ascii=False, indent=1, default=str))
"""

# ---- 存盘（渲染输出路径已在上面设好） --------------------------
blend_path = os.path.join(OUT, "01_project", "char_skill.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
t_build = time.time() - t0

sc.frame_set(FRAME)
png = os.path.join(OUT, "04_render", "shot01", "frame_%04d.png" % FRAME)
sc.render.filepath = png
t1 = time.time()
bpy.ops.render.render(write_still=True)
t_render = time.time() - t1

print("=== BUILD_SECONDS=%.2f ===" % t_build)
print("=== RENDER_SECONDS=%.2f ===" % t_render)
print("=== RENDER_FILE=%s size=%s ===" % (png, os.path.getsize(png) if os.path.exists(png) else "MISSING"))
print("=== ENGINE=BLENDER %s CYCLES_CPU samples=%d res=%dx%d frame=%d ===" % (bpy.app.version_string, SAMPLES, RES_X, RES_Y, FRAME))
print("=== RENDER_PATH_IN_BLEND=%s ===" % os.path.join(OUT, "04_render", "shot01", "frame_"))
