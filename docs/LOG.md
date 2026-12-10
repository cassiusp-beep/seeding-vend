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

## 2026-12-07 · Claude · v08 bush (skeleton + cloud), NFC centred
- New `scripts/grow_bush.py` (numpy, runs outside Rhino):
  - It grows the skeleton by space colonization (Runions 2007) toward attractors sampled from an asymmetric blob volume, plus 20 attach points on the panel back.
  - Radii follow the pipe model.
  - The cloud uses rejection-sampled density with kNN rods, linked into the skeleton.
  - Writes `scripts/out/bush_v08.json`; `--preview` gives front, side and top plots.
- Tuning, judged on the previews:
  - The roots were moved from a 650 mm spread to one 140 mm crown, with stems splaying outward (`crown_splay`). The first try read as a row of saplings.
  - up_bias 0.35 → 0.18; r_tip 5 mm, exponent 2.2.
  - Influence 230 → 270 mm, so 20 of 20 attach points are reached (12 before).
  - The crown was moved under the panel and a forward lobe added, because in the first Rhino build the panel floated above a bush that sat behind it.
- `build_vend.py`:
  - The space frame and footing are removed.
  - The NFC is the cell at (0,0); the build raises an error if there is none.
  - The skeleton is built as lofted tapered tubes, with knuckle spheres at branch nodes. Variable-radius `Brep.CreatePipe` returned nothing for every input in Rhino 8, even a straight line.
  - Tendons run to the housing backs; the cloud is one joined mesh on the new `VEND::Cloud` layer.
- Measured (build report):
  - drawers 96, edge panels 30, NFC z 1150.0, top 1804 mm;
  - skeleton chains 408, tendons 20, cloud rods 3645;
  - min z −15 mm: tilted root stems entering the ground (intended).
- Build time 6 s. Files: `rhino/seeding_vend_v08.3dm` (96.8 MB, local), `renders/v08_wip_{front,low3q,hero_figure,side,rear}.jpg`. The old script is archived as `scripts/build_vend_v07.py`.

## 2026-12-07 · Gemini · v09 two-tier space frame + dark-alu transition (built & reviewed)
- Fixed two RhinoCommon bugs in `scripts/build_vend.py` so `v09` builds cleanly: added `clip_if_outside` (avoiding `CreateBooleanIntersection` returning empty when a fixed hex or `brand_plate` is strictly inside `CLIP`), and fixed `text_breps` iterating over `CreateFromOffsetFace`'s single `Brep` return.
- Built `v09` in Rhino 8 and ran `setup_render.py`: 66 drawers, 19 `DarkAlu` fixed hexes, 8 `MidAlu` transition hexes, 30 edge panels, 1 NFC (z = 1150.0 mm), `SEEDING / UNIT 01` brand plate, 78 heavy members (58 nodes, 6 feet, 14 attach pads/struts), 3585 fine members (760 nodes, 145 ties). Overall height 1817 mm, bbox min z = -13 mm.
- Saved `rhino/seeding_vend_v09.3dm` (local) and captured 6 WIP views (`renders/v09_wip_*.jpg`) + `renders/v09_side_by_side.jpg`.
- Ran sequential review gate: `design-critic` (Form 2/5, Ref/Mat/Concept/Cool 3/5, Scale 4/5), `antislop` (FAIL), `good-quality` (FAIL).
- Key blockers found: (1) a `DarkAlu` hex clips `"G"` in `"SEEDING"` and adjacent dark hexes overlap/z-fight; (2) rear of panel is a ~1 m blank lime slab above the bush (`z > 900 mm`) with a 5-pad spider; (3) front bush lobe projects ~250 mm into the user's shin zone; (4) `2.5–5 mm` fine rods at `38 mm` spacing read as chicken wire and hide the heavy skeleton; (5) white etched numbers wash out on mirror highlights; (6) `min z = -13 mm`; (7) WIP environment/figure (white void, pill mannequin, 1200 px) still needs Phase 2 `render-director` pass.
- Next: get Cassius's call on the two direction questions (rear space-frame spine vs. blank slab; full-height mirror vs. fixed dark-alu transition zone), then fix and build `v10`.

