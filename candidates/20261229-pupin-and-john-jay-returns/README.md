# Pupin Hall 与 John Jay Hall 的窗框承托

[13 组同镜 66 帧](views.md) · [接地、窗面与遮挡](contact.json) · [逐件记录](operations/) · [回导](readback.json) · [材质及 UV](addendum.json) · [尺寸](sizes.json) · [全文件散列](index.json) · [前版](previous.json)

以哥大草稿 `fac1369c1566a5304fe3acc593ac6af0773db147` 为前件。保留两栋的窗洞、视差窗、透明材质、标高、原点、围护范围和 PNG。沿构件本身的截面将窗台、边框和窗楣后端延至实际墙面。只在可定位的窗格上收回穿过视差窗的竖梃和横档。保留正交构件的前后关系并裁去已由其他面覆盖的矩形部分。

| 资产 | 单包前版 → 本版，字节 | 近 / 中档离墙组，各档 | 近 / 中档侵入窗面内区的边 | 更新后主体面数，近 / 中 / 远 | 远档含窗 |
|---|---:|---:|---:|---:|---:|
| [John Jay](views.md#johnjayhall) | 6,857,061 → 6,853,524 | 48 → 0 | 12,416 / 3,056 → 0 / 0 | 90,636 / 57,504 / 500 | 2,028 |
| [Pupin](views.md#pupinhall) | 7,834,988 → 7,780,469 | 333 → 0 | 11,064 / 2,580 → 0 / 0 | 76,063 / 48,666 / 492 | 1,950 |

- 从每栋前版完全重建 5 个改动文件并逐字节核验。16 个 FBX 全数回导。三档全部层从 297,826 降至 283,267 面，两包合计减 58,056 字节。没有新增穿过窗面的截线。原有 UV 在半精度转换后无翻转或退化。
- Pupin 的远档门柱和端头有四处约 0.4 毫米竖向交叠，按相邻石材面接平。删除 8 片完全位于地块内的底面。John Jay 远档文件未动。每栋每档从地块下方投射 228,343 条竖直探针，均先命中局部 −0.05 米的正向底面。该数值是出模基准，并非地理绝对高程。
- 两栋远档同向共面重叠计数均为零。近中档仍有小构件共面和石材交叠，反向装配接触在记录中另列。John Jay 的中远档最小轮廓交并比由 0.98735 微降至 0.98714，Pupin 由 0.98829 提高至 0.99036。近档局部窗格与窗面距离小于 9 毫米，需在编辑器内测试闪烁、窗面与夜景。
- 按[官方建筑管线](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings)分列主体和附加层。远档主体均不超过 500 面，含窗仍超过。继续保留草稿，游戏测试 0/153。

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
