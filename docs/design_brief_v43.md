# v43: what it's built on, and what would make it better

Written 2026-12-07 by Claude, in answer to the four messages you queued in Antigravity. Pictures: `renders/v43_side_by_side.jpg` (v43 next to the reference board) and `renders/v43_front_reflection.png`.

**Status: v43 is not finished.** Antislop was never run on it. When I ran it today it **failed**. This brief is a diagnosis.

## 1. The references v43 works from

| Reference (Figma p4) | What v43 takes from it | Where v43 drifts from it |
|---|---|---|
| **MAGIC telescope**, with your comment *"outside material reflective so people know that at the end of the day, it's all about them and nature"* | A concave dish of small tiles, with one odd tile (the green NFC). | The tiles render as a grey wash. Nobody sees themselves or the trees in them. **This is the concept, and v43 misses it.** |
| **MAGIC structure** | Structural on purpose, with X-braced lattice. | In MAGIC, the dish is held from behind by its own ribs and arch. In v43, the dish **sits on top of** a tower. X-bracing belongs; the problem is placement and hierarchy. |
| **Your bush decisions** (v07–v19: "a bush, not a tree", "the mirror rises from the bush", left-side climb) | Not much. | The growth is gone. What's left is a near-symmetric tower plus one butterfly stalk. That loses the "and nature" half of the concept. |
| **JWST hex mirror** | Hex cells, silver against dark. | The cells' dark side walls show, so the field reads as separate prisms, not one surface. |
| **#poetic** | Lime on the NFC ring, drawer 39, pins and wing veins only. | Holds well. |
| **Sci-fi vending bot / drawer cutaway** | Drawer 39 slides out with a packet. | Holds, but the packet is blank. |

## 2. What would improve it, ranked

1. **Material and environment together: make the mirror a mirror.**
   - Use a true chrome tile material, a raytraced render, and something worth reflecting: a sky image, real trees and a real figure.
   - Chrome reflecting a white void renders as grey as it does now.
   - **Risk to test first:** each hex is dished and tilted, so the reflection will be a broken mosaic of the viewer, not one image. I'd render one test frame with a person 1.2 m away before promising "you see yourself".
   - The lower dark-to-mirror gradient stays (it's locked), read as smoked mirror.
2. **Lattice: grow the bush back, behind and below the dish.**
   - Keep it a branching space frame: several stems from one asymmetric crown, heavier and climbing on the left.
   - The stems' upper members turn into ribs that follow the dish curve and hold it from behind, the way MAGIC is held.
   - This replaces the tower read and brings back "nature".
   - *Not* a single trunk: that's a tree, which you rejected.
3. **The edge regressed.**
   - The code now drops every partial hex (`build_vend.py`, field loop: any cell less than 99.9% inside the rectangle is skipped).
   - So the outline zigzags, with no half-hex edge panels and no rim.
   - Your v02–v04 and v17 decisions (frame cuts through hex centres, clean half-hexes, dark graphite rim) aren't met.
   - The dish curve also drifted, from the locked 700/2800 mm to 600/2400 mm.
   - Both are geometry fixes to make before any restyle.
4. **The dish reads as a stack of prisms.** Hide the side walls behind one continuous backing that follows the curve, and tighten seams to one 2–3 mm dark line.
5. **Design the rear.** 54 identical pucks on a black slab is the view from every path behind it. Let barrel depth follow the curve, and let the bush members run into the pattern.
6. **Glyphs.**
   - The assignment already stops neighbours matching, but each pick starts at `(index × 5) mod 12`, so the order is near-cyclic: the same flower shows at 01/13/25/49.
   - Fix: a seeded shuffle across the whole field.
   - Glyphs and numbers are also dark grey and barely legible. v05 made them frosted white; recheck once the tiles are chrome.
7. **Small items:**
   - Sign: drop the stray "/" (`params.json` says `CXP SEEDING / ADVENTURE`). Align it to one hex row, centred on a seam junction. The size stays locked.
   - Butterflies: keep them on the right edge (locked), but give them a real perch and a slight wing fold.
   - The puck at the base has no stated job.
   - The drawer-39 packet needs its species printed on it.

## 3. Your question: material, or the look of the lattice?

**Both, material first.** The mirror is the idea, and right now it isn't there. The lattice is a close second, because the lost bush is the "nature" half of the same sentence.

## 4. One conflict to settle

You chose today to keep the frame behind and below the dish. CLAUDE.md rule 5 still says "never remove front-crawling growth from the panel face". Should I change rule 5 to match? Or do you want a little growth to come round onto the lower-left front?

## 5. Option B (wooden lattice box)

The same dish is set in a pale-oak orthogonal lattice box, with a thin oak bezel, an 80 mm margin and a plinth to the ground (your choices today). It is a separate branch (`v44b`); v43 stays intact. It knowingly sets aside the v19 Westworld gunmetal palette, the "tech-ish, sterile" aesthetic and the space-frame bush. It's an alternative to compare, not a replacement.
