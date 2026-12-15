# Columbia model baseline cross-check — 2026-12-16

Compared ten cleaned building candidates against their existing repaired archive counterparts. All 164 asset files matched at the level checked: 64 FBX files have matching geometry (including UV/normal layers), model transforms, material records and connection records; 100 PNGs have identical decoded pixels, image size and mode (18 differ in encoded bytes). This is not a claim of full FBX or PNG byte equality, nor a comparison of settings or external dependencies. Do not revert the already preserved archive repairs by replacing them with earlier variants.

Independently reopened all 64 FBX files in Blender 4.3.2 and decoded all 100 PNGs. Each FBX contained one mesh with finite coordinates and a UV layer. No zero-area geometry triangles were found at the 1e-10 m² cutoff. Four buildings had no point/line UV triangles in this screen. The other six had hits in main/mid body meshes, not in the checked far or window/glass meshes. Do not treat those hits as 6 failed models: deliberate atlas swatches need to be distinguished from broken UV charts against the rendered surface before editing. Begin with Havemeyer main and mid, the highest-volume case.

Evidence note only. No asset bytes replaced or pushed. This does not constitute visual sign-off, Editor import, gameplay validation, or packaging.
