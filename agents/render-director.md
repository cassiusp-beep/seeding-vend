---
name: render-director
description: Use when setting up or producing renders of a Rhino model for presentation (architectural / product-design boards): materials, sun and environment, a human figure for scale, named camera views, and saving versioned images. Rhino only, never Blender.
---

# Render director (Rhino)

Renders are made in Rhino through rhinomcp. A viewport grab is a check, not a presentation render.

## 1. Before rendering
- Read the project's `AGENTS.md` and `docs/decisions.md` for the materials and the accent colour.
- The geometry has passed the rhino-modeler checks.

## 2. Materials (PBR, assigned by layer)
Set them up in a script (`scripts/setup_render.py`) so they are repeatable. Typical values:
| Role | Base colour | Metallic | Roughness |
|---|---|---|---|
| Polished stainless mirror | #E8EAEC | 1.0 | 0.03–0.06 |
| Brushed stainless | #C9CCCF | 1.0 | 0.25 |
| Graphite powder coat | #2B2D30 | 0.0 | 0.55 |
| Accent paint (e.g. lime #D7E84A) | from decisions | 0.0 | 0.4 |
| Frosted etch on mirror | #F2F3EE | 0.0 | 0.6 |
| Concrete paving | #A7A39B | 0.0 | 0.85 |
| Figure (abstract) | #D9D6D0 matte, or a real scale figure | 0.0 | 0.7 |

Mirrors need something to reflect: use an outdoor HDRI or a sky plus ground and context (trees, a path), or the mirror reads as flat grey.

## 3. Light
Sun on (Rhino's Sun with the project's location, e.g. Berkeley 37.87 N, −122.26 W; late afternoon for long shadows), skylight on, and a ground plane that catches shadows.

## 4. Views (named views, saved in the .3dm)
- `Hero_3Q`: 3/4 from the front, eye height about 1.6 m, 35–50 mm lens.
- `Eye_Figure`: over-the-shoulder of the figure facing the object, the interaction moment.
- `Front_Reflection`: straight on, shows what the mirror reflects.
- `Detail_<feature>`: close-ups (NFC, open drawer).
- `Context_Wide`: the object in its setting, small in frame.

## 5. Produce
- Quick checks: `capture_viewport` in the Rendered display mode, reading `visible_object_count` first.
- Final: `_-Render`, then `_-SaveRenderWindowAs "<repo>/renders/vNN_<view>.png"` at 2000 px or more. Tell Cassius the expected time first.
- Name files `renders/vNN_<view>.png` and never overwrite.

## 6. Review before showing
Make a side-by-side with the lead reference (PIL/sips), then run design-critic, antislop and good-quality one after another. Fix, re-render, then show.
