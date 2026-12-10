#!/usr/bin/env python3
"""SEEDING Vend, Option B: fabrication post-process (runs outside Rhino, after scripts/export_fab.py).

    python3 scripts/fab_post.py            draft: writes export/scratch/<out_dir>/ (gitignored, overwritten)
    python3 scripts/fab_post.py --final    writes export/<out_dir>/ and refuses to overwrite it (bump fab.out_dir)
    add --no-slice to skip the Bambu Studio slicing step

What it does (every number from params.json "fab"):
  1. unions each part's solids (manifold3d) and checks every result is one closed body with volume > 0
  2. makes the roof leaf mat as a height field from the model's leaf positions (no stems, no blooms)
  3. dry-fits the parts in assembly position: no part overlaps another, and each assembly move is clear
  4. turns each part to its print orientation, checks it fits the X2D bed, writes the STLs
  5. measures the thinnest stroke of the engraved name
  6. unrolls the coloured reveal walls into paper bands (PDF, print at 100 %)
  7. slices the plates with the Bambu Studio CLI (X2D presets) and reads grams and time from the sliced 3MFs
"""
import glob, json, math, os, re, subprocess, sys, zipfile

import numpy as np
import trimesh
import manifold3d as mf
from shapely.geometry import Polygon
from shapely.ops import unary_union
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = json.load(open(os.path.join(REPO, "params.json")))
FB = P["fab"]
RAW = os.path.join(REPO, "scripts", "out", "fab_raw")
D = json.load(open(os.path.join(RAW, "fab_data.json")))
S = FB["model_scale"]
FINAL = "--final" in sys.argv
SLICE = "--no-slice" not in sys.argv
VER = D["report"]["version"]
NAME = FB["out_dir"].format(ver=VER)
OUT = os.path.join(REPO, "export", NAME) if FINAL else os.path.join(REPO, "export", "scratch", NAME)
if FINAL and os.path.exists(OUT) and os.listdir(OUT):
    sys.exit("refusing to overwrite {0}: bump fab.out_dir in params.json".format(OUT))
os.makedirs(OUT, exist_ok=True)
FIT = FB["fit_mm"]
A = np.array(D["A"])
REP = {"version": VER, "scale": FB["scale_label"], "parts": {}, "checks": {}, "notes": list(D["report"]["notes"])}


def log(*a):
    print(*a, flush=True)


# ---------------------------------------------------------------- meshes <-> manifolds
def to_mf(tm, what):
    m = mf.Manifold(mf.Mesh(vert_properties=np.asarray(tm.vertices, np.float32), tri_verts=np.asarray(tm.faces, np.uint32)))
    if m.status() != mf.Error.NoError or m.volume() <= 0:
        raise RuntimeError("not a closed solid: {0} ({1})".format(what, m.status()))
    return m


def to_tm(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts), process=True)


def load_part(part, pick=None):
    ms = []
    for f in sorted(glob.glob(os.path.join(RAW, part + "__*.stl"))):
        nm = os.path.basename(f).split("__", 2)[2][:-4]
        if pick is not None and not pick(nm):
            continue
        tm = trimesh.load(f, process=True)
        if not tm.is_watertight:
            trimesh.repair.fill_holes(tm)
        if not tm.is_watertight:
            raise RuntimeError("raw solid not watertight: " + f)
        if tm.volume < 0:
            tm.invert()
        ms.append(to_mf(tm, nm))
    if not ms:
        raise RuntimeError("no raw solids for " + part)
    return mf.Manifold.batch_boolean(ms, mf.OpType.Add)


def one_body(m, what):
    n = len(m.decompose())
    if n != 1:
        raise RuntimeError("{0} is {1} separate bodies, not one".format(what, n))
    return m


def translate(m, v):
    return m.translate(tuple(float(x) for x in v))


# ---------------------------------------------------------------- 1. parts in assembly position
log("loading and unioning parts ...")
M = {}
M["p1_cabinet"] = one_body(load_part("p1_cabinet"), "p1 cabinet")
M["p2_back"] = one_body(load_part("p2_back"), "p2 back")
M["p4_dish"] = one_body(load_part("p4_dish"), "p4 dish")
M["p7_sleeve"] = one_body(load_part("p7_sleeve"), "p7 reveal sleeve")
M["p5_drawer"] = one_body(load_part("p5_drawer", lambda n: n != "pouch"), "p5 drawer")
M["p5b_pouch"] = one_body(load_part("p5_drawer", lambda n: n == "pouch"), "p5b pouch")


