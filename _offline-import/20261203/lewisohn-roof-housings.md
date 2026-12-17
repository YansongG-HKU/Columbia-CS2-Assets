# Lewisohn Hall: four roof housings in the far model

![Fixed-view mid reference, original far model and candidate](lewisohn-roof-housings.jpg)

- The pinned 152-face far model had four painted roof features without corresponding relief. The trial adds local housing and cap geometry from the exact exported LOD1; the four middle-tier housings are centered at X = -13, -3, 7, 15 m (Y = 11 m). It reuses nonemitting patches of the far atlas and makes no map changes.
- Retains all 152 original triangles with unchanged positions and UVs before export, including the previously corrected entrance. Adds 88 triangles; 240 total. Independent Blender 4.3.2 import of the FBX preserves exported topology and UV, no zero-area triangles. Reopened coordinates exactly matched what Blender exported; corner-normal delta under 0.000047.
- All 36 support probes hit the original roof above housing bottoms (24.666–24.865 m against 24.1 m) and the revised caps at 25.5 m. The existing building height is unchanged.
- In 16 orthographic comparisons, all 135 new silhouette points fall inside the mid reference. Four views gained visible coverage; 12 unchanged. Minimum overlap 98.350% to 98.409%; the difference is deliberately local.
- Exact far source `ea129941a0bf01a838c27ef6e7977c1032d63e09581f70c70a80308231e5f5e0`; local trial `85a0a48f2f16f75c9d7f3f89a4be8c8bf0cb1d2fce0742a48ce3ca0df112529d`. The near/mid appearance, far material and night masking have not been accepted. Only this note and preview added to the draft; no source replacement, upload of FBX, Editor, gameplay, or release.
