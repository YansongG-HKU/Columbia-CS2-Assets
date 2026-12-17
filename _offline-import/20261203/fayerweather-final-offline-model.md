# Fayerweather Hall — offline model acceptance

The far mesh restores both exterior stair parapets using the near/mid geometry as its profile reference. The existing stairs, building mass, roof, materials and near/mid FBX files were preserved. The new stone surfaces use a previously unused 64 × 36 area of the far texture atlas with no change to texels owned by existing UVs.

- Blender 4.3.2 reopened all seven FBX files, including independent window/glass meshes. Body triangle counts: 37,874 / 19,322 / 368; the far tier previously had 336. No zero-area faces, same-facing duplicates or out-of-range UVs were found by the defined checks. Relative texture references resolve locally.
- Across 954 samples on the outer stair edge, the maximum height difference from LOD1 fell from 1.20910 m to 0.00001 m. Three more inboard sections remained unchanged. Across 16 whole-building viewpoints, no sampled reference silhouette was lost and no newly gained sample fell outside the reference.
- Four-direction Blender night checks produced the same luminous and window-match counts after the repair. Neither game shader behavior nor asset-editor import was tested.

![Original and repaired far stair parapets](fayerweather-final-offline-model.jpg)

Model-stage evidence only. No source archive, texture set, model binaries or new import package is published by this commit.
