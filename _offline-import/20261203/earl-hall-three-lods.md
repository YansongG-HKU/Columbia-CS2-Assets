# Earl Hall 3×6 stairs trial — offline model acceptance

The 3×6 stairs trial, not the older 3×5 asset, passes the offline model stage. The three body LODs and four auxiliary glass/window FBXs reopened separately in Blender 4.3.2. Body triangle counts are 22,861 / 10,097 / 1,795; glass is 112 per near/mid and window overlays are 70 per near/mid. No zero-area triangles, exact same-facing geometry duplicates at six-decimal coordinate precision, or nonfinite/out-of-range UVs (tolerance 0.00001). Body bounds and origin are identical across tiers. All 10 PNGs decode (4,096² near/mid set; 1,024² far set; RGBA), with base color, normal, packed material mask, emissive and control mask preserved.

The far variant restores the four portico capitals (+224 triangles) without altering existing faces or texture pixels. Across 16 azimuth/elevation checks at a 0.5 m grid, the minimum whole-building silhouette IoU vs LOD1 was 98.52% before and after: no new outside or lost silhouette samples at this spacing. The separate close portico test takes finer samples and checks the repair against the mid-tier surfaces, not just the outer outline.

Near/mid retain the authored flat UVs (3,554 and 1,556 triangles): the dominant two repeated coordinates correspond to dark trim/recesses and green flashing; the far tier has no collapsed UVs. These authored swatches were not blanket-remapped. The dark window banks still read as window banks with the normal map bypassed in the matched far views; they are not evidence that the normal map alone introduces a black artifact.

[Matched two-angle main / LOD1 / LOD2 body preview](earl-hall-three-lods.jpg) · [Previous portico close-up](earl-hall-far-capitals.jpg)

Preview is a Blender daylight check of the body using base color and normal maps, not a game material/lighting test. No Editor import, night/emissive material binding, in-game test, or release. Only evidence files are added to this draft; source assets are unchanged on GitHub.
