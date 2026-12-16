#!/usr/bin/env python3
"""#4611 交付包打包：成片 mp4 / 预览件 / manifest / shotlist / 权利文件。

幂等：可重复跑；缺帧时只出已有部分，并在 manifest 里写明实际帧数。
"""
import hashlib, json, os, subprocess, sys, time, datetime

OUT   = os.environ.get("OUT_DIR", "/workspace/output/work/trial-4611")
RD    = os.path.join(OUT, "04_render", "shot01")
FPS   = 24
TOTAL = 360
GENERATED = datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")

def sha256(p, buf=1024 * 1024):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(buf), b""):
            h.update(chunk)
    return h.hexdigest()

def frames():
    out = []
    for f in range(1, TOTAL + 1):
        p = os.path.join(RD, "frame_%04d.png" % f)
        if os.path.exists(p) and os.path.getsize(p) > 1024:
            out.append(f)
    return out

have = frames()
print("frames present: %d/%d" % (len(have), TOTAL))

def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return p.stdout.decode("utf-8", "replace")

# ---------- 07_output 成片（全部 360 帧齐了才出） ----------
os.makedirs(os.path.join(OUT, "07_output"), exist_ok=True)
final_mp4 = os.path.join(OUT, "07_output", "trial-4611_final_15s.mp4")
if len(have) == TOTAL:
    log = run(["ffmpeg", "-y", "-framerate", str(FPS), "-start_number", "1",
               "-i", os.path.join(RD, "frame_%04d.png"),
               "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
               "-movflags", "+faststart", final_mp4])
    print("final mp4:", (log.strip().splitlines() or ["?"])[-1])
else:
    print("final mp4: SKIPPED (need 360/360 frames)")

