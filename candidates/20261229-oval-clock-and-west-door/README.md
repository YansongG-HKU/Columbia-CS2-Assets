# 哥大四栋的门洞、檐口与贴图复验

本批与前一批六栋法线修复互不覆盖。基于各栋[前版](previous.json)，把[独立候选](index.json)回导 Blender，检查 31 个 FBX，按 24 个机位渲染 129 帧。[同镜图](views.md)和[帧清单](frames.csv)均保留前版。四套共 345,323 → 325,388 三角，原目录重新压缩的 ZIP 合计少 542,662 B。大小按十进制 MB。下表主体三角数不含分开的窗面和玻璃。

|建筑|主体近 / 中 / 远|ZIP 前 → 后，MB|当前整目录，MB|
|---|---|---|---|
|Fayerweather Hall|37,294 / 17,664 / 500|8.287 → 8.140|8.611|
|Havemeyer Hall|66,506 / 35,154 / 491|7.244 → 7.033|7.634|
|Schermerhorn Hall|44,971 / 23,590 / 499|8.348 → 8.160|8.671|
|Low Memorial Library|52,262 / 38,876 / 500|26.665 → 26.668|27.377|

## 实际改动

* Fayerweather 的八处转角石收回穿窗的端面，保留窗格。椭圆窗近中档暗面靠到原框，远档按 12 个原轮廓点重接内缘。三档 24 / 16 / 12 组节点最大间隙均为 0。远档补回楼梯两侧缺面，每侧 47,637 条采样，最大偏差 0.00148 mm。
* Havemeyer 的[校方项目记录](https://designconstruct.cufo.columbia.edu/content/havemeyer-hall-accessible-ramp-and-entryway)用于核实西入口。切口尺寸取自模型。保留前 924 个窗面三角和 UV，裁掉遮住原门洞的部分，每档保留 2.49284 m²。各档重新测了 25,531 条射线，覆盖区的实体位于窗面前至少 332 / 332 / 224 mm。还补齐了远档门框侧边，消除两处 UV 交叠。
* Schermerhorn 远档坡檐按屋脊和两檐的现有截面，从八个三角补成 20 个，30 条边均方向相反成对相接。近中档修正底面贴合，远档门框收至原楣底。
* Low 修复 27 个远档三角的图集边缘，保留轮廓。四级缩图、两种 UV 精度复查，原有的透明阈值丢失样本清零。压缩包仅增 2,320 B。

## 验证范围和遗留项

三栋门窗改动的脱开部件计数分别由 55 / 67 / 2、266 / 266 / 0、112 / 128 / 1 降到三档均为零。每档在底板范围内从下向上测量 228,343、224,453、226,009 点，全落在 −0.05 m ± 0.02 mm。超出底板的挑檐另列，未把挑檐投影当成落地面积。上述检查只涉及模型坐标。校园绝对高程仍需独立控制点。

三栋中远档合成轮廓 IoU 依次为 0.987485、0.992951 和 0.991943。第一栋原为 0.988002，局部轮廓恢复有轻微代价。标准合成角度远档可见背面样本降至零。另增的低视点仍查到 Havemeyer 栏柱背面，108 视角原始命中 57，局部加密检查 2,684，列入下一版。Low 还留有两个原始命中，加密检查未重现。近中档共面候选数保存在测量表，不能据此排除所有闪烁。尚未通过 CS2 编辑器或游戏验收。

复查[构件和高程](contact.json)、[扩展检查](addendum.json)、[逐件操作](operations/)、[切档数据](measures/)、[回导结果](readback.json)和[新版体积](sizes.json)。

## 可重复验证

使用 Linux x86_64、Blender 4.3.2、g++ 及[固定版本依赖](requirements.txt)。从本目录运行。FULL 是 12 月 27 日已核对的技术树，内含 Columbia 目录。WORK 指向不存在的新目录。每个候选直接从 FULL 和自身清单复原，前版由脚本独立还原。保留各件目录内的设置和相对 PNG。

```sh
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 RAYON_NUM_THREADS=1
T=../20261227-morningside-uv-precision
python replay.py "$FULL" "$WORK" "$T" --render
python audit.py "$WORK" "$T"
python additional.py "$WORK" "$T"
python rebuild.py "$WORK" "$T"
python certificate.py "$WORK" "$T"
```