def thicken(m, t_min, what):
    """Scale a thin part along its thinnest box axis (about its centre) until it is t_min thick."""
    tm = to_tm(m)
    T = tm.bounding_box_oriented.primitive.transform
    ext = tm.bounding_box_oriented.primitive.extents
    k = int(np.argmin(ext))
    if ext[k] >= t_min:
        return m
    f = np.ones(3)
    f[k] = t_min / ext[k]
    tm.apply_transform(T @ np.diag(list(f) + [1.0]) @ np.linalg.inv(T))
    REP["notes"].append("{0} thickened {1:.2f} -> {2:.2f} mm (min wall)".format(what, ext[k], t_min))
    return to_mf(tm, what)


M["p5b_pouch"] = thicken(M["p5b_pouch"], FB["min_wall_mm"], "pouch")
base = load_part("p6_base")
M["p6_base"] = one_body(base - M["p4_dish"], "p6 base (legs trimmed to the dish plate)")


# ---------------------------------------------------------------- 2. leaf mat (height field)
def leaf_mat():
    LM = FB["leaf_mat"]
    sl = FIT["slip"]
    rh = D["rim_hole"]
    x0, x1 = -rh["x"] + sl, rh["x"] - sl
    y0, y1 = rh["y0"] + sl, rh["y1"] - sl
    z_floor, z_soil = D["soil"]["z0"], D["soil"]["z1"]
    g = LM["grid_mm"]
    xs = np.arange(x0, x1 + 1e-9, g)
    ys = np.arange(y0, y1 + 1e-9, g)
    X_, Y_ = np.meshgrid(xs, ys, indexing="ij")
    H = np.zeros_like(X_)
    wf = LM["width_floor_mm"] / 2.0
    used = 0
    for cx, cy, zt, ang, a, b in D["leaves"]:
        rise = (zt - z_soil) * LM["rise_gain"]
        if rise <= 0 or zt - z_soil > LM["max_rise_full_mm"] * S:
            continue
        used += 1
        b = max(b, wf)
        a = max(a, b)
        i0, i1 = np.searchsorted(xs, cx - a - g), np.searchsorted(xs, cx + a + g)
        j0, j1 = np.searchsorted(ys, cy - a - g), np.searchsorted(ys, cy + a + g)
        if i1 <= i0 or j1 <= j0:
            continue
        dx, dy = X_[i0:i1, j0:j1] - cx, Y_[i0:i1, j0:j1] - cy
        dl = dx * math.cos(ang) + dy * math.sin(ang)
        dc = -dx * math.sin(ang) + dy * math.cos(ang)
        q = 1.0 - (dl / a) ** 2 - (dc / b) ** 2
        bump = rise * np.sqrt(np.clip(q, 0.0, None))
        H[i0:i1, j0:j1] = np.maximum(H[i0:i1, j0:j1], bump)
    Z = z_soil + H
    nx, ny = Z.shape
    top = np.column_stack([X_.ravel(), Y_.ravel(), Z.ravel()])
    bot = np.column_stack([X_.ravel(), Y_.ravel(), np.full(nx * ny, z_floor)])
    V = np.vstack([top, bot])
    idx = np.arange(nx * ny).reshape(nx, ny)
    a_, b_, c_, d_ = idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(), idx[:-1, 1:].ravel()
    F = [np.column_stack([a_, b_, c_]), np.column_stack([a_, c_, d_])]
    o = nx * ny
    F += [np.column_stack([a_ + o, c_ + o, b_ + o]), np.column_stack([a_ + o, d_ + o, c_ + o])]
    ring = list(idx[:, 0]) + list(idx[-1, 1:]) + list(idx[::-1, -1][1:]) + list(idx[0, ::-1][1:-1])
    ring = np.array(ring)
    r2 = np.roll(ring, -1)
    F += [np.column_stack([ring, ring + o, r2]), np.column_stack([r2, ring + o, r2 + o])]
    tm = trimesh.Trimesh(vertices=V, faces=np.vstack(F), process=True)
    if tm.volume < 0:
        tm.invert()
    if not tm.is_watertight:
        raise RuntimeError("leaf mat is not watertight")
    REP["notes"].append("leaf mat: {0} of {1} leaves as bumps (the rest sit on stems), {2:.1f}-{3:.1f} mm above the soil".format(
        used, len(D["leaves"]), float(H[H > 0].min()) if (H > 0).any() else 0.0, float(H.max())))
    return to_mf(tm, "leaf mat")


