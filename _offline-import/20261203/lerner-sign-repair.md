# Lerner Hall: legible entrance sign, reversible model candidate

[Before and after, near front and mid oblique](lerner-sign-repair.jpg).

The stone projection covered the middle of the original lettering. Both near and mid candidates reuse the full existing wordmark: 200 moved vertices across 180 triangles (179 flat-mapped plus one verified connected end triangle). The letters are 56% of their former width and height, placed entirely on the unobstructed left stone fascia, keeping the existing ~30 mm offset from the fascia. This is a readable game-scale approximation, not a documented restoration of exact sign placement. No distant sign was added.

Moving the lettering alone left an old baked ghost. The final candidate remaps only two fascia triangles per tier to an existing clean same-stone part of their original chart. No shared atlas image was changed; glass and window meshes, all other UVs, all normals/tangents, stone profiles, topology, and the 88-triangle distant roof are unchanged.

Exact FBX field comparison passed for both tiers. Both reopened in Blender, body triangles remain 30,708 / 23,652. All 180 letter triangle centers per tier are visible from frontal and ±29.3° body-mesh ray directions; every center has fascia 30 mm behind. Fixed-camera daylight renders include original glass / windows. This is an offline sign decision, not a check of game rendering, mip behavior, night, or whole-model acceptance. No binary uploaded.

- Near candidate SHA-256: `663fcdc2bd2baca9fe5a40a4b2460230f8a8f8c18916613975aeb5ea27c34710`
- Mid candidate SHA-256: `6efb949167f206f047bd02ab5781a17bcd148ca77b42fcfab4520a2c36213d0d`
