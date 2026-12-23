# Independent sculpture models | Offline model QA checkpoint 2026-12-24

This is a model-stage checkpoint only. Runtime placement, game lighting, Editor import and packaged release not validated. The hashes below identify the offline preferred binary files; this manifest alone is not a complete asset upload. Each asset remains an independent Prop.

## Alma Mater, Columbia University
Main/LOD1/LOD2 triangles: 26,640 / 7,078 / 500. Actual FBX binary and Blender re-read agree. Far LOD closed, source-traced visible silhouette preserved: min 24-view IoU 96.7371%, base contact 49/49; no far UV or geometry defects. Main and middle source scan have inherited open boundaries and two overconnected edges each; this is photogrammetry-derived approximation, not a survey. Model figure is calibrated to the archived 2.538m figure height; final game placement not tested.

Credit: M. K. Turkcan / mkturkcan, *Alma Mater*, CC BY 4.0, https://doi.org/10.5281/zenodo.10312053 and author-processed Valdrada source, https://github.com/mkturkcan/valdrada/blob/main/LICENSING.md . Derivative assets under CC BY 4.0: https://creativecommons.org/licenses/by/4.0/ . Changes include scale, source-derived texture and geometry repairs, selective book/sceptre improvements, independent prop, three LOD tiers, far depth-carved geometry and texture reprojection. Source file https://huggingface.co/datasets/mehmetkeremturkcan/valdrada/resolve/fba5986a0246fd5677e7de9fc94026df96b7ec91/Content/models/landmarks/alma_mater.glb?download=true . Campus identification: https://library.columbia.edu/libraries/rbml/uarchives/resources/alma-mater/almastatue.html . Artist Daniel Chester French (1903). No third-party reference photograph pixels used in textures.

## The Thinker (Columbia-inspired)
Main/LOD1/LOD2 triangles: 28,186 / 6,612 / 638. All three tiers closed; one duplicate sheet removed per tier; source geometry retained, UV exact, min silhouette IoU 99.80% mid and 99.00% far, 49/49 base contacts. Exact physical cast not established as Columbia’s own cast. Pedestal approximate.

Credit: Scan the World (Jonathanbeck uploader), geometry adapted from https://commons.wikimedia.org/wiki/File:Scan_the_World_-_The_Thinker_(Auguste_Rodin).stl under CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/ . Derivative model licensed CC BY-SA 4.0. Changes: scale, remove round donor scan plate, low rectangular bronze plate, triangulation, LOD reductions, original bronze/granite atlas, Columbia-style pedestal. Exact source SHA1 486307df3882858a36cbb5812beaf5f881b800c7. No reference photographs copied into texture.

## Expected binary SHA-256 inventory

```
4598e76ee0637615e21c33f502269ea795405a8f2743ef81f67e5ecff4809cda  AlmaMater/ColumbiaAlmaMaterScan.fbx
ca3f9e202f1592efc2a1524d8f6e57220fddffeb163ec311da711401e31991e2  AlmaMater/ColumbiaAlmaMaterScan_BaseColor.png
4366893496c99f69cef48e1359ec843e15879ba94879171d8596e5514ea615aa  AlmaMater/ColumbiaAlmaMaterScan_ControlMask.png
03937270bf28203b87786e0a667bc030f6af2e5b286e28a89196205232946476  AlmaMater/ColumbiaAlmaMaterScan_Emissive.png
2278db19b9b6a6974517cc4800dc744af29a0fa5d919079261e680a061dd2994  AlmaMater/ColumbiaAlmaMaterScan_LOD1.fbx
9a23483fad95640dba31ca437f42f8155163767a2a38f5ae694e2fef1228c1ee  AlmaMater/ColumbiaAlmaMaterScan_LOD2.fbx
d7e4e661f094437891c95646af2cb4c3090a817c56c0a09caf7aea36cfcf7fd4  AlmaMater/ColumbiaAlmaMaterScan_LOD2_BaseColor.png
f12ddfea20dcca2fa350d75d5ed2ae76a4fffbcdfd2b8f2357558b90072dab9f  AlmaMater/ColumbiaAlmaMaterScan_LOD2_ControlMask.png
1af492182b170f5e1b5931023b442c35cad9adcc865e018688369c41e6be4883  AlmaMater/ColumbiaAlmaMaterScan_LOD2_Emissive.png
12e2f4137a38645b4373b82958c226df798522dc8c9deb1203032aa6591debd8  AlmaMater/ColumbiaAlmaMaterScan_LOD2_MaskMap.png
3298dffc7593dd11e25c2726459ec91cae78a6b98444eedd123765082eddbc45  AlmaMater/ColumbiaAlmaMaterScan_LOD2_Normal.png
b705da4f8806b7617a8c93440910a7fbabbbc9139b7954dcc24df00d7562960e  AlmaMater/ColumbiaAlmaMaterScan_MaskMap.png
de1d6e4edaac95e1c13abdfb2fc641584a4347505f8235e0262f6b9ac943bfe5  AlmaMater/ColumbiaAlmaMaterScan_Normal.png
c9d8d5b689a4141e7fa0f9be9759e547d4837532c356128cd1fedd5949cc7296  Thinker/NA_PhilosophyHall_RodinThinker.fbx
1f15e25069c4955d352ccce9990a5582fd2aec6e5e0444f2a946d14de271cb87  Thinker/NA_PhilosophyHall_RodinThinker_LOD1.fbx
0632542737f2901c2c4d124a7430dafc30d005877f87c3a910a892d85aa31ca1  Thinker/NA_PhilosophyHall_RodinThinker_LOD2.fbx
43237eb628869097c96b1631d71757787f9ebb282513179fb7a15a75c7dc5f95  Thinker/NA_PhilosophyHall_RodinThinker_BaseColor.png
70d74c65f92adba64768cbbddf8608f453530af73c0bfa824fa322e014eb5b6d  Thinker/NA_PhilosophyHall_RodinThinker_LOD2_BaseColor.png
a92c05a208bf9b7a3fc8056e0adb7f878f7b0463c266c6fa8095dbaf788033c0  Thinker/NA_PhilosophyHall_RodinThinker_ControlMask.png
004c0da60be05efebf543eb7ed2a51aba399a57d19c58d74290344ce5c54a1f3  Thinker/NA_PhilosophyHall_RodinThinker_LOD2_ControlMask.png
81dbe7611aefd45c6fe6e180bff5fd022485b5268552bf5ce3a7f4f7c257fbc4  Thinker/NA_PhilosophyHall_RodinThinker_LOD2_MaskMap.png
575e9bf162a2fade49dbdc3f74f55e82715f898adf92b192e238498477a783fa  Thinker/NA_PhilosophyHall_RodinThinker_MaskMap.png
3da5bc6d17269b64269aa10035fa934ac6664827eecc2f8b105d23ff5c4993e1  Thinker/NA_PhilosophyHall_RodinThinker_LOD2_Normal.png
86993e9276b669289b91c2563b704bd0116c0c59af1949f08c79bfc2e2e8ff9b  Thinker/NA_PhilosophyHall_RodinThinker_Normal.png
a92c05a208bf9b7a3fc8056e0adb7f878f7b0463c266c6fa8095dbaf788033c0  Thinker/NA_PhilosophyHall_RodinThinker_Emissive.png
004c0da60be05efebf543eb7ed2a51aba399a57d19c58d74290344ce5c54a1f3  Thinker/NA_PhilosophyHall_RodinThinker_LOD2_Emissive.png
```
