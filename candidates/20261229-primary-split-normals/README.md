# 哥大近中档墙角与门窗阴影

[177 张同镜对照](views.md) · [画面差异](lighting.json) · [FBX 回导与文件摘要](readback.json) · [逐档硬边](creases.json) · [前版本](previous.json) · [模型差量](patches/)

选取 13 件在 Blender 同镜图中出现局部异常暗斑的模型。只校正 26 份近、中档主体的顶点共享关系。近中远三档所有 102 份 FBX 共 1,092,499 个三角面，面数、外形、模型高程、贴图坐标和三档放置不变。PNG、设置、窗面、玻璃、特殊附层与远档文件均按前版本逐文件比对 SHA-256。组合交付包 ZIP 合计从 113,576,725 调整为 115,143,956 字节，增量 1,567,231 字节。

Dodge、Hamilton、Kent、Mathematics、Philosophy、Pupin 的独立玻璃和既有窗层修复均随各自候选保留。没有新增玻璃贴图。

## 模型与画面

按面角原有法线索引区分共享同一坐标的点。先选原生回导时平均顶点法线与面向冲突、近乎垂直或与面角法线近反向的三角面，再包括超过[各件阈值](selection.json)的大面。阈值单位 m²，为零的资产检查全部点。对入选位置的所有相邻面，出现次数最多的法线组沿用原点，其余组分配同位置的点。这样可限制增加的顶点数。只改 Vertices、PolygonVertexIndex、Edges 三个数组，恢复三者后逐节点核验全部原始数据。

按保存版本复建后，原始与新 FBX 的逐角坐标和 UV 一致。原生 Blender 4.3.2 回导的面角法线最大夹角变化 0.0259273°。原有 FBX 面角法线背向计数前后都是 0。顶点平均法线筛查报警由 14,899 降为 0。报警按三角面计数，可能位于遮挡处。物理朝向、屏幕亮度、引擎内法线处理分别判断。FP32 及额外 FP16 模拟无面积不大于 10⁻⁹ 的 UV 三角面或精度转换翻面。

表内近中档差异为两个整体机位的均值，中远档差异为包含远档参照的机位。按近似线性光覆盖率缩到 160 像素宽，回到 8 位色域后取 RGB 平均绝对差，越小表示相邻档画面越接近。独立保留 96、160、240 像素宽的亮度结构相似度、绝对差和局部细节对照。各项指标可能不同步。带 diffuse 后缀的视角仅关闭法线贴图。Cycles 每帧 12 个采样，窗面与特殊层用固定色辨位。

| 资产 | 变更档次 | 远档主体 / 含附层 | ZIP 字节，前 → 后 | 近中档差异 | 中远档差异 | 最大连续提亮 / 变暗像素 |
|---|---|---:|---:|---:|---:|---:|
| [DodgeHall](views.md#dodgehall) | 近中 | 440 / 932 | 9,584,802 → 9,682,073 | 1.435 → 1.370 | 8.856 → 7.782 | 479 / 12 |
| [FayerweatherHall](views.md#fayerweatherhall) | 近中 | 500 / 904 | 8,215,133 → 8,286,697 | 3.630 → 3.357 | 12.796 → 11.432 | 511 / 29 |
| [FurnaldHall](views.md#furnaldhall) | 近中 | 444 / 1033 | 6,388,152 → 6,491,193 | 2.420 → 2.277 | 12.168 → 11.159 | 507 / 1 |
| [HamiltonHall](views.md#hamiltonhall) | 近中 | 498 / 1242 | 6,537,935 → 6,610,750 | 3.009 → 2.961 | 3.666 → 3.485 | 68 / 1 |
| [HavemeyerHall](views.md#havemeyerhall) | 近中 | 500 / 1430 | 7,099,357 → 7,243,756 | 3.088 → 2.875 | 10.881 → 9.104 | 5,718 / 8 |
| [JohnJayHall](views.md#johnjayhall) | 近中 | 500 / 2028 | 6,634,337 → 6,857,061 | 0.890 → 0.928 | 13.737 → 13.366 | 280 / 2 |
| [KentHall](views.md#kenthall) | 近中 | 500 / 1005 | 9,166,289 → 9,292,315 | 1.815 → 1.778 | 3.874 → 3.111 | 225 / 1 |
| [LewisohnHall](views.md#lewisohnhall) | 近中 | 500 / 931 | 8,702,118 → 8,783,841 | 3.088 → 2.951 | 13.498 → 11.858 | 328 / 286 |
| [MathematicsHall](views.md#mathematicshall) | 近中 | 80 / 441 | 9,885,438 → 9,949,692 | 2.185 → 2.021 | 11.267 → 10.212 | 723 / 1 |
| [PhilosophyHall](views.md#philosophyhall) | 近中 | 500 / 1027 | 7,547,075 → 7,654,139 | 3.053 → 2.959 | 8.396 → 4.310 | 5,565 / 1 |
| [PupinHall](views.md#pupinhall) | 近中 | 500 / 1958 | 7,630,271 → 7,834,988 | 1.692 → 1.685 | 9.773 → 8.949 | 96 / 14 |
| [SchermerhornHall](views.md#schermerhornhall) | 近中 | 500 / 1115 | 8,248,201 → 8,347,762 | 2.523 → 2.329 | 8.552 → 7.315 | 3,127 / 15 |
| [StPaulsChapel](views.md#stpaulschapel) | 近中 | 500 / 923 | 17,937,617 → 18,109,689 | 0.772 → 0.771 | 2.403 → 2.381 | 520 / 3 |

复查时保留下列相邻档差异略增的情况。近中档包括 JohnJayHall。暗斑修复按原始硬边、同镜和关闭法线贴图的对照核实。最大连续亮暗区按平均变化大于 22 且单通道变化超过 28 的八连通像素计。

## 复验方法

Linux x86_64、Blender 4.3.2 与[固定依赖](requirements.txt)。在当前目录运行，FULL 指向已核过哈希的 [12 月 27 日候选](../20261227-morningside-uv-precision/)实物根目录，下一层为 Columbia。WORK 是未创建的目录。两份版本各自取自 FULL，禁止顺次叠加差量。

```sh
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 RAYON_NUM_THREADS=1
T=../20261227-morningside-uv-precision
python replay.py "$FULL" "$WORK" "$T" --render
python audit.py "$WORK" "$T"
```

第二步从前版重新生成变动文件，逐字节比对。省略 --render 时只复验模型。RGB 摘要需相同渲染、浮点和版本环境。参照 [Paradox 建筑流程](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings) 分列主体与含附层数。游戏导入器可能重新合并顶点或重建法线，仍需在获准的 [Editor](https://cs2.paradoxwikis.com/Assets%3A_Importing) 中核验斜坡、昼夜、切档、玻璃、碰撞和重载。三校实机 0/153。
