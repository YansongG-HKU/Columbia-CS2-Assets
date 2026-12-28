# Butler Library | 两侧窗头与后窗横梃

补齐此前传输中断的 Butler-raised-planter-surface 前件。分段重读 7,798,188 字节前件，Git blob 为 `5d5425aede0f6ae34848045d3229581cd073afb1`。复建完整候选 ZIP 的 SHA-256 为 `130149f20bc4702ce4c0852815fef98ad98c77647a0edc1d6e9d7d98204c23d4`。核对完整候选的 22 个成员和单栋 ZIP 后，哥大 19 栋均已取得主体直接测量结果。首次检查总数不变。

本试件单独应用于[上一轮完整候选](../20261227-butler-colonnade-and-approaches)。沿用[校方设施页](https://operations.cufo.columbia.edu/content/butler-library)和[广场工程记录](https://cufo.columbia.edu/news/university-officials-join-recognize-butler-plaza-and-lawn-restoration-project-completion)中的建筑身份与入口范围。以下长度为导出模型本地米。窗洞与石檐按现有几何配合，未引入新的外部测绘标高。

[总览](views/Overall.svg) · [横梃](views/Crossbar.svg) · [窗头](views/Head.svg) · [顶层](views/Upper.svg) · [入口](views/South.svg) · [檐口](views/Street.svg) · [斜视](views/Front.svg)

## 窗与支承

* 448 片窗原来与主体的相交三角面对数为 13,034 / 2,708 / 0，其中近中档各有 20 对在石檐，其余主要位于窄窗格。把三档窗向墙面移入 14 mm。四道横梃背面原来伸到 Y = −24.499，收至 −24.633，保留外表面。每道两端各 176 个探针，合计 1,408 个测点在 1 mm 内接到竖框。变更范围与邻接体同向共面重叠为 0，24 对反向接触仍保留。
* 东西侧翼各四窗的旧上沿约 Z = 25.500，石檐下沿约 25.400。旧窗上部按每窗 75 × 27 正向取样，近中档各 16,200 条射线全部被檐口或窗格挡住，远档缺该檐口，16,200 条均未被挡。三档窗头对齐到 Z = 25.399，远档随之少露 10.1 cm 玻璃。檐下留 1 mm 装配缝。抽样不证明缝隙在任意角度不可见。
* 修改后三档窗与墙的三角形穿插对数均为 0，窗间交叉与窗间同向共面重叠也为 0。每档 40,320 个背向测点全部找到承托面，最小间隔约 6 / 46 / 46 mm。远档最大背墙间隔约 126 mm。每档 896 个窗层三角面和原窗保持逐角 UV 一致，SHA-256 为 `7c82411b0525cd631bec2dc89da0b6cdb39395b361a9df1939e3cf86f65b2f68`。窗层原精度与半精度均无退化、翻转和内部重叠。近档不透明主体仍有 70 个小面积 UV，零面积为 0。
* 本次改动近档主体及三份 `_Win`，原 `_Gls` 玻璃灯、`_Gra`、全部 PNG 和 settings 保留。上一轮入口和灯已做 Blender 专项，结论只适用于当时的文件。这里另附新一轮可重放的 [22 份文件与 11 份 FBX 校验记录](evidence/ButlerLibrary.json)。

## 切档与包体

* 四组错位 96 mm 采样中，近中档与中远档共同覆盖处没有跨过 5 cm 落地线的点，未见新增或消失的接地点。中远档仍有约 38.42–44.06 m² 投影的离地构件下缘相差超过 5 cm，两边都高于地面。高于 2 m 的屋顶投影中，差过 1 m 的面积约 0.009–0.037 m²。仅近档横梃变更后，首组网格复验仍保留原接地范围。
* 32 个固定方向中，主体对中档的轮廓交并比均值近档约 99.97%，远档约 99.79%。窗层均值近档 78.06% → 76.67%，远档 86.66% → 85.66%。移入窗面可消除穿插，斜看时也会改变竖框遮挡宽度。中远档原有细梃简化仍明显，需看实际游戏视距的夜景、视差和过渡。蓝色窗只标示遮挡范围。
* 近中远档主体各 91,933 / 52,494 / 500 个三角面。远档另有窗层 896 和草面 4，合计 1,400。单栋目录 8,858,966 → 8,884,134 字节，ZIP 8,023,420 → 8,001,401 字节。原件与试件均按相同方式打包复读。

JavaScript 从原件与试件再次重算几何和同镜图。63 帧的 15,522,192 个 RGB 分量与存档一致。图中显示的是主体和窗层，玻璃灯与草面另核原件哈希。

## 复验方法

输入为完整候选 `20261227-butler-colonnade-and-approaches` 对应的单栋文件集。按所属学校的完整清单在独立目录重建，`FULL` 指向含学校子目录的完整根目录。先检查原始成员摘要。不要顺序叠加其他独立试件。输出目录预先不存在。以下命令在本目录执行。工具环境为 Python 3.12、zstandard、zlib 1.3.2、NumPy、Pillow、支持 Math.f16round 的 Node.js、Blender 4.3.2。

```sh
set -eu
P=../20261227-morningside-apse-and-sills
mkdir -p work/current/Columbia
cp -R "${FULL:?}/Columbia/ButlerLibrary" work/current/Columbia/
python "$P/delta.py" apply work/current work/trial patches
node measure.mjs work/current work/trial ButlerLibrary
python "$P/pack.py" work/trial index.json work/zips work/sizes.json
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 --python "$P/scan_blender.py" -- work/trial work/cache index.json .
python check_return.py work/cache work/sizes.json
```

已用 JavaScript 重建并逐成员复读两份 ZIP，保留全部 PNG 和共享设置。对照源的字节数和摘要与独立清单完全一致。差量内是有实体数据的 Zstandard 替换帧，应用后检查原件与结果 SHA-256。ZIP 与目录大小都按单资产计，审查用图片和脚本不随资产安装。变更试件仍需按上述步骤运行原生打包与 Blender 回导，任何不符都应保留原候选。

仅在独立获准的 CS2 Editor 和游戏中验证。保持单一同名资产、同级全部 PNG 和 settings，检查平地与斜坡、日夜、接地、碰撞、侧翼檐下窗头、横梃、草台、坡脚、双灯与门廊和正反切档，再保存测试存档并重载。记录版本、日志、视距和同机位截图。未发布，游戏验收仍为 0/153。
