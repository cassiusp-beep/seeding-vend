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

## 2026-12-06: Offered only round hex-ring layouts; the lead reference has a rectangular outline
- **Who:** Claude
- **What:** my first questions offered 19 or 37 hexes in rings around the center. v01 was built as a round hex flower.
- **The truth:** the MAGIC dish on page 4, and Cassius's intent, is a rectangular frame filled with many hexes.
- **Harm:** one full modelling and review round (v01) spent on a form Cassius rejected ("I don't want it to look like that").
- **Caught by:** Cassius, on seeing v01 in the Rhino viewport.
- **Rule added:** before offering form options, list the lead reference's silhouette (outline shape, proportion, count) and make at least one option match it. Added to AGENTS.md ground rule 5.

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
