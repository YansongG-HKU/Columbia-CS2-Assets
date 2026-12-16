# Dodge Hall — offline model verification

[Roof, plinth and entry stair renders](dodge-final-offline-model.jpg)

- Corrected corner normals and tangent frames on six LOD2 roof triangles and sixteen large plinth triangles. Roof glare and the dark diagonal plinth wedge clear in fixed-camera renders.
- Projected the two native LOD1 entry stairs onto six existing LOD2 slope faces. The tread cue follows 34 measured elevation transitions per wing. The slope geometry is unchanged and each isolated atlas tile has a 16-pixel guard. All pixels outside those tiles are unchanged.
- Seven FBX files reopened in Blender 4.3.2; ten PNG maps decoded. Body triangle counts remain 37,936 / 22,408 / 134, with 492 window and 276 glass triangles in each applicable tier. The sixteen-view comparison still has 97.14% worst whole-building silhouette overlap with LOD1 and no new lost or outside samples.
- Offline evidence only. No model binaries, Editor import, in-game acceptance or release package.
