# Low Memorial Library — localized far wall shading repair

[Same-camera Blender before and after](low-memorial-wall-shading.jpg).

The exact cleaned far FBX reopens unchanged. Disabled-normal controls localized abnormal wall black strips behind the portico and on the side. In the far normal map, changed only 405 low-blue pixels with exclusive UV ownership by four targeted wall triangles: 283 repaired from same-face neighboring normals, 122 neutral fallback. The alpha and every other pixel are retained; other maps, mesh, and UVs unchanged.

Not all shadows were treated as errors. At 180 target and 146 other sample points, native / 2× / 4× / 8× / 16× negative-Z counts changed from 180/174/152/102/74 to 3/3/4/4/20; all control samples unchanged. Candidate Blender render at the 180 screen samples reduced near-black pixels from 180 to 1. This is not a general correction to terrace, dome, openings or all façades. Mip and lighting behavior in game remain untested.

Source far FBX: `19ce505c26c05d714f10682e596f49b140c19e04372bac5977b8c9e94c236a35`. Cloud candidate Normal: `6855c7cd4c58630ea56462a2df94d1183e42b658c115db767509295021558721`. No model binary upload, Editor, game, or package.
