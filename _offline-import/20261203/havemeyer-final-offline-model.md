# Havemeyer Hall — offline model validation

![Havemeyer Hall before and after](havemeyer-final-offline-model.jpg)

- Reprojected the upper roof color from LOD1 and filled sampling seams inside roof-only UV islands. Median/p95 RGB distance on 36,021 same-height roof samples decreased from 16.91/26.19 to 1/3. No upper-roof geometry or facade texture was changed.
- Replaced a stepped rear-annex roof approximation with 42 original LOD1 pitched triangles, removing 32 obsolete far-tier triangles. Far mesh: 557 → 567 triangles. Old and new sampled on the same 2,237 paired annex points: p95 height error 3.19 m → zero at recorded precision; some local edge discrepancies remain. Minimum 16-view outer silhouette agreement unchanged at 97.87%, with no lost reference or newly outside samples.
- All 5 FBX files reopened. Far mesh has no identified collapsed UVs, zero-area faces or same-facing exact duplicates. Main/LOD1 shared point-color UVs retained as authored; no global recolor. New annex atlas chart isolated from earlier use and the upper-roof repair.
- Night checks preserve counts of matched window samples in each cardinal view and add no light samples. Six unmatched west-side samples disappear; p95 offset ≤0.15 m in all four views.
- Far FBX SHA-256: `ee1d4cb165d169ecc301e29b425eb619c33685c4732009dcd794f101830cca95`.
- Far base color SHA-256: `5db0a94a5789e3918aa832ce1ca6d6dc7beb0e4a9b33f2627ece77447cdf29c3`.

Model-stage evidence only; no media sourced from third parties, asset binaries, Editor import, game acceptance, packaging or release.
