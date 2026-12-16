# Butler Library — offline model verification

[Day/night model views](butler-final-offline-model.jpg)

- Retains the localized tangent-normal correction on two far colonnade faces and confirms east, west and north elevations from fixed-camera Blender views. No geometry, body colors or near/mid atlases were changed.
- The far baked window map was screened against visible LOD1 window meshes from all four elevations on a 0.18 m grid. The three anomalous samples more than 0.36 m from a visible window came from an isolated three-texel emissive spot on one south-facing wall triangle. Removed only those three RGB texels. Exact window hits did not change on any elevation and the three outliers cleared; remaining edge hits are within the tolerance of this screen. This tests the baked LOD2 map's position, not whether the game lights LOD0/1 window meshes.
- Blender reopened all five FBX files and decoded ten PNG maps. Body triangle counts 102,145 / 64,694 / 1,006; separate near/mid window meshes 894 each. The worst of sixteen whole-building silhouette comparisons stayed at 98.78%.
- Draft verification only. No asset binaries, Editor import, gameplay lighting test or package release.
