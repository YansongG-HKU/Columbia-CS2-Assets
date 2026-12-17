# Philosophy Hall — offline model validation

![Philosophy Hall roof and night comparison](philosophy-final-offline-model.jpg)

- Four original LOD1 chimney bodies and cap surfaces restored to LOD2 (408 → 480 triangles); the stone and brick use an isolated patch. Original far surfaces, including the terrain, steps and roof planes, retain their mesh and UV arrays. Across 16 views the minimum silhouette IoU rose from 98.44% to 98.54%, with 61 recovered reference samples, none lost and no new outside hits.
- Main and LOD1 meshes are byte-identical to baseline and retain their authored shared color points; no global swatch adjustment. Near and intermediate 527-triangle window pieces had no embedded material slot. They now reopen with a named window slot; their geometry, normals and UVs are unchanged. This does not verify Editor shader binding.
- All five meshes open again. Far surfaces and window meshes have no detected zero-area triangles, same-facing exact duplicates or collapsed/out-of-range UVs. Four cardinal night checks reproduced all baseline light coordinates; no sample is more than 1 m from the intermediate visible window reference.
- Far FBX SHA-256: `b85ad056e8702f76cf8913c8f5a6a29f30c9e85523392ef0ce1a8809ce521ea0`.
- Far base color SHA-256: `2e24561a61e1e7b92bc56470498d060e45517028f22128adeda93d2511e8cfbf`.

Model-stage evidence only. No asset binary upload, Editor import, game acceptance, packaging or release.
