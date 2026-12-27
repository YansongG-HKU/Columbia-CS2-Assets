# 哥伦比亚大学 · 屋面、入口与远档复验

截至 2026-12-27，本批 9 个独立导入单元，71 份 FBX 从差量重建并在 Blender 4.3.2 重新打开。远档主体合计 6,703 → 4,107 三角。独立 ZIP 合计 105.32 → 106.04 MB，以十进制计。完整目录含本校 19 个单元。三校离线首检仍为 119 个独立资产，另有宾大 Quad 34 段，CS2 Editor 和游戏验收仍为 0/153。

## 三档高程及远景

- Uris Hall 按[原测绘外壳](../20261120-uris-survey-envelope)和当前屋面共同覆盖的区域重做三块台地。三档分别采用 16.34、16.35、11.17 米的同一组局部高度。每档 [34,568 个测点](details/UrisHall-sections.json)对比存档外壳。地面基准、机房和排水构件仍待核对。
- Low Memorial Library 依据[存档穹顶剖面](../20261121-low-library-lidar-crown)恢复顶部曲率。半径 3.6 至 11.5 米内取 [4,608 点](details/LowMemorialLibrary-sections.json)。相对剖面的绝对误差中位数，近档约 0.690 → 0.027 米，远档 0.830 → 0.111 米。仅穹冠采用 NAVD88 减 45 米的局部参考。
- Dodge 和 Fayerweather 恢复平台净高 6.00 和 6.40 米，前缘矮墙各高 1 米，中央开口宽 3.20 米。Dodge 远档每侧 35 级。Fayerweather 远档每侧 20 级，对照中档 37 级，74 个踏面中心的最大高差 0.087 米。中央平台与护墙分开测量。
- Havemeyer 与 Schermerhorn 用中档的后半穹顶重新衔接屋面。Hamilton 修复柱身并对齐檐口。Furnald 和 John Jay 保留宿舍屋面窗列，John Jay 另需游戏远景检查窄窗在 mip 层中的明暗。
- 先前六栋玻璃绑定修订包含在完整目录内。继续保留原有玻璃和窗层的文件边界。模型内台地高程、测量网格贴合和真实门槛分别记录。

## 逐项核对

数字见[完整表](assets.csv)。高度列是 17 视角检查中，中远档在同一平面位置最高可见表面相差大于 1 米的投影面积。其值包括檐口和附属体量，不能当作测绘误差。特殊窗层、玻璃等在总数中单列。图中采用固定颜色表示特殊表面，实机着色待验。

| 资产和核验记录 | 远档主体三角 | 远档全层 | 高差面积 m² | ZIP MB | 同镜 |
|---|---:|---:|---:|---:|---|
| [DodgeHall](records/DodgeHall.json) | 696 → 440 | 932 | 6.39 → 0.4 | 10.49 → 10.10 | [远景](views/DodgeHall-distant.webp) · [台阶](views/DodgeHall-terrace.webp) |
| [FayerweatherHall](records/FayerweatherHall.json) | 944 → 500 | 904 | 126.38 → 0.39 | 8.43 → 8.89 | [远景](views/FayerweatherHall-distant.webp) · [台阶](views/FayerweatherHall-terrace.webp) |
| [FurnaldHall](records/FurnaldHall.json) | 652 → 444 | 1033 | 1.0 → 1.0 | 6.48 → 6.96 | [远景](views/FurnaldHall-distant.webp) · [立面](views/FurnaldHall-profile.webp) |
| [HamiltonHall](records/HamiltonHall.json) | 382 → 420 | 1158 | 23.64 → 9.51 | 7.53 → 7.47 | [远景](views/HamiltonHall-distant.webp) · [立面](views/HamiltonHall-profile.webp) |
| [HavemeyerHall](records/HavemeyerHall.json) | 557 → 500 | 1524 | 93.07 → 3.45 | 7.20 → 7.33 | [远景](views/HavemeyerHall-distant.webp) · [背面](views/HavemeyerHall-rear.webp) |
| [JohnJayHall](records/JohnJayHall.json) | 1456 → 460 | 1988 | 5.26 → 3.74 | 6.98 → 7.02 | [远景](views/JohnJayHall-distant.webp) · [立面](views/JohnJayHall-profile.webp) |
| [SchermerhornHall](records/SchermerhornHall.json) | 498 → 500 | 1226 | 87.36 → 0.23 | 8.66 → 8.87 | [远景](views/SchermerhornHall-distant.webp) · [背面](views/SchermerhornHall-rear.webp) |
| [UrisHall](records/UrisHall.json) | 296 → 344 | 410 | 21.7 → 21.7 | 26.36 → 26.33 | [北](views/UrisHall-north.webp) · [南](views/UrisHall-south.webp) |
| [LowMemorialLibrary](records/LowMemorialLibrary.json) | 1222 → 499 | 733 | 95.08 → 80.86 | 23.19 → 23.06 | [远景](views/LowMemorialLibrary-distant.webp) · [穹顶](views/LowMemorialLibrary-dome.webp) |

## 按哈希重放

本次增量的直接输入提交为 `9b81960316e1f507eee65b40a42b434dd8c0d66f`。从[屋面参考版](../20261226-roof-reference)先还原到独立的 `work/ref`。在本目录运行以下命令。[重建程序](replay.py)会按[层次](layers.json)自动应用[上一批](../20261227-entrance-roof-glass)与本批增量，不需手动叠包。保留所有原目录。输出路径必须为空缺。仅对独立资产重建，芝大组合场景另行管理。

```sh
python replay.py work/ref work/final
python pack.py work/final index.json work/zips work/sizes.json
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 --python scan_blender.py -- work/final work/cache index.json '.'
python check_delivery.py work/final work/cache
python replay.py work/ref work/previous --previous
blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 --python proof.py -- work/previous work/final index.json cameras.json work/proof
```

最后两行仅供重画。[文件总表](full.json)及[独立包摘要](packages.json)覆盖完整学校目录。只重建变更单元的压缩包时使用 `index.json`。重建全部压缩包时改用 `full.json`。重建环境为 CPython 3.12、NumPy、Pillow、zstandard 和 zlib 1.3.2。差量重建会拒绝占位指针、哈希不符或未锁定的输入。

[建模与测点程序](tools)用于追溯。专项射线检查另用 embreex、SciPy、Shapely 等。可在脚本副本中用 `g++ -O3 -std=c++17 -fPIC -shared tools/raster.cpp -o tools/raster.so` 构建正交投影工具。将 `index.json` 放到 `work` 目录后，`python tools/replay_probes.py work work/probes` 复查涉及的专项断面。校验程序按重建后的 FBX、Blender 网格和摘要判定，不依赖原始创作过程的非确定性重烘焙。

## 仍需实机的项目

依据 [CS2 建筑资产流程](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings)和[导入说明](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/adding-custom-assets)核对文件层级、窗 UV、比例、相对 PNG、法线及远档开销。500 三角用于远档主体优化，另核算特殊层。标准精度的零面与极小 UV 已查，半精度往返为附加模拟，保留原文件中仍有的敏感区。未经核实的绝对地面、门槛或贴图显示不能按通过处理。

在独立、获准的 CS2 环境逐项导入。记录游戏版本、文件 SHA、导入警告、昼夜窗面和反射，分别检查平地、斜坡、接地、碰撞、近中远切换、保存重载。问题关闭前保持草稿，不上传创意工坊。
