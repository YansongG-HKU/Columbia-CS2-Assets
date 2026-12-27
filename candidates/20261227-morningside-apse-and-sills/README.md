# 哥伦比亚大学 · 弧墙、门前台阶和窗框法线

本批覆盖 4 个导入单元。差量重建后，Blender 4.3.2 回读 30 份 FBX，使用 12 组同镜图复核。远档主体合计 1,960 → 2,000 三角，独立 ZIP 合计 30.79 → 30.69 MB。按十进制计，本校完整候选 19 个导入单元中，最大单包 23.67 MB。单包只含导入文件，不重复装入脚本、对照图、历史版本或源项目。

### 弧墙、门前高差和窗框

- [Havemeyer Hall](details/apse/HavemeyerHall.json) 和 [Schermerhorn Hall](details/apse/SchermerhornHall.json) 按近档弧窗的实际方向重排远档墙面，恢复窗间转折。利用被地面和半穹顶挡住的封盖重新分配面数。逐栋核对顶部和底部覆盖范围，后方接合处各取 129,731 个测点，最薄遮挡 0.15 米。穹顶外形保留，Havemeyer 在檐底按现有顶点补回两片封面。两栋远档主体仍各 500 个三角面，独立窗层分别从 1,024 减至 935、726 减至 615。
- 以中档为参照，每个半圆墙段取 1,441 个方向。Havemeyer 的平均剖面误差从 8.66 厘米降至 2.96 厘米，最大值从 22.31 厘米降至 9.54 厘米。Schermerhorn 从 9.49 厘米降至 3.43 厘米，最大值从 19.44 厘米降至 9.98 厘米。24 视角中远档平均轮廓交并比维持在 99.75% 左右。按远档向近档投影，两栋合计 6,200 个窗面测点全部匹配，UV 误差超过 0.0001 的面积从 33.57 平方米降至 0。弧窗再含边、角复测 12,155 点。离墙保留 18 毫米。
- [John Jay Hall](details/jay/JohnJayHall.json) 保留原有近中档，恢复远档 0.96 米高入口和两侧低台。上下口为实体踏步，中段控制坡度并在法线贴图上表现四道踢面。六级中线共测 1,470 点，名义高度依次为 0.16、0.32、0.48、0.64、0.80、0.96 米。连续取 411 点得到的平均高差从 55.36 降至 2.71 厘米，最大差 7.96 厘米。两侧 38,786 个探点中，内台面保持 10 厘米，原高 8 厘米的收边在远档与顶面并平。176,980 条屋面射线读数不变，五类贴图的保留区采样差为零。
- [Lewisohn Hall](details/diffuse.json) 修正中档窗台等细构件 1,073 个三角面的法线，保持位置、UV、面数与窗层。36 个视角可见其中 644 面。与近档共同可见处，插值法线平均夹角从 70.70° 降至 37.25°，16 个方向的平均漫反射绝对差由 0.295 降至 0.160。远档轮廓仍作简化，重叠部位夹角 88.17° → 80.30°。

## 分项证据

[统计表](assets.csv)含三档主体、附加层合计、原始字节数、压缩包摘要与轮廓投影。核验记录还列出逐文件摘要、单位、PNG 引用、着色法线、浮点 UV 与半精度敏感区。表中高差面积取中档和远档共同覆盖处，统计顶面高差大于 1 米的平面投影。此通用检查按几何计算，不扣除透明像素。轮廓检查包含 17 个视角。同镜图用固定色标记独立窗层、玻璃和其他特殊表面。

地面记录在同一栋建筑的局部米制坐标中，核对主体上下表面和 −0.125、0.025、0.35、1.25 米四个高度的切线。线长包含内侧面和重合线，面积包含架空层与檐口。局部切档偏差不能直接换算为实景海拔误差，也不能单凭最低点判断悬浮或穿地。

