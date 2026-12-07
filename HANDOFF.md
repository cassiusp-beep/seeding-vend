# HANDOFF

Update this at the end of every session (Claude: `/handoff`; Gemini: `agents/handoff.md`). Keep it short; history goes in `docs/LOG.md`.

| | |
|---|---|
| **Baton** | Claude |
| **Updated** | 2026-12-07 |
| **Current version** | v04 |
| **Rhino file** | `rhino/seeding_vend_v04.3dm` |
| **Phase** | 1 done (form approved through v04); 2 next: materials + render |

## Last thing done
- v04 built at vending-machine height (1818 mm): standing-mirror proportion, rectangular slim frame, concave field of 129 mm hexes, 84 drawers + NFC. See docs/LOG.md.

## Next step
- Phase 2: write scripts/setup_render.py (PBR materials per layer, sun at Berkeley, named views) following agents/render-director.md, render, then run the three look reviewers before showing.

## Open questions for Cassius
- Frame: keep the slim box frame, or a thin edge band so the mirror edge is the silhouette (critic suggestion)?
- Lime: on every glyph (current decision), or frosted-white glyphs with lime only on the NFC ring and packets?
- Species list (6 defaults are assumed) and the physical model scale (1:5 suggested so etching survives).

## Do not touch
- Layers under `VEND::` and `CONTEXT::` are rebuilt by the script.