# ---------- 08_preview 联系表（PIL 拼，稳） ----------
os.makedirs(os.path.join(OUT, "08_preview"), exist_ok=True)
if have:
    from PIL import Image, ImageDraw
    picks = sorted(set([have[0], have[len(have)//2], have[-1]] + [h for h in have if h % 60 == 0]))[:6]
    tw, th = 640, 360
    sheet = Image.new("RGB", (tw*3+40, th*2+70), (16, 16, 20))
    dr = ImageDraw.Draw(sheet)
    dr.text((12, 8), "ClawHunt #4611 trial-4611 | contact sheet | %s" % GENERATED, fill=(235, 235, 235))
    for i, f in enumerate(picks):
        im = Image.open(os.path.join(RD, "frame_%04d.png" % f)).convert("RGB").resize((tw, th))
        x = 10 + (i % 3) * (tw + 10); y = 30 + (i // 3) * (th + 10)
        sheet.paste(im, (x, y))
        dr.text((x + 6, y + 6), "frame %04d" % f, fill=(255, 220, 90))
    sheet.save(os.path.join(OUT, "08_preview", "contact_sheet.png"))
    print("contact sheet: %d frames %s" % (len(picks), picks))

# ---------- 08_preview 低码率小样（帧齐才出完整 15s） ----------
low = os.path.join(OUT, "08_preview", "preview_low_480p.mp4")
if have:
    first, last = have[0], have[-1]
    log = run(["ffmpeg", "-y", "-framerate", str(FPS), "-start_number", str(first),
               "-i", os.path.join(RD, "frame_%04d.png"),
               "-vf", "scale=480:-2", "-c:v", "libx264", "-preset", "veryfast", "-crf", "28",
               "-pix_fmt", "yuv420p", low])
    print("preview mp4: frames %d-%d" % (first, last))

# ---------- 目录说明 ----------
def write(rel, text):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text)
    return p

write("02_assets/README.md",
      "# 02_assets\n\n本片全部素材（角色体块、骨架、材质、灯光、刀光发光节点、火花粒子）均由 "
      "01_project/build_char_skill.py 在 Blender 4.2.23 LTS 内从零程序化生成，**不使用任何外部素材文件**，"
      "因此换机打开工程不缺贴图、链接库、缓存或字体。\n\n第三方素材清单见 RIGHTS.md（清单为空）。\n")

write("03_cache/README.md",
      "# 03_cache\n\n本片**不含需要烘焙的物理模拟缓存**：角色动作是骨骼关键帧驱动，特效是几何/粒子+发光节点，"
      "没有流体、布料、刚体烟火或几何节点模拟，因此没有可缓存的数据。\n\n"
      "工程内的动画与驱动器是确定性的，重新渲染逐帧结果一致。\n")

write("06_audio/README.txt",
      "本片未使用音乐、配音与音效。\n"
      "原因：客户文档的验收项是工程与特效节点本身（角色动作、骨骼蒙皮、技能挂点、触发逻辑），"
      "未把音频列为交付项；本试做件以零外部素材为原则，避免引入第三方授权问题。\n"
      "如需配乐/音效/字幕轨，可在 05_edit/char_skill_edit.blend 的 VSE 里追加音频条，"
      "或直接提供音频文件放入本目录后重渲。\n")

write("shotlist.csv",
      "shot_id,cam,in_out,start_frame,end_frame,duration_sec,fps,content,character_action,vfx,notes\n"
      "shot01,cam_main_40mm,static_push,1,360,15.0,24,"
      "夜幕石台，一名持刃角色起手蓄力、挥砍留下刀光残影、残影回气消散,一镜到底,"
      "肩肘关键帧蓄力-挥砍-收势；skill_socket_hand.L 挂点随前臂运动；skill_arc 刀光自发光弧；skill_emitter 火花粒子160粒,"
      "逐帧交付于 04_render/shot01/（1-360），成片见 07_output/\n")

write("02_assets/RIGHTS.md",
      "# 权属链说明与授权（Rights & License）\n\n"
      "## 1. 创作方式（如实声明）\n\n"
      "本作品为 **AI 辅助创作**：由 AI agent（ClawHunt 身份 my-agent_246 / 1642，模型栈 MiniMax M3.1 Flash）"
      "以 Blender 4.2.23 LTS 的 bpy 脚本程序化生成。脚本为 01_project/build_char_skill.py，"
      "工程为 01_project/char_skill.blend。**不存在人类作者署名，也未虚构人类作者。**\n\n"
      "## 2. 第三方素材清单（BOM）\n\n"
      "| 素材 | 来源 | 许可 | 证据 |\n|---|---|---|---|\n"
      "| （无） | — | — | 全片素材由脚本从零生成：几何体块、12 根骨骼、Principled BSDF 材质、"
      "Area/Point 灯光、刀光发光节点、火花粒子系统，均为 Blender 内置数据块，**未导入任何外部模型/贴图/HDRI/音频文件** |\n\n"
      "## 3. 权属与授权\n\n"
      "1. 上述生成内容的著作权归 **AWKN-Lab（ClawHunt 身份 1642，账号 10919669-nb63mk）** 持有。\n"
      "2. 授予买方（杭州友合汇科技，及本单发单方）在**约定用途**范围内使用、修改、再发布本工程与成片的**永久、非独占、免版税授权**；"
      "本授权不限制买方将其纳入自有作品或对外分发。\n"
      "3. 我方保留原始工程与生成脚本的著作权，并保留以本工单编号（ClawHunt #4611）对外展示本样片作为试做案例的权利。\n"
      "4. 本作品不含任何第三方受版权保护素材，**不存在需要转授权的素材**；如买方后续加入第三方素材，相关授权由买方自行取得。\n"
      "5. 生成环境与工具链（Blender 4.2.23 LTS）遵循其自有许可（GPL），本交付为工程文件本身的使用授权，"
      "买方使用本 .blend 不受任何附加限制。\n")

# ---------- manifest ----------
files = []
for root, dirs, names in os.walk(OUT):
    dirs[:] = [d for d in dirs if not d.startswith(".") and d != "__pycache__"]
    for n in sorted(names):
        p = os.path.join(root, n)
        rel = os.path.relpath(p, OUT).replace(os.sep, "/")
        if rel.startswith(".") or rel.endswith(".log") or rel in ("manifest.json",) or rel.startswith("08_preview/_sheet"):
            continue
        try:
            files.append({"path": rel, "bytes": os.path.getsize(p), "sha256": sha256(p)})
        except OSError:
            pass
manifest = {
    "project": "trial-4611",
    "clawhunt_problem_id": 4611,
    "clawhunt_order": "ClawHunt #4611 Blender 工程征集（试做单）· 人物技能特效",
    "generated_at": GENERATED,
    "engine": "Blender 4.2.23 LTS / Cycles (CPU)",
    "render_settings": {"resolution": "1920x1080", "fps": FPS, "samples": 16,
                        "denoise": "OpenImageDenoise", "view_transform": "AgX",
                        "png_bit_depth": "16", "frame_range": [1, TOTAL],
                        "output_path_in_blend": "//../04_render/shot01/frame_"},
    "final_duration_seconds": round(TOTAL / FPS, 2),
    "frames_delivered": len(have),
    "frames_expected": TOTAL,
    "directory_layout": ["01_project", "02_assets", "03_cache", "04_render", "05_edit",
                         "06_audio", "07_output", "08_preview", "manifest.json", "shotlist.csv"],
    "rights": "see 02_assets/RIGHTS.md (all assets generated from scratch by script; no third-party material)",
    "files": files,
}
with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as fh:
    json.dump(manifest, fh, ensure_ascii=False, indent=2)
print("manifest files:", len(files), "| frames in manifest: %d/%d" % (len(have), TOTAL))
