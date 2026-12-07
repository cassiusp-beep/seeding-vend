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

## 2026-12-07 · Claude · v04 vending-machine height
- Measured: 1818 mm tall, 1140 mm wide over the frame, 84 drawers + 28 edge half-cells + NFC at z 1185, corners 73 mm forward, min z 0.
- Applied from the v02 critique: clean edge cells (no slivers, min_partial_area_frac 0.15), truss nodes moved out toward the frame edges, leg ends above ground.
- Open from the v02 critique (for Cassius): thin edge band instead of a box frame; lime on all glyphs vs frosted-white glyphs; a focal-point cue toward the visitor.
- Files: rhino/seeding_vend_v04.3dm, renders/v04_wip_*.
- Next: Phase 2 materials + Rhino render, then design-critic, antislop and good-quality before showing renders.

## 2026-12-07 · Claude · v05 lime monolith
- Q&A with Cassius (see decisions). Built v05: a 169 mm deep matte-lime slab (25 mm rim, closed back), 84 dimpled mirror pods (8 mm sag) + 28 edge half-pods + graphite NFC, white seam glow on every full pod, green glow on the selected pod, two 12 mm blade legs.
- New scripts/setup_render.py: a render material per params.materials entry, assigned per object, plus sun (Berkeley, 16:30 in April), skylight and named views (Hero_3Q, Front_Reflection, Side, Detail_Open).
- Mistake fixed in the same session: PBR values set through Material.ToPhysicallyBased() did not show in Rendered mode (everything grey). Switched to the standard diffuse/reflectivity/emission fields and verified SV_body resolves to (200,218,58).
- Measured: 1808 mm tall, NFC at z 1185, slab 169 mm deep.
- Files: rhino/seeding_vend_v05.3dm, renders/v05_wip_hero3q_rendered.jpg, scripts/build_vend_v04.py (archived).
- Next: an outdoor environment so the mirrors reflect sky and trees, a better scale figure, the look reviewers, then presentation renders.

## 2026-12-07 · Claude · v06 space frame
- Built a double-layer square-on-diagonal space frame in the panel plane (240 mm grid, 140 mm deep at the top to 320 mm at the base). Growth margin: 2 cells at the lower left and 1 at the lower right, tapering to 0 at 70% height; outer grown nodes drop out at random (seed 7), and nodes left without a neighbour are removed.
- Perimeter and grown nodes sit 10 mm behind the panel face so the frame reads from the front; inside nodes sit behind the panel.
- Footing: a space-frame grid 260 mm square (x −900..660, y −300..780) on 80 mm pads; frame nodes below z 420 drop to the nearest footing node.
- Rim reduced to 10 mm. NFC: the off-centre weight is now a parameter (0.5), which moved it from z 1245 (above reach) to 1128.
- Measured: 1870 mm tall, 48 front + 33 rear + 59 footing nodes, 474 members.
- Files: rhino/seeding_vend_v06.3dm, renders/v06_wip_hero3q_rendered.jpg, renders/v06a_wip_rear3q_rendered.jpg (before the perimeter came forward).

## 2026-12-07 · Claude · v07 thin panel, left-climbing growth
- Panel: housings 30 mm deep (was 60), drawers 22 mm, travel 45 mm, rim reduced to a 40 mm front band, back open (`slab.closed_back: false`). Panel depth 135 mm (was 169).
- Growth: separate left/right tapers (left 2 cells to 85% → rows 0–4; right 1 cell to 40% → rows 0–1).
- .3dm files removed from git tracking and gitignored (v06 was 65 MB). They remain in local `rhino/`. Note: earlier commits still contain v01–v06 .3dm files in history.
- Measured: 1870 mm tall, NFC at z 1128, 474 members.
- Files: renders/v07_wip_*.
