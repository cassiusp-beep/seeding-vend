# v46b review findings: status in v47b

Written 2026-12-07 by Claude (MISTAKES rule: list every open finding before the next capture). Checks quoted from the v47b build report.

## Fixed in v47b
| Finding (reviewer) | How | Check |
|---|---|---|
| Side splits into triangle + rectangle (critic 1) | Upright box: the sides are plain rectangles with a full frame | geometry rebuilt |
| Flat plank cap ignores lean (critic 2) | Box is upright now. Planted roof with an oak rim, 6 mm chamfer and a rear scupper | built |
| Ledge at the plinth crease (critic 3) | No plinth (Cassius) | built |
| Door: no shut line, exposed hinges (critic 4, antislop 7) | Framed door, 3 mm gap, face 4 mm inside the frame; knuckle hinges in the gap; lock centred on the door stile, sizes in params | builder raises if the lock rose is wider than the stile |
| Conduit invisible (critic 5, antislop 7) | Cable gland on the solid rear kick, conduit drops to the ground behind | visible in rear view |
| Rebate too fine for 1:4 (critic 6) | Rebate dropped; the reveal gives the shadow line. Clearance 4 → 6 mm (1.5 mm at 1:4) | params |
| Oak reads as one MDF board (critic adj 1) | Face cut into 62 mm staves with 3×2 mm joints; 3 mm chamfer on the front corners | 12 staves (report) |
| Loud black vent (critic adj 2) | No plinth, no front vent | built |
| Feet like furniture glides (critic adj 3, antislop 7) | Recessed steel base channel, 15 mm shadow gap | built |
| Burnt text raised and Helvetica (critic adj 4, gq 12) | Cut 1 mm into the face with a charred floor; Avenir Next | captured close-up: all letters, reads correctly |
| Bottom of the opening lost in dark (critic adj 5) | The reveal wall now frames the whole opening | needs review |
| Cyan card in the sky (gq 1) | sky_reflection_panel removed | rear view |
| Glyph 12-cycle (antislop 2) | Seeded layout: no neighbour repeats, ring-2 repeats kept low | species counts 5–7 each (report) |
| Fern is not a seed plant (antislop 4) | Swapped for Lacy phacelia, new "curl" glyph (Cassius) | params |
| Packet pokes above drawer lip (gq 3) | Packet sunk 26 mm into the well; builder raises if its top passes the lip; species glyph printed on it | build passed the check |
| Face/side coplanar overlap (gq 4) | Sides start behind the face; the face owns the front | rebuilt |
| Light leaks / cell collisions at the bottom (gq 5) | Reveal ends 8 mm behind every cell, following the dish curve | clash check: 0 of 275 outer-ring and open-drawer parts touch the face |
| Uneven gap round the opening (gq 6) | Opening and reveal are extruded along the dish axis, so the gap is constant | clash check |
| Lock straddles the stile (gq 7) | See door | |
| Slat wedge with no slat (gq 10) | Rectangular panels; slats overlap the frame 0.5 mm | rebuilt |
| Backing reads as plastic (gq 11) | Backing is a darker oiled-oak tone (#A58560) | material |
| Hard-coded hardware sizes (antislop 11) | Moved to option_b.door, cable_gland_mm, standoff_mm; `rear_depth_w_mm` renamed `barrel_rear_w_mm` | params |
| Figure collides with the dish in the side view (antislop 5) | Figure moved to 500 mm+ in front of the face | params |
| Crops: cap and feet cut, empty ground (antislop 10, gq 14) | Views reframed; "Front_Reflection" renamed "Front" | captures |

## Carried open (Cassius: "fix geometry first", raytraced set later)
- The mirror reflects nothing; no cast shadows; grid in reflections (antislop 1, gq 2, 13). Needs a raytraced render with a sky image.
- Oak grain texture, cap speckle (gq 9, critic adj 1 texture part).
- Pill figure and lollipop trees; no campus cue (antislop 5).
- No matched-angle side-by-side with the Figma reference (gq 6).
- Lower dark cells have no job (antislop 9). This is a concept question for Cassius; the gradient is locked.
- Second line "VENDING MACHINE" is filler (antislop 8). Cassius's copy: ask him.
- Small oak-edge radii on slats and posts (gq points 2). Only the face corners and the roof rim are chamfered.
- Height: v48b sinks the tray (Cassius). Oak and rim 1880, tray floor 1835, flower tops 2079 (Rhino bounding box, build report). Against "about 1.8 m": reported to Cassius.
- Option A has none of these fixes yet, except the shared ones (glyphs, phacelia, packet, sky card).

## v48b (2026-12-07): small fixes after Cassius approved the v47b look
- Fixed: rear door centred, with the missing back post restored (wrong skip_edges index); conduit inside the box; scupper spout at the rear-right corner; tray sunk (rim flush at 1880).
- Still open: the packet in drawer 39 is boxed in by the drawer body and shows only as a dark slot, so the drawer's packet presentation needs a redesign. Antislop v48b findings 3–9 are queued for the next fix pass.
