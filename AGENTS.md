# SEEDING Vend: guide for every AI agent on this project

Claude Code, Gemini (Antigravity), or anyone else: read this whole file first, then `HANDOFF.md`. `CLAUDE.md` and `GEMINI.md` are symlinks to this file, so there is one ruleset.

## The job
Design a **conceptual seed vending artifact** for the SEEDING project (Simsarian Design Studio, UC Berkeley). It stands outdoors at points across Berkeley's campus. People tap a phone on the center hex (NFC); one mirrored hex cell pushes out like a drawer and offers a native wildflower seed packet.

Deliverables, in order:
1. A parametric Rhino model (`scripts/build_vend.py` from `params.json`).
2. Rhino renders with a human figure, in an outdoor campus setting (architectural / product-design presentation).
3. Later: a scaled physical model, laser-cut (frame, base) plus PLA prints (cells).

This is a modeling and presentation project. **Do not engineer the vending internals.** Everything behind the mirror face is a simple housing box, and all design effort goes into the front.

## Read these, in this order
1. `HANDOFF.md`: who has the baton, the current version, and the next step.
2. `docs/decisions.md`: locked design decisions. Don't reopen one without asking Cassius.
3. `docs/sources/`: the Figma references (page 4 "New Version Ideation" is the lead reference). Open the images; don't cite them from memory.
4. `docs/MISTAKES.md`: mistakes made on this project and the rules added because of them.
5. `docs/LOG.md`: what the last agent did.
6. `agents/`: briefs for the helper roles (rhino-modeler, fab-prep, render-director, reviewers, handoff). Gemini: follow these as checklists. Claude: the same roles exist globally in `~/.claude/agents` and `~/.claude/skills`.

## Ground rules
1. **`params.json` is the single source of truth.** Scripts read it, and nobody hard-codes a dimension. One value per quantity. Delete keys the code no longer reads.
2. **Never overwrite a version.** Rhino files are `rhino/seeding_vend_vNN.3dm`, **kept local, not in git** (they reach 65 MB+; every version rebuilds exactly from `params.json` + `scripts/` at that commit). Renders go in `renders/vNN_<view>.png`. Bump the version for any geometry change that is shown to Cassius.
3. **Build in Rhino, render in Rhino** (rhinomcp). No Blender.
4. **Nothing visual is shown to Cassius before review** (this includes "direction checks"; no exceptions without his say-so). Capture the views, then run design-critic, antislop and good-quality as separate passes (one after another, not in parallel), fix what they find, and only then show it. The builder never reviews its own work.
5. **Form first, from the references.** Before every form change, reopen the lead references and write one line per reference on what this change takes from it. Organic/growth structure comes from a growth process (branching, tapering, irregular), never a grid with noise. Never move an interaction point to satisfy a number without asking. A new adjective from Cassius ("bush", "cloud") modifies the locked decisions, never replaces them: list the locked decisions a change touches and how each survives. **The frame stays behind and below the dish** (Cassius, 2026-12-07, superseding the earlier front-crawling rule): no growth crosses the mirror face; the structure reads from the sides, rear and base. **Never delete a user-requested design feature (such as the lower dark-to-mirror gradient) to fix a reviewer's craft complaint—fix the craft bug while keeping the feature.** Before offering form options, state the lead reference's outline, proportion and count, and make one option match it. The dish reads as one designed object, a segmented mirror like the MAGIC telescope, not a kit of parts. Details (glyphs, numbers, NFC ring) live in the surface.
6. **No claim without a check.** Counts, heights and clearances are measured in Rhino (`get_objects`, bounding boxes) and the output is quoted. Label everything `verified`, `assumed` or `unknown`.
7. **Own mistakes at once.** Name the mistake in the first line of the next message, fix it, log it in `docs/MISTAKES.md` with a rule that prevents a repeat.
8. **Log your work.** Append to `docs/LOG.md` (date, agent, what changed, files, next). At the end of a session, update `HANDOFF.md` (the `/handoff` skill in Claude; Gemini follows `agents/handoff.md`).
9. **Ask before** pushing anything public, deleting files, or changing a locked decision.
10. **Compute budget:** one heavy job at a time on Cassius's Mac.
11. Plain English to Cassius: short sentences, pictures before paragraphs.

## Rhino conventions
- Units mm, Z up. **The front of the machine faces −Y** (the viewer stands at −Y).
- Layer tree (the build script owns and rebuilds these; don't hand-edit them):
  `VEND::Mirror`, `VEND::Etch`, `VEND::NFC`, `VEND::Drawers`, `VEND::Packet`, `VEND::Body`, `VEND::Glow`, `VEND::Glow_Select`, `VEND::Structure`, `CONTEXT::Figure`, `CONTEXT::Ground`.
- Hand-made work goes on layers outside `VEND::` and `CONTEXT::`, or it will be deleted on rebuild.
- Run the build in Rhino 8 (open a blank mm document first): `VEND_REPO = r"<repo>"; exec(open(VEND_REPO + "/scripts/build_vend.py").read()); exec(open(VEND_REPO + "/scripts/setup_render.py").read())`, or through the rhinomcp python tool.

## Folder map
| Path | What |
|---|---|
| `params.json` | every dimension, count, material and species |
| `scripts/` | `build_vend.py` (model), `setup_render.py` (materials, views), later `export_fab.py` |
| `rhino/` | versioned .3dm files (local only, gitignored; rebuild from the scripts) |
| `renders/` | review and presentation images |
| `export/` | fabrication files (DXF, STL, 3MF) |
| `docs/` | decisions, mistakes, log, sources |
| `agents/` | tool-agnostic role briefs |
