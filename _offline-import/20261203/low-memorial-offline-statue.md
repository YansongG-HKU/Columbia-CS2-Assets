# Low Memorial Library — offline model verification

[Model renders and statue comparison](low-memorial-offline-statue.jpg)

- Replaced the Alma Mater sculpture's distant box with a 250-triangle reduction of the native LOD1 sculpture on the existing stone pedestal. Across 12 isolated silhouette views, worst intersection-over-union against the native statue improved from 47.4% to 89.1%; mean was 91.0%. All 734 retained far triangles preserved their coordinates, UV and normal data. The sculptural palette uses native samples in an unused guarded atlas tile; all pixels outside the tile are unchanged from the model-stage inputs. The earlier portico normal-map correction remains in place.
- Repaired 144 collapsed LOD1 UV faces on the sculpture via 146 corner shifts, at most 0.18 texels. The nearest BaseColor, Normal, ControlMask and MaskMap samples at all moved corners are identical to the originals. Intended point-sampled details were preserved.
- Blender 4.3.2 reopened seven FBX files and all ten PNG maps decoded. The three body meshes have 108,407 / 50,407 / 984 triangles. The 16-view whole-building check stayed at a 96.59% worst full-silhouette overlap; no new exterior pixels and no lost intersection pixels in the sampled views.
- Evidence only. No asset binary, Editor import, gameplay test or package release in this draft update.
