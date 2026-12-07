# SEEDING Vend log

Newest at the bottom. One entry per step: date, agent, what changed, files, next.

## 2026-12-06 · Claude · Phase 0 setup
- Read Figma pages 1, 4 and 6 for context; page 4 is the lead reference.
- Created the repo layout, AGENTS.md (symlinked as CLAUDE.md and GEMINI.md), HANDOFF.md, params.json, and the decisions, mistakes and log docs.
- Wrote global rules (`~/.claude/CLAUDE.md`, `~/.gemini/GEMINI.md`) and agents/skills: rhino-modeler, fab-prep, design-critic, antislop, good-quality, truth-keeper, render-director, handoff.
- Next: Phase 1, building the model.

## 2026-12-06 · Claude · v01 → v02
- v01 (round 19-hex flower) built and reviewed by design-critic (scores 2/5). Cassius rejected the form.
- v02: rectangular portrait frame (1.3 × 1.5 m opening), concave field of 180 mm hexes clipped flush: 38 drawers, 40 edge panels, NFC hex. New truss: 4×4 front grid + 3×3 rear layer, struts to the frame, two front legs and a rear A-frame.
- Measured: height 1968 mm (frame top), NFC centre z 1150.0, corners 154 mm forward of the centre.
- Known: leg end caps dip 3 mm below ground (bbox min z −3). Figure is still an abstract capsule.
- Files: scripts/build_vend.py (v02), scripts/build_vend_v01.py, rhino/seeding_vend_v01.3dm, rhino/seeding_vend_v02.3dm, renders/v02_wip_*.
- Next: look review of v02, then Phase 2 materials + render.

## 2026-12-06 · Claude · v03 standing mirror
- Cassius asked for a slimmer, standing-mirror proportion at 1.5× with smaller cells.
- Script: separate focal lengths across width/height (`dish.focal_length_u_mm`, `dish.focal_length_v_mm`); NFC picked by `dish.nfc_target_z_mm`; leg ends lifted so nothing dips below ground.
- Measured: 2548 mm tall, 1080 mm wide over the frame, 136 drawers + 36 edge panels + NFC, NFC at z 1091, corners 99 mm forward, min z 0.
- Files: rhino/seeding_vend_v03.3dm, renders/v03_wip_*.
- Next: Cassius confirms the proportion, then the look review and the material/render round.
