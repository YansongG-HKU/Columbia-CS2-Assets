# Hamilton Hall — offline model check

![Blender day/night comparison](hamilton-final-offline-model.jpg)

The projecting stone cornice replaces the flat far-tier edge. Seven original LOD1 cornice sections restore 84 triangles (LOD2: 1,403 → 1,487); original topology and UV arrays remain as unchanged prefixes, and the new material occupies a guarded, previously unused atlas patch. The original main and middle models, separate window meshes and shared asset settings are byte-identical.

- Blender reopened all five FBX files. No zero-area triangles, duplicate triangles with matching winding, collapsed UVs or out-of-range UVs were detected. Ten PNGs and five texture aliases were checked offline.
- Across 16 views the minimum LOD1/LOD2 silhouette IoU rose from 97.22% to 98.98% with 587 recovered reference samples; no previously covered reference sample was lost and no new sample fell outside the reference.
- In the four cardinal night checks, far-light sample coordinates were unchanged; distance to the nearest visible middle-detail window had p95 ≤0.15 m and maximum 0.213 m. This is not a game-lighting result.
- Far FBX SHA-256: `042121b5ac39e975e3b5f1de040c751baec04c66f429a4803196de14042bc518`.
- Far base color SHA-256: `b5dfb01343fcf83db8305d7d3d87b93da4d9a2113f99c96390cb8e807872914a`.

Model-stage evidence only. No asset binaries, Editor import, in-game acceptance, packaging or release in this draft change.
