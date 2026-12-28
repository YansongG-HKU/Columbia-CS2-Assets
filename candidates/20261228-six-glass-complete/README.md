# 哥大六栋的 12 件真实玻璃 FBX 已全部复读

[逐文件来源与实测](members.json) · [上一轮回读和同镜对照](../20261228-six-glass-verification/) · [当前试装版本](../20261227-morningside-apse-and-sills/)

Dodge、Hamilton、Kent、Mathematics、Philosophy、Pupin 六栋，各含近、中两件。上轮只有六件可从头读到尾。本次从[归档提交](https://github.com/YansongG-HKU/Columbia-CS2-Assets/tree/138b3038637cb9a1d5f0d892c051846ae4938643)取得独立源，按顺序复原全部 26 个中间和最终 FBX。每一步的长度和完整 SHA-256 都匹配。最后 12 件共 295,088 字节，全部与已入库的 Blender 回导记录和全校清单吻合。逐角实读 1,672 个三角面，原始 UV 非有限值、FP32 和模拟 FP16 的零面积及符号翻转均为零。原修复去掉普通材质和纹理连接，解绑前后 12 件的压缩数组解码后逐项同哈希。Hamilton 还按灯座调整后的第三阶段核对。

| 归档来源 | 每栋两档 | 校验内容 |
|---|---|---|
| `model-qa/20261224-0500/restored-current-model-only` | Dodge、Mathematics、Pupin | 独立实体 FBX |
| `model-stage/20261224/columbia-followup` | Hamilton、Kent、Philosophy | 八份有序分卷与卷内 FBX 的摘要、目录和 CRC |

仅 Hamilton 的两份起点与首层清单逐字节相同。其余十份直接使用另行校验的归档件作数组输入。首层 F 差量提供完整文件结构并按序异或已解压数组，结果需与目标哈希严格相等。从生成首层文件开始，后续各阶段的输入输出均逐字节锁定。这样不会将旧归档认作遗失的本地源文件，也不依赖空指针。原整包应用器的校验规则保持不变。

## 离线重放

在本目录执行，传入上述归档提交的独立检出路径。需要 Python、NumPy、zstandard，以及支持 `Math.f16round` 和 `zstdDecompressSync` 的 Node.js。已有完整候选时可直接把最后一行的 `work/glass` 换成其根目录。

```sh
python recover.py "${ARCHIVE:?}" work/glass
node ../20261228-six-glass-verification/verify.mjs work/glass
```

程序只输出一个新目录中的 12 件分件，用于复核。完整试装仍按全校清单带上主体、窗、远档、PNG 和 settings。这里没有增加任何游戏资源，本轮在 JavaScript 中执行了数组重建、全件校验和先前校验器的整件分支。命令行入口及新一轮 Blender 回导留待相应环境。玻璃显示顺序、灯罩和夜景仍需 CS2 编辑器和游戏实测，实机通过 0/153。
