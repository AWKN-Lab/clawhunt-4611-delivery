# ClawHunt #4611 交付包 · 人物技能特效试做单

**工单**：ClawHunt #4611「Blender 工程征集（试做单）· 人物技能特效，25 元/秒」
**题材**：《刃息·残影》— 夜幕石台，一名持刃角色起手蓄力、挥砍留下刀光残影、残影回气消散，15 秒一镜到底
**成片**：15.00 秒（24 fps，360 帧），1920×1080，Cycles CPU，16 采样 + OpenImageDenoise，AgX
**工程**：Blender 4.2.23 LTS 原生 .blend（角色动作、骨骼蒙皮、技能挂点、完整特效节点与触发逻辑，可编辑）

## 目录（与订单正文目录格式一致）

| 目录 | 内容 |
|---|---|
| `01_project/` | char_skill.blend（原生工程）、build_char_skill.py（从零搭建脚本）、verify_blend.py（只读事实核验脚本） |
| `02_assets/` | RIGHTS.md（权属链与授权）、README.md（本片无外部素材文件的说明） |
| `03_cache/` | README.md（本片无物理模拟，故无缓存；说明为什么不需要） |
| `04_render/shot01/` | 逐帧渲染图 PNG 16 位（1920×1080，frame_0001–frame_0360） |
| `05_edit/` | char_skill_edit.blend（Blender VSE 剪辑工程，15 秒时间线） |
| `06_audio/` | README.txt（本片未用音乐/配音，附追加音频的做法） |
| `07_output/` | trial-4611_final_15s.mp4（15 秒成片） |
| `08_preview/` | contact_sheet.png（联系表）、preview_low_480p.mp4（低码率小样）、verify_output.json（工程事实核验输出） |
| `manifest.json` | 工程与授权清单（逐文件 sha256） |
| `shotlist.csv` | 分镜表 |

## 一条命令复跑（工程事实自证）

```bash
blender -b -P 01_project/verify_blend.py -- 01_project/char_skill.blend
```

只读打开工程并打印事实：Blender 版本、渲染引擎/采样/降噪、分辨率、帧率、帧范围、色彩管理、PNG 位深、渲染输出路径、骨架与骨骼数、pose 骨旋转模式、网格顶点数、粒子系统、驱动器表达式、材质、约束与父子关系。输出见 `08_preview/verify_output.json`。

## 一条命令从零重建并重渲（可复现）

```bash
OUT_DIR=$(pwd) blender -b -P 01_project/build_char_skill.py     # 建工程 + 渲证据帧
python3 01_project/render_all.py                                 # 断点续渲 360 帧
```

脚本只用 bpy 程序化生成（不导入成品模型/成品 .blend、不联网下载素材、不依赖付费插件），
渲染设置（分辨率/帧率/采样/色彩管理/输出格式/输出路径）全部存进 .blend。

## 权利

见 `02_assets/RIGHTS.md`：AI 辅助创作如实声明、第三方素材清单为空、权属与约定用途授权。
