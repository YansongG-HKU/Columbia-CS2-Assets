# Earl Hall · 3×6 独立入口试件

**只从本批 3×5 兼容版重建。** 请在独立项目里试放，保留主项目与旧版。用新的 3×6 地块，入口朝局部负 Y，勿叠加另一套 Earl Hall。下列命令在上一级候选目录执行，先按上级说明重放出 `work/staged` 并编译所列验证工具。只需取模型时执行第一条命令，生成目录为 `long/staged/Columbia/EarlHall/`。

```sh
python long-stair/build.py work/staged long/staged
cp long-stair/index.json long/index.json
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 --python scan_blender.py -- long/staged long/cache long/index.json '.'
cmp long/cache/Columbia/EarlHall/reopen.json long-stair/evidence/reopen.json
python tools/shading_audit.py long/cache long/shading.json
cmp long/shading.json long-stair/evidence/shading.json
python tools/window_integrity.py long long/win.json
cmp long/win.json long-stair/evidence/win.json
python tools/earl_check.py work long long/steps.json 3x6
cmp long/steps.json long-stair/evidence/steps.json
python tools/masked_lod.py long long long/masked Columbia/EarlHall
cmp long/masked/Columbia/EarlHall.json long-stair/evidence/masked.json
python tools/grade_sections.py long long/sections
cmp long/sections/Columbia/EarlHall.json long-stair/evidence/sections.json
python tools/approach.py long long/street
cmp long/street/Columbia/EarlHall.json long-stair/evidence/street.json
python tools/pack.py long/staged long/index.json long/zips long/sizes.json
cmp long/sizes.json long-stair/evidence/sizes.json
```

### 依据和版本范围

[哥大 University Life](https://universitylife.columbia.edu/book-space)与[美国国家公园管理局](https://www.nps.gov/places/earl-hall.htm)记录二层入口、22 级花岗岩台阶和三段式侧墙。顶段安置两盏灯。NPS 照片在本次下载环境返回 HTTP 403，未用其推定尺寸。沿用[十一月试件说明](../../20261123-earl-hall-22stairs-3x6-whole-trial/README.md)的每级 0.153 米、平台 3.366 米、冠顶约 34.816 米和整体沿 Y 移 3 米，均属版本估值。既有[十二月试件](../../../_offline-import/20261203/earl-hall-three-lods.md)与此版本有区别。四个相关旧包的获准下载均返回 `proxy tunnel HTTP 403`，无法核对旧包内容和哈希。

本次独立改造当前可重建的模型。沿用其砖墙、四柱、窗位、穹顶与小灯亭，未恢复旧试件的圆窗鼓座等其他差异。保留原有两道花池边框，不增设刚性草面。平台以上按既有冠顶估值线性调整高度，侧墙宽度、三段标高和 9.30 米进深为新试配。各档 X 最大绝对值约 11.50 米，前缘 Y 最小约 −23.052 米，后缘约 +20.60 米，24 × 48 米地块内仍有余量。道路、坡地、灯具夜景和人物通行须实机核实。

### 复验

- 近、中、远主体分别为 23,100、15,336、500 个三角面。三档各 140 个窗层三角面，近中档各保留 112 个灯罩玻璃三角面。10 张 PNG，5 条中档共享映射。独立包 16.22 MB，文件全量校验见 [index.json](index.json) 和 [ZIP 清单](evidence/sizes.json)。
- 每档 18,810 个踏面点、1,287 个平台点和 8,404 个柱身测点全部命中。三段侧墙分左右核对，排除灯座覆盖的墙顶。两盏灯的独立玻璃都与灯架相接。每档 9,240 个窗面点均有背衬，没有小于 1 毫米的间距。实际 UV 和模拟半精度的零面积计数均为 0。
- 24 个视角的中远档平均轮廓交并比为 98.86%，平均深度差超过 1 米的区域为 11.74 平方米。该表用试件自身作为基准，三个栏位相同，不跨地块比较切档。16 个方向的可见窗层中远档交并比约 84.39%。远档柱头、灯罩、侧墙线脚、穹顶剖面均有简化，不能用于碰撞或通行判定。
- [实测截面](evidence/steps.json) · [接地](evidence/street.json) · [三档轮廓](evidence/masked.json) · [回读](evidence/reopen.json) · [窗层 UV](evidence/win.json)

对照图左列为 3×5 兼容版，右列为新建 3×6 试件。同镜头保留整体 Y 偏移，两个版本单独放置。

[22 级踏面与侧墙](views/run.webp) · [四柱与大门](views/front.webp) · [全貌](views/high.webp)

在上级目录可用以下命令复画同镜图。

```sh
blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 --python proof.py -- work/staged long/staged long/index.json long-stair/cameras.json long/views
```