| 资产和证据 | 远档主体三角 | 远档全层三角 | 高差面积 m² | ZIP MB | 同镜 |
|---|---:|---:|---:|---:|---|
| [HavemeyerHall](records/HavemeyerHall.json) · [地面](details/HavemeyerHall-grade.json) | 500 → 500 | 1435 | 3.45 → 3.45 | 7.10 → 7.10 | [弧墙](views/HavemeyerHall-apse.webp) · [窗间墙](views/HavemeyerHall-edge.webp) · [全景](views/HavemeyerHall-main.webp) |
| [SchermerhornHall](records/SchermerhornHall.json) · [地面](details/SchermerhornHall-grade.json) | 500 → 500 | 1115 | 0.23 → 0.23 | 8.26 → 8.25 | [弧墙](views/SchermerhornHall-apse.webp) · [窗间墙](views/SchermerhornHall-edge.webp) · [全景](views/SchermerhornHall-main.webp) |
| [JohnJayHall](records/JohnJayHall.json) · [地面](details/JohnJayHall-grade.json) | 460 → 500 | 2028 | 3.74 → 3.74 | 6.73 → 6.65 | [台阶](views/JohnJayHall-steps.webp) · [低台](views/JohnJayHall-bed.webp) · [全景](views/JohnJayHall-main.webp) |
| [LewisohnHall](records/LewisohnHall.json) · [地面](details/LewisohnHall-grade.json) | 500 → 500 | 931 | 0.68 → 0.68 | 8.70 → 8.70 | [正面](views/LewisohnHall-front.webp) · [侧向](views/LewisohnHall-end.webp) · [斜视](views/LewisohnHall-oblique.webp) |

## 重建和回读

本次增量基于提交 `6a45b26e01b62d05a4d3f79836198bbfb82c5b8a`。先按[屋面参考版](../20261226-roof-reference)说明在独立路径还原 `work/ref`，保留原目录。下列命令从当前候选目录执行，脚本按[层次表](layers.json)自动重放全部前置差量，输出目录必须尚未创建。三校分开重建，芝大独立住宅与食堂的组合场景不混入独立单元。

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
python tools/apse_check.py prior work work/apse
python tools/jay_check.py prior work work/jay
python tools/narrow_sides.py prior work/diffuse.json work
cmp work/diffuse.json details/diffuse.json
python tools/contact_views.py prior work/low-prior
python tools/masked_lod.py prior work work/masked $(python -c 'import json;print(*json.load(open("index.json")))')
python tools/approach.py work work/street
python tools/contact_views.py work work/low
python - <<'PY'
import json
from pathlib import Path
for k in json.load(open('index.json')):
    nm=k.split('/')[1]+'.json'
    for f,d in [('masked','masked'),('street','approach'),('low','low'),('low-prior','low-prior')]:
        if (Path('details')/d/nm).exists()==False:raise FileNotFoundError((d,nm))
        assert (Path('work')/f/(k+'.json')).read_bytes()==(Path('details')/d/nm).read_bytes(),(k,f)
PY
for tag in apse jay
do
    for file in details/$tag/*.json
    do
        cmp "$file" "work/$tag/Columbia/${file##*/}"
    done
done
```

**试验边界**　反向从近档检查时，Havemeyer 和 Schermerhorn 正门上方各有约 4.01 平方米的既有窗格未在远档单列。对各档沿法线投射，门廊在其前方形成遮挡。斜向视线、透明与照明仍待实测。John Jay 门形继续采用当前仓库的入口，另存的[五拱入口研究](../20261123-johnjay-five-arch-entry)面向不同源网格，未把旧版尺寸当作现状实测。所有高程均为模型局部米。见[逐栋改动](details/operations)和[低位切档检测](details/low)。

## 验收边界

2026-12-27 查阅 [Paradox 建筑资产流程](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings)和[导入指引](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/adding-custom-assets)。本项目用 500 个三角面筛查远档主体开销，分别核算独立窗层和玻璃。缩减三角面后，仍需检查真实设备上的材质、反射、采样与切换距离。离线首检累计为三校 119 个独立资产，另计宾大 Quad 34 段。编辑器及游戏仍为 0/153。

后续在获准的独立 CS2 环境逐项导入。按文件 SHA 记录版本、导入警告、平地和坡地的落地、入口碰撞、昼夜窗面、玻璃、各距离切档与保存重载。待实机和标注疑项关闭后再评估合并，当前保持草稿。
