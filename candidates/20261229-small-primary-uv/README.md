# 哥伦比亚大学 · 极小 UV 面复验

共 8 栋、66 份 FBX。近中档主体中共有 **559 个三角形** 在导回精度或模拟半精度时 UV 面积不超过 10⁻⁹。这里的阈值用于筛查纹理精度。所有原始面积均非零。独立玻璃、窗面、远档和设置文件均未改动。Hamilton Hall 与 Kent Hall 已有单独的玻璃层。六栋的玻璃验证见[玻璃回导](../20261229-six-glass-native-return/)。本轮仅更新其中两栋主体及对应贴图，两个资产的玻璃层沿用原校验值。

| 楼栋与面号 | 改动三角形 | 主体 FBX | 半精度最大色阶偏移，修复前 → 后 | ZIP 字节，修复前 → 后 | 同镜 |
|---|---:|---:|---:|---:|---|
| [ButlerLibrary](operations/ButlerLibrary.json) | 112 | 2 | [8.955 → 0.501](fidelity/ButlerLibrary.json) | 8,001,401 → 7,597,819 | [图](views.md#butlerlibrary) |
| [HamiltonHall](operations/HamiltonHall.json) | 14 | 2 | [7.714 → 0.755](fidelity/HamiltonHall.json) | 6,872,522 → 6,537,935 | [图](views.md#hamiltonhall) |
| [HavemeyerHall](operations/HavemeyerHall.json) | 8 | 2 | [8.777 → 0.443](fidelity/HavemeyerHall.json) | 7,097,211 → 7,097,194 | [图](views.md#havemeyerhall) |
| [JohnJayHall](operations/JohnJayHall.json) | 200 | 2 | [12.330 → 0.492](fidelity/JohnJayHall.json) | 6,645,503 → 6,634,337 | [图](views.md#johnjayhall) |
| [KentHall](operations/KentHall.json) | 18 | 1 | [8.041 → 0.497](fidelity/KentHall.json) | 9,165,140 → 9,167,659 | [图](views.md#kenthall) |
| [LernerHall](operations/LernerHall.json) | 132 | 2 | [19.778 → 0.494](fidelity/LernerHall.json) | 8,046,248 → 8,044,043 | [图](views.md#lernerhall) |
| [LowMemorialLibrary](operations/LowMemorialLibrary.json) | 31 | 2 | [1.409 → 0.499](fidelity/LowMemorialLibrary.json) | 23,665,496 → 23,665,535 | [图](views.md#lowmemoriallibrary) |
| [StPaulsChapel](operations/StPaulsChapel.json) | 44 | 2 | [4.227 → 0.496](fidelity/StPaulsChapel.json) | 18,016,875 → 17,937,617 | [图](views.md#stpaulschapel) |

## 复核依据

- 在同一尺寸的原图集内，近中档一起排除已有三角形在两种精度下的包围框。每个新区域保留 10 像素外边距。按原图采样重排五张材质图。保留切线方向、面朝向、顶点、索引、法线、相对路径与单位。每栋的具体通道和改写像素数见面号链接。
- Blender 4.3.2 分别导入前版与本次交付文件，逐角比较。FP32 的极小面从 558 个降至 0 个，模拟 FP16 从 9 个降至 0 个。两者存在交集。未发现零面积或翻转。详见[前版 UV](precision-before.json)、[本版 UV](precision.json)和[实际回导记录](readback.json)。
- 逐个改动面检查 10 个重心取样点 × 5 张图，共 27,950 次。以原始全精度值为参照，回导后全精度最大偏移 0.755201/255。模拟半精度最大偏移从 19.778395 降至 0.755201/255。偏移超过 3 的次数从 1,618 降至 0。改变的图集上另核对 26,902,000 个未改面采样，偏移为零。结果仅覆盖这些采样点和基础纹理层级。
- [同镜对照](views.md)共 30 张，按同位 RGB 逐像素统计，单通道最大变化 5/255。[相机](cameras.json) · [画面摘要](frames.csv) · [包体和完整哈希](assets.csv)。本组完整 ZIP 合计 87,510,396 → 86,682,139 字节。
- 游戏编辑器尚未运行。压缩纹理、斜视时的远距采样、夜窗和实际转档保留待测。此批不改变实地高程认定。

## 在空目录重放

从本目录执行。将 FULL 设为含学校子目录的 [12 月 27 日完整候选](../20261227-morningside-uv-precision/)的实物根目录。WORK 必须是未创建的新路径。两次重建都独立从 FULL 开始。请勿把本目录增量串接在其他候选上。[前版索引](previous.json)记录单栋需要的先前候选，空值表示直接使用 FULL。[最终索引](index.json)覆盖包内全部成员。

```bash
export PYTHONDONTWRITEBYTECODE=1 RAYON_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python replay.py "$FULL" "$WORK" ../20261227-morningside-uv-precision --bake --render
```

默认步骤重建两个版本、用 Blender 回导、核对贴图采样、压缩包及其摘要。可选的 --bake 从前版重新计算所有操作并逐字节比较，--render 另外输出同镜图。运行依赖 Linux、Python 3.12、Blender 4.3.2、g++、zlib 1.3.2、zstandard 0.25.0、NumPy 2.3.5、Shapely 2.2.0、SciPy 1.17.0、Pillow 13.0、embreex 4.4.0.post1 和 pyoxipng 9.1.1。重放环境按既有工具约定，从 `/usr/share/blender/scripts/addons_core/io_scene_fbx` 读取 Blender 自带模块。不同版本可能影响压缩流、光照或最后一位采样数值。不要在游戏安装目录运行。