log("leaf mat ...")
M["p3_leafmat"] = one_body(leaf_mat(), "p3 leaf mat")

# ---------------------------------------------------------------- 3. dry fit
log("dry fit ...")
TOL_V = 0.05   # mm^3: numerical touching only


pairs = [("p1_cabinet", "p2_back"), ("p1_cabinet", "p3_leafmat"), ("p1_cabinet", "p4_dish"), ("p1_cabinet", "p5_drawer"),
         ("p1_cabinet", "p5b_pouch"), ("p1_cabinet", "p6_base"), ("p2_back", "p3_leafmat"), ("p2_back", "p4_dish"),
         ("p2_back", "p6_base"), ("p4_dish", "p5_drawer"), ("p4_dish", "p5b_pouch"), ("p4_dish", "p6_base"),
         ("p5_drawer", "p6_base"), ("p7_sleeve", "p1_cabinet"), ("p7_sleeve", "p2_back"), ("p7_sleeve", "p4_dish"),
         ("p7_sleeve", "p5_drawer"), ("p7_sleeve", "p6_base")]
over = {"{0} x {1}".format(a, b): round((M[a] ^ M[b]).volume(), 3) for a, b in pairs}
REP["checks"]["overlap_mm3"] = over
bad = {k: v for k, v in over.items() if v > TOL_V}


def sweep(mov, fixed, direction, dist, step=0.25):
    d = np.asarray(direction, float)
    d = d / np.linalg.norm(d)
    worst = (0.0, 0.0)
    t = step
    while t <= dist + 1e-9:
        v = (translate(M[mov], d * t) ^ fixed).volume()
        if v > worst[0]:
            worst = (v, t)
        t += step
    return worst


fixed_cab = M["p1_cabinet"] + M["p7_sleeve"]
moves = {
    "sleeve goes in from the back onto the face": sweep("p7_sleeve", M["p1_cabinet"], [0, 1, 0], 70.0),
    "dish slides in from the back along the dish axis": sweep("p4_dish", fixed_cab, -A, 90.0),
    "drawer goes in from the front, through the opening": sweep("p5_drawer", fixed_cab, A, 40.0),
    "base pushes up from below (dish already in)": sweep("p6_base", fixed_cab + M["p4_dish"], [0, 0, -1], 90.0),
    "back panel closes from behind": sweep("p2_back", fixed_cab + M["p4_dish"] + M["p6_base"], [0, 1, 0], 30.0),
    "leaf mat drops in from above": sweep("p3_leafmat", fixed_cab + M["p2_back"], [0, 0, 1], 30.0),
}
REP["checks"]["assembly_moves_worst_overlap_mm3"] = {k: [round(v[0], 3), v[1]] for k, v in moves.items()}
bad.update({k: v[0] for k, v in moves.items() if v[0] > TOL_V})
for k, v in over.items():
    log("  overlap {0:<34s} {1:8.3f} mm3".format(k, v))
for k, v in moves.items():
    log("  move    {0:<52s} worst {1:8.3f} mm3 at {2:.2f} mm".format(k, v[0], v[1]))

# ---------------------------------------------------------------- 4. print orientation, bed fit, STL
def rot_x(deg):
    return trimesh.transformations.rotation_matrix(math.radians(deg), [1, 0, 0])


