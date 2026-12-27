# 哥伦比亚大学 · Butler Library 坡道、柱廊及正门

本批覆盖 1 个导入单元。差量重建后，Blender 4.3.2 回读 11 份 FBX，使用 7 组同镜图复核。远档主体合计 500 → 500 三角，独立 ZIP 合计 7.87 → 8.02 MB。按十进制计，本校完整候选 19 个导入单元中，最大单包 26.33 MB。单包只含导入文件，不重复装入脚本、对照图、历史版本或源项目。

## 北侧入口、东西向坡道和十四根柱

[校方设施记录](https://operations.cufo.columbia.edu/content/butler-library)和[广场改造竣工记录](https://cufo.columbia.edu/news/university-officials-join-recognize-butler-plaza-and-lawn-restoration-project-completion)确认了主门、东西两条坡道和更远的北向通路。[正面照片](https://commons.wikimedia.org/wiki/File:2014_Columbia_University_Butler_Library_entrance_wide.jpg)用于辨认门扇、灯和题字。保留[原模型](../../ButlerLibrary/SOURCES.txt)的地块，参照[旧入口试件](../../_audit/20261124-butler-central-entry-and-side-approaches.md)和[屋面记录](../../_audit/20261126-butler-lod2-roof-parapet.md)重做本轮 FBX。场地边界以外的北向坡道未建。局部标高为模型估算，不能用来判定通行条件。

- 调整居中的双扇门、上方斜格和简化门额。两盏玻璃灯移到两侧，修正玻璃被金属件完全挡住的问题。前部原来 45 厘米悬空的底座向下接到地面，中央平台高 0.50 米，东西两侧各延伸 11 米至 6 毫米厚的坡脚。保留草面 +0.30 米和屋顶设备间 +31.40 米。
- 使石饰、拱顶和窗框避开上层窗，补齐被实体占据的窗位，后门上原先重叠的一窗改配西端。三档 448 个窗位共用相同坐标和 UV。柱后墙独立取样，远处保留十四根五边形柱、两翼和四组屋面设备。
- [Blender 回导专项](details/steps.json)每档检查 18,722 个坡面点、7,155 个平台点、11,084 个前基座底点、47,530 个柱身点和 59,136 个窗面点。全部有对应承托面，近档有 560 个窗面点前方为窗格。两档各 5,550 条灯具正视射线先命中玻璃，玻璃与内芯相距约 10 至 34 毫米。悬离地面构件组从 70 / 12 / 0 降至各档零，同向重叠外露中心从 3,433 / 112 / 21 降至各档零。远档草面下用原花坛顶面支承，省略中档 4 厘米填层。独立草层需随主体一起加载，24 个角度以 731 像素检测组合后无背面首命中。保留相交石饰和局部开边，未将整栋布尔合并。
- [模拟半精度检查](details/operations/UV.json)把会塌缩或翻转的 101,006 个三角面按 19,509 组原采样位置迁移，保持图集尺寸。重新打开全部 FBX 后模拟半精度零面积 100,187 → 0。迁移前后每个原样区测 28 点，基础色通道偏差第 95 百分位为 0.467/255，最高约 9.05/255。控制图有四组局部偏差超过 3/255，最大 26.96/255。门牌和门扇另占[三个留白区](details/operations/portal.json)。
- [24 个角度](details/masked/ButlerLibrary.json)中远档主体平均轮廓交并比 97.59% → 99.81%，深度差超过 1 米的平均投影 146.67 → 33.39 平方米，深度差第 95 百分位的视角均值 0.777 → 0.414 米。正投影底面相差 5 厘米以上的面积 4,226.17 → 25.44 平方米，其中任一档底面不高于 35 厘米的差异归零。剩余差别集中在窗台、线脚和高处细节，远档简化门灯和细窗格。

## 分项证据

[统计表](assets.csv)含三档主体、附加层合计、原始字节数、压缩包摘要与轮廓投影。核验记录还列出逐文件摘要、单位、PNG 引用、着色法线、浮点 UV 与半精度敏感区。表中高差面积取中档和远档共同覆盖处，统计顶面高差大于 1 米的平面投影。此通用检查按几何计算，不扣除透明像素。轮廓检查包含 17 个视角。同镜图用固定色标记独立窗层、玻璃和其他特殊表面。

地面记录在同一栋建筑的局部米制坐标中，核对主体上下表面和 −0.125、0.025、0.35、1.25 米四个高度的切线。线长包含内侧面和重合线，面积包含架空层与檐口。局部切档偏差不能直接换算为实景海拔误差，也不能单凭最低点判断悬浮或穿地。

| 资产和证据 | 远档主体三角 | 远档全层三角 | 高差面积 m² | ZIP MB | 同镜 |
|---|---:|---:|---:|---:|---|
| [ButlerLibrary](records/ButlerLibrary.json) · [地面](details/ButlerLibrary-grade.json) | 500 → 500 | 1400 | 99.88 → 0.0 | 7.87 → 8.02 | [正面](views/ButlerLibrary-main.webp) · [入口](views/ButlerLibrary-entry.webp) · [坡脚](views/ButlerLibrary-end.webp) · [柱廊](views/ButlerLibrary-west.webp) · [后墙](views/ButlerLibrary-back.webp) · [屋面](views/ButlerLibrary-roof.webp) · [门洞](views/ButlerLibrary-door.webp) |

## 重建和回读

本次增量基于提交 `1021b6263271f64d230818a42c5173c691488da0`。先按[屋面参考版](../20261226-roof-reference)说明在独立路径还原 `work/ref`，保留原目录。下列命令从当前候选目录执行，脚本按[层次表](layers.json)自动重放全部前置差量，输出目录必须尚未创建。三校分开重建，芝大独立住宅与食堂的组合场景不混入独立单元。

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
python tools/butler_check.py prior work work/steps.json
cmp work/steps.json details/steps.json
python tools/masked_lod.py prior work work/masked Columbia/ButlerLibrary
cmp work/masked/Columbia/ButlerLibrary.json details/masked/ButlerLibrary.json
python tools/approach.py work work/street
cmp work/street/Columbia/ButlerLibrary.json details/approach/ButlerLibrary.json
```

### 试导入

仅导入重建目录 ButlerLibrary，保留 settings.json、相对贴图和各独立层。在实际编辑器检查草面覆盖、坡脚接地、主门路径及碰撞，白天和夜间观察柱间阴影、窗格、控制图和玻璃灯。平地、斜坡各保存再重载。

## 验收边界

2026-12-27 查阅 [Paradox 建筑资产流程](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings)和[导入指引](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/adding-custom-assets)。本项目用 500 个三角面筛查远档主体开销，分别核算独立窗层和玻璃。缩减三角面后，仍需检查真实设备上的材质、反射、采样与切换距离。离线首检累计为三校 119 个独立资产，另计宾大 Quad 34 段。编辑器及游戏仍为 0/153。

后续在获准的独立 CS2 环境逐项导入。按文件 SHA 记录版本、导入警告、平地和坡地的落地、入口碰撞、昼夜窗面、玻璃、各距离切档与保存重载。待实机和标注疑项关闭后再评估合并，当前保持草稿。
