# Lewisohn Hall — offline model-stage acceptance

![Matched building and stair detail: LOD1 reference, previous LOD2, and finished offline LOD2](lewisohn-final-offline-model.jpg)

Restored four source-backed roof housings on the far model. Fixed four collapsed UV faces on two small middle-tier front brackets using the adjacent bracket face as the donor; those four surfaces disturbed no mesh positions, normals, or material assignments. The tiny deliberate point-sampled detail elsewhere was retained.

The two far stair slopes intentionally remain low-poly envelopes: measured elevations agree with the middle steps to within 0.1654 m at the sampled points (about one riser). Matching the two flights to actual middle mesh measurements recovered 37 riser transitions on each side. Their treads are now visible in the far texture without adding geometry. Four affected triangles were placed in two existing free regions of the 1024 atlas with 16-pixel gutters; other decoded atlas pixels and non-UV FBX arrays are unchanged from the roof candidate. At the extreme side rails, rays that found parapets instead of treads used the matching step position from the center of the same flight.

Seven actual FBX files reopened: body 37,682 / 16,932 / 240, separate glass 112 per near/middle and window 431 per near/middle. All ten PNGs decoded. No zero-area triangles below the defined threshold, no exact same-facing duplicate triangles, and no out-of-range UVs. The minimum of 16 silhouette comparisons was 98.38%; 38 additional reference hits from the recovered roof parts, zero lost or newly outside. Final middle FBX SHA-256 e368bee087f25d62d4e712c73d97fffadef0fd1f3e982193c396b1349ae93f54; final far FBX SHA-256 3c5bdc1306678664b6ab5ea341b3a83454faf7b8da537a473384054948c9d255. 

Evidence only, offline model-stage acceptance. No Editor import, gameplay, binary upload or release.
