# 哥大六栋 · 清理独立玻璃分件的普通材质

[建筑资产规范](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings)于 2026-12-27 可读的索引段落要求玻璃、窗和草地等分件不指定普通材质。原版十二个近中档 `_Gls` FBX 各自引用了主体的普通贴图。此次移除对应材质层、材质、纹理、视频节点及其连接和定义。未删除主体贴图、改变窗层或修改贴图像素。

| 建筑 | 配对图 | 实际回读 |
|---|---|---|
| DodgeHall | [近中档](views/DodgeHall-glass.webp) | [几何和 UV 摘要](records/DodgeHall.json) |
| HamiltonHall | [近中档](views/HamiltonHall-glass.webp) | [几何和 UV 摘要](records/HamiltonHall.json) |
| KentHall | [近中档](views/KentHall-glass.webp) | [几何和 UV 摘要](records/KentHall.json) |
| MathematicsHall | [近中档](views/MathematicsHall-glass.webp) | [几何和 UV 摘要](records/MathematicsHall.json) |
| PhilosophyHall | [近中档](views/PhilosophyHall-glass.webp) | [几何和 UV 摘要](records/PhilosophyHall.json) |
| PupinHall | [近中档](views/PupinHall-glass.webp) | [几何和 UV 摘要](records/PupinHall.json) |

全部 48 个 FBX 重开。改动的十二个文件在 Blender 中的顶点与三角顺序、UV、角法线、对象缩放及包围盒均与参考一致，普通图片引用为零。固定代色下的十二组配对图没有像素差，目的是检查改动有无误伤几何。透明、反射、遮挡顺序和引擎着色待测。

另列 `_Win` 对应关系的筛查。Philosophy Hall 远档投向近档有约 1.62 平方米未对应，约 18.08 平方米的 UV 偏差大于 0.0001。该估计基于每三角四个样本，容易受叠窗和邻面影响。Kent Hall 有约 5.27 平方米远档窗面探针落在主体之后超过一厘米。分件解绑没有处理这些问题。Dodge、Kent、Philosophy、Pupin 的远档主体仍需轻量化。

## 复建与检查

输入为[上一版全校参考目录](../20261226-roof-reference)，锁定提交 `8cdc0e4ea05a4785e52a75d5a440583b1f45f1c5`。先按前版 README 还原到 `work/ref`。每一份输出都用不存在的新目录。差量仅生成上表或本页涉及的独栋。替换时按整栋文件夹选取，其余沿用上一版。原件不变。

```sh
python delta.py apply work/ref work/changed patches
python pack.py work/changed index.json work/zips work/sizes.json
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 --python scan_blender.py -- work/changed work/cache index.json '.'
python shading_audit.py work/cache work/shading.json
```

使用 Python 3.12、NumPy、Pillow、zstandard 和 zlib 1.3.2。重建前后逐文件校验 SHA-256，压缩后重开并校验每个成员。Blender 4.3.2 禁用自动执行和图片搜索后按同目录引用重开。近中档共享图由 settings 文件解析。几何、UV、单位及法线见[逐件记录](records)，保留各文件原单位并按世界米比较。半精度列表示模拟结果，实际顶点精度和压缩策略需引擎复核。

[体积及三角数](assets.csv) · [差量清单](patches/manifest.json) · [制作记录](changes.json) · [同镜参数](cameras.json) · [制作与专项检查源码](tools)

草稿待验。按[官方导入指南](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/adding-custom-assets)在获准安装 CS2 的独立测试机上导入单件，检查平地、斜坡、昼夜、近中远切换、玻璃、接缝、接地与碰撞，保存并重载。此批未进行 Editor 或游戏验收，三校仍为 0/153。
