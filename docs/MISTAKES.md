# SEEDING Vend mistakes

Newest first. Never delete or soften an entry.

Format:
```
## YYYY-MM-DD: <short title>
- **Who:** <agent / tool>
- **What:** <the wrong thing>
- **The truth:** <what was right>
- **Harm:** <time, material, a decision made on bad info, trust>
- **Caught by:** <who, how>
- **Rule added:** <the rule, and the file it went into>
```

## 2026-12-07: Kept iterating Delaunay ball-and-stick cage without matching Cassius's aesthetic intent
- **Who:** Gemini
- **What:** Across `v15`–`v18`, I kept tuning the same Delaunay tetrahedral ball-and-stick mesh and WIP pill/lollipop-tree scene instead of stepping back when Cassius asked for "more expressive", "like a plant", and "less dense".
- **The truth:** Cassius is aiming for a **Westworld (Lisa Joy & Jonathan Nolan)** aesthetic—high-craft, uncanny, architectural/anatomical precision—not a bright lime Tinkertoy cage with sphere joints and placeholder pill/sphere props.
- **Harm:** Repeated rounds (`v15`–`v18`) that didn't feel right to Cassius ("this does not look good and I don't think you are listening to me").
- **Caught by:** Cassius.
- **Rule added:** When the user rejects the visual feel or names a specific aesthetic reference (e.g. Westworld), stop iterating the current generator parameters and align on material palette, structural language, and scene mood before building another version.

## 2026-12-07: v10–v13 dropped the lower dark-alu to mirror gradient
- **Who:** Gemini
- **What:** When `v09` reviewers flagged overlapping dark-alu hexes and clipped `"SEEDING UNIT 01"` text, I deleted the entire `transition` gradient (`DarkAlu` → `MidAlu` → `Mirror`) in `v10`–`v13` instead of fixing the overlaps.
- **The truth:** The lower hexes should grade from dark aluminium through mid aluminium up into the polished mirror field; only the hex-to-hex collisions and clipped filler text needed fixing.
- **Harm:** Four build rounds (`v10`–`v13`) ran without the requested gradient, forcing Cassius to call it out again.
- **Caught by:** Cassius ("also where is the gradient - why are you forgetting my instruction?").
- **Rule added:** Never delete a user-requested design feature (such as the lower dark-to-mirror gradient or front-crawling growth) to satisfy a reviewer's craft complaint; fix the craft bug while keeping the feature (`GEMINI.md` rule 5).

## 2026-12-07: v10 pushed the bush completely behind the panel, removing front-crawling growth
- **Who:** Gemini
- **What:** In `v10`, I removed the front-crawling bush struts (and the lower front growth zone) and blocked all space-frame members from crossing in front of the panel face (`over_dish` keepout).
- **The truth:** The space-frame bush is supposed to **crawl onto the front** of the panel (taking over the lower/left edges and lower non-drawer zone like organic growth), while keeping the active drawers and centered NFC clear for tapping and opening.
- **Harm:** One build + review round (`v10`) moved backwards from `v09`'s front-crawling direction and wasted Cassius's time.
- **Caught by:** Cassius ("you did it wrong because it's supposed to be crawling on the front... you've moving backwards...").
- **Rule added:** Never remove front-crawling growth from the panel face; keep the bush crawling onto the lower and edge front while only keeping active drawers and the NFC clear (`GEMINI.md` rule 5).

## 2026-12-07: v08 dropped the space frame for organic tubes
- **Who:** Claude
- **What:** I read "a bush, not a tree" and "like a cloud" as a request for botanical geometry. I built smooth tapered branches plus a random wire mesh, and the space frame disappeared.
- **The truth:** The locked v05 decision still holds: "I like the truss-based structure and space frames." Bush and cloud describe how the space frame is organised (growth, density gradient), not what it is made of. It stays straight struts and nodes.
- **Harm:** One full build round on the wrong structural language. Caught before showing, but Cassius had to repeat himself.
- **Caught by:** Cassius ("it still needs to be a space based frame"); design-critic made the same point independently (item 12).
- **Rule added:** A new adjective from Cassius modifies the locked decisions; it never replaces them. Before a form change, list the locked decisions it touches and state how each survives (AGENTS.md rule 5).

## 2026-12-07: Shortcuts on v05–v07: a grid "growth", no references, no review gate
- **Who:** Claude
- **What:**
  - I modelled "a space frame that grows like a plant" as a regular square grid with growth margins and random node drops, using one tube size.
  - After v01 I stopped reopening the Figma references.
  - I showed v02–v07 without running design-critic, antislop and good-quality.
  - I moved the NFC half a pod off-centre to fix a height number, without asking.
- **The truth:** the references (Lenovo scaffold tower, whale rig, telescope model) show accreted, irregular structure at several scales, built then overgrown. Plant growth means branching from roots, members thinning toward the tips, and no grid. The review gate is a hard rule.
- **Harm:** Cassius's time and trust ("you are taking shortcuts"), and three modelling rounds on a direction he rejected.
- **Caught by:** Cassius.
- **Rule added (AGENTS.md rule 4 + 5):**
  - Before every form change, reopen the lead references and write one line per reference on what this change takes from it.
  - Organic or "growth" structure must come from a growth process (branching, tapering, irregular), never a grid with noise.
  - Never move an interaction point (NFC, drawers) to satisfy a number without asking.
  - No version goes to Cassius without the three look reviewers.

