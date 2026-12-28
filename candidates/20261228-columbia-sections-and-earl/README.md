# Earl Hall | 八级兼容版的底级和平台

本目录附[哥大 19 栋的检查表和重放命令](campus/README.md)，含 18 栋直接测量、Butler 的原档案及两套独立试件。

**这里的模型差量仅适用于 3×5 兼容版。** 参考[上次入口研究与来源](../20261227-earl-hall-entrance-options/README.md)。如果按二层主入口和 22 级台阶试放，沿用[独立的 3×6 方案](../20261227-earl-hall-entrance-options/long-stair/README.md)。后者底级侧墙三档已经一致，两者不要混装。本轮没有改动完整候选和二十二级方案。

[首级侧边](views/Toe.svg) · [平台下部](views/Rise.svg) · [俯视](views/LookingDown.svg) · [入口](views/Portico.svg) · [完整数值和 SHA-256](evidence/EarlHall.json)

## 改动范围

三档八级踏面都在对应的 0.20 m 倍数高度。中档底级宽 11 m，后缘仍为 11 m。原远档后缘跟随最上层收至 9.6 m，落地部分两侧各少了 0.70 m。还原远档后端两个底角的横坐标至 ±5.50 m，保持每级的前缘与踏面高度。平台底面后角两点回收到主体底边 Y = −14.95 m，消除藏在地面的 1.856 m² 同向叠面。

* 只改远档主体，共 4 个几何点，重算法线与切向基。500 个三角形中 25 个受影响，475 个逐角位置相同。原 114 条开放边没有增多，同向共面重叠对从 2 降至 0，保留 4 对平台内的反向接触。二进制 FBX 从 47,580 减到 46,428 字节。整目录减小 1,152 字节。
* 原有窗层 140 个三角形，远档总计 640。UV 数组摘要相同，半精度模拟未见塌缩或翻向。贴图、路径、settings、近中档、灯玻璃和全部窗层均沿用。ZIP 估算约 16.06 MB。
* 在 0.025、0.175、0.3001、0.425、0.61、0.75、1.1 m 七个高度，沿两侧各取 200 个位置。2,100 处中远档共同命中的最大外沿偏移由 0.70 m 降至 0.0875 m，平均绝对差 0.2867 → 0.0392 m。最低截面最大偏差 12.5 mm。远档仍用斜侧壁表示分层台阶侧缘。每档复核 12,936 个对应踏面点和底部点，以及 4,551 个平台点，均命中。两套错位网格中，中远档接地阈值的差异从 6.64 / 6.38 m² 降到 4.84 / 4.55 m²。花池的省略底盖与灯脚简化分开记。
* 12 个局部机位的主体轮廓平均交并比 0.974151 → 0.994334，24 个全景 0.987914 → 0.988364。窗面读数不变。图版为 FBX 同机位投影。首两排统一中性色查看形体，末排远档用实际底色贴图，中档仍用中性色。窗区以蓝色标出。独立灯玻璃和游戏光照未模拟。36 格 RGB 共 12,457,152 个通道读数重放一致。

## 复验方法

输入为完整候选 `20261227-earl-hall-entrance-options`。按其说明在独立路径重建，并将 `FULL` 设为含学校子目录的完整候选根目录。切勿叠加其他试件。当前目录的清单锁定每个原件、差量和输出的 SHA-256。命令在本目录执行，输出路径事先应不存在。使用 Python 3.12、zstandard、zlib 1.3.2、NumPy、Pillow、支持 Math.f16round 的 Node.js 和 Blender 4.3.2。通用差量和回导工具借用同仓库另一批次，文件身份依本目录清单核验。

```sh
set -eu
P=../20261227-morningside-uv-precision
mkdir -p work/current/Columbia
cp -R "${FULL:?}/Columbia/EarlHall" work/current/Columbia/
python "$P/delta.py" apply work/current work/trial patches
node measure.mjs work/current work/trial EarlHall
python "$P/pack.py" work/trial index.json work/zips work/sizes.json
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 --python "$P/scan_blender.py" -- work/trial work/cache index.json .
python check_return.py work/cache work/sizes.json
```

已用 JS 直接复原差量并检查 FBX、图像与测点，所有尺寸以本地米制坐标衡量。ZIP 估算使用原包记录加各变动成员的 DEFLATE 6 压缩字节差。试件的原生 Python 打包、Blender 重开以及 CS2 Editor 和游戏实测尚未完成。出现哈希、单位、相对 PNG 名称、UV、法线或轮廓不符时停止采用试件，保留完整候选。

只在独立获准的编辑器和游戏中逐个试导入。保留同目录全部贴图与 settings，避免载入另一个同名候选。日夜各从近至远再返回，平地与斜坡都看接地、入口碰撞、玻璃、阴影、屋缘和遮挡。保存测试存档，重开记录编辑器版本、导入日志、截图、机位与距离。不要发布。当前游戏验收仍为 0/153。