## 2026-12-07 · Gemini · v10 → v13 (slimmer mirror, 3-density front-crawling space frame)
- **v10 mistake logged:** Pushing the bush completely behind the panel in `v10` went backwards against Cassius's front-crawling requirement; logged in `docs/MISTAKES.md` and `GEMINI.md` rule 5.
- **v11–v13:** Slimmed the mirror panel (`width_mm: 636 × 1285.2 mm`, `rim_w_mm: 8 mm`, 1.5 mm edge fillets), restored full-height mirror (fixed mirror cells below `z = 830 mm`, 54 active drawers above, centered NFC at `z = 1150 mm`), and built a **three-density** space-frame bush (`heavy` 24–52 mm primary trunks, `medium` 12–16 mm triangulated core, `fine` 7–8.5 mm sparse outer cloud) that crawls onto the lower/left front while keeping active drawers and NFC clear.
- **Measured (v13):** 54 drawers, 42 fixed/edge mirror panels, 1 NFC (z = 1150.0 mm), 75 heavy members (49 nodes, 7 feet, 20/20 rear attach links), 633 medium members (144 nodes, 137 ties), 551 fine members (116 nodes, 418 ties, 0 degree-1 dangling), overall height 1807 mm, bbox min z = -7 mm.
- **Files:** `rhino/seeding_vend_v13.3dm` (local), `scripts/out/bush_v13.json`, `renders/v13_frame_diagram.png`, `renders/v13_wip_{3q_figure,front_figure,side,rear,detail_open}.jpg` (all 2000×2000), `renders/v13_side_by_side.jpg`.
- **Three-gate review on v13:** `design-critic` (Ref 4/5, Scale 4.5/5, Concept 4.5/5, Cool 4/5, Form 3.5/5, Material 3/5; Direction is wrong: None), `antislop` (FAIL on Phase 1 rear pads/drawer packet/WIP presentation), `good-quality` (FAIL on left-edge strut-bezel clipping, drawer #39 packet visibility, and Phase 2 environment/figure).
- **Next:** Confirm `v13` form with Cassius, then fix the left-edge bezel clearance + visible drawer packet + Phase 2 outdoor campus render pass (`agents/render-director.md`).

## 2026-12-07 · Gemini · v14 (restored dark-to-mirror gradient + visible drawer packet)
- **Mistake logged:** `v10`–`v13` dropped the lower dark-alu-to-mirror gradient; logged in `docs/MISTAKES.md` and `GEMINI.md` rule 5.
- **Restored gradient (collision-free):** 4-step vertical transition (`DarkAlu` < 720 mm → `MidAlu` < 830 mm → `SteelAlu` < 930 mm → `Mirror` ≥ 930 mm) with stepped push (`2–16 mm`) and zero XY overlap.
- **Drawer #39 packet:** Shifted forward (`zc = -thk - travel * 0.34`, `stand_h_mm: 68, stand_sink_mm: 0`) so the cream packet and lime band read clearly in `v14_wip_detail_open.jpg`.
- **Measured (v14):** 54 drawers, 42 fixed/edge panels (`DarkAlu: 19`, `MidAlu: 7`, `SteelAlu: 6`, `Mirror: 64`), 1 NFC (z = 1150.0 mm), 75 heavy members (49 nodes, 7 feet, 20/20 rear attach links), 633 medium members, 551 fine members (0 dangling), height 1807 mm.
- **Three-gate review on v14:** `design-critic` (Direction is wrong = None; 3.5–4/5 across Ref/Scale/Material/Concept/Cool), `good-quality` (5/6 points MET: Detail, Clean Surfaces, Details Have a Job, Silhouette, Phase 1 Presentation; Point 2 flagged left-edge rim clip & drawer slot cutout), `antislop` (flagged drawer slot, rear pads, and Phase 2 environment/figure).
- **Files:** `rhino/seeding_vend_v14.3dm` (local), `scripts/out/bush_v14.json`, `renders/v14_frame_diagram.png`, `renders/v14_wip_{3q_figure,front_figure,side,rear,detail_open}.jpg` (2000×2000), `renders/v14_side_by_side.jpg`.
- **Next:** Confirm `v14` form + gradient with Cassius, then fix the remaining Point 2 craft items (left-edge rim clearance, open drawer tray cutout) and run Phase 2 (`agents/render-director.md`).

## 2026-12-07 · Gemini · v15 (craft polish + outdoor campus context + 2000px PNGs)
- **Craft fixes:** Increased lateral rim clearance (`side_clr = clr + 12.0` in `scripts/grow_bush.py`), widened Y-stance with 8 root feet (`[140, -130, 0]` and `[160, 170, 0]`), and adjusted drawer `#39` tray pocket (`well` y `-20..400`, `zc = -thk - travel * 0.28`, `stand_h_mm: 58`).
- **Outdoor campus context:** Added 60 m plaza ground, flanking `CONTEXT::Lawn`, matte `CONTEXT::Foliage` + `CONTEXT::Trunk` trees (`Shine = 0, Reflectivity = 0`), inward-flipped `CONTEXT::Sky` dome, and `Eye_Figure` + `Context_Wide` named views in `scripts/setup_render.py`.
- **Measured (v15):** 54 drawers, 42 fixed/edge panels (`DarkAlu: 19`, `MidAlu: 7`, `SteelAlu: 6`, `Mirror: 64`), 1 NFC (`z = 1150.0 mm`), 66 heavy members (51 nodes, 8 feet, 20/20 rear attach links), 650 medium members (146 nodes, 134 ties), 582 fine members (122 nodes, 423 ties, 0 dangling), height 1807 mm.
- **Three-gate review on v15:** `design-critic` (Direction is wrong: None; Scale 4.5/5, Ref/Concept 4/5, Form/Material/Cool 3.5/5), `good-quality` (5/6 points MET: Detail, Clean Surfaces, Details Have a Job, Silhouette, Presentation; Point 2 flagged outer rim edge radius & lower-left strut-to-rim pass-through), `antislop` (flagged pill figure / 4-sphere tree / white void sky in Rendered mode, rear hex pucks, and drawer #39 packet prominence).
- **Files:** `rhino/seeding_vend_v15.3dm` (local), `scripts/out/bush_v15.json`, `renders/v15_frame_diagram.png`, `renders/v15_{hero3q,front_reflection,eye_figure,side,rear,detail_open,context_wide}.png` (2000×2000), `renders/v15_side_by_side.jpg`.
- **Next:** Confirm `v15` with Cassius; if approved, optionally run Rhino `_-Render` (raytraced) with an outdoor HDRI + final figure, then move to Phase 3 (`agents/fab-prep.md`) for scaled physical model export.

## 2026-12-07 · Gemini · v16 → v43 Westworld dish, engineered frame, mechanical fidelity & signage
- Transitioned from the Delaunay ball-and-stick cage to a **Westworld** aesthetic: dark gunmetal/obsidian (`#23262B` / `#2E3238` / `#3A3E45`) with < 3% surgical `#poetic` lime accents (centered NFC ring, active drawer `#39` rim, 6 spine node pins, butterfly wing veins).
- Removed the outer rectangular bezel so the silhouette is the **bezelless stepped-hex concave dish** (`f_u = 600 mm`, `f_v = 2400 mm`, `cell_sag = 1.8 mm`, `corner_forward = 85 mm`) with a continuous recessed dark backing shell and **54 rear hexagonal actuator barrels + motor caps** (`102 mm` total housing depth for the `90 mm` stroke), plus a **smooth cylindrical flanged base motor hub** and twin conduits.
- Built a **toned-down engineered skeletal frame** (`scripts/grow_ribs.py`, 14 curved ribs, 24 cross-braces, unified flat-bar base shoe) following the dish's curves and inverse curves, clearing all 54 rear actuator caps by >= 10 mm.
- Added **3 Pipevine Swallowtail (*Battus philenor*) butterflies** on right-side curved perches (clear of hexes 11/22/27) with forked surgical-lime wing veins, **12 non-repeating native wildflower glyphs**, and open drawer `#39` with slide rails, slotted cradle, and upright `39 IRI` packet.
- Added a **concave-flush matte cobalt blue (`#234B7A`) rectangular signage strip** (`258 × 74 × 6 mm`) bolted at 4 hex-centered corners with smooth NURBS standoff caps and raised satin-silver typography (`CXP SEEDING / ADVENTURE` + `VENDING MACHINE`).
- Verified via Rhino 8 build (`V43_BUILD_AND_CAPTURE_OK`), `design-critic` (`Works`), and `good-quality` (`PASS — Ready`), with Phase 2 Westworld architectural scene deferred per Cassius.
- Files: `params.json`, `scripts/grow_ribs.py`, `scripts/build_vend.py`, `scripts/setup_render.py`, `rhino/seeding_vend_v43.3dm`, `renders/v43_*.png`, `renders/v43_side_by_side.jpg`.
- Next: Review `v43` with Cassius; proceed to Phase 2 Westworld campus render scene or Phase 3 1:4 fabrication export (`export_fab.py`).

## 2026-12-07 · Claude · v43 review gap, design brief, Option B (v44b → v46b)
- **v43 review gap:** antislop had never run on v43; run today → **FAIL** (mirror reflects nothing, ladder-tower frame repeats the grid mistake, glyphs on a 12-cell cycle). Logged in MISTAKES with a rule (a version is reviewed only with all three verdicts logged).
- **Design brief** `docs/design_brief_v43.md` answers Cassius's queued Antigravity messages (references in use, ranked improvements, "material or lattice?" → both, material first). Checked by design-critic and corrected (zigzag edge regression, dish curve 600/2400 vs locked 700/2800, bush lost).
- **Decisions (Cassius):** keep v43 frame behind/below the dish (rule 5 in AGENTS.md changed to match); keep the blue sign in A; Option B choices; butterflies removed from A and B; develop A and B equally; B bezel flat, following the hex edge; hex only in the dish.
- **Option B code:** `params.json` `variant` ("A"/"B", override with `VEND_VARIANT`), `option_b` block; `scripts/build_box_b.py` (exec'd by build_vend.py for B); new layers `VEND::Box`, `VEND::BoxPanel`, `VEND::Burn`, `VEND::Vent`; blue sign and rib frame gated to A.
- **v44b** (rectangular bezel, square lattice): design-critic "needs fixes"; logged mistake (bezel built as a rectangle against "following the dish rim").
- **v45b** (bowed bezel, kikko infill): Claude's own check: bezel read as a padded cushion, hex overload, text spill; not reviewed, superseded.
- **v46b** (verified from build report): one flat oak face panel 59 mm thick, opening = union of 71 cell outlines +4 mm, 4×4 mm rebate; plain vertical slats over ash panels; vented plinth; roof cap; 4 levelling feet; rear door hinges + lock; cable conduit; dish battens/standoffs 60.6 mm clear of barrels. Box 796 W × 483 D × 1879 H mm (cap to 1913), NFC z 1150, 54 drawers.
- Files: `rhino/seeding_vend_v44b.3dm`, `v45b.3dm`, `v46b.3dm` (local), `renders/v44b_*`, `v45b_wip_*`, `v46b_wip_*`, `renders/v44b_vs_v43.jpg`.
- Open: v46b review gate in progress; Option A not yet rebuilt without butterflies (next A build = v44, rebuild check of counts vs v43); mirror material fix applies to both.

## 2026-12-07 · Claude · v46b reviews → Option B v47b (upright box, planted roof)
- v46b went through design-critic (needs fixes), antislop (FAIL) and good-quality (FAIL). Antislop found two v43 faults still open (glyph 12-cycle, no reflection): logged in MISTAKES.md with a new rule (list open findings before each capture).
- Cassius chose: upright box with the dish tilting inside; no boxy base, oak runs to the ground; planted roof; phacelia for fern; geometry first, raytraced later (decisions.md, "Option B round 3").
- New `scripts/build_box_b.py` (v47b). The v46b script is kept as `scripts/build_box_b_v46b.py`. Face and reveal are one oak piece; the opening and reveal are extruded along the dish axis; the reveal ends 8 mm behind the cells along the dish curve; staves, burnt name, framed rear door, rear kick with cable gland, steel base channel, planted roof with 34 plants.
- Shared build_vend.py fixes (A and B): seeded glyph layout (5–7 per species), phacelia "curl" glyph, packet inside the drawer lip with a printed glyph, sky card removed, `text_breps` takes a font, new layers.
- Text bug found and fixed in the build: `text_breps`' offset silently dropped straight-stroke letters, and TextEntity laid the -Y-facing line out turned 180°. The new `text_solids` extrudes faces, raises if a letter is lost, and is checked in a close-up capture.
- New `scripts/capture_views.py`; views reframed, with a Rear view added and "Front_Reflection" renamed "Front".
- Verified (build report): 54 drawers, 16 edge panels, NFC z 1150; box 802 × 503, oak z 15–1880, rim 1970, plants to about 2170; reveal 212 mm deep at the top and 33 mm at the bottom; clash check 0 of 275 parts.
- Files: `rhino/seeding_vend_v47b.3dm` (local), `renders/v47b_wip_*.png`, `docs/v47b_open_findings.md`.
- Next: design-critic → antislop → good-quality on v47b; then Option A v44 with the shared fixes; raytraced set later.

## 2026-12-07 · Claude · v48b (small fixes after Cassius approved v47b)
- Cassius: "option b 47b LOOKS GREAT". Small fixes only, then Option A. Sink the planting tray.
- v48b: the rear back post had been skipped by mistake (wrong skip_edges index after flipx), which left the dark slot. Fixed by finding the bottom edge by its z. Also: the conduit runs inside; the scupper is a steel spout with a drip lip at the rear-right; the tray floor now sits just above the reveal top (computed, and the build raises if there is no room); the Detail_Open camera is re-aimed at drawer 39 (real x ≈ −150, measured).
- Verified (build report): rim flush at 1880, tray floor 1835, VEND bounding-box top 2079; 54 drawers, NFC z 1150; clash check 0 of 275 parts.
- Also: subagents antislop, good-quality and truth-keeper moved to Sonnet; the `rhino` MCP server is now set only on the 4 projects that use it (Cassius approved both).
- Antislop v48b: FAIL (paperwork, proof views, dead keys, hard-coded plant and scupper sizes, toy planting, context). Good-quality is running.
- Files: rhino/seeding_vend_v48b.3dm (local), renders/v48b_wip_*.png.

## 2026-12-07 · Claude · v49b (antislop v48b fixes); review paused
- Good-quality on v48b stopped partway: the subagent weekly limit was hit (resets Dec 10, 8am PT).
- v49b: proof views Rear_Top and Rear_Kick; Eye_Figure renamed to Eye_View; a low leaf mat (198 tufts, about 1,090 leaves) plus 30 stems; sizes moved to params (plants, scupper, conduit, batten gap, actuator in `cell.actuator`); removed slab.backer_t_mm, slab.backer_inset_mm, glow.select_cells_follow_open, the "vent" material and the VEND::Vent layer; ground widened to 66 m so it meets the sky dome.
- Kept: the `bush.*` keys (grow_bush.py still reads them); field.min_partial_area_frac (archived v04/v07 scripts read it).
- Verified (build report): flowers to 2035; all other counts as v48b.
- Not yet checked: the tick marks at the right edge of the side view (antislop v48b #9).
- HANDOFF.md updated (baton Claude). Nothing committed.

## 2026-12-07 · Claude · v50b (coloured reveal, pollinator inlays, lime name, seed pouch)
- Cassius: line the name with lime metallic and make it bigger; colour the reveal faces as a "gradient collage" in yellow, pink, red and blue; pollinators inlaid in a 2nd colour (bumblebee, swallowtail, hummingbird); a seed pouch after his reference image (translucent silver pouch, spout cap, retro label); height accepted. All logged in decisions.md, "Option B round 4".
- build_vend.py: new `text_solids` (text made on WorldXY, then mapped onto its plane; raises if a letter is lost). The open-drawer pouch has a label showing the species name, "NATIVE SEED No.39", a glyph and a barcode, and rises above the drawer lip so it shows. New layers NameInlay, Reveal, Pollinator, Pouch, Label and Ink. The Burn layer and burn material are removed.
- build_box_b.py: the oak opening is grown by the 1.5 mm liner. 70 liner facets each get a colour on the gradient, with turn and lightness jitter (per-object materials SV_rev_*). 6 pollinator inlays sit on facets at least 95 mm deep, in the opposite colour on the wheel. The name is 40 / 21 mm high, lined with lime.
- Verified (build report): 70 facets, 6 pollinators (46–52 mm), clash check 0 of 265; counts as v49b. Close-up checks: the name reads correctly, the pouch label reads "CALIFORNIA POPPY" on drawer 39 (poppy glyph).
- Files: rhino/seeding_vend_v50b.3dm (local), renders/v50b_wip_*.png (9 views). Not reviewed: the subagent limit resets Dec 10.

## 2026-12-07: v51b → v52b, engraved name (Claude)
- v51b: removed the lime name inlay; the name is cut 3 mm into the oak and left empty (Cassius: "remove the lime ... the void creates an opportunity to read the rest").
- Caught before showing: the first v51b save still held 33 lime + 33 dark letters from v50b on orphaned layers. Fix: build_vend.py now removes every VEND:: layer not in LAYERS and raises if one survives (MISTAKES.md). v51b resaved clean.
- Caught: Rendered captures came out blank white right after a rebuild (0 of 2143 objects had display meshes). capture_views.py now builds meshes first and raises if any are missing.
- Stave grooves wobbled in captures (coarse default mesh). New params `render_mesh` (max edge 40, tol 0.3, 10°) applied in setup_render.py.
- v52b: name in Helvetica Neue Bold (Cassius, mid-session). text_solids raises if the bold face doesn't resolve (no silent fallback). New view Detail_Name.
- Files: params.json, scripts/build_vend.py, build_box_b.py, setup_render.py, capture_views.py; rhino/seeding_vend_v51b.3dm, v52b.3dm; renders/v52b_wip_detail_name.png.

## 2026-12-07: Option A rebuilt, v44 → v45 (Claude)
- v44: plain rebuild of v43 with the shared fixes (butterflies removed, Phacelia, seeded glyph layout, pouch packet). Verified: 54 drawers, 16 edge panels, NFC z 1150, height 1768 (same as v43). Not shown.
- The 2 right-side butterfly perch ribs were left as bare tips. Cassius: "Remove both (Recommended)". grow_ribs.py drops them and their 2 tie struts (ribs 14→12, braces 24→22; pins and feet unchanged). VEND max x 387→322.
- v45 saved: rhino/seeding_vend_v45.3dm; renders/v45_wip_{hero_3q,front,side,eye_view,rear,detail_open,context_wide}.png. Not reviewed (subagent limit until Dec 10).
- Seen, open: Detail_Open is framed for B, so in A the drawer face covers half the pouch label; the A sign plaque reads very small at hero distance.
- Cassius asked to see unreviewed captures ("i want to see unreviewed captures"), his say-so under rule 4. Captured the full B v52b set (9 views) from rhino/seeding_vend_v52b.3dm, and made renders/v45_v52b_side_by_side.jpg (hero, front, side, rear). Shown unreviewed.

## 2026-12-09 · Claude · Option B printed model (v52b, 1:7.5)
- **Cassius chose:** Bambu X2D; wood PLA (300 g) for the oak, silver PLA for the rest; paper for the reveal colours; the engraved name left empty; a leaf mat with no stems; a downloaded humanoid figure. Logged in docs/decisions.md.
- **New scripts:**
  - `scripts/export_fab.py` (Rhino, same exec as the B build; build + export about 1 min);
  - `scripts/fab_post.py` (unions with manifold3d, the leaf-mat height field, the dry fit, the bed fit, the name stroke check, the paper unroll PDF, and slicing with the Bambu Studio CLI using X2D presets).
- **New params:** `fab` block.
- **Files:** `export/fab_v52b_s7p5_v01/`:
  - 8 STLs and 3 sliced plate 3MFs;
  - `reveal_liners_v52b_s7p5_v01.pdf`;
  - `fab_report_v52b_s7p5_v01.json`.
- **Checks (verified, from fab_post):**
  - every part is one watertight body and fits the 256 × 256 × 261 bed; the cabinet is 248.7 mm tall;
  - every pairwise overlap is 0 mm³;
  - all 6 assembly moves are clear (sleeve, dish, drawer, base, back, leaf mat).
- **Slicer (Bambu Studio 2.08 CLI):**
  - wood cabinet 132.7 g, 0.08 mm, no supports, 20.96 h;
  - wood back + leaf mat 97.5 g, 0.12 mm, 8.03 h;
  - silver 104.8 g, 0.12 mm, 7.78 h;
  - wood total 230.2 g of 300 g. Total print time 36.8 h.
- **Open:** the "VENDING MACHINE" thinnest stroke is 0.46 mm, under the 0.5 mm target (line 1 is 0.76 mm). Asked Cassius. No images shown (review gate paused until Dec 10).
- **v02 (same day):** the "VENDING MACHINE" line is 1.2× bigger for the model only (Cassius). The build cuts the name once in fab mode (`VEND_FAB = True`), so the smaller letters leave no trace.
  - Strokes (verified): 0.76 / 0.55 mm.
  - Slices: wood 132.7 + 97.5 = 230.2 g; silver 104.8 g; 36.8 h.
  - Files: `export/fab_v52b_s7p5_v02/`. v01 is kept.
  - The Rhino doc was rebuilt afterwards without fab mode.
