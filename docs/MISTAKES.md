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
