# 哥伦比亚大学 · Earl Hall 兼容版与独立 22 级试件

本批覆盖 1 个导入单元。差量重建后，Blender 4.3.2 回读 8 份 FBX，使用 6 组同镜图复核。远档主体合计 500 → 500 三角，独立 ZIP 合计 18.67 → 16.06 MB。按十进制计，本校完整候选 19 个导入单元中，最大单包 26.33 MB。单包只含导入文件，不重复装入脚本、对照图、历史版本或源项目。

## 两个地块，择一试放

本次只计一个独立资产。全校重放会生成延续原资产名和地块的 **3×5 八级兼容版**。要对照实际入口，优先另行重放 [3×6 二十二级试件](long-stair/README.md)。两套文件不得混装。第二套单包 16.22 MB，独立验算，未重复计入上面的合计。

[校方介绍](https://universitylife.columbia.edu/book-space)和[美国国家公园管理局的建筑记录](https://www.nps.gov/places/earl-hall.htm)确认入口在二层，有 22 级花岗岩台阶、三段式侧墙以及上部灯具。现有 [3×5 源版说明](../../EarlHall/SOURCES.txt)把层高、柱廊深度、窗位和屋面比例列为估算。**八级不能作为实景入口验收。** 两套都未确认绝对高程、道路衔接和人物可达性。

### 3×5 的修复与实测

- 把四个柱头的顶板下缘从 11.680 米落到中央支座 11.620 米，保留两侧卷饰。旧版靠卷饰相连，单查整体邻接会漏掉中央透缝。近中档各 2,108 条穿缝测线从全部落空变为全部命中。三档各用 8,404 条横测线复核柱身到过梁。[柱头与门扇对照](details/control.json)
- 门扇和六块近档饰板整体外移 48 毫米，石基、框线和踏步位置保留。门下沿 4,949 个测点中，旧近档 2,803 个、中档 4,949 个先碰到石基，现在均为零。八级分别升 0.20 米到 1.60 米，三档各通过 6,840 个踏面点、1,287 个平台点，四柱与双灯保留。地面检查使用模型局部零点。[踏面、柱廊和灯罩](details/steps.json)
- 两侧四组窗套接回外墙。退回拱窗处的水平石带，修正转角石和横竖棂交叉处。三档各 9,240 个采样点都有背衬，没有间距小于 1 毫米的命中。原有独立窗层的 140 个三角面和 UV 在三档一致，回读坐标最大相差不到 0.01 毫米。灯罩玻璃单独保留在近中档，远档为不透明近似。
- 使尖饰落到顶亭。删除三件完全在屋顶内的端部棱柱，错开檐线相交的收边。近中档外露同向共面交片中心由 584、47 降至零，首个可见背面及高于地面的分离组在三档均为零。相同平面上的内嵌面、内部交叠和远档开边仍有保留，未认定整栋水密。
- 原 UV 在实际精度下未检出零面积。在半精度模拟下，原近档 5,656 个、中档 2,530 个三角面会塌缩。对塌缩、翻向或过小的共 8,299 个面在原 4,096 像素五图内重采样，避开已有图块。修订后半精度塌缩为零。底色和法线通道的第 95 百分位绝对差分别约 0.51 和 0.42，最大 5.14 和 10.96，按 0 至 255 计。实机的压缩、过滤与色彩表现待核。[采样记录](details/operations/uv.json)
- 远档保留两翼、门廊、空心花池边框、两灯与穹顶轮廓。重排 1,024 像素图集，铜屋面按原斜面单独取样。24 个视角的中远档平均轮廓交并比从 97.22% 提高到 98.82%，深度相差超过 1 米的平均面积从 32.28 降到 8.56 平方米。16 个视角的中远档可见窗层交并比约 85.88%，窗棂遮挡变化、柱头简化和高处端墙的错位仍需实机观察。[轮廓](details/masked/EarlHall.json) · [地面](details/approach/EarlHall.json) · [窗层](details/windows-uv.json)

本轮近中档和远档均从差量重放后读回。各自保留原 FBX 的单位标记，主体与近中档独立窗层的原始单位字段不同，换算到同一米制空间再配准。编辑器仍需验证各子网格的自动比例和绑定。

## 分项证据

[统计表](assets.csv)含三档主体、附加层合计、原始字节数、压缩包摘要与轮廓投影。核验记录还列出逐文件摘要、单位、PNG 引用、着色法线、浮点 UV 与半精度敏感区。表中高差面积取中档和远档共同覆盖处，统计顶面高差大于 1 米的平面投影。此通用检查按几何计算，不扣除透明像素。轮廓检查包含 17 个视角。同镜图用固定色标记独立窗层、玻璃和其他特殊表面。

地面记录在同一栋建筑的局部米制坐标中，核对主体上下表面和 −0.125、0.025、0.35、1.25 米四个高度的切线。线长包含内侧面和重合线，面积包含架空层与檐口。局部切档偏差不能直接换算为实景海拔误差，也不能单凭最低点判断悬浮或穿地。

| 资产和证据 | 远档主体三角 | 远档全层三角 | 高差面积 m² | ZIP MB | 同镜 |
|---|---:|---:|---:|---:|---|
| [EarlHall](records/EarlHall.json) · [地面](details/EarlHall-grade.json) | 500 → 500 | 640 | 23.78 → 13.9 | 18.67 → 16.06 | [入口](views/EarlHall-entry.webp) · [穹顶](views/EarlHall-dome.webp) · [两翼与屋面](views/EarlHall-side.webp) · [踏步与花池边](views/EarlHall-stairs.webp) · [门廊](views/EarlHall-portal.webp) · [柱头接缝](views/EarlHall-capital.webp) |

## 重建和回读

本次增量基于提交 `fbee47b33cd8daa5b2a3a3ecf9b20b2d84b7f61d`。先按[屋面参考版](../20261226-roof-reference)说明在独立路径还原 `work/ref`，保留原目录。下列命令从当前候选目录执行，脚本按[层次表](layers.json)自动重放全部前置差量，输出目录必须尚未创建。三校分开重建，芝大独立住宅与食堂的组合场景不混入独立单元。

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
python tools/earl_check.py prior work work/steps.json 3x5
cmp work/steps.json details/steps.json
python tools/earl_control.py prior work work/control.json
cmp work/control.json details/control.json
python tools/masked_lod.py prior work work/masked Columbia/EarlHall
cmp work/masked/Columbia/EarlHall.json details/masked/EarlHall.json
python tools/approach.py work work/street
cmp work/street/Columbia/EarlHall.json details/approach/EarlHall.json
```

制作过程见 [近中档](tools/earl_detail.py)、[门扇与柱头](tools/earl_door.py)、[远档](tools/earl_shell.py)、[材质投影](tools/earl_atlas.py)、[长阶](tools/earl_study.py)、[长阶远档](tools/earl_long_shell.py)和[独立命名](tools/earl_rebind.py)。选择 3×6 时请按[单独重放说明](long-stair/README.md)使用，勿覆盖兼容版。

## 验收边界

2026-12-27 查阅 [Paradox 建筑资产流程](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings)和[导入指引](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/adding-custom-assets)。本项目用 500 个三角面筛查远档主体开销，分别核算独立窗层和玻璃。缩减三角面后，仍需检查真实设备上的材质、反射、采样与切换距离。离线首检累计为三校 119 个独立资产，另计宾大 Quad 34 段。编辑器及游戏仍为 0/153。

后续在获准的独立 CS2 环境逐项导入。按文件 SHA 记录版本、导入警告、平地和坡地的落地、入口碰撞、昼夜窗面、玻璃、各距离切档与保存重载。待实机和标注疑项关闭后再评估合并，当前保持草稿。
