# St Paul's Chapel: drum window and far ControlMask check

December 14, 2026. Blender offline/model stage, on the same cleaned input used for the recent base mesh fixes.

- Main and LOD1 window submeshes each contain 16 independent nine-face drum window components (models' Z = 20.4–23.2 m). Their bounds match tier to tier. Each component center is about 7.592 m from the fitted ring center; spacing is 22.4995–22.5004 degrees. The 16 count matches the [Columbia chapel description](https://religiouslife.columbia.edu/content/st-pauls-chapel). This is a modeled-feature check, not a survey of real dimensions. The lantern glass and lower wall glazing were excluded from the count.
- The main 4096 RGBA ControlMask has six encoded colors, with 573,696 alpha-zero texels of 16,777,216. The far 2048 RGB ControlMask has one encoded color (black; all 4,194,304 pixels), no stored alpha. A constant alpha or direct reuse of the main map would not be supported by this check. No new mask or geometry was written.
- Source mesh and window files left unchanged. The existing separate base mesh repairs remain separate. No Editor, package, release or merge.