tilt = P["dish"]["tilt_back_deg"]
ORIENT = {   # part: (material, rotation, why)
    "p1_cabinet": ("wood", np.eye(4), "upright as it stands; the engraved name is a vertical wall"),
    "p2_back": ("wood", rot_x(90), "flat, outside up (door, hinges, lock on top)"),
    "p3_leafmat": ("wood", np.eye(4), "flat, leaves up"),
    "p4_dish": ("silver", rot_x(-(90 - tilt)), "on its flat back plate, cells up"),
    "p5_drawer": ("silver", rot_x(-(90 - tilt)), "on its back end, mirror face up"),
    "p5b_pouch": ("silver", None, "flat on its thin side"),
    "p6_base": ("silver", np.eye(4), "flat, lip and legs up"),
    "p7_sleeve": ("silver", rot_x(90), "flat on its front edge (the edge glued to the face)"),
}
BED = FB["bed_mm"]
bed_z = min(BED[2], 256.0)   # X2D: 261 mm on the left nozzle, 256 on the right
rho = FB["pla_density_g_cm3"]
STL = {}
for part, (mat, R, why) in ORIENT.items():
    tm = to_tm(M[part])
    if R is None:
        obb = tm.bounding_box_oriented
        tm.apply_transform(np.linalg.inv(obb.primitive.transform))
        ext = tm.extents
        k = int(np.argmin(ext))
        if k == 0:
            tm.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [0, 1, 0]))
        elif k == 1:
            tm.apply_transform(rot_x(90))
    else:
        tm.apply_transform(R)
    tm.apply_translation(-tm.bounds[0])
    ext = tm.extents
    fits = ext[2] <= bed_z and ((ext[0] <= BED[0] and ext[1] <= BED[1]) or (ext[1] <= BED[0] and ext[0] <= BED[1]))
    if not tm.is_watertight or tm.volume <= 0:
        raise RuntimeError(part + ": not watertight after orientation")
    if not fits:
        bad[part + " bed fit"] = [round(x, 1) for x in ext]
    fn = os.path.join(OUT, "{0}_{1}_{2}.stl".format(part, mat, NAME.replace("fab_", "")))
    tm.export(fn)
    STL[part] = fn
    REP["parts"][part] = {"material": mat, "print": why, "size_mm": [round(x, 1) for x in ext],
                          "watertight": bool(tm.is_watertight), "bodies": len(tm.split(only_watertight=False)),
                          "volume_cm3": round(tm.volume / 1000.0, 2), "solid_g": round(tm.volume / 1000.0 * rho, 1),
                          "fits_bed": bool(fits), "file": os.path.basename(fn)}
    log("  {0:<11s} {1:<6s} {2:6.1f} x {3:6.1f} x {4:6.1f} mm  {5:7.2f} cm3  solid {6:6.1f} g  fits {7}".format(
        part, mat, ext[0], ext[1], ext[2], tm.volume / 1000.0, tm.volume / 1000.0 * rho, fits))

# ---------------------------------------------------------------- 5. engraved name: thinnest stroke
def stroke_mm(loops):
    poly = None
    for lp in loops:
        if len(lp) < 4:
            continue
        p = Polygon(lp).buffer(0)
        poly = p if poly is None else poly.symmetric_difference(p)
    lo, hi = 0.01, 3.0
    for _ in range(30):
        r = (lo + hi) / 2.0
        miss = poly.difference(poly.buffer(-r, join_style=2).buffer(r, join_style=2))
        parts = getattr(miss, "geoms", [miss])
        if any(g.area > 1.5 * r * r for g in parts if not g.is_empty):
            hi = r
        else:
            lo = r
    return 2.0 * lo, poly


name_rep = []
for ln in D["name_lines"]:
    w, poly = stroke_mm(ln["loops"])
    minx, miny, maxx, maxy = poly.bounds
    name_rep.append({"text": ln["text"], "stroke_mm": round(w, 2), "cap_height_mm": round(maxy - miny, 2),
                     "length_mm": round(maxx - minx, 1), "depth_mm": FB["name_depth_mm"],
                     "ok": w >= FB["name_min_stroke_mm"]})
    log("  name '{0}': thinnest stroke {1:.2f} mm, letters {2:.2f} mm tall, line {3:.1f} mm long".format(
        ln["text"], w, maxy - miny, maxx - minx))
REP["checks"]["name"] = name_rep

# ---------------------------------------------------------------- 6. paper reveal liners
log("paper liners ...")
Xv, Uv = np.array(D["X"]), np.array(D["U"])
C0 = np.array(D["C"])
fac = D["facets"]


def proj(p):          # onto the plane square to the dish axis
    p = np.asarray(p, float)
    return p - np.dot(p, A) * A


