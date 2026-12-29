# Mathematics Hall 的门柱和台阶

[九组 54 帧同镜](views.md) · [三档剖面](contact.json) · [原始场景测点](source-rays.txt) · [三角面与贴图](readback.json) · [远档 UV](addendum.json) · [逐步重建](operations/) · [文件散列](index.json) · [前件](previous.json) · [尺寸](sizes.json)

哥大草稿 `3c87cfe6262cec2641e991fe4ed27d25b79f081f` 的逐栋前件。单包从 9,949,692 降到 9,035,931 字节，解压 9,535,205 字节。三档全部网格合计从 54,561 降至 51,221 面。保留原点、相对贴图引用、设置、窗网格和玻璃网格。地块仍为 56 × 40 米，底面 −0.05 米，屋脊 26.20 米。

## 柱脚和柱头

[校方建筑资料](https://operations.cufo.columbia.edu/content/mathematics)用于确认建筑身份。几何依据为[原始场景及资料](../../MathematicsHall/)，全部尺寸为模型局部米值。校图书馆正门照片与 Commons IMG 0949 的二进制下载均返回 HTTP 403，未据网页缩略图推断柱座尺寸。

从仓库 LFS 校验原始场景及近景图。近、中档柱心在 x = ±3.00、y = −7.80。两档每柱各以 961 条向上与向下的射线核对原场景。柱础下缘在 1.20 米，正下方直到 0 米才有实体，台阶只到 x = ±2.40 米。柱头中央承托面为 5.42 米，头板下缘为 5.48 米。最高处卷饰到 5.4674 米。

沿原 0.8556 米方形柱础延至地块顶面，中央承托面抬高 60 毫米至原头板。保留卷饰、柱身和原七级踏步。承托部分取自同一门廊的石材，使用原 4096 共享图集内八个新图块，每块留边 8 像素。实际柱脚构造尚无测绘资料，这项修复表达连续受力所需的最小支承范围。

- 沿每根柱子 19 列、5,601 个高度采样。每柱每档 106,419 点，前版近中档各漏 23,940 点，原远档没有柱体。新版三档两根共 638,514 点均连续。
- 近、中档的窗框与墙面接实，侵入窗面内区超过 1 毫米的边从 3,622 / 706 条降至 0 / 0。近档仍保留 11 个独立字面，114 个三角形中心均在门楣前方约 20 毫米。近、中档还有小构件同向共面需逐处复核。每档 228,343 个地块测点均命中 −0.05 米底面。

## 远档与切换

原 80 面远档缺少完整门廊。保留四坡屋面与主脊、地块及主要墙线，用五边形截面保留柱轴与柱身尺度。台阶两端实体踏面之间采用坡面表达总高差和进深。栏杆、灯杆和铭文保留近景细节，远档未还原这些独立轮廓。按中档材质以 5 × 5 采样投射到 1024 图集，各区留边 6 像素。

| 三档 | 主体 | 窗 | 玻璃 | 合计 |
|---|---:|---:|---:|---:|
| 近 | 31,864 | 361 | 112 | 32,337 |
| 中 | 17,914 | 361 | 112 | 18,387 |
| 远 | 136 | 361 | 0 | 497 |

远档主体重叠 UV 对从 552 降至 0。半精度 UV 没有退化或翻转。中远档最小轮廓交并比从 0.97920 提高至 0.98827，顶视共同区域的高差超过 1 米的面积从 5.409 降至 3.153 平方米。九个固定机位 160 像素平均绝对色差从 30.34 降至 11.21。[官方管线](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings)相关的远档面数和图集分别列出。10 个变动文件独立重建逐字节相符，8 个实际 FBX 全部回导。仍需在编辑器内确认台阶碰撞、灯具消隐、文字、窗材质和斜坡放置，三校游戏验收为 0/153。

## 源场景单独核对

使用 LFS 中的实物文件。SRC 指向哥大仓库的 MathematicsHall 目录。核对哈希后从本目录运行，不保存源场景。

```sh
echo "2a69fd6d27335fdca7da68c72d6bcd3d5467c18e7a46c29893b70f1faa0209f5  $SRC/NA_MathematicsHall_7x5.blend" | sha256sum -c -
echo "16c8a73646174f78e1ade9074eba200bc9bc448734f19903ac4fc213d77210b2  $SRC/renders/render_03_closeup.png" | sha256sum -c -
blender -b --factory-startup --disable-autoexec -t 1 "$SRC/NA_MathematicsHall_7x5.blend" --python-exit-code 1 --python source_check.py | grep '^Original ' | diff source-rays.txt -
```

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
