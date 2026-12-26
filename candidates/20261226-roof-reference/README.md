# 哥伦比亚大学 · 三档屋面与材质参考版

**离线对照，待验。** 本校 19 项中有 19 项相对独立底包发生变化。全部 152 份 FBX 用 Blender 4.3.2 按实际目录读回，191 份 PNG 逐张解码。保留原单位、对象变换、相对引用及 settings 共享关系。按十进制 MB 计算，ZIP 合计从 237.86 降至 207.99，单件最大 26.36，解包最大 26.72。压缩文件体积不能预测游戏内存。

本版完整包含[上一轮 UV 修复](../20261226-uv-precision)。可独立从旧底包复现，请勿顺次叠加。原始目录及早先候选均保留。

Low Memorial Library 的中档屋面内缘是 22.85 米。原远景整块拉平至 23.70 米，且部分角法线背向三角。依照同一资产中档恢复十字形折面、前廊、鼓座上缘及栏板，保留原穹顶形态。新增的十字形部分和线脚分别做了封闭检查，整栋原有的 40 条开边仍保留。Avery 与 Lewisohn 的反向角法线另行修复。

Low 的[既有点云研究](../20261121-low-library-lidar-crown)只校准冠顶相对曲率。本步不把它外推为整栋的绝对高程。

| 资产与回读 | 中远档屋面相差超过 1 米的面积 m² | ZIP MB | 对照图 |
|---|---:|---:|---|
| [AveryHall](records/AveryHall.json) | 0.41 → 0.41 | 2.745 → 2.637 | [同镜](views/AveryHall.webp) |
| [HamiltonHall](records/HamiltonHall.json) | 23.64 → 23.64 | 11.275 → 7.534 | [同镜](views/HamiltonHall.webp) |
| [LewisohnHall](records/LewisohnHall.json) | 0.68 → 0.68 | 9.599 → 9.563 | [同镜](views/LewisohnHall.webp) |
| [LowMemorialLibrary](records/LowMemorialLibrary.json) | 355.67 → 95.08 | 25.601 → 23.185 | [同镜](views/LowMemorialLibrary.webp) |

## 核验方法和边界

- 17 个等机位正交投影。水平与仰角 32° 各取 8 个方位，加一次俯视。轮廓交并比采用 512 像素方图。另按 768 像素方图打垂直射线，统计两档都有高于本地 Z=2 米的表面且顶面相差超过 1 米的投影面积。只在一档有表面的部分独列。所有层均计入投影，玻璃按轮廓面积计，不能据此删除内部面。
- 逐件保留主体和全部层的结果。地面数据为模型本地底部沿 Z 方向的投影。5 厘米筛查带不代表实测地面，也不验证架空层、游戏地形和碰撞。屋面相符不能证明与实楼一致。
- 回导几何零面积筛查及 UV 两倍面积小于 1e−12 均为 0。半精度模拟风险仍按文件列出。修复前 329 个三角至少有一个角法线与三角法线点积低于 −0.001，修复后为 0。此项不判断整片绕序是否朝内。
- 三校 17 组超限远景贴图从 2048 缩至 1024，五个角色同步。底色按线性光平均，法线按向量平均再归一化。三校 52 张远景法线贴图的实际 UV 覆盖区曾读到 B<127 的像素。只在覆盖区与外扩 4 像素内校正反向 Z，保留 XY 和透明度，缩图时统一朝上半球。回读覆盖区该项均为 0。未覆盖区、微小 UV 岛的子像素采样、贴图压缩、通道重构及深层 mip 仍需引擎复核。
- [建筑资产规范](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings)的公开索引摘要在 2026-12-26 提及建筑远档三角目标 500 及 512–1024 贴图。原网页全文未完整读回。此参考版优先保存可见形体与窗层，本校远档主体超过 500 的有 14 项，连同附层超过 500 的有 17 项。请勿将其当作轻量终版。
- 未运行 [CS2 Editor 与游戏](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/adding-custom-assets)，三校仍为 0/153。各楼的历史测绘差异、玻璃、接地、碰撞、LOD、昼夜、存档及重载需继续验证。

## 复现

输入是[三校独立底包说明](https://github.com/YansongG-HKU/UChicago-Campus-CS2-Assets/blob/85b40d9e14c08d3b3bb1fe5a40b3b0a7af883193/candidates/three-campus-portable/REPLAY.md)中的 folders。运行环境为 Python 3.12.14、zlib 1.3.2、NumPy 2.3.5、Pillow 13.0.0、zstandard 0.25.0，输出必须为新目录。脚本检查原始文件、差量和重建字节的 SHA-256。压缩器不一致导致哈希变化时停止。

```sh
python delta.py apply /path/to/folders /tmp/ColumbiaReference patches
python pack.py /tmp/ColumbiaReference index.json /tmp/ColumbiaZips /tmp/ColumbiaSizes.json
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 --python scan_blender.py -- /tmp/ColumbiaReference /tmp/ColumbiaReadback index.json '.'
```

[逐件表](assets.csv) · [差量摘要](patches/manifest.json) · [文件摘要](index.json) · [贴图变化](maps.json) · [固定机位](cameras.json)
