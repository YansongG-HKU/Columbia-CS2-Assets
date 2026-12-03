# Columbia CS2 候选版本与合并门槛（2026-12-01）

**离线候选，不是游戏验收或发布。** 本校范围：19 个候选、22 个 ZIP、120 个 FBX、195 张主 PNG；Editor 验收 0/19，已发布 pmod 0。本清单是已验证的交付子集，不等于仓库历史库存，也不表示下表 ZIP 已上传到 GitHub。此提交只增加文本；不更新任何正式资产、Git LFS 配置或 `main`。

## 最新验证与试验顺序

2026-12-01 的 Dot 云机预检：Linux，未发现可运行的游戏与 Editor、GPU 设备不可用，工作盘约 11 GB 可用。未进入 Editor。Irvine 整栋试验包实际验证 SHA-256 与 ZIP CRC 通过。[官方最低配置](https://store.steampowered.com/app/949230/)与[官方导入流程](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/adding-custom-assets)供环境准备使用。

- Lewisohn Hall：锁定整栋 B，不再叠加 A 或旧补丁。入口两翼远景从 92 调整到 152 个三角面（整档）；LOD1 八处饰件修复已随 B 保留。参见 [现有修复报告](20261127-lewisohn-lod2-approach-union.md)。
- Uris Hall：原 A 和当前 B 同用，不能混用旧 B。建筑与铺地分别导入并对齐同一原点；三档近/中/远西侧饰条已离线核对。St. Paul’s Chapel 同样是 A+B 配套，不可只取一包。
- Columbia 首轮实机按 Uris A+B、Lewisohn B 逐项留证；Irvine 是两校共用流程的先行试验，不替代本校测试。

验收需记录确切游戏版本、图形设置、升频选项、场景与时段，用同一视角捕捉近中远档及日夜；记录导入警告、比例落地、铺地/碰撞、保存后重开结果。没有日志或截图的步骤标为未验证。[12 月 2 日基础游戏免费更新](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/park-adventures-free-update)包含 Editor 与显示变化，不假定会修复本候选的导入或外观问题。

## 当前文件匹配表

按 SHA-256 识别，不按文件名猜版本；多包项目须取齐同一行组。名称是待验收包名，并非仓库文件链接。

| 资产 | ZIP | 字节 | SHA-256 |
| --- | --- | ---: | --- |
| Uris Hall | 哥大-Uris-Hall-10x12校验修正版-A-未游戏验收.zip | 14518781 | `2238f6d53dfa6e876ac61aee3a657321e4a9f4df60f8d072670cb33d42ef1cb6` |
| Uris Hall | 哥大-Uris-Hall-10x12南立面三处叠面修复-B-未游戏验收.zip | 12320150 | `d8fbfe1d5be9b9fdccea96d78dd6bfc5b8be9cfa2dce60015c33b8ac8562c592` |
| St. Paul’s Chapel | 哥大-圣保罗礼拜堂-远景外墙受光修复-A模型与远景图-未游戏验收.zip | 5650434 | `232858766b8e7dd9a2aad770173ecdd7f3a291df1ed320a70c48d4212b73d99d` |
| St. Paul’s Chapel | 哥大-圣保罗礼拜堂-远景外墙受光修复-B近中共用图-未游戏验收.zip | 17275153 | `c2b5ba7db9f35b23c57efa4dfd47146c8b389d435dc99da3f14f0680b528430f` |
| Pupin Hall | 哥大-Pupin-Hall-双穹顶及近中景贴图修复整栋-未游戏验收.zip | 9071432 | `2f9b3208777f6fbd350c2301204f5d620f8fd08989644639ee6262fa0ea25bd5` |
| Alfred Lerner Hall | 哥大-Lerner-Hall-远景屋顶墙面受光修复整栋-未游戏验收.zip | 10427201 | `a73081407f4b663385893273f1519ab228365505e0b0ae1cab06ec3bffcd5fe5` |
| Lewisohn Hall | 哥大-Lewisohn-Hall-6x4远景入口两翼修复-B-未游戏验收.zip | 10268297 | `782caab7f8c8fd861e3414b7cc31de083239e678b7095a36b031f90f0d26ca0a` |
| Low Memorial Library | 哥大-Low-Memorial-Library-远景立面受光修复-A模型与远景图-未游戏验收.zip | 13178176 | `a91307621c548c862757231ef1fa86e2e206d3754e2744a63e05fc0fe314e100` |
| Low Memorial Library | 哥大-Low-Memorial-Library-低屋面去重-B近中共用图-未游戏验收.zip | 17424640 | `5762a4435309c9f4d30afa90f5d51ff2391d53ad0ea6458511f3a258401bf45a` |
| Avery Hall | 哥大-Avery-Hall-九开间整栋三档试放-未游戏验收.zip | 4205696 | `93fbb51f88245337c16a644f88852a4def3871518fe9e97f55c2d70b546418c7` |
| John Jay Hall | 哥大-John-Jay-Hall-五拱入口及近中景贴图修复整栋-未游戏验收.zip | 8261262 | `b03ef5ed2ff57b4a1816e801c4556f25cd3866799eedaaebfbdc092e31ebee1c` |
| Kent Hall | 哥大-Kent-Hall-远景四柱门廊整栋-未游戏验收.zip | 11017930 | `12332314e46f7065b36dbd831e8a725f24a69b6cf7c46b1e24ffb6a3bc97ed7b` |
| Earl Hall | 哥大-Earl-Hall-鼓座圆饰窗轻量远景整栋-未游戏验收.zip | 16444005 | `826fabb3caba1e70795920d662da6e950fed6fb667a438a52183342caf04c14c` |
| Philosophy Hall | 哥大-Philosophy-Hall-远景屋顶立面受光修复整栋-未游戏验收.zip | 9440334 | `d421d30a57346b07cc74e96aeafb47d0b8cb8bc0ddca9d22143f1e4561af2953` |
| Fayerweather Hall | 哥大-Fayerweather-Hall-远景屋顶立面受光修复整栋-未游戏验收.zip | 9994762 | `4ac834ffd5ee580c7d46d65361558e69b9d7d6ee58f27d6280287a2146700fb0` |
| Schermerhorn Hall | 哥大-Schermerhorn-Hall-近中景贴图映射整栋-未游戏验收.zip | 10828183 | `472f36bf5647657025c5dcd605d2546902618e9d4e970ec8df7797e2c61a28a6` |
| Havemeyer Hall | 哥大-Havemeyer-Hall-远景背墙接缝整栋-未游戏验收.zip | 9041284 | `141c1045fac270f82ea46e6f71c86a15a09ea6491ad6c29250762e33b0055638` |
| Dodge Hall | 哥大-Dodge-Hall-远景入口双翼台阶整栋-未游戏验收.zip | 11473220 | `2f8bbd9de23af943dce4bb00f8db8652ea951b16b93bbdab3626dd7249714d8c` |
| Hamilton Hall | 哥大-Hamilton-Hall-远景西墙接缝整栋-未游戏验收.zip | 9452376 | `2115aa6568c9e1dcc980dfe43f3168a69b86dd6ba6788eb325f69b5b3b0cd5a7` |
| Butler Library | 哥大-Butler-Library-远景屋顶女儿墙整栋-未游戏验收.zip | 12649186 | `c99bd4729dc383aeab63a759777246a7bee1019eeed6a2330972e2268ef357f5` |
| Furnald Hall | 哥大-Furnald-Hall-远景坡屋面与外墙受光修复整栋-未游戏验收.zip | 8389377 | `7ee56e68bd882119af1fb54dfb805eb7ee736e5237ad0d450bfe9a1f5c8b25fb` |
| Mathematics Hall | 哥大-Mathematics-Hall-远景坡屋面与外墙受光修复整栋-未游戏验收.zip | 10661687 | `6c7169ad00097b6e31ee037e2ecdca2df14516b5e2860c1ed31e7d6faba12a2e` |

## 合并建议（非外部评审签署）

本次审查基线 `cb2b70b0a797da9042fb00be8d9fe46d0789354b` → `98587eeddab6ddf83a0c562efbf449207d633582`：GitHub 计算无合并冲突，但仍是草稿；未发现评审、行级讨论或 CI 结果。不要把可合并视作验收。现 PR 混有大量历史审计、脚本、压缩差量与试验参考，不能只看 PR 描述就当纯文档合并。

1. **不要整包合并 #1。** 保留草稿和历史证据。若需要先并仓库维护工作，从 `main` 独立拆出最小的文档/工具 PR，不带试验目录和模型；逐文件复核、运行适用 smoke test 后再审。
2. **二进制另开小批资产 PR。** 先核实 Git LFS 写入与配额，使用正常 LFS 流程；不提交孤立指针、不用 ZIP 或普通 Git blob 绕过约定。干净克隆后必须能拉取并校验真实对象，并检查近中远、贴图和目录版本一致性。
3. **第一栋 Editor 验收通过后再推进资产合并。** 仓库卫生、Git LFS 可交付性、游戏运行分别留签收；未验收的资产不标已发布，不覆盖原版本。
