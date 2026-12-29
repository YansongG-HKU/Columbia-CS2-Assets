# 哥大校园建筑与独立雕塑

本次覆盖 19 栋建筑及 8 件道具。候选共 445 个文件，含 176 个 FBX、242 张 PNG、27 份设置。
Blender 逐一回读了 176 个 FBX。18 组带有进一步观察项。**全套尚待游戏 Editor 导入和保存重载。**

[来源版本 1590175e](https://github.com/YansongG-HKU/Columbia-CS2-Assets/commit/1590175edd5d3a1910372100e853c3d76fa48332) · [跟踪 #2](https://github.com/YansongG-HKU/Columbia-CS2-Assets/issues/2) · [草稿 PR #3](https://github.com/YansongG-HKU/Columbia-CS2-Assets/pull/3)

## 核查顺序

1. 按[来源清单](https://github.com/YansongG-HKU/Columbia-CS2-Assets/blob/model-qa/20261226-strict/quality/20261226/source-ledger.json)核对纳入的文件及摘要。另校验了 85 份历史增量。旧版记录保留用于比对。
2. 查阅[模型表](https://github.com/YansongG-HKU/Columbia-CS2-Assets/blob/model-qa/20261226-strict/quality/20261226/models.csv)、[窗面表](https://github.com/YansongG-HKU/Columbia-CS2-Assets/blob/model-qa/20261226-strict/quality/20261226/windows.csv)、[玻璃、草地和水面表](https://github.com/YansongG-HKU/Columbia-CS2-Assets/blob/model-qa/20261226-strict/quality/20261226/surfaces.csv)、[主体表面复核](https://github.com/YansongG-HKU/Columbia-CS2-Assets/blob/model-qa/20261226-strict/quality/20261226/finishes.csv)、[汇总](https://github.com/YansongG-HKU/Columbia-CS2-Assets/blob/model-qa/20261226-strict/quality/20261226/validation.json)。完整下载包在 `QA/` 提供相同记录。`models.csv` 中的 `directory` 给出相对路径，`observations` 给出复查项目。空表仅有表头。
3. 查看文件前后变化。建筑主体 LOD1 的三角面数严格低于主体近景的一半，LOD2 至多 500 个三角面。独立网格另列，不能把主体面数当成整件开销。道具单列。
4. 逐件检查玻璃、草坪、窗面、穹顶与雕塑底座，核对场地和灯位。与 Next 版礼拜堂分开导入。保留作品来源及许可。按照[官方导入流程](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/adding-custom-assets)选择项目、资产目录和匹配的预设。在隔离项目中保留相对目录、共享贴图和 `settings.json`。在跟踪单记录游戏版本、预设、导入日志、截图及保存重载结果。

请保留 [雕塑署名、来源、修改和许可](https://github.com/YansongG-HKU/Columbia-CS2-Assets/blob/model-qa/20261226-strict/quality/20261226/CREDITS.md)。Alma Mater 适用 CC BY 4.0，The Thinker 的改编模型适用 CC BY-SA 4.0。Butler Library 的外部草坪参考与架高草地区分记录。

## 补充视角

[分层复核](https://github.com/YansongG-HKU/Columbia-CS2-Assets/blob/model-qa/20261226-strict/quality/20261226/perspectives.csv)从首轮表面修复后开始。单体共设 168 个补充视角，包括 72 个 768 像素视角。先做几何相交检查，没有同向重叠对的主体可直接排除。单体冲突采样 477 → 0。14 个层级有补修，另做 3,150 次补修前后轮廓对照，最大可见深度变化为 0.00535 毫米。 部分视角也用于方案选择，和下面的复测有重合。不要将两组数字相加。 Fayerweather Hall 的远景主体沿相邻覆盖面的边缘收窄，保留两片原 UV 区域，主体仍为 500 个三角面。

## 数值精度与切线

[逐文件结果](https://github.com/YansongG-HKU/Columbia-CS2-Assets/blob/model-qa/20261226-strict/quality/20261226/precision.csv)包含 176 份 FBX 检查，其中 0 份仅供指定组合。核对原始平滑层长度、法线和已有切线数据。局部坐标和 UV 分别模拟转为单精度，检查三角形面积和朝向。未检出坍缩或翻转。

作为敏感性检查，若进一步把 UV 直接量化到半精度，498,916 个三角面的 UV 会退化，另计 1,326 次朝向翻转。未确认 Editor 会做这种量化。原始 UV 保持现有精度，实机需近看小窗、细格栅和石材接缝。

## 按名称标注的地块试放

[外伸区间表](https://github.com/YansongG-HKU/Columbia-CS2-Assets/blob/model-qa/20261226-strict/quality/20261226/lot-edges.csv)按每格 8 米复核近、中、远三档。有 4 栋超出以原点居中的名称尺寸。高度取边界向外 1 毫米以外的三角形区域。`X_min` 与 `X_max` 的区间沿 Z 轴，`Z_min` 与 `Z_max` 的区间沿 X 轴。保留模型原尺寸、共享坐标、设置和文件名。以下为容纳全部网格的格数下限，需在独立预设核对道路、碰撞和坡地。

| 建筑 | 坐标原点不变 | 外伸位置 |
|---|---:|---|
| Havemeyer Hall | 9 × 8 格 | 近、中景两侧各约 0.55 米，在 33.7 米以上 |
| Kent Hall | 9 × 4 格 | 三档两侧各约 0.35 米，远景延伸到地面 |
| Schermerhorn Hall | 9 × 6 格 | 近、中景两侧各约 0.30 米，在 25.9 米附近 |
| Hamilton Hall | 9 × 4 格 | 近、中景两侧各约 0.40 米，在 25.3 米附近 |

在 `NA_ButlerLibrary_11x7_LOD1` 的 38,442 条窗后射线中，7 条先命中的面朝向发生变化。最近命中背面的计数为 1,866 → 1,873。逐条分别检测正面、背面，修订前后均在同一深度找到两面，四次读数最大差不超过 10⁻¹⁰ 米。原始命中方向、两面编号与米制深度保存在 [validation.json](https://github.com/YansongG-HKU/Columbia-CS2-Assets/blob/model-qa/20261226-strict/quality/20261226/validation.json) 的 `equal_depth_hits.complete`。需在 Editor 近看该处室内、遮挡与闪烁。

### 远景窗面

2 栋楼的 `_LOD2_Win` 从 902 个三角面减至 870 个。移除的 32 片在不透明封闭构件内部。用 FBX 双精度坐标、文件坐标转单精度、世界坐标转单精度及两次舍入分别核实，并检查从内部到外部的视线。开放墙体、裁切透明贴图、局部受挡以及仅在有限角度看不见的窗面不据此删除。

保留窗面的坐标、法线及 UV 逐角相等。近中景和主体网格不随这次精简变动。[逐栋记录](https://github.com/YansongG-HKU/Columbia-CS2-Assets/blob/model-qa/20261226-strict/quality/20261226/validation.json) 的 `culled_windows` 列出独立文件摘要、原始及保留面数和证据。`enclosures` 每行为精简前的窗面编号、封闭构件最小主体面编号、构件面数及四次检查得到的最小间距下界（米）。索引从 0 计。进入 Editor 后仍要核对内院、凹窗、透明过滤和夜景切换。

楼栋 | 原远景窗面 | 保留 | 剔除
--- | ---: | ---: | ---:
`NA_EarlHall_3x5` | 164 | 160 | 4
`NA_HamiltonHall_8x4` | 738 | 710 | 28

## 表面与遮挡

主体以调整表面前的版本作对照。在 25 个 512 像素视角和 32 个 640 像素视角中检查同向、局部距离不超过 0.02 毫米的重叠三角面。桥体另看下方。检查接近可见表层的采样点，标出基础色通道差至少 12 或法线差超过 5° 的冲突。同一视角中相同像素只计一次，再按视角和主体累计。

- 共检查 81 个主体层级，修订 41 个。上述冲突采样数由 731,314 降至 0。
- 修订处另用 96 个视角复测，桥体用 144 个。加测冲突 0 次。修订前后轮廓一致，深度变化超过 1 毫米的采样为零。部分加测视角用于修订取舍。
- 窗后正向支撑在 3 米内命中 1,538,626 / 1,538,626 个探针。没有窗面时两项均为零。遮挡、背面命中、透明过滤、地基和光照仍需实机复查。

## 下载与重建

仓库保存了[增量索引](https://github.com/YansongG-HKU/Columbia-CS2-Assets/blob/model-qa/20261226-strict/quality/20261226/payload/index.json)和 `changes.zip.partNNN` 分片。分片需要匹配的输入，不能直接导入。维护者可在 [GitHub Releases](https://github.com/YansongG-HKU/Columbia-CS2-Assets/releases) 查看未发布的草稿文件 `CS2-Columbia-20261226-r3.zip`。草稿只供有相应仓库权限的协作者使用。请选择与此版本同名的所有编号分卷和 `.parts.json`，其他版本留作回退。

从[共用工具](https://github.com/YansongG-HKU/Columbia-CS2-Assets-Next/tree/model-qa/20261226-strict/tools/cs2_models)取同一分支的脚本，以下命令在该工具目录执行。`QUALITY` 表示此仓库的 `quality/20261226` 的实际路径。校验下载包需要 Python 3.11 或更新版本。独立地从 Git 获取索引，勿以包内索引自证。

用 GitHub CLI 或从草稿下载后，在同一目录合并文件。把 `FULL_SHA256` 替换为本版草稿或 PR 所列完整 ZIP 摘要。在包含同名 ZIP 的目录中合并会被拒绝，已有完整包时从第三条命令开始。

```sh
gh release download model-qa-20261226-strict -R YansongG-HKU/Columbia-CS2-Assets -p "CS2-Columbia-20261226-r3.zip.*" --skip-existing -D .
python join_download.py CS2-Columbia-20261226-r3.zip.parts.json FULL_SHA256
python delivery.py QUALITY CS2-Columbia-20261226-r3.zip
python replay.py verify QUALITY/payload Ready/Columbia
```

后两条分别校验包内文件及复核记录、解压后的模型目录。若持有来源清单所列的 `reference/` 或 `separated/` 原件，在单独环境安装 `zstandard==0.25.0`。用包含这些目录的路径替代 `INPUT`，向不存在的 `OUTPUT` 恢复。

```sh
python replay.py restore QUALITY/payload INPUT OUTPUT
```

当前记录只覆盖文件与离线几何。游戏内表现、可玩性、帧耗与发布均待验证。
