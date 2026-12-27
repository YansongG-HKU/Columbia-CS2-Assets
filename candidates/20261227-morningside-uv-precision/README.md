# 哥伦比亚大学 · 15 栋主体 UV、窗层和无损压缩

本批覆盖 15 个导入单元。差量重建后，Blender 4.3.2 回读 119 份 FBX，使用 22 组同镜图复核。远档主体合计 6,641 → 6,641 三角，独立 ZIP 合计 171.47 → 162.23 MB。按十进制计，本校完整候选 19 个导入单元中，最大单包 23.67 MB。单包只含导入文件，不重复装入脚本、对照图、历史版本或源项目。

### UV 复验

- 15 栋分别回读近、中、远三档，共 1,150,147 个三角面。30 份近中档主体和 15 份窗层的 UV 有改动。所有档的三角索引、位置、法线、单位、贴图相对引用和 settings 共享关系完全保留。此前校正过的独立玻璃层未改。每栋可查[实际读回结果](details/fidelity)与[分区、窗层和 PNG 处理记录](details/operations)。
- 原精度检查改前改后均无零面积 UV。另将坐标转成浮点半精度复算有向面积，检查面收缩、翻转和过小投影。主体 385,067 → 0 个风险面，窗层 66 → 0。该项是压力测试，不据此推定 CS2 的内部精度。Dodge、Havemeyer、Lerner、Mathematics 和 Schermerhorn 按三档共同处理窗格，保留房间所属网格与投影。
- 五类贴图均保持分辨率，按原图材质重采样。Kent、Low Memorial、Mathematics 和 St Paul’s 的 38 处纹理取样再校正。对每个三角面取十个重心坐标，在原分辨率下做双线性比较。改动区域 19,253,350 个采样的最大通道差为 2.730／255，平均 0.038／255。未移动且所用图像有过改动的区域复查 34,824,360 个采样，差值全为零。最后一道 PNG 编码优化逐像素无损，优化前的图集重排另按上述误差验收。重放差量无需安装编码器。
- 模拟半精度取样的通道误差超过 8／255 的位置由 68,104 减至 16,942，最大误差仍可达 127.5／255。细线缩小后的滤波、夜景、点灯和真实切档仍需进编辑器检查。[22 组相同机位](views)含 118 帧，独立窗层和玻璃以统一颜色展示。

## 分项证据

[统计表](assets.csv)含三档主体、附加层合计、原始字节数、压缩包摘要与轮廓投影。核验记录还列出逐文件摘要、单位、PNG 引用、着色法线、浮点 UV 与半精度敏感区。表中高差面积取中档和远档共同覆盖处，统计顶面高差大于 1 米的平面投影。此通用检查按几何计算，不扣除透明像素。轮廓检查包含 17 个视角。同镜图用固定色标记独立窗层、玻璃和其他特殊表面。

地面记录在同一栋建筑的局部米制坐标中，核对主体上下表面和 −0.125、0.025、0.35、1.25 米四个高度的切线。线长包含内侧面和重合线，面积包含架空层与檐口。局部切档偏差不能直接换算为实景海拔误差，也不能单凭最低点判断悬浮或穿地。

