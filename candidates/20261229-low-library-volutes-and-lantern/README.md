# Low Memorial Library 的柱头、穹顶小亭和南阶

[16 个机位的 96 张对比图](views.md) · [回导清单](readback.json) · [底面、入口与视线](contact.json) · [轮廓](measures/LowMemorialLibrary-transition.json) · [同镜帧指纹](frames.csv)

对照 [NPS 建筑记录](https://npgallery.nps.gov/GetAsset/27a13f31-b556-4aaa-b7b7-87c3b5261550)、[校方建筑资料](https://operations.cufo.columbia.edu/content/low-library)与[纪念窗修缮记录](https://designconstruct.cufo.columbia.edu/content/low-library-monumental-window-restoration)核对十根柱、题字带和半圆窗。数值修复取自本件原模型的对应位置，未从照片推断场地标高。保留此前校核的铜穹顶轮廓。前版在哥大草稿 bcd15aa，具体输入见[逐文件记录](previous.json)。

| 离线量测 | 前版 | 本次 |
|---|---:|---:|
| 单件导入 ZIP 字节 | 23,665,535 | 26,665,364 |
| 解包字节 | 24,262,027 | 27,374,856 |
| 三档主体三角面 | 54,633 / 32,638 / 499 | 52,262 / 38,876 / 500 |
| 各档窗层与草面三角面 | 210 + 24 | 240 + 24 |
| 三档 9 份 FBX 三角面合计 | 88,472 | 92,430 |
| 近中档未连接主体的构件组，1 mm 容差 | 94 / 40 | 0 / 0 |
| 近中档同向共面重叠对，Blender 回导 | 8,239 / 6,901 | 0 / 0 |
| 中远档轮廓最小 / 平均交并比 | 0.975859 / 0.991277 | 0.972380 / 0.989789 |
| 3120 格中远档首个表面高差超过 1 m 的共同投影面积，m² | 97.6419 | 59.8708 |
| 同网格投影范围差异，m² | 11.4412 | 7.9342 |
| 同网格绝对高差积分，m³ | 1,672.6565 | 1,317.585 |

## 修复和复核

- [柱头](views.md#carving)的中档装饰只剩碎片。10 个位置各用近档的 680 面完整构件替换 86 面残片，原有点位均可配对。用已有近档文字补中档，给 94 组字面补 5 或 20 mm 侧面，39,420 个向后测点命中原有石面。保留门楣后刻字的原轮廓，未增写字句。
- [穹顶小亭](views.md#summit)用对侧扇区和现存点位补三段缺面。缺损立柱匹配相邻完好八边柱，保留 15 个站点，缺的上端点取正下方原足点和同柱顶面。近中档矩形石作只保留外部需要的片段，按 0.1 mm 网格覆盖检查。详见[几何处理](operations/primary/body.json)。
- [窗面](operations/primary/windows.json)按遮挡裁剪并给窗棂留出净距。远档八角墙从 16 m 调回 15.5 m，窗面一起移动。三档窗面 UV 逐角一致。每档 104,400 个采样点均命中背墙，近中档约 10.31 至 12.01 mm，远档约 18 mm。近中档分别有 6,496 / 4,551 个样本在窗框后 8 至 18 mm，另各有 178 次窗缘接触，未检出内部交叉。草面每档 4,104 点均有约 2 mm 衬面。
- [共用近中档五图](operations/primary/maps.json)在空白处安放 92 个独立 UV 小片，为 99 个精度风险面和题字侧面保留纹理。按原边界调整接点，对浮点和半精度坐标复核。远档五图按中档重采至 [1024 方图](operations/distant/LowMemorialLibrary-far.json)，每像素 16 个子样本。6 份 FBX 和 10 张 PNG 改动，外置相对路径、草面和设置保留。
- 底面 104 × 80 m，三档局部零面各 888,800 个向上测点均命中，最大绝对偏差低于 0.007 mm。远档直坡按两段各 16、22 级的踏面中心拟合，保留平台高程。每段 289,419 点，近中档读数相同。仅踏步最大差由 147.97 / 166.17 mm 降至 75.00 / 83.21 mm。门廊后 10 mm 通缝以 5 mm 入墙收口。高差均以模型局部坐标计。

## 尚需检查

远档主体达到 500 面，计窗、草面共 764 面。上段有 220 个测点落在柱座，远档省略独立柱座，局部差约 180 mm。中远档轮廓重合率略降，六组分辨率的高差面积及积分均下降。主体保持组装结构，删除遮挡面、增补题字和窗框后开放边计数近中远为 10,172 / 6,066 / 190，含未共用顶点的装配缝。反向接触仍存在。原始几何和 Blender 均未检出同向共面重叠、重复三角形、错向成对边和塌边。栅格初筛的疑似背面经相同光线双精度复查，未确认可见背面。上述检查不能证明封闭实体或实机效果。

## 复现

Linux x86_64、Blender 4.3.2、g++ 和[固定依赖](requirements.txt)。在本目录执行。FULL 为已核验的 12 月 27 日技术候选根目录，下一层为 Columbia。WORK 指向新目录。前后两版从同一基线分别还原。模型导入包只用 [after 侧清单](index.json)内的 FBX、PNG 和 settings.json。

```sh
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 RAYON_NUM_THREADS=1
T=../20261227-morningside-uv-precision
python replay.py "$FULL" "$WORK" "$T" --render
python audit.py "$WORK" "$T"
python additional.py "$WORK" "$T"
python rebuild.py "$WORK" "$T"
python certificate.py "$WORK" "$T"
```

[压缩包指纹](sizes.json)、16 个改动文件的完整重建、9 个回导记录、96 张图的原始 RGB 均已复核。按 [Paradox 建筑指南](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings)区分主体与附属层。在获准的独立 CS2 环境仍需验证单位、昼夜窗面、柱座和南阶切档、平斜地接地、碰撞、存档重载。未运行 Editor 或游戏，维持草稿。
