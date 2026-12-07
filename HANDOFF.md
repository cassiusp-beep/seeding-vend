# HANDOFF

Update this at the end of every session (Claude: `/handoff`; Gemini: `agents/handoff.md`). Keep it short; history goes in `docs/LOG.md`.

| | |
|---|---|
| **Baton** | Claude |
| **Updated** | 2026-12-07 |
| **Current version** | v07 |
| **Rhino file** | `rhino/seeding_vend_v07.3dm` (local only; rebuild with the scripts) |
| **Phase** | 1: form in progress with Cassius (v07 = space frame); 2: materials set up |

## Last thing done
- v05–v07 (see docs/decisions.md and LOG.md): lime monolith → lime space frame that grows up the left side and holds a thin pod panel (135 mm deep, open back), on a space-frame footing. Dimpled mirror pods, subtle white seam glow, green glow on the selected pod.
- scripts/setup_render.py assigns materials per object (the layer-only assignment didn't show).

## Next step
- Show Cassius v07. Then: an outdoor environment so the mirrors reflect sky and trees, a proper scale figure, the three look reviewers, and presentation renders (agents/render-director.md).

## Open questions for Cassius
- Lime strength (it renders neon in Rhino's preview); dimple depth (8 mm); glow on all pods or only stocked ones.
- Creature element: waiting for his references; attach to the left-side growth.
- Species list (6 defaults are assumed); physical model scale (1:5 suggested).

## Do not touch
- Layers under `VEND::` and `CONTEXT::` are rebuilt by the script.
