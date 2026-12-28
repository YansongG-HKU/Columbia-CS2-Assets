# 可直接用于复核的六栋玻璃分件

[修复和同镜对照](../20261227-entrance-roof-glass/) · [完整重放清单](../20261227-morningside-apse-and-sills/full.json) · [每份 FBX 的 SHA-256、单位和整栋体积](glass.csv) · [所有版本与 Blender 记录](glass.json)

**12 个近中档独立玻璃分件的普通材质和 PNG 引用均为零。** 已检查三种信息。首先对照解绑前后 Blender 回读的坐标、索引记录、角法线、UV 摘要、面数和包围盒。其次，直接从 26 个 Zstandard 差量的 FBX 字段读出节点、属性、数组维数、单位和局部缩放。最后，按当前全校清单核对真正用于试导入的版本，包含 Hamilton 后来调整过的灯罩。

| 建筑与同镜 | 每档玻璃三角面 | 文件单位 cm × 缩放 | 近中档局部 Z 米 | 全栋 ZIP 字节 | 这次另取整份玻璃 FBX |
|---|---:|---:|---|---:|---|
| [DodgeHall](../20261227-entrance-roof-glass/views/DodgeHall-glass.webp) | 276 | 100 × 1 | 1.25–9.35 | 9,584,802 | 按原始回读与差量字段核对 |
| [HamiltonHall](../20261227-entrance-roof-glass/views/HamiltonHall-glass.webp) | 112 | 100 × 1 | 3–3.5 | 6,872,522 | 两档均复读 |
| [KentHall](../20261227-entrance-roof-glass/views/KentHall-glass.webp) | 112 | 1 × 100 | 7.7–8.3 | 9,165,140 | 两档均复读 |
| [MathematicsHall](../20261227-entrance-roof-glass/views/MathematicsHall-glass.webp) | 112 | 100 × 1 | 2.85–3.35 | 9,885,438 | 按原始回读与差量字段核对 |
| [PhilosophyHall](../20261227-entrance-roof-glass/views/PhilosophyHall-glass.webp) | 112 | 1 × 100 | 9.7–10.3 | 7,547,075 | 两档均复读 |
| [PupinHall](../20261227-entrance-roof-glass/views/PupinHall-glass.webp) | 112 | 100 × 1 | 3–3.5 | 7,630,271 | 按原始回读与差量字段核对 |

每份玻璃的三个轴折合每坐标单位 1 m，三种阶段的 12 份玻璃文件总字节数为 397,488 → 296,096 → 295,088。各栋独立成包，表中压缩体积沿用已校验[全校打包记录](../20261227-morningside-apse-and-sills/packages.json)。此次复核没有新增游戏资源。玻璃只在近档和中档出现，远档另看窗层。这里的 Z 值只表示模型中的位置。

- 解绑前每份关联三种普通 PNG，解绑后为零。单独解绑时位置、法线、逐角 UV 和包围盒未改变。后续 [Hamilton 灯座](../20261227-hamilton-terrace-and-west-wing/)改动了坐标，X 轴范围从 ±3.64 扩大到 ±5.43 m，中点 Y 从 −7.00 移到 −4.92 m。Z 和 UV 保留，最新版本两档仍无普通材质。复验时应采用 CSV 中的最新摘要。
- 26 份差量包括 12 份解绑前、12 份解绑后和 2 份 Hamilton 最终修订。只解析差量中的字面字段。每次跨过压缩数组都检查原始数组类型、尺寸和偏移量，缺少前件的数组不会补值或作为模型写出。对 Hamilton、Kent、Philosophy 的六份整件另外逐字节核对字面段、解码真实三角与 UV、核对 SHA-256 和模拟 FP16。Dodge、Mathematics、Pupin 在当前复核环境中只有 LFS 指针、差量及先前的 Blender 记录，未宣称这三栋本次重新回导。六栋的既有 Blender 记录均与最终摘要匹配。
- 此项复核只涉及 `_Gls`。玻璃的普通材质解绑不能证明 `_Win` 完全对应。请在实际编辑器中分别从近到远及逆向测试，重点看 Hamilton 的灯罩与灯座、Kent 与 Philosophy 窗面、斜视时的遮挡顺序、日夜照明和玻璃消失时机。

## 复验

从本目录执行。使用支持 `zstdDecompressSync` 与 `Math.f16round` 的 Node.js。第一条使用仓库内差量和清单。第二条额外要求[完整重放树](../20261227-morningside-apse-and-sills/)中的 12 个真实文件，`FULL` 是含 Columbia 子目录的根目录。若某个文件是指针、版本错误或缺失，整件模式将拒绝通过。

```sh
node verify.mjs
node verify.mjs "${FULL:?}"
```

此次在 JavaScript 中运行了差量检查和上表明确标出的六份整件检查。全 12 件模式仍须在有全部实体文件的环境运行。保留此前的模型修复，未更改发布状态，CS2 编辑器和游戏通过 0/153。