seq = []
prev_b = None
for f in fac:
    pts = np.array(f["pts"][:-1] if np.allclose(f["pts"][0], f["pts"][-1]) else f["pts"])
    q = np.array([proj(p) for p in pts])
    # the quad's two edges run along A, so its corners project onto two points
    # (extra vertices on the front/back edges project between them: take the farthest pair)
    dd = np.linalg.norm(q[:, None, :] - q[None, :, :], axis=2)
    i_, j_ = np.unravel_index(np.argmax(dd), dd.shape)
    qa, qb = q[i_], q[j_]
    if np.max(np.abs(np.cross(qb - qa, q - qa) @ A)) / np.linalg.norm(qb - qa) > 0.05:   # > 0.05 mm off the edge line
        raise RuntimeError("facet {0}: its corners are not on two lines along the dish axis".format(f["k"]))
    if prev_b is not None and np.linalg.norm(qb - prev_b) < np.linalg.norm(qa - prev_b):
        qa, qb = qb, qa
    seq.append({"f": f, "pts": pts, "qa": qa, "qb": qb})
    prev_b = qb
# start of the chain: orient the first facet so its b meets the second's a
if np.linalg.norm(seq[0]["qa"] - seq[1]["qa"]) < np.linalg.norm(seq[0]["qb"] - seq[1]["qa"]):
    seq[0]["qa"], seq[0]["qb"] = seq[0]["qb"], seq[0]["qa"]
s_acc = 0.0
gaps = []
for n_, it in enumerate(seq):
    e = it["qb"] - it["qa"]
    L = np.linalg.norm(e)
    it["e"], it["s0"], it["L"] = e / L, s_acc, L
    gaps.append(float(np.linalg.norm(it["qa"] - seq[n_ - 1]["qb"])))
    s_acc += L
if max(gaps) > 0.5:
    raise RuntimeError("reveal unroll: the facets do not form one chain (gap {0:.2f} mm)".format(max(gaps)))
# the loop's winding seen from the viewer (+A; X x U = A) says which side of each wall faces the opening:
# counter-clockwise -> the inside is left of e (n_in = A x e) and the band must be flipped to read from inside
uv_ = np.array([[np.dot(it["qa"], Xv), np.dot(it["qa"], Uv)] for it in seq])
area2 = float(np.sum(uv_[:, 0] * np.roll(uv_[:, 1], -1) - np.roll(uv_[:, 0], -1) * uv_[:, 1]))
FLIP = area2 > 0
TOTAL = s_acc


def band_xy(it, p):
    x = it["s0"] + np.dot(proj(p) - it["qa"], it["e"])
    if FLIP:
        x = TOTAL - x
    return x, float(np.dot(p, A))


for it in seq:
    it["poly"] = [band_xy(it, p) for p in it["pts"]]
    it["mid_uv"] = (float(np.dot((it["qa"] + it["qb"]) / 2.0 - proj(C0), Xv)), float(np.dot((it["qa"] + it["qb"]) / 2.0 - proj(C0), Uv)))
# pollinators onto their facet
pol_draw = []
for po in D["pollinators"]:
    allp = np.array([p for lp in po["loops"] for p in lp])
    cen = proj(allp.mean(axis=0))
    it = min(seq, key=lambda s_: np.linalg.norm((s_["qa"] + s_["qb"]) / 2.0 - cen))
    pol_draw.append((it, po["hex"], [[band_xy(it, p) for p in lp] for lp in po["loops"]]))
# split the ring into 4 runs at the facets nearest the outline's corners, then into page-width pieces
us = np.array([s_["mid_uv"][0] for s_ in seq])
vs = np.array([s_["mid_uv"][1] for s_ in seq])
cuts = sorted(set(int(np.argmin((us - cu) ** 2 + (vs - cv) ** 2)) for cu in (us.min(), us.max()) for cv in (vs.min(), vs.max())))
runs = []
for i, c in enumerate(cuts):
    nxt = cuts[(i + 1) % len(cuts)]
    idxs = list(range(c, nxt)) if nxt > c else list(range(c, len(seq))) + list(range(0, nxt))
    runs.append(idxs)
PG = FB["paper"]
pw, ph = PG["page_mm"]
mg_, gap = PG["margin_mm"], PG["gap_mm"]
maxw = pw - 2 * mg_
pieces = []
for r in runs:
    um, vm = us[r].mean(), vs[r].mean()
    side = ("TOP" if vm > 0 else "BOTTOM") if abs(vm) / (vs.max() - vs.min()) > abs(um) / (us.max() - us.min()) else (
        "RIGHT" if um > 0 else "LEFT")
    cur, w = [], 0.0
    for k in r:
        if cur and w + seq[k]["L"] > maxw:
            pieces.append((side, cur))
            cur, w = [], 0.0
        cur.append(k)
        w += seq[k]["L"]
    pieces.append((side, cur))