| 资产和证据 | 远档主体三角 | 远档全层三角 | 高差面积 m² | ZIP MB | 同镜 |
|---|---:|---:|---:|---:|---|
| [DodgeHall](records/DodgeHall.json) · [地面](details/DodgeHall-grade.json) | 440 → 440 | 932 | 0.4 → 0.4 | 10.10 → 9.58 | [全景](views/DodgeHall-main.webp) |
| [FayerweatherHall](records/FayerweatherHall.json) · [地面](details/FayerweatherHall-grade.json) | 500 → 500 | 904 | 0.39 → 0.39 | 8.89 → 8.22 | [全景](views/FayerweatherHall-main.webp) |
| [FurnaldHall](records/FurnaldHall.json) · [地面](details/FurnaldHall-grade.json) | 444 → 444 | 1033 | 1.0 → 1.0 | 6.96 → 6.39 | [全景](views/FurnaldHall-main.webp) |
| [HavemeyerHall](records/HavemeyerHall.json) · [地面](details/HavemeyerHall-grade.json) | 500 → 500 | 1524 | 3.45 → 3.45 | 7.33 → 7.10 | [全景](views/HavemeyerHall-main.webp) · [局部](views/HavemeyerHall-surface.webp) |
| [JohnJayHall](records/JohnJayHall.json) · [地面](details/JohnJayHall-grade.json) | 460 → 460 | 1988 | 3.74 → 3.74 | 7.02 → 6.73 | [全景](views/JohnJayHall-main.webp) · [局部](views/JohnJayHall-surface.webp) |
| [KentHall](records/KentHall.json) · [地面](details/KentHall-grade.json) | 500 → 500 | 1005 | 0.59 → 0.59 | 9.32 → 9.17 | [全景](views/KentHall-main.webp) |
| [LernerHall](records/LernerHall.json) · [地面](details/LernerHall-grade.json) | 374 → 374 | 1527 | 4.08 → 4.08 | 8.79 → 8.02 | [全景](views/LernerHall-main.webp) · [局部](views/LernerHall-surface.webp) |
| [LewisohnHall](records/LewisohnHall.json) · [地面](details/LewisohnHall-grade.json) | 500 → 500 | 931 | 0.68 → 0.68 | 9.05 → 8.70 | [全景](views/LewisohnHall-main.webp) · [局部](views/LewisohnHall-surface.webp) |
| [LowMemorialLibrary](records/LowMemorialLibrary.json) · [地面](details/LowMemorialLibrary-grade.json) | 499 → 499 | 733 | 80.86 → 80.86 | 23.06 → 23.67 | [全景](views/LowMemorialLibrary-main.webp) · [局部](views/LowMemorialLibrary-surface.webp) |
| [MathematicsHall](records/MathematicsHall.json) · [地面](details/MathematicsHall-grade.json) | 80 → 80 | 441 | 0.0 → 0.0 | 10.04 → 9.89 | [全景](views/MathematicsHall-main.webp) |
| [PhilosophyHall](records/PhilosophyHall.json) · [地面](details/PhilosophyHall-grade.json) | 500 → 500 | 1027 | 1.37 → 1.37 | 7.85 → 7.55 | [全景](views/PhilosophyHall-main.webp) |
| [PupinHall](records/PupinHall.json) · [地面](details/PupinHall-grade.json) | 500 → 500 | 1958 | 1.49 → 1.49 | 7.63 → 7.63 | [全景](views/PupinHall-main.webp) |
| [SchermerhornHall](records/SchermerhornHall.json) · [地面](details/SchermerhornHall-grade.json) | 500 → 500 | 1226 | 0.23 → 0.23 | 8.87 → 8.26 | [全景](views/SchermerhornHall-main.webp) · [局部](views/SchermerhornHall-surface.webp) |
| [StPaulsChapel](records/StPaulsChapel.json) · [地面](details/StPaulsChapel-grade.json) | 500 → 500 | 923 | 19.53 → 19.53 | 20.22 → 18.02 | [全景](views/StPaulsChapel-main.webp) · [局部](views/StPaulsChapel-surface.webp) |
| [UrisHall](records/UrisHall.json) · [地面](details/UrisHall-grade.json) | 344 → 344 | 410 | 21.7 → 21.7 | 26.33 → 23.32 | [全景](views/UrisHall-main.webp) |

## 重建和回读

本次增量基于提交 `50187bffcd4f5188d96b2a60c767caee871a3ff1`。先按[屋面参考版](../20261226-roof-reference)说明在独立路径还原 `work/ref`，保留原目录。下列命令从当前候选目录执行，脚本按[层次表](layers.json)自动重放全部前置差量，输出目录必须尚未创建。三校分开重建，芝大独立住宅与食堂的组合场景不混入独立单元。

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
python tools/uv_fidelity.py prior work work/fidelity
python tools/masked_lod.py prior work work/masked $(python -c 'import json;print(*json.load(open("index.json")))')
python tools/approach.py work work/street
python tools/contact_views.py work work/low
python - <<'PY'
import json
from pathlib import Path
for k in json.load(open('index.json')):
    nm=k.split('/')[1]+'.json'
    for f,d in [('masked','masked'),('street','approach'),('low','low'),('fidelity','fidelity')]:
        assert (Path('work')/f/(k+'.json')).read_bytes()==(Path('details')/d/nm).read_bytes(),(k,f)
PY
```

**窗层对照的边界**　把每个中、远档窗面按四个测点投向近档，命中区域内没有新增超过 0.0001 的 UV 偏差。弧墙原有差异仍在。[Havemeyer](details/fidelity/HavemeyerHall.json) 远档偏差覆盖约 13.619 平方米，另有 0.059 平方米未匹配。[Schermerhorn](details/fidelity/SchermerhornHall.json) 的对应读数为 19.948 和 3.386 平方米。对照应结合墙面法线和遮挡判读。

## 验收边界

2026-12-27 查阅 [Paradox 建筑资产流程](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings)和[导入指引](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/adding-custom-assets)。本项目用 500 个三角面筛查远档主体开销，分别核算独立窗层和玻璃。缩减三角面后，仍需检查真实设备上的材质、反射、采样与切换距离。离线首检累计为三校 119 个独立资产，另计宾大 Quad 34 段。编辑器及游戏仍为 0/153。

后续在获准的独立 CS2 环境逐项导入。按文件 SHA 记录版本、导入警告、平地和坡地的落地、入口碰撞、昼夜窗面、玻璃、各距离切档与保存重载。待实机和标注疑项关闭后再评估合并，当前保持草稿。
