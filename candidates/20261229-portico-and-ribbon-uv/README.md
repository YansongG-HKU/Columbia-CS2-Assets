# 哥大四栋窗层对应关系

差量只改动八个 _Win.fbx。保留主体、六栋独立玻璃修复、PNG、导入配置和各自原点。按[差量清单](patches/manifest.json)与[独立生成记录](operations/windows/)两路复原。四栋共 30 个 FBX 经 Blender 4.3.2 回导，292,672 个三角形均通过浮点与半精度 UV 零面积、微小面积和翻转检查。以下为[回导后的窗面及遮挡检查](panes.json)。

| 资产 | 原近/中/远窗面数 | 现在每档窗面数 | 独立 ZIP 字节 |
|---|---:|---:|---:|
| Havemeyer Hall | 939 / 939 / 935 | 930 | 7,097,194 → 7,099,357 |
| Kent Hall | 505 / 505 / 505 | 505 | 9,167,659 → 9,166,289 |
| Schermerhorn Hall | 628 / 628 / 615 | 615 | 8,249,148 → 8,248,201 |
| Uris Hall | 1,144 / 834 / 834 | 1,144 | 23,066,318 → 23,085,453 |

- **Kent** 恢复门廊六扇窗被远档收窄的 0.25 或 0.30 m，保留各处的墙面进退。**Uris** 将中远档 29 条连片窗带按近档 184 扇窗分开，窗间实体不再连成一片发光。每个改动层增加 310 面，整包增加 19,135 字节。原来 6.2522% 的窗 UV 覆盖差异降为零。
- **Havemeyer** 门廊一扇窗的两种远档深度相差 0.264 m。用同一组 6 个 UV 三角形表达近档平面与远档两段，保留原有进退。该楼和 **Schermerhorn** 各移除一组被主体封住的拱窗。每三角面取 406 点、72 方位与 17 仰角，双面测试未发现外露。未用透明玻璃作遮挡物。
- 四栋的三档窗面 UV 三角形集合相同。Schermerhorn 远档存储次序不同。与同一档原文件相比，672 像素、70 种角度、有无背面剔除两组光栅结果一致。Kent 远档多出 2,565 个可见窗面像素，其他层无损失。Uris 中远档分别少 17,482 / 879,576 和 18,063 / 918,668 个像素，来自取消窗间连续亮带。其余两栋窗面像素无增减。以上是几何遮挡统计。需 Editor 确认夜景与房间随机分配。[同镜 49 帧](views.md)。
- [额外检查](addendum.json)保留原有主体风险。Havemeyer 远档有两对主体 UV 交叠、四条主体边进入窗面，Schermerhorn 等仍有可见背面采样。此次窗层变更未清理这些主体问题。远档额外窗面数应与主体分别列账，不据此认定通过预算或实机验收。

## 重建和复测

Linux x86_64、Blender 4.3.2 含 io_scene_fbx、g++、[依赖版本](requirements.txt)。在本目录中运行。FULL 指向已核过 SHA-256 的 [12 月 27 日完整候选](../20261227-morningside-uv-precision/)实物根目录，下一层为 Columbia。WORK 是未创建的工作目录。前版本选择见 [previous.json](previous.json)，前后版本都从 FULL 独立重建。请勿按日期反复叠加差量。

```sh
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 RAYON_NUM_THREADS=1
T=../20261227-morningside-uv-precision
python replay.py "$FULL" "$WORK" "$T" --render
python audit.py "$WORK" "$T"
python additional.py "$WORK" "$T"
python rebuild.py "$WORK" "$T"
python verify_panes.py "$WORK" "$T"
```

分别验证[归档和 FBX 回导](readback.json)、[几何与同镜图](measures/)、[主体远档 UV、窗面及背面](addendum.json)和[窗层生成](operations/)。无图模式可省略 --render。复现文件与 RGB 摘要需相同版本、渲染设备和浮点环境。测量使用局部米制坐标，不能代替场地实测。按 [Paradox 建筑流程](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings)分别列主体和含附层的三角面数。尚需在获准的 [Editor](https://cs2.paradoxwikis.com/Assets%3A_Importing) 中查看比例、地形贴合、昼夜、玻璃、切档、碰撞及存档重载。三校实机 0/153。