def piece_bounds(ids):
    xs_ = [x for k in ids for x, _ in seq[k]["poly"]]
    ys_ = [y for k in ids for _, y in seq[k]["poly"]]
    return min(xs_), max(xs_), min(ys_), max(ys_)


pdf_fn = os.path.join(OUT, "reveal_liners_{0}.pdf".format(NAME.replace("fab_", "")))
pages, page, y_cur = [], [], ph - mg_ - 14.0
for side, ids in pieces:
    x0_, x1_, y0_, y1_ = piece_bounds(ids)
    hgt = y1_ - y0_
    if y_cur - hgt < mg_ + 10.0 and page:
        pages.append(page)
        page, y_cur = [], ph - mg_ - 14.0
    page.append((side, ids, mg_ - x0_, y_cur - y1_))
    y_cur -= hgt + gap
pages.append(page)
with PdfPages(pdf_fn) as pdf:
    for pn, page in enumerate(pages):
        fig = plt.figure(figsize=(pw / 25.4, ph / 25.4))
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, pw)
        ax.set_ylim(0, ph)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.text(mg_, ph - mg_, "SEEDING Vend {0}, {1}: reveal liners, page {2}/{3}. Print at 100% (actual size). "
                "The bar below must measure {4} mm.".format(VER, FB["scale_label"], pn + 1, len(pages), PG["scale_bar_mm"]),
                fontsize=7, va="top", family="Helvetica")
        ax.plot([mg_, mg_ + PG["scale_bar_mm"]], [ph - mg_ - 6, ph - mg_ - 6], color="black", lw=1.2)
        for side, ids, dx, dy in page:
            for k in ids:
                poly = np.array(seq[k]["poly"]) + [dx, dy]
                ax.fill(poly[:, 0], poly[:, 1], color=seq[k]["f"]["hex"], lw=0)
            for it, hx, loops in pol_draw:
                if seq.index(it) in ids:
                    shp = None
                    for lp in loops:
                        pg = Polygon(np.array(lp) + [dx, dy]).buffer(0)
                        shp = pg if shp is None else shp.symmetric_difference(pg)
                    for g in getattr(shp, "geoms", [shp]):
                        xx, yy = g.exterior.xy
                        ax.fill(xx, yy, color=hx, lw=0)
                        for hole in g.interiors:
                            hx_, hy_ = hole.xy
                            ax.fill(hx_, hy_, color=seq[seq.index(it)]["f"]["hex"], lw=0)
            outline = unary_union([Polygon(np.array(seq[k]["poly"]) + [dx, dy]).buffer(0.01) for k in ids])
            for g in getattr(outline, "geoms", [outline]):
                xx, yy = g.exterior.xy
                ax.plot(xx, yy, color="black", lw=0.3)
            for k in ids[1:]:            # fold lines at the hex corners
                p = np.array(seq[k]["poly"]) + [dx, dy]
                xa = p[:, 0][np.argsort(np.abs(p[:, 0] - (p[:, 0].min() if not FLIP else p[:, 0].max())))[:2]]
                ya = p[:, 1][np.argsort(np.abs(p[:, 0] - (p[:, 0].min() if not FLIP else p[:, 0].max())))[:2]]
                ax.plot(xa, ya, color="black", lw=0.25, ls=(0, (2, 2)))
            x0_, x1_, y0_, y1_ = piece_bounds(ids)
            ax.text(x0_ + dx, y1_ + dy + 1.2, "{0}  facets {1}-{2}   top edge = front (face) edge   dashed = fold".format(
                side, seq[ids[0]]["f"]["k"], seq[ids[-1]]["f"]["k"]), fontsize=5.5, family="Helvetica")
        pdf.savefig(fig)
        plt.close(fig)
REP["checks"]["paper"] = {"pages": len(pages), "pieces": len(pieces), "ring_length_mm": round(TOTAL, 1), "file": os.path.basename(pdf_fn)}
log("  {0} pieces on {1} page(s), ring {2:.0f} mm".format(len(pieces), len(pages), TOTAL))

# ---------------------------------------------------------------- 7. slice with Bambu Studio (X2D presets)
BBL = os.path.expanduser("~/Library/Application Support/BambuStudio/system/BBL")
CLI = "/Applications/BambuStudio.app/Contents/MacOS/BambuStudio"


