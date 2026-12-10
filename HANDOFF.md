# HANDOFF

Update this at the end of every session (Claude: `/handoff`; Gemini: `agents/handoff.md`). Keep it short; history goes in `docs/LOG.md`.

| | |
|---|---|
| **Baton** | Claude (review gate paused: the subagent weekly limit resets Dec 10, 8am PT) |
| **Updated** | 2026-12-09 |
| **Current version** | **Option B v52b** (name cut into the oak, Helvetica Neue Bold, no lime); v50b had the coloured gradient reveal, pollinator inlays and seed pouch; was v49b: an upright oak cabinet, with the dish tilted 8° inside behind a hex-edge reveal; the oak runs to a recessed steel base; a planted wildflower roof. Option A is **v45** (v43 + shared fixes, butterflies and their perch ribs removed; `rhino/seeding_vend_v45.3dm`, build with `VEND_VARIANT="A"`, params `version` v45). |
| **Rhino file** | `rhino/seeding_vend_v52b.3dm` (local). Rebuild with `VEND_VARIANT="B"` → `scripts/build_vend.py` (runs `scripts/build_box_b.py`) → `scripts/setup_render.py` → `scripts/capture_views.py` |
| **Phase** | Option B: Cassius approved the v47b look ("option b 47b LOOKS GREAT"). v48b and v49b are small fixes. v49b–v52b are **not reviewed yet** (subagent limit until Dec 10, 8am PT). Open craft item: stave grooves wobble in viewport captures even with the finer `render_mesh`. |

## Last thing done
- v46b failed all three reviews. Cassius then chose: an upright box with the dish tilting inside; no plinth; a planted roof; phacelia for fern; geometry before raytracing (docs/decisions.md, "Option B round 3").
- v47b was a new `build_box_b.py` (the v46b script is kept as `build_box_b_v46b.py`). v48b: door centred, conduit inside, scupper spout, tray sunk flush.
- v49b fixed the antislop v48b findings:
  - proof views Rear_Top and Rear_Kick;
  - Eye_Figure renamed to Eye_View;
  - a low leaf mat (198 tufts) plus 30 flowering stems;
  - plant, scupper, conduit and actuator sizes moved to params;
  - removed the unread keys and the dead Vent layer;
  - the ground now reaches the sky dome.
- Verified (build report): 54 drawers, NFC z 1150, box 802 × 503, oak and rim 1880, flowers to 2035; reveal clash check 0 of 275.
- Shared fixes in `build_vend.py` (A and B): seeded glyph layout, phacelia glyph, packet inside the drawer lip, sky card removed.
- Config (Cassius approved): antislop, good-quality and truth-keeper on Sonnet; the `rhino` MCP server only in the 4 projects that use it.

## Fab (2026-12-09)
Option B v52b printed model at **1:7.5**, in `export/fab_v52b_s7p5_v02/` (current; v01 has the smaller name line) (see docs/LOG.md 2026-12-09).
- **Re-run:** Rhino: `VEND_VARIANT="B"; VEND_FAB=True`, then the `build_vend.py` + `export_fab.py` exec. Then `python3 scripts/fab_post.py --final`, after bumping `fab.out_dir`.
- **Next:** Cassius prints the plates. The plate preview images wait for the review gate (Dec 10).

## Next step
Cassius saw the unreviewed A v45 / B v52b captures (`renders/v45_v52b_side_by_side.jpg`) on 2026-12-07 and said "okay"; no design feedback yet. Everything is committed and pushed (`9f7671f`).

1. **Review round** (once the subagent limit resets, Dec 10, 8am PT): good-quality, then antislop, then design-critic on A v45 and B v52b, one after another. Fix what they find, then show Cassius A and B side by side again.
2. **Craft fixes, listed and not started** (Cassius 2026-12-07: "no - list them in the handoffs"; don't start them without his go-ahead):
   - **A drawer close-up:** `Detail_Open` is framed for B, so in A the drawer face hides half the pouch label. Reframe it for A (a per-variant view or a shared framing).
   - **B wavy board grooves:** the stave grooves look wobbly in captures, even with the finer `render_mesh` (max edge 40, tol 0.3). Find out whether it's the geometry or the display mesh, then fix it.
   - **Person in the front views:** the figure (`context.figure_y_mm` -720) stands close to the camera in Front/Eye_View, so it reads oversized against the machine (A 1768 mm, B 1880 mm). Move it back or reframe.
   - **Raytraced test:** one frame each of A and B with sun, shadows and a sky the mirror can reflect. It tests whether the dish reads as a mirror (the main concept) and whether B's engraved name casts a readable shadow.
3. Also seen, not yet listed as fixes: A's blue sign is too small to read from the 3/4 view (the sign size is locked; ask before changing it). B's engraved name is faint in the viewport light (expected to read in the raytraced test).
4. Then the full raytraced presentation set (reflection, shadows, oak grain, figure, campus) for A and B. Develop both equally (Cassius).

## Open questions for Cassius
- The dish focal length drifted (600/2400 against the locked 700/2800); the edge zigzag against the half-hex rim lock (docs/design_brief_v43.md).
- Do you want a backup of the local .3dm files (e.g. on iCloud)? They are not in git.

## Do not touch
- Layers under `VEND::` and `CONTEXT::` are rebuilt by `scripts/build_vend.py`.
