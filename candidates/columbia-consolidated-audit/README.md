# 哥大 19 栋独立模型候选

这批只检查 19 栋建筑。材质和几何来自 [QA 1590175](https://github.com/YansongG-HKU/Columbia-CS2-Assets/tree/1590175edd5d3a1910372100e853c3d76fa48332)，包含 [模型 138b303](https://github.com/YansongG-HKU/Columbia-CS2-Assets/tree/138b3038637cb9a1d5f0d892c051846ae4938643) 的后续贴图调整。草稿基于 66389e9。源目录、原合包和 8 个独立雕塑灯具的几何均未改写。没有 CS2 Editor 或游戏运行记录，不作正式发布包。

## 可复验结果

- 从合包清单按 SHA-256 还原 359 个所需成员，包含一张由雕塑目录共享的发光图。把 Lerner、Kent、Philosophy、Pupin 的外部贴图复用改成本栋内部引用。每个文件夹单独带 settings.json，其余楼和雕塑可不在场。
- 将 60 份 FBX 中 750 个 PNG 字段归一到本地名称，其中 24 份共有 270 个字段指向上层路径。原来能加载的别名不计作缺图。对这 60 份逐一重新导入前后版本，关闭自动搜索，顶点、面、角点法线、UV 指纹一致。Avery 中档原先实际未找到 Normal 和 Emissive，修复后 180 个导入图片记录全部可读。源 FBX 的文档元数据保留。
- Blender 4.3.2 读回 152 份 FBX 7400，包含主体和附属网格。物体比例均为 1，原生单位字段按文件保留。检查了 285 个材质角色、192 个实际 PNG，几何面积小于 1e-10 平方米的三角为零。19 个 ZIP 分别为 2.75–26.37 MB，合计 237,850,430 字节，解压合计 251,512,348 字节，均包含下述圆顶修整。
- Lerner 三档顶高 37.40 m，近中各 2,880 个玻璃三角。St Paul's 三档顶高 35.30 m。旧版本的补顶方案未叠加。
- Dodge、Low、Mathematics、Hamilton、Pupin 共 14 份文件有 160,353 个 UV 双倍面积低于 1e-12 的三角，主要为点采样。[可选 UV 试件](swatch/README.md) 仅对其中 60 个给出独立的复验方案，本目录的 19 栋包不包含此项。落地与坡地、材质切换、窗光、玻璃、原生子网格及碰撞需在 Editor 和游戏验证。

## Low Memorial Library 圆顶

对较高两档均存在的五个半径和高度测点环作简化。远档原最高 43.00 m，现为 43.57 m。保留原边界 24 条边及其 UV，替换上部 70 个面为 126 个面，另外 736 个三角的位置和 UV 已逐一对照。主体 806 → 862 三角，FBX 79,324 → 95,100 字节。顶端围护仍作简化体块，未建中档每处开孔。

![同镜中档、旧远档和候选远档](evidence/low-dome.webp)

图为 Blender 回导三角网格的正交深度栅格化，中性着色。圆顶中心半径 2.6 m 内 38,656 个垂直采样点，相对 LOD1 的平均绝对高差由 56.1 cm 降至 3.6 cm。8 向 10 m 宽局部裁切的轮廓不符像素均减少。此处参考为已有近中档，未据此推定实楼测量精度。

## 从固定源码重放

在仓库根目录使用 Linux、Git LFS、Python 3、zstandard 和 Pillow。目标路径均须是新目录。只读取合包清单需要的建筑文件及贴图。无需将两条 QA 分支合并到草稿。

```bash
A=candidates/columbia-consolidated-audit
git fetch origin model-qa/20261224-shared-textures
GIT_LFS_SKIP_SMUDGE=1 git worktree add --detach ../qa 1590175edd5d3a1910372100e853c3d76fa48332
git -C ../qa lfs pull --include='model-qa/20261224-0500/restored-current-model-only/LewisohnHall/textures/NA_LewisohnHall_6x4_Normal.png,model-qa/20261224-0500/restored-current-model-only/LewisohnHall/textures/NA_LewisohnHall_6x4_BaseColor.png,model-qa/20261224-0500/restored-current-model-only/PupinHall/textures/NA_PupinHall_8x3_Normal.png' origin
python "$A/apply.py" ../qa ../verified --with-low-crown --archives ../archives
python "$A/check_pack.py" ../verified ../archives > ../archives.json
```

standalone-deltas.json 内含 61 个按文件编码的 Zstandard 差量，用原 FBX 字节作字典。生成前后分别核 SHA-256。省略 --with-low-crown 可只回放便携目录和贴图路径改动，check_pack.py 专用于含圆顶版本。ZIP 容器字节可能随压缩库变化，以成员 SHA-256 为准。

## 从原始 QA 成员重算

另用 Blender 4.3.2、NumPy、Pillow 和 DejaVu 字体。下列脚本在独立新目录依次生成基线、路径清理版、远档圆顶版与定量证据。

```bash
python "$A/reconstruct.py" ../qa ../buildings
blender -b -t 1 --factory-startup --python-exit-code 2 --python "$A/localize.py" -- ../buildings ../standalone ../changes.json
blender -b -t 1 --factory-startup --python-exit-code 2 --python "$A/readback_paths.py" -- ../buildings ../standalone ../changes.json ../path-images.json
blender -b -t 1 --factory-startup --python-exit-code 2 --python "$A/blender_audit.py" -- ../standalone ../evidence.json ../cache
blender -b -t 1 --factory-startup --python-exit-code 2 --python "$A/low_crown.py" -- ../standalone/LowMemorialLibrary ../LowCrown ../crown.json ../crowncache
python "$A/compare.py" ../cache ../crowncache ../comparison
```

[evidence.json](evidence/evidence.json) 保存路径清理版的逐件大小、SHA、回导、单位、包围盒、UV 和全部角色解析。[crown.json](evidence/crown.json) 只替换其中一份 Low 远档记录。[changes.json](evidence/changes.json) 和 [path-images.json](evidence/path-images.json) 保存路径字段与回导指纹。[archives.json](evidence/archives.json) 按栋列最终独立包。[low-comparison.json](evidence/low-comparison.json) 列逐视角结果。
