# HANDOFF

Update this at the end of every session (Claude: `/handoff`; Gemini: `agents/handoff.md`). Keep it short; history goes in `docs/LOG.md`.

| | |
|---|---|
| **Baton** | Claude (review gate paused: the subagent weekly limit resets Dec 10, 8am PT) |
| **Updated** | 2026-12-07 |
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

## Next step
1. Once the limit resets: run good-quality on v52b and v45, then antislop and design-critic if anything changed. Fix, then show Cassius A v45 and B v52b side by side.
2. **Option A v44:** rebuild with the shared fixes and no butterflies. Check: 54 drawers, 16 edge panels, NFC z 1150, about 1768 mm. Then review it and develop it to the same level as B (Cassius: "develop both equally").
3. The raytraced presentation set (reflection, shadows, oak grain, figure, campus), for A and B.

## Open questions for Cassius
- The drawer 39 packet is boxed in by the drawer body (shows as a dark slot). Should the drawer present the packet differently?
- The second burnt line, "VENDING MACHINE": keep it, or use something informative ("Native seed · tap to take one")?
- Height: the oak is 1.88 m and the flowers 2.04 m, against "about 1.8 m".
- The dish focal length drifted (600/2400 against the locked 700/2800); the edge zigzag against the half-hex rim lock (docs/design_brief_v43.md).

## Do not touch
- Layers under `VEND::` and `CONTEXT::` are rebuilt by `scripts/build_vend.py`.