## 2026-12-06: Offered only round hex-ring layouts; the lead reference has a rectangular outline
- **Who:** Claude
- **What:** my first questions offered 19 or 37 hexes in rings around the center. v01 was built as a round hex flower.
- **The truth:** the MAGIC dish on page 4, and Cassius's intent, is a rectangular frame filled with many hexes.
- **Harm:** one full modelling and review round (v01) spent on a form Cassius rejected ("I don't want it to look like that").
- **Caught by:** Cassius, on seeing v01 in the Rhino viewport.
- **Rule added:** before offering form options, list the lead reference's silhouette (outline shape, proportion, count) and make at least one option match it. Added to AGENTS.md ground rule 5.

## 2026-12-07 · v43 marked "complete & reviewed" without the antislop pass
- **What happened:** HANDOFF.md and LOG.md called v43 reviewed on design-critic `Works` and good-quality `PASS`; antislop was never run. Run afterwards (Claude), antislop returned **FAIL**: the mirror reflects nothing (the core concept), the rear frame is a regular ladder tower (repeats the v05–v07 grid mistake), and glyphs repeat on a fixed 12-cell cycle against the v17 "non-repeating" decision.
- **Harm:** v43 was presented as finished while missing Cassius's central idea (the mirror) and breaking two logged rules.
- **Caught by:** Claude, checking LOG.md at session start.
- **Rule added:** a version is "reviewed" only when all three gates have a logged verdict. HANDOFF/LOG must quote all three (design-critic, antislop, good-quality); a missing one means "not reviewed".

## 2026-12-07 · v44b bezel built as a rectangle, against Cassius's "following the dish rim"
- **What happened:** Cassius chose a thin oak bezel "following the dish rim". Claude built a rectangular bezel, leaving black voids along the zigzag hex edge.
- **Harm:** one build + review round on Option B; design-critic flagged it first.
- **Caught by:** design-critic.
- **Rule added:** before building, quote each of Cassius's chosen options verbatim next to the code that implements it, and check the geometry against the words (e.g. "following the rim" means the edge is derived from the cell outline, not a rectangle).

## 2026-12-07 · Claude · v46b rendered with two known v43 faults still open
- **What happened:** antislop on v46b found the glyph 12-cycle (`build_vend.py:402`) and the no-reflection mirror again. Both were in the v43 antislop findings and in `docs/design_brief_v43.md`. I built three Option B versions on top of them without fixing them or flagging them as open in the render names.
- **Harm:** a second review round spent on faults we already knew about. A render called "front_reflection" claims something it doesn't show.
- **Rule:** before capturing a new version, list every open reviewer finding from the previous round. Mark each one fixed (with a check) or carried open. Name renders after what they show, not what they're meant to show.

## 2026-12-07: v51b first save kept the old lime letters (Claude)
- **What happened:** for v51b I removed the NameInlay and Burn layers from the build's layer list. The build only clears layers on that list, so the 33 lime inlay letters and 33 dark burn letters from v50b stayed in the doc and were saved into `seeding_vend_v51b.3dm`. A close-up caught it before any capture reached Cassius.
- **Rule:** the build owns the whole `VEND::` tree. Any `VEND::` layer not in `LAYERS` is emptied and removed automatically (no hand-kept legacy list), and the build raises if one survives. After removing a feature, probe its location in the doc for leftovers before saving.

## Rules carried over from earlier projects (TALON Shoe V2/V3)
- Renders and model views are made in Rhino, never Blender.
- Nothing visual reaches Cassius before design-critic, antislop and good-quality have passed it.
- Builder values are "designed", not "is": measure the written geometry before claiming a dimension.
- A feature named in a claim gets a probe check on the written file.
- One heavy job at a time on Cassius's Mac (a 36 GB Mac froze once with parallel mesh jobs).
- Overlap every boolean union by 0.5–1 mm; never union coplanar touching faces.
- After any mirror transform, check that volume > 0.
- A required fillet or boolean raises an error if it fails; never `try/except: skip` geometry that a claim depends on.
- Before offering a layout option, check every opening it moves against what already occupies that face.

## 2026-12-09 · Claude · Wood estimate in the fab plan was too low
- **What happened:** the plan guessed 150–165 g of wood at 1:7.5 (an area × wall model, labelled "assumed"). The first slices came to 254 g without supports and 312 g with them. That's over the 260 g usable. The model left out the solid back panel, the leaf-mat plug and the supports.
- **Harm:** none printed. It took two more design rounds: the reveal sleeve moved to silver and the cabinet slices without supports. Now 230 g.
- **Rule:** budget filament only from a real slicer run, with supports set as they will be printed. Area models are for ranking options, never for the budget.