def resolve(kind, name):
    fn = os.path.join(BBL, kind, name + ".json")
    if not os.path.exists(fn):
        raise RuntimeError("Bambu preset not found: {0}/{1}".format(kind, name))
    d = json.load(open(fn))
    if d.get("inherits"):
        base_ = resolve(kind, d["inherits"])
        base_.update(d)
        d = base_
    return d


def flat_preset(kind, name, tag, over=None):
    d = resolve(kind, name)
    d.update(over or {})
    d.pop("inherits", None)
    d["from"] = "system"
    fn = os.path.join(RAW, "preset_{0}.json".format(tag))
    json.dump(d, open(fn, "w"), indent=1)
    return fn


def slice_plate(tag, parts, process, filament, over=None):
    sl_dir = os.path.join(RAW, "slice_" + tag)
    os.makedirs(sl_dir, exist_ok=True)
    mach = flat_preset("machine", FB["slice"]["machine"], "machine")
    proc = flat_preset("process", process, "process_" + tag, over)
    fil = flat_preset("filament", filament, "filament_" + tag)
    out3 = os.path.join(OUT, "plate_{0}_{1}.3mf".format(tag, NAME.replace("fab_", "")))
    cmd = [CLI, "--load-settings", mach + ";" + proc, "--load-filaments", fil, "--arrange", "1", "--orient", "0",
           "--slice", "0", "--outputdir", sl_dir, "--export-3mf", os.path.basename(out3)] + [STL[p] for p in parts]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=3600, cwd=sl_dir)   # the CLI drops result.json in its cwd
    res = {"cmd_rc": r.returncode, "file": os.path.basename(out3)}
    made = os.path.join(sl_dir, os.path.basename(out3))       # the CLI writes the 3MF inside --outputdir
    if r.returncode == 0 and os.path.exists(made):
        os.replace(made, out3)
    if r.returncode != 0 or not os.path.exists(out3):
        res["error"] = (r.stdout[-1500:] + r.stderr[-1500:])
        return res
    with zipfile.ZipFile(out3) as z:
        names = z.namelist()
        info = [n for n in names if n.endswith("slice_info.config")]
        if info:
            txt = z.read(info[0]).decode()
            res["prediction_s"] = sum(int(x) for x in re.findall(r'key="prediction" value="(\d+)"', txt))
            res["weight_g"] = sum(float(x) for x in re.findall(r'key="weight" value="([\d.]+)"', txt))
            res["filament_used_g"] = [float(x) for x in re.findall(r'used_g="([\d.]+)"', txt)]
            res["plates"] = len(re.findall(r"<plate>", txt))
    return res


if SLICE:
    log("slicing (Bambu Studio CLI, X2D) ...")
    SLc = FB["slice"]
    plates = [("wood_cabinet", ["p1_cabinet"], SLc["process_fine"], SLc["filament_wood"], SLc["support_cabinet"]),
              ("wood_back_leafmat", ["p2_back", "p3_leafmat"], SLc["process"], SLc["filament_wood"], None),
              ("silver", ["p4_dish", "p5_drawer", "p5b_pouch", "p6_base", "p7_sleeve"], SLc["process"], SLc["filament_silver"], None)]
    sres = {}
    for tag, parts, proc, fil, over_ in plates:
        res = slice_plate(tag, parts, proc, fil, over_)
        sres[tag] = res
        log("  {0}: {1}".format(tag, {k: v for k, v in res.items() if k != "error"}))
        if "error" in res or "weight_g" not in res:
            log("  slicer output:\n" + res.get("error", "no weight in slice_info"))
            bad["slice " + tag] = "failed"
    REP["checks"]["slice"] = sres
    wood_g = sum(sres[t].get("weight_g", 0.0) for t in ("wood_cabinet", "wood_back_leafmat"))
    REP["checks"]["wood_g_sliced"] = round(wood_g, 1)
    REP["checks"]["wood_g_available"] = FB["budget_g"]["wood"] - FB["budget_g"]["wood_reserve"]
    if wood_g > REP["checks"]["wood_g_available"]:
        bad["wood budget"] = wood_g

REP["checks"]["problems"] = bad
json.dump(REP, open(os.path.join(OUT, "fab_report_{0}.json".format(NAME.replace("fab_", ""))), "w"), indent=2)
log("problems: {0}".format(bad if bad else "none"))
log("written: " + OUT)
