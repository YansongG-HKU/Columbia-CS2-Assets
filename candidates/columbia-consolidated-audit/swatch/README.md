# 两栋局部 UV 试件

本选项单独依赖 [19 栋独立包](../README.md) 的 Hamilton 和 Pupin 目录，保留主候选。无需叠加 Low 圆顶，勿把本选项和 QA 原合包直接拼接。仅更新两栋近中档四份 FBX 的 UV 与索引，用已有色块把 60 个点采样展开为非零三角。两栋文件增量分别为 128 和 976 字节，共 1,104 字节。逐件哈希和三角编号在 [readback.json](evidence/readback.json)。

![同一 UV 范围内的几何变化，底色取自现有图集](evidence/swatch.webp)

## 排除范围及依据

原 160,353 个 UV 双倍面积低于 1e-12 的三角中，160,345 个是点，另有 8 个 Hamilton 极小且非零的 UV。玻璃 176 个点采样另有材质语义，不动。以下仅列主体两档。表中恒色要求五张 4096 贴图分别在原 UV 周围 18×18 像素内所有通道均完全一致。

| 建筑 | 主体点采样 | 恒色 | 近中档匹配 | 保留原正交切线后可展开 |
|---|---:|---:|---:|---:|
| Dodge | 34,720 | 0 | 0 | 0 |
| Low | 13,192 | 66 | 64 | 0 |
| Mathematics | 27,425 | 0 | 0 | 0 |
| Hamilton | 64,496 | 40 | 40 | 8 |
| Pupin | 20,336 | 296 | 296 | 52 |

按原有切线方向在点周围最多移动 2 个纹素。仅接受原三角三个角点切线基正交且一致、近中档均满足、转换到半精度后 UV 有向面积仍保留原切线方向者。四份新 FBX 按完整解析树校验后回导，除指定 UV 项外的顶点、三角、法线及贴图不变。所有三角的双线性采样范围均落在原有恒色色块内，含二进制半精度坐标与 0、1、2 级方框降采样。共 60 × 5 × 3 = 900 次支持范围核验。更深的 mip、压缩后外观、各向异性过滤与原生着色器仍须实测。

应用本选项后仍有 160,293 个三角低于阈值。大批量转绘需重新评估图集纹理和原始材质，不作批量替换。本图展示 UV 坐标，未执行游戏验收。

## 重放

沿用上级 README 的仓库根路径和环境。先由 apply.py 生成 ../verified，再从导入文件生成缓存。screen.py 可独立重算 [筛查表](evidence/screen.json)，make.py 使用提交内固定筛查表，并核对输入和输出 SHA-256。输出两个新目录可单独与主候选对照。

```bash
A=candidates/columbia-consolidated-audit
S="$A/swatch"
blender -b -t 1 --factory-startup --python-exit-code 2 --python "$A/blender_audit.py" -- ../verified ../swatch-baseline.json ../source-cache
python "$S/screen.py" ../verified ../source-cache ../screen.json
blender -b -t 1 --factory-startup --python-exit-code 2 --python "$S/make.py" -- ../verified ../swatches ../source-cache ../swatch-cache ../swatch-readback.json
mkdir ../swatch-proof
python "$S/proof.py" ../swatches ../source-cache ../swatch-cache ../swatch-proof
```
