# Lerner Hall: shared atlas blocks a body-only UV patch

All seven FBXs in the inspected offline set reopened in Blender. The body meshes are 30,708 / 23,652 / 88 triangles. This uses the portable far-roof candidate, not the historical 76-triangle roof. No zero-area geometry or exact coincident triangle triplets were found in these checks; partial face overlap was not ruled out.

At a UV determinant threshold of 1e-12, the near body has 9,911 degenerate UV triangles and the middle body has 7,775. The far body and four glass/window components have none. These counts mix fixture sides, edge strips and intentionally flat mappings; they are not equivalent to visible defects.

The largest shared point-mapped cluster is the entrance lettering: 179 triangles in each of the near and middle body meshes sample the same atlas point, with positive geometry area. A body-only planar test changed no source geometry, but its proposed 128 by 24 pixel atlas tile at x=352, y=24 was **rejected**. Both glass FBXs use the same base-color, emissive and normal image filenames. Including their UVs in the 2,048 × 2,048 occupancy check shows that the glass covers all 3,072 candidate tile pixels. The glass charts rasterize across the complete shared atlas, so there is no isolated patch in that atlas under this check. Do not reuse this tile or rewrite the live atlas from the rejected candidate.

Next: inspect other UV-degenerate regions for visible issues first. If the sign needs new UVs, reserve padding only as part of a shared body/glass atlas change and preserve the glass sampling. The original files and existing distant roof correction remain unchanged. Offline Blender evidence only; no Editor import, game validation, binary upload or packaging.
