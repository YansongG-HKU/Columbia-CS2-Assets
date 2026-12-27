# 哥伦比亚大学 · Avery 窗位与礼拜堂地坪

本批覆盖 2 个导入单元。差量重建后，Blender 4.3.2 回读 14 份 FBX，使用 12 组同镜图复核。远档主体合计 2,103 → 1,000 三角，独立 ZIP 合计 22.78 → 23.43 MB。按十进制计，本校完整候选 19 个导入单元中，最大单包 26.33 MB。单包只含导入文件，不重复装入脚本、对照图、历史版本或源项目。

## 两处主要改动

### Avery Hall

采用分支内的九开间 V7，沿用 48 × 32 米地块、原点与 −0.238 米基础线。重做三面墙和勒脚的连续过渡，支撑窗框。后侧天窗补下沿，八根栏杆立柱接回基础。近中档各翻正 21 道拱券的 672 个三角，保留原有曲线。入口斜坡每档 10,431 个垂直测点、四级踏步每档 5,148 个测点均符合中档原剖面。五段基座每档 24,255 个测点在基础线 7 毫米以内。看[剖面与窗位记录](details/avery.json)。

- 门口三个窗下方原来各少一个三角面，远档切换时露出蓝色斜角。根据近中档实体的上缘，把玻璃起点收至 7.1400、6.9972、7.1400 米。各档拱下 26,265 个采样点全覆盖，墙内 26,265 点均未误报窗面。三个独立窗层各 435 个三角，回读后的 UV 数组逐项相等。
- 近中档采用独立 2K 底色。原有黑底和微小 UV 导致柱身、金属细部漏色。在同样分辨率下重排 UV，延展非空边缘，保留原砖面纹理与石材、金属、屋面色板。每个主体三角至少覆盖两个像素中心。独立窗层和主体在单精度与模拟半精度下未发现塌缩或有面积的重叠。原来的共用法线和三张控制图分别为恒定值，仍属占位。检查[底色和 UV](details/operations/AveryHall-atlas.json)。
- 远档保留全部九座屋面构件、台阶、门廊和天窗。两道斜扶手用底色透明通道表示，在阈值 0.5 下，1,406 个实体点和 602 个间隙点均符合预期。侧面坡道栏杆与天窗护栏仍为近中档细节。表面相邻的砖墙和拱券颜色来自本项目，缺少现场校色。
- [哥大图书馆的历史记录](https://library.columbia.edu/libraries/avery/about.html)可证实地下扩建。天窗收边与栏杆用现有模型建立相对支承关系。未据此认定实景高程或扶手高度。未混入旧十三开间模型。预览脚本现在读取中档独立底色及共享配置，原版和修订版都采用修正后的贴图读取逻辑。

### St. Paul’s Chapel

[哥大修复说明](https://cufo.columbia.edu/news/chapelrestoration)和[修复方记录](https://wbmelvin.com/portfolio-item/st-pauls-chapel/)用于核对后殿铜屋面及鼓座采光。以既有远档颜色协调近中档后殿，未据此认定现场铜材反射率。西侧山花原有穿插遮住圆窗，修复后开口可见。墙脚七段并成连续基座，近中档各 146,760 处原先向上首次命中 1 米的测点均已消除。核对[剖面与开孔](details/chapel.json)。

- 修正东侧窗面和石带搭接，中档补回一根漏掉的短柱。独立窗层保留 38 组，含 16 处鼓座采光。两档独立玻璃与灯亭主体共同闭合。远档保留四级踏步和四柱，主穹顶、后殿各测 60,200 点，中远档高度差第 95 百分位分别从 0.903 降到 0.130 米、从 1.403 降到 0.175 米。
- 远档地面围边内 12,100 个空位未填死，2,576 个边缘点均可见。栏杆的 396 个立柱和 374 个间隙采样通过。近中档细部仍有模拟半精度 UV 风险，须检查导入器精度、实际显示和远处缩小纹理后的开孔。

## 切档测量

[礼拜堂](details/masked/StPaulsChapel.json)和 [Avery](details/masked/AveryHall.json)各取 24 个固定视角。以 300 × 300 条视线测量主体，按原尺寸底色和 0.5 透明阈值穿过空位。Avery 中远档平均轮廓交并比由 98.56% 提至 99.28%，共同可见区的深度差超过 1 米的平均面积从 125.00 降到 5.87 平方米。礼拜堂从 93.26% 提至 98.12%，对应面积从 63.98 降到 37.71 平方米。两个图层的独立玻璃、窗面与着色器均另行检查。仍有栏杆、檐口和细部切换偏差。

既有模型包含开放装饰片和装配接触。对外露同向共面重叠，检查法线和八个斜向能否从重叠中心通向外部，三档均无命中。保留[详细筛查](details/facing)和[共面清单](details/planes)。此方法只筛查采样位置，不能据此确认没有闪烁。

## 分项证据

[统计表](assets.csv)含三档主体、附加层合计、原始字节数、压缩包摘要与轮廓投影。核验记录还列出逐文件摘要、单位、PNG 引用、着色法线、浮点 UV 与半精度敏感区。表中高差面积取中档和远档共同覆盖处，统计顶面高差大于 1 米的平面投影。此通用检查按几何计算，不扣除透明像素。轮廓检查包含 17 个视角。同镜图用固定色标记独立窗层、玻璃和其他特殊表面。

地面记录在同一栋建筑的局部米制坐标中，核对主体上下表面和 −0.125、0.025、0.35、1.25 米四个高度的切线。线长包含内侧面和重合线，面积包含架空层与檐口。局部切档偏差不能直接换算为实景海拔误差，也不能单凭最低点判断悬浮或穿地。

| 资产和证据 | 远档主体三角 | 远档全层三角 | 高差面积 m² | ZIP MB | 同镜 |
|---|---:|---:|---:|---:|---|
| [StPaulsChapel](records/StPaulsChapel.json) · [地面](details/StPaulsChapel-grade.json) | 1604 → 500 | 923 | 40.25 → 19.53 | 20.21 → 20.22 | [远景](views/StPaulsChapel-distant.webp) · [正面](views/StPaulsChapel-front.webp) · [后殿](views/StPaulsChapel-apse.webp) · [立面](views/StPaulsChapel-wall.webp) · [穹顶](views/StPaulsChapel-dome.webp) · [门廊](views/StPaulsChapel-portal.webp) · [围边](views/StPaulsChapel-rim.webp) |
| [AveryHall](records/AveryHall.json) · [地面](details/AveryHall-grade.json) | 499 → 500 | 935 | 0.41 → 0.41 | 2.57 → 3.21 | [远景](views/AveryHall-distant.webp) · [入口](views/AveryHall-entry.webp) · [天窗](views/AveryHall-sky.webp) · [西向](views/AveryHall-west.webp) · [拱券](views/AveryHall-reveal.webp) |

## 重建和回读

本次增量基于提交 `8e3e98044ee9fb007f0966a13262a5fc4aae7243`。先按[屋面参考版](../20261226-roof-reference)说明在独立路径还原 `work/ref`，保留原目录。下列命令从当前候选目录执行，脚本按[层次表](layers.json)自动重放全部前置差量，输出目录必须尚未创建。三校分开重建，芝大独立住宅与食堂的组合场景不混入独立单元。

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
python tools/stpaul_check.py prior work work/chapel.json
python tools/avery_check.py prior work work/avery.json
cmp work/chapel.json details/chapel.json
cmp work/avery.json details/avery.json
python tools/masked_lod.py prior work work/masked Columbia/AveryHall Columbia/StPaulsChapel
cmp work/masked/Columbia/AveryHall.json details/masked/AveryHall.json
cmp work/masked/Columbia/StPaulsChapel.json details/masked/StPaulsChapel.json
```



## 验收边界

2026-12-27 查阅 [Paradox 建筑资产流程](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings)和[导入指引](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/adding-custom-assets)。本项目用 500 个三角面筛查远档主体开销，分别核算独立窗层和玻璃。缩减三角面后，仍需检查真实设备上的材质、反射、采样与切换距离。离线首检累计为三校 119 个独立资产，另计宾大 Quad 34 段。编辑器及游戏仍为 0/153。

后续在获准的独立 CS2 环境逐项导入。按文件 SHA 记录版本、导入警告、平地和坡地的落地、入口碰撞、昼夜窗面、玻璃、各距离切档与保存重载。待实机和标注疑项关闭后再评估合并，当前保持草稿。
