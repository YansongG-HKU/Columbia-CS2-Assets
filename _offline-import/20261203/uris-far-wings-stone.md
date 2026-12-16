# Uris Hall: restore the pale stone across the far south wings

![Matched Blender day renders, before and after](./uris-far-wings-stone.jpg)

Both ends of the south facade were mapped to a far atlas island carrying angular dark color and severe tangent-normal values. The new shared wing island takes surface values from the reopened mid-detail masonry and uses a neutral tangent-space normal suitable for this simplified surface. Exactly four far faces move to the quarantined atlas inset; no geometry, vertex normals, origin or unrelated corner UVs changed. Synthetic atlas box-filter comparisons at 1×, 2×, 4×, 8× and 16× showed no changed sampled texels on other faces. This is not a measurement of the engine sampler.

- Main and mid files include the previously verified east/south strip overlap repair. Blender reopened 7 FBX and decoded 10 maps, body counts 5,680 / 4,480 / 136, extra glass 72 and window 66 triangles each in near/mid. No zero-area or exact same-facing duplicate faces or out-of-range UVs in the FBX scan. Preserved original point-sampled UVs on near/mid repetitive details, and original glass/window submesh conventions.
- No far silhouette delta; worst of 16 overhead/elevation sample overlaps with mid remains 98.82%. Front daylight views show the angular dark patches gone. This is an offline model-stage result only; attachment of game glass/window shaders and game lighting are not verified. No model binary transfer, Editor import, packaging, merge or release.
