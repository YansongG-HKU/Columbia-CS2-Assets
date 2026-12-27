# 哥伦比亚大学 · 入口台阶、窗层与双穹顶

本批覆盖 7 个导入单元。差量重建后，Blender 4.3.2 回读 57 份 FBX，使用 11 组同镜图复核。远档主体合计 7,216 → 3,499 三角，独立 ZIP 合计 63.61 → 62.96 MB。按十进制计，本校完整候选 19 个导入单元中，最大单包 26.33 MB。单包只含导入文件，不重复装入脚本、对照图、历史版本或源项目。

### 入口、窗层和双穹顶

- [Kent](details/KentHall-probes.json) 根据近中档相同位置的实体壁柱，按原 UV 的仿射关系裁去六块窗片被壁柱遮住的 3.96 平方米，保留 505 个窗层三角。2,020 个远档到近档样本没有漏配或 UV 超差，5,050 个支撑面样本未出现背穿 1 厘米。反查仍应保留被裁窗缘的记录。四根门廊柱 800 个穿测点全命中。每侧 26 级简化到 14 级，上段六级简化到四级，旧踏面中心与新表面的高差分别不超过 0.08462 米和 0.08001 米。
- [Philosophy](details/PhilosophyHall-probes.json) 将远档独立窗层从 662 个三角换为中档保留的 527 个。向近档核对 2,108 个样本，漏配投影 1.6208 平方米和 UV 差值大于 0.0001 的估算面积 18.081 平方米均降至零，另有 5,270 个支撑样本。门前六级和双灯保留，侧梯每侧 38 级改为 20 级，踏面中心最大高差 0.08422 米。
- [Pupin](details/PupinHall-probes.json) 保留门前六级、门柱和双穹顶。顶面各 4,608 个测点，以中档轮廓为参照，第 95 百分位高差 0.11173 米，最大 0.17795 米以内。鼓座与上缘浅色带取自输入模型。孔位和玻璃显示须在实机重新检查。
- 本批前置的六栋玻璃修复仍在近、中档。独立玻璃、普通贴图和窗层各自核验。Earl 和 Kent 的通用高差投影分别增加约 0.93 和 0.59 平方米。Butler 外轮廓仍有旧差异。Avery 一楼接地、St. Paul’s 小教堂细节另列复核。

## 分项证据

[统计表](assets.csv)含三档主体、附加层合计、原始字节数、压缩包摘要与轮廓投影。核验记录还列出逐文件摘要、单位、PNG 引用、着色法线、浮点 UV 与半精度敏感区。表中高差面积取中档和远档共同覆盖处，统计顶面高差大于 1 米的平面投影。此通用检查按几何计算，不扣除透明像素。轮廓检查包含 17 个视角。同镜图用固定色标记独立窗层、玻璃和其他特殊表面。

地面记录在同一栋建筑的局部米制坐标中，核对主体上下表面和 −0.125、0.025、0.35、1.25 米四个高度的切线。线长包含内侧面和重合线，面积包含架空层与檐口。局部切档偏差不能直接换算为实景海拔误差，也不能单凭最低点判断悬浮或穿地。

| 资产和证据 | 远档主体三角 | 远档全层三角 | 高差面积 m² | ZIP MB | 同镜 |
|---|---:|---:|---:|---:|---|
| [AveryHall](records/AveryHall.json) · [地面](details/AveryHall-grade.json) | 580 → 499 | 931 | 0.41 → 0.41 | 2.64 → 2.57 | [远景](views/AveryHall-distant.webp) |
| [LewisohnHall](records/LewisohnHall.json) · [地面](details/LewisohnHall-grade.json) | 932 → 500 | 931 | 0.68 → 0.68 | 9.56 → 9.05 | [远景](views/LewisohnHall-distant.webp) |
| [ButlerLibrary](records/ButlerLibrary.json) · [地面](details/ButlerLibrary-grade.json) | 536 → 500 | 1398 | 99.88 → 99.88 | 7.87 → 7.87 | [远景](views/ButlerLibrary-distant.webp) |
| [EarlHall](records/EarlHall.json) · [地面](details/EarlHall-grade.json) | 1708 → 500 | 664 | 22.85 → 23.78 | 18.30 → 18.67 | [远景](views/EarlHall-distant.webp) |
| [PhilosophyHall](records/PhilosophyHall.json) · [地面](details/PhilosophyHall-grade.json) | 1000 → 500 | 1027 | 12.83 → 1.37 | 7.88 → 7.85 | [远景](views/PhilosophyHall-distant.webp) · [入口](views/PhilosophyHall-entry.webp) |
| [KentHall](records/KentHall.json) · [地面](details/KentHall-grade.json) | 1600 → 500 | 1005 | 0.0 → 0.59 | 9.15 → 9.32 | [远景](views/KentHall-distant.webp) · [入口](views/KentHall-entry.webp) |
| [PupinHall](records/PupinHall.json) · [地面](details/PupinHall-grade.json) | 860 → 500 | 1958 | 1.49 → 1.49 | 8.21 → 7.63 | [远景](views/PupinHall-distant.webp) · [入口](views/PupinHall-entry.webp) · [屋面](views/PupinHall-roof.webp) |

## 重建和回读

本次增量基于提交 `4254e9afd1fc5bee03efd6eef90f8a666f709c30`。先按[屋面参考版](../20261226-roof-reference)说明在独立路径还原 `work/ref`，保留原目录。下列命令从当前候选目录执行，脚本按[层次表](layers.json)自动重放全部前置差量，输出目录必须尚未创建。三校分开重建，芝大独立住宅与食堂的组合场景不混入独立单元。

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
mkdir -p work/prior
cp previous.json work/prior/index.json
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 --python scan_blender.py -- work/previous work/prior/cache previous.json '.'
python tools/distance_probes.py work/prior work work/probes
```



## 验收边界

2026-12-27 查阅 [Paradox 建筑资产流程](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings)和[导入指引](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/adding-custom-assets)。本项目用 500 个三角面筛查远档主体开销，分别核算独立窗层和玻璃。缩减三角面后，仍需检查真实设备上的材质、反射、采样与切换距离。离线首检累计为三校 119 个独立资产，另计宾大 Quad 34 段。编辑器及游戏仍为 0/153。

后续在获准的独立 CS2 环境逐项导入。按文件 SHA 记录版本、导入警告、平地和坡地的落地、入口碰撞、昼夜窗面、玻璃、各距离切档与保存重载。待实机和标注疑项关闭后再评估合并，当前保持草稿。
