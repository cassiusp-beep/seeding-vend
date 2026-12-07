# HANDOFF

Update this at the end of every session (Claude: `/handoff`; Gemini: `agents/handoff.md`). Keep it short; history goes in `docs/LOG.md`.

| | |
|---|---|
| **Baton** | Claude |
| **Updated** | 2026-12-06 |
| **Current version** | v01 (in progress) |
| **Rhino file** | `rhino/seeding_vend_v01.3dm` (not saved yet) |
| **Phase** | 1: parametric model |

## Last thing done
- Phase 0: repo, AGENTS.md, params.json, decisions, global rules and agents set up.

## Next step
- Run `scripts/build_vend.py` in Rhino, verify counts and heights, capture views, run the look reviewers.

## Open questions for Cassius
- Species list: the 6 default species in `params.json` are an assumption (common Berkeley-area natives). Replace them with the project's list if the systems map names different ones.
- Physical model scale (Phase 3): 1:8 is assumed.

## Do not touch
- Layers under `VEND::` and `CONTEXT::` are rebuilt by the script.
