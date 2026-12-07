# SEEDING Vend decisions

Newest at the bottom. Superseded entries stay, marked SUPERSEDED.

- 2026-12-06 (Cassius): **Pivot** from the earlier physical touchpoints (Figma pages 1–3) to a conceptual vending artifact, placed outdoors across Berkeley's campus. Lead reference: Figma page 4 "New Version Ideation" (MAGIC segmented mirror dish, hex-mirror telescope model, Vend Bot drawers, shingled-exterior note, "#poetic").
- 2026-12-06 (Cassius, Figma comment): **The outside material is reflective,** "so people know that at the end of the day, it's all about them and nature."
- 2026-12-06 (Cassius): **The whole array is one concave dish.** (Form SUPERSEDED below; the concave dish stays.) Each hex is lightly dished and tilted onto a paraboloid aimed at the person in front.
- SUPERSEDED 2026-12-06 (Cassius): **About 1.9 m tall, 19 hexes:** the center hex is the NFC reader (the green box on page 4) and 18 hexes are seed cells (2 rings).
- 2026-12-06 (Cassius): **Exposed space-frame / truss** behind the dish, telescope-mount feel, lightly framed.
- 2026-12-06 (Cassius): **A cell opens as a drawer that pushes straight out** along its own normal and reveals a tray with a seed packet.
- 2026-12-06 (Cassius): **Each mirror hex carries a species glyph and a number,** etched or frosted.
- 2026-12-06 (Cassius): **Materials:** polished stainless mirror hexes, a graphite powder-coated truss, and the #poetic lime accent only on the NFC ring and the etched glyphs and numbers.
- 2026-12-06 (Cassius): **No vending engineering.** Rear housings are simple boxes; all material is front-loaded. A physical model (laser cut + PLA) comes later.
- 2026-12-06 (Cassius): **Workflow:** Claude and Gemini share this repo. AGENTS.md is the shared ruleset, HANDOFF.md the baton.
- 2026-12-06 (Claude, assumed, for Cassius to confirm): focal length 1600 mm, so a person at about 1.2–1.5 m sees an upright, enlarged reflection (they stand inside the focal length). NFC hex center at 1150 mm (within the accessible reach band). Dish tipped back 8° so its axis points up toward eye height.
- 2026-12-06 ~00:10 (Cassius, after seeing v01): **"I don't want it to look like that."** The form becomes a **rectangular frame filled with a concave field of many hexagonal cells**, like the MAGIC dish outline. Replaces the 19-hex flower.
  - **Edges:** hexes clipped flush to the frame; edge partials are fixed mirror panels, not drawers.
  - **Cells:** about 180 mm across flats (v02 built: 38 drawer cells + 40 edge panels + the NFC hex).
  - **Frame:** portrait, about 1.3 × 1.5 m opening, bottom about 0.4 m off the ground, top about 1.9 m, on the exposed truss with legs. NFC stays at 1150 mm.
- 2026-12-06 ~00:20 (Cassius, on v02): **"Make it slimmer and make the cells smaller, like a standing mirror but 1.5× bigger."** v03 reads this as:
  - opening 0.9 × 2.4 m (a 0.6 × 1.6 m full-length mirror × 1.5), 0.1 m off the ground, leaning back 8°;
  - 120 mm cells (v03 built: 136 drawers + 36 edge panels + NFC);
  - a slim profile: the curve is stronger across the width (focal 1300) than along the height (focal 6000), so the corners come 99 mm forward and the frame is 120 mm deep;
  - NFC in the centre-line cell nearest 1150 mm (built at 1091 mm).
- 2026-12-07 (Cassius, on v03): **"Good, now make it human height, vending machine height."** v04: 1818 mm tall (a standard vending machine is about 72 in / 1830 mm), frame opening 959 × 1661 mm, 129 mm cells sized so the frame cuts through hex centres (clean half-hexes, no slivers). 84 drawers + 28 edge half-cells + NFC (at 1185 mm, inside the 1220 mm forward-reach limit). Standing-mirror lean, slim frame and curvature carried over from v03.
- 2026-12-07 (Cassius, design Q&A after v04, "I'm not seeing what I like"):
  - **Aesthetic:** tech-ish, sterile. **Character:** a monolith, still built from hexagons.
  - **Pods:** each one a visible dimple. **Light:** a subtle seam glow around every pod; the selected pod flashes green.
  - **Body:** matte lime (pink and white were the other candidates). **Edge:** a light slab edge that the structural frame will later "take over like organic growth"; v05 keeps the edge clean.
  - **Legs:** two thin blades. **Stance:** keep the 8° lean.
  - **Later element:** creatures as extensions of the structure onto the frame.
  - Follows from this: the etched glyphs and numbers turn frosted white (the lime moved to the body). The truss is removed (monolith); the back is closed.
- 2026-12-07 (Cassius, on v05): **"The frame is supposed to be much more structural on purpose. I like the truss-based structure and space frames."** SUPERSEDES the v05 solid rim and blade legs:
  - a **space frame that "grows"** past the panel edges (heavier at the lower left, tapering to nothing toward the top);
  - a **thin lime pod panel** held inside it;
  - the **structure is lime**, the same as the body;
  - it rises from a **low space-frame footing**, which replaces the blades.
- 2026-12-07 (Cassius): **Thinner panel: yes.** Growth amount: **Claude's recommendation** (it climbs the left side to about 60% of the height, 2 cells wide at the base; the right side only roots, 1 cell low). **Rhino .3dm files stay local** (gitignored); versions rebuild from the scripts.
