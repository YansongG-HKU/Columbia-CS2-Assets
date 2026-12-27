# 哥伦比亚大学 · Hamilton Hall 主入口与西翼

本批覆盖 1 个导入单元。差量重建后，Blender 4.3.2 回读 8 份 FBX，使用 7 组同镜图复核。远档主体合计 420 → 498 三角，独立 ZIP 合计 7.47 → 6.87 MB。按十进制计，本校完整候选 19 个导入单元中，最大单包 26.33 MB。单包只含导入文件，不重复装入脚本、对照图、历史版本或源项目。

## 入口证据与估算范围

[校方设施页](https://operations.cufo.columbia.edu/content/hamilton-hall)确认主入口有坡道，并单列 College Walk 入口。参照[校方外景](https://www.college.columbia.edu/cct/issue/summer19/article/class-notes)、[三门试件记录](../../_audit/20261124-hamilton-triple-entry-and-statue-trial.md)和[西墙检查记录](../../_audit/20261124-hamilton-lod2-west-wall-seam.md)，在这次的 8×4 模型上重新布置三门、四柱、两盏壁灯和门前平台。独立玻璃灯罩随支座一起移动，两个档的玻璃都保留专用对象。窗层与玻璃层分开核验。

- 保留 [源版](../../HamiltonHall/SOURCES.txt) 30.10 米屋顶、底部枢轴及两端各 0.40 米的檐口外挑。低区入口采用既有试件的四个踏面标高 0.17、0.34、0.51、0.68 米。右侧坡面横向展开 7.814 米，上端与平台齐平，脚部留 4 毫米厚度。楼层、柱高、踏步宽深、侧坡和灯位为试模尺寸，未测实地海拔和无障碍条件。
- 三道门移到同一组柱间。恢复被西翼遮住的 16 扇前窗及门区上层 3 扇窗。用简化的石质圆饰表示三处印记，另做 HAMILTON 题字和门板，未复制原石刻。未增加雕像、行人路径、College Walk 入口或独立校园坡道。原始照片没有装入模型。
- 近、中档削去西翼与主墙、屋顶及檐口重叠部分，接回阁楼、细石框和灯座。纠正柱脚与柱头反向面 576、288 个。按 1 毫米连接判断，离地构件组 489、90 组均降到零，三档外露同向重叠中心均清零。内部装配件仍有共边，未将模型视为单体密封实体。

## 交付文件实测

- [逐项测点](details/steps.json)每档 6,120 条踏面、3,306 条平台、5,439 条坡面、5,985 条门扇、12,308 条柱身射线。西墙五处剖面各 2,795 点，屋顶交界 7,874 点。使用重放后在 Blender 打开的交付文件。一次 512 像素扫描在 135° 方位、26° 仰角报出一个近档背面像素，重测同一像素内 21×21 条三维射线全部先命中正面，保留[原始记录](details/back/HamiltonHall.json)。
- 三档均为 372 组窗、744 个窗三角面。对应 UV 与顶点一致。每档 49,104 个采样点有墙体承托，间距约 0.06–0.09 米。近档有 470 点向外遇窗格横条，中远档省略细格。16 视图的窗面可见交并比 76.45% 和 84.90%，需看实际照明切档。近中档两盏灯另计各档 112 个玻璃三角。
- [半精度保护](details/operations/UV.json)在不扩大贴图的情况下对 5,530 种 UV 取样重新分配空间，沿用旧五张贴图的采样值。局部插值有变化，基础色通道绝对偏差的第 95 百分位为 0.258/255，最高约 13.17/255。另用[三处独立留白](details/operations/portal.json)制作门区材质。全套模拟半精度零面积三角面 7,454 → 0，原浮点及重建浮点均为零。
- [24 个角度](details/masked/HamiltonHall.json)的中远档主体平均轮廓交并比 98.50% → 99.66%，深度差超过 1 米的平均投影 27.15 → 5.95 平方米。中远档底部相差 5 厘米以上的投影 169.56 → 28.95 平方米。两侧较低点在 0.35 米以内的差异归零，余下主要是高处窗台和细线脚。正投影顶面相差 1 米以上还约 1.67 平方米，保留近中档外伸的阁楼窗台。深度差第 95 百分位的视角均值由 0.290 升至 0.316 米，远处窗台、柱身与门灯仍有简化。

## 分项证据

[统计表](assets.csv)含三档主体、附加层合计、原始字节数、压缩包摘要与轮廓投影。核验记录还列出逐文件摘要、单位、PNG 引用、着色法线、浮点 UV 与半精度敏感区。表中高差面积取中档和远档共同覆盖处，统计顶面高差大于 1 米的平面投影。此通用检查按几何计算，不扣除透明像素。轮廓检查包含 17 个视角。同镜图用固定色标记独立窗层、玻璃和其他特殊表面。

地面记录在同一栋建筑的局部米制坐标中，核对主体上下表面和 −0.125、0.025、0.35、1.25 米四个高度的切线。线长包含内侧面和重合线，面积包含架空层与檐口。局部切档偏差不能直接换算为实景海拔误差，也不能单凭最低点判断悬浮或穿地。

| 资产和证据 | 远档主体三角 | 远档全层三角 | 高差面积 m² | ZIP MB | 同镜 |
|---|---:|---:|---:|---:|---|
| [HamiltonHall](records/HamiltonHall.json) · [地面](details/HamiltonHall-grade.json) | 420 → 498 | 1242 | 9.51 → 1.67 | 7.47 → 6.87 | [正面](views/HamiltonHall-main.webp) · [入口](views/HamiltonHall-entry.webp) · [翼楼](views/HamiltonHall-junction.webp) · [背面](views/HamiltonHall-rear.webp) · [门洞](views/HamiltonHall-door.webp) · [侧坡](views/HamiltonHall-walk.webp) · [题带](views/HamiltonHall-band.webp) |

## 重建和回读

本次增量基于提交 `6f876771f44378f47c386dcfbac795a15209a9ab`。先按[屋面参考版](../20261226-roof-reference)说明在独立路径还原 `work/ref`，保留原目录。下列命令从当前候选目录执行，脚本按[层次表](layers.json)自动重放全部前置差量，输出目录必须尚未创建。三校分开重建，芝大独立住宅与食堂的组合场景不混入独立单元。

```sh
python replay.py work/ref work/staged
python pack.py work/staged index.json work/zips work/sizes.json
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 --python scan_blender.py -- work/staged work/cache index.json '.'
python check_delivery.py work/staged work/cache
python replay.py work/ref work/previous --previous
blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 --python proof.py -- work/previous work/staged index.json cameras.json work/proof
```

[完整目录](full.json)与[单包摘要](packages.json)覆盖全校。上述打包与回读仅处理 [本批单元](index.json)。若要打包全部单元，给 `pack.py` 传入 `full.json`。两个图像输入目录分别是本次修改前后的同一批资产。重建用 CPython 3.12、NumPy、zstandard、zlib 1.3.2 和 Pillow，按最终字节摘要校验。重新烘焙可能因浮点库和分图方式产生不同字节，交付复验以本次锁定的差量重建为准。

[建模和测量代码](tools)供追溯。附加剖面测量使用 embreex、SciPy、Shapely 等依赖。可在工作副本内用 `g++ -O3 -std=c++17 -fPIC -shared tools/raster.cpp -o tools/raster.so` 构建正交投影工具。执行下列追加命令可复测地面及专项测点。

```sh
cp index.json work/index.json
python tools/grade_sections.py work work/sections
g++ -O3 -std=c++17 -shared -fPIC tools/support_scan.cpp -o tools/tri_ties.so
mkdir -p prior
python - <<'PY'
import json,pathlib
d=json.load(open('patches/manifest.json'))['assets']
rows=json.load(open('index.json'))
pathlib.Path('prior/index.json').write_text(json.dumps({k:dict(base=v['base'],final=d[k]['original']) for k,v in rows.items()}))
PY
mv work/previous prior/staged
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 --python scan_blender.py -- prior/staged prior/cache prior/index.json '.'
python tools/window_integrity.py work work/windows-uv.json
cmp work/windows-uv.json details/windows-uv.json
python tools/hamilton_check.py prior work work/steps.json
cmp work/steps.json details/steps.json
python tools/masked_lod.py prior work work/masked Columbia/HamiltonHall
cmp work/masked/Columbia/HamiltonHall.json details/masked/HamiltonHall.json
python tools/approach.py work work/street
cmp work/street/Columbia/HamiltonHall.json details/approach/HamiltonHall.json
```

### 导入前提示

只导入重建出的 HamiltonHall 目录及其 settings.json 和相对路径贴图。先在平地复查侧坡接点、门前平台、东西檐口和两盏玻璃灯，再看斜坡、碰撞、夜间窗格切换及保存重载。旧试件的哈希不用于确认本次模型。

## 验收边界

2026-12-27 查阅 [Paradox 建筑资产流程](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings)和[导入指引](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/adding-custom-assets)。本项目用 500 个三角面筛查远档主体开销，分别核算独立窗层和玻璃。缩减三角面后，仍需检查真实设备上的材质、反射、采样与切换距离。离线首检累计为三校 119 个独立资产，另计宾大 Quad 34 段。编辑器及游戏仍为 0/153。

后续在获准的独立 CS2 环境逐项导入。按文件 SHA 记录版本、导入警告、平地和坡地的落地、入口碰撞、昼夜窗面、玻璃、各距离切档与保存重载。待实机和标注疑项关闭后再评估合并，当前保持草稿。
