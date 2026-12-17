# ClawHunt #4611 验收证据（逐条 AC → 可复算命令 → 逐字输出）

> 生成时间（UTC）：2026-12-16T22:52:25Z
> 复算入口：blender -b -P 01_project/verify_blend.py -- 01_project/char_skill.blend

## 证据 1 · 工程事实（只读核验脚本逐字输出）

```
{
 "blend": "01_project/char_skill.blend",
 "blender": "4.2.23 LTS",
 "engine": "CYCLES",
 "device": "CPU",
 "samples": 8,
 "denoise": true,
 "denoiser": "OPENIMAGEDENOISE",
 "res": [
  1280,
  720
 ],
 "fps": 24,
 "frames": [
  1,
  360
 ],
 "view_transform": "AgX",
 "png_color_depth": "16",
 "render_filepath": "//../04_render/shot01/frame_",
 "armatures": [
  "rig_hero"
 ],
 "bone_count": 12,
 "bones": [
  "chest",
  "forearm.L",
  "forearm.R",
  "head",
  "root",
  "shin.L",
  "shin.R",
  "spine",
  "thigh.L",
  "thigh.R",
  "upper_arm.L",
  "upper_arm.R"
 ],
 "pose_rotation_modes": [
  "XYZ"
 ],
 "pose_bone_rotation_modes": {
  "root": "XYZ",
  "spine": "XYZ",
  "chest": "XYZ",
  "head": "XYZ",
  "upper_arm.L": "XYZ",
  "forearm.L": "XYZ",
  "upper_arm.R": "XYZ",
  "forearm.R": "XYZ",
  "thigh.L": "XYZ",
  "shin.L": "XYZ",
  "thigh.R": "XYZ",
  "shin.R": "XYZ"
 },
 "animated_pose_bones": [
  "chest",
  "forearm.L",
  "forearm.R",
  "upper_arm.L",
  "upper_arm.R"
 ],
 "meshes": [
  [
   "ground_arena",
   4
  ],
  [
   "char_hero_body",
   2886
  ],
  [
   "skill_arc",
   480
  ],
  [
   "skill_emitter",
   4
  ]
 ],
 "empties": [
  "skill_socket_hand.L",
  "skill_trigger_ctrl"
 ],
 "constraints": [
  [
   "skill_socket_hand.L",
   "CHILD_OF",
   "rig_hero",
   "forearm.L"
  ]
 ],
 "parents": [
  [
   "ground_arena",
   null
  ],
  [
   "rig_hero",
   null
  ],
  [
   "char_hero_body",
   "rig_hero"
  ],
  [
   "skill_socket_hand.L",
   null
  ],
  [
   "skill_trigger_ctrl",
   null
  ],
  [
   "skill_arc",
   "skill_socket_hand.L"
  ],
  [
   "skill_emitter",
   "skill_socket_hand.L"
  ],
  [
   "key_skill",
   null
  ],
  [
   "light_skill_point",
   null
  ],
  [
   "cam_shot01",
   null
  ]
 ],
 "particles": [
  [
   "skill_emitter",
   [
    [
     "ParticleSystem",
     160,
     36.0,
     300.0,
     20.0,
     0.11999999731779099,
     0.5,
     "VERT",
     7
    ]
   ]
  ]
 ],
 "object_drivers": [
  [
   "skill_arc",
   "scale",
   "0.2 + p * 0.8"
  ]
 ],
 "material_drivers": [
  [
   "M_skill",
   "nodes[\"SKILL_EMISSION\"].inputs[1].default_value",
   "p * 12.0"
  ]
 ],
 "custom_props": {
  "skill_trigger_ctrl": {
   "cast_power": 0.05
  }
 },
 "pose_eval": {
  "rest_frame": 1,
  "pose_frame": 180,
  "max_vertex_displacement_m": 0.435405,
  "verts_compared": 2886
 }
}
```

## 证据 2 · 逐帧图抽检（首/中/尾）

frame_0001.png  2032281 B  sha256=1666ef1210e87e32e2b94eebdf319acf7c2aff2fbf7f8ae732c83f5e00573fba
frame_0181.png  2178577 B  sha256=733e59574d966c9e66b4ac0f28cb0c8b105064b871a356a94e96f4a01a4763d6
frame_0360.png  2040284 B  sha256=801842852979fd9fd89ba5282cbca62e78833de63fa2e1759ca10bb572194b10

## 证据 3 · 交付物清单与哈希

manifest.json 覆盖 402 个文件（仓内全部文件，manifest.json 自身因自引用不列入），逐文件 sha256；本文件与 manifest 同源生成。两份文档的哈希与字节数以 manifest.json 中记录为准。

## 证据 4 · 权利文件

02_assets/RIGHTS.md：AI 辅助创作如实声明、第三方素材 BOM 为空、权属与约定用途授权。

## 证据 5 · 已知限制

见 DELIVERY.md 第 4 节（逐条列出，含交付逐帧图分辨率/采样档与投标稿的差异及原因）。
