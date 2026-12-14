# Avery Hall: portable far mesh candidate

December 14, 2026. Model stage only. The previously isolated geometry trial now exists as a standalone, path-clean far FBX in the cloud workspace; it does not replace the current frozen import archive or any LFS object.

- Fresh Blender readback against both the approved clean baseline and the old geometry trial: 484 → 524 far triangles, zero zero-area faces; original oriented world positions/UVs and 1452 unambiguously matched corner normals preserved. Verified every far map is unchanged. The trial's near/mid FBX differ in bytes, not in the compared surfaces/UVs/normals. They are not part of the new candidate.
- Sixteen fixed orthographic views, 1 m sample spacing and middle geometry as reference: worst sampled silhouette IoU 91.57% → 94.30%; 121 recovered samples, no newly hit sample outside the middle silhouette. This sampling is not a visual or game guarantee and is separate from older archived sweeps.
- Sanitized only absolute-path metadata. FBX parsed properties checked, and a fresh Blender reopen matched the candidate before metadata normalization. Candidate SHA-256: `282f1808570df5de725bd2d1089d2e170384bd88c66ca683caa2c964e077f0b4`.

Evidence only. No FBX or package uploaded, no Editor, release or merge. Keep the pinned baseline and this candidate separate until all modeling-stage checks close.
