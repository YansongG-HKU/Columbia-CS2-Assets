# 作品来源与改动

下列两段保留来源记录中的署名、许可与处理说明。段内测量值属于输入版本。当前三角面与改动见 models.csv，文件摘要见 payload/index.json（下载包内 QA/index.json）。本轮另做 FBX 结构、几何属性和材质数据检查与修订，并校正角点法线及已有切线。两件作品分别继续按原列许可提供。

## Alma Mater, Columbia University
Main/LOD1/LOD2 triangles: 26,640 / 7,078 / 500. Actual FBX binary and Blender re-read agree. Far LOD closed, source-traced visible silhouette preserved: min 24-view IoU 96.7371%, base contact 49/49; no far UV or geometry defects. Main and middle source scan have inherited open boundaries and two overconnected edges each; this is photogrammetry-derived approximation, not a survey. Model figure is calibrated to the archived 2.538m figure height; final game placement not tested.

Credit: M. K. Turkcan / mkturkcan, *Alma Mater*, CC BY 4.0, https://doi.org/10.5281/zenodo.10312053 and author-processed Valdrada source, https://github.com/mkturkcan/valdrada/blob/main/LICENSING.md . Derivative assets under CC BY 4.0: https://creativecommons.org/licenses/by/4.0/ . Changes include scale, source-derived texture and geometry repairs, selective book/sceptre improvements, independent prop, three LOD tiers, far depth-carved geometry and texture reprojection. Source file https://huggingface.co/datasets/mehmetkeremturkcan/valdrada/resolve/fba5986a0246fd5677e7de9fc94026df96b7ec91/Content/models/landmarks/alma_mater.glb?download=true . Campus identification: https://library.columbia.edu/libraries/rbml/uarchives/resources/alma-mater/almastatue.html . Artist Daniel Chester French (1903). No third-party reference photograph pixels used in textures.

## The Thinker (Columbia-inspired)
Main/LOD1/LOD2 triangles: 28,186 / 6,612 / 638. All three tiers closed; one duplicate sheet removed per tier; source geometry retained, UV exact, min silhouette IoU 99.80% mid and 99.00% far, 49/49 base contacts. Exact physical cast not established as Columbia’s own cast. Pedestal approximate.

Credit: Scan the World (Jonathanbeck uploader), geometry adapted from https://commons.wikimedia.org/wiki/File:Scan_the_World_-_The_Thinker_(Auguste_Rodin).stl under CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/ . Derivative model licensed CC BY-SA 4.0. Changes: scale, remove round donor scan plate, low rectangular bronze plate, triangulation, LOD reductions, original bronze/granite atlas, Columbia-style pedestal. Exact source SHA1 486307df3882858a36cbb5812beaf5f881b800c7. No reference photographs copied into texture.


## Butler Library

Ground reference © OpenStreetMap contributors, used under ODbL.
[Way 49432328](https://www.openstreetmap.org/way/49432328) · [Copyright and licence](https://www.openstreetmap.org/copyright).
The exterior lawn is a site reference separate from the raised in-model grass surfaces.
