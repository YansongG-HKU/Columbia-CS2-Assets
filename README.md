# Columbia CS2 Assets

> [模型修订与验收清单](quality/20261226/README.md) · 19 栋建筑及 8 件道具 · 176 个 FBX 已在 Blender 回读。本分支供离线复核，待 Editor 试导入。

Cities: Skylines II building assets of Columbia University's Morningside Heights campus, modelled procedurally in Blender
to a common standard: real dimensions (1 unit = 1 m), detailed facades, full PBR texture set (`_BaseColor`, `_Normal`,
`_MaskMap`, `_ControlMask`, `_Emissive`), LOD0/LOD1/LOD2, Base/Win/Gls sub-meshes, CS2 window UV grid, `settings.json`,
FBX (Forward -Z, Up Y), lots sized in 8 m cells, names `NA_<Name>_<WxD>`.

| Building | Folder | Asset | Lot |
|---|---|---|---|
| Low Memorial Library | [LowMemorialLibrary](LowMemorialLibrary) | NA_ColumbiaLowLibrary_13x10 | 13x10 |
| Butler Library | [ButlerLibrary](ButlerLibrary) | NA_ButlerLibrary_11x7 | 11x7 |
| St. Paul's Chapel | [StPaulsChapel](StPaulsChapel) | NA_StPaulsChapel_4x6 | 4x6 |
| Philosophy Hall | [PhilosophyHall](PhilosophyHall) | NA_PhilosophyHall_6x4 | 6x4 |
| Kent Hall | [KentHall](KentHall) | NA_KentHall_8x4 | 8x4 |
| Avery Hall | [AveryHall](AveryHall) | NA_AveryHall_6x4 | 6x4 |
| Hamilton Hall | [HamiltonHall](HamiltonHall) | NA_HamiltonHall_8x4 | 8x4 |
| John Jay Hall | [JohnJayHall](JohnJayHall) | NA_JohnJayHall_8x4 | 8x4 |
| Lewisohn Hall | [LewisohnHall](LewisohnHall) | NA_LewisohnHall_6x4 | 6x4 |
| Pupin Hall | [PupinHall](PupinHall) | NA_PupinHall_8x3 | 8x3 |
| Uris Hall | [UrisHall](UrisHall) | NA_UrisHall_6x9 | 6x9 |
| Earl Hall | [EarlHall](EarlHall) | NA_EarlHall_3x5 | 3x5 |
| Schermerhorn Hall | [SchermerhornHall](SchermerhornHall) | NA_SchermerhornHall_8x6 | 8x6 |
| Havemeyer Hall | [HavemeyerHall](HavemeyerHall) | NA_HavemeyerHall_8x8 | 8x8 |
| Dodge Hall | [DodgeHall](DodgeHall) | NA_DodgeHall_9x5 | 9x5 |
| Fayerweather Hall | [FayerweatherHall](FayerweatherHall) | NA_FayerweatherHall_6x5 | 6x5 |
| St. | [StPaulsChapel](StPaulsChapel) | NA_StPaulsChapel_4x6 | 4x6 |
| Furnald Hall | [FurnaldHall](FurnaldHall) | NA_FurnaldHall_8x5 | 8x5 |
| Mathematics Hall | [MathematicsHall](MathematicsHall) | NA_MathematicsHall_7x5 | 7x5 |
| Alfred Lerner Hall | [LernerHall](LernerHall) | NA_LernerHall_9x9 | 9x9 |

Each folder: `fbx/` (combined LOD FBX + `split/` per sub-mesh), `textures/`, `settings.json`, `<asset>.blend`,
`renders/` (day, aerial, close-up, night, LOD comparisons), `SOURCES.txt`, README with specs and mesh checks.

## Credits
- Low Memorial Library includes the "Alma Mater" 3D scan by **mkturkcan**, licensed under
  [CC BY 4.0](http://creativecommons.org/licenses/by/4.0/) -
  https://sketchfab.com/3d-models/alma-mater-cdf8f9aef6354ee49c7cf801176d8a44 (modified: cleaned, re-oriented, scaled,
  decimated, re-textured as procedural bronze). Original sculpture by Daniel Chester French (1903).
- Footprints/heights: (c) OpenStreetMap contributors (ODbL). Other references listed per building.
- All other geometry and textures are procedurally generated for this project.
