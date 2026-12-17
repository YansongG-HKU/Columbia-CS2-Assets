# Mathematics Hall — offline model validation

![Mathematics Hall before and after](mathematics-final-offline-model.jpg)

- Restored four projecting eaves, the front stairs and the portico in the far model: 36 → 394 triangles. Eave/stair surfaces use their original LOD1 geometry, and the columns and lintel use a simplified profile based on the existing portico. The original sloped roof and façade surfaces remain byte-identical as FBX arrays; new stone charts use a guarded free area.
- All seven FBX files reopened, six byte-identical including glass and window geometry. No identified zero-area triangles, same-facing exact duplicates or collapsed / out-of-range UVs. Ten texture PNGs decode and five shared aliases resolve.
- Minimum silhouette IoU against LOD1 across 16 views: 97.92% → 99.20%; 775 reference samples recovered, none lost, no new sample outside reference.
- Matched window-light samples preserved in all four cardinal checks. Twenty formerly unmatched south-side light samples are no longer visible, with no new samples; p95 distance from far glow to visible intermediate windows ≤0.15 m.
- Far FBX SHA-256: `1ba2acbfd4d9207babef625cc0950d966da1b12829eb9f22708572c752f9efc9`.
- Far base color SHA-256: `4b235d030eee0831018145812dac72f5122dbc3dfd5baf84781cff6835dac80d`.

Blender evidence only. No asset binary uploads, Editor import, in-game acceptance, packaging, or release.
