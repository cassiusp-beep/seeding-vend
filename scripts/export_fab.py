# SEEDING Vend, Option B: fabrication export (Rhino side). Cassius 2026-12-09: "fabricate option b ... as big as possible
# without running out of filament"; wood PLA for the oak, silver PLA for the rest, paper for the coloured reveal, the
# engraved name left empty. Every number comes from params.json "fab".
#
# Run in Rhino 8, in ONE exec scope right after the B build (it reuses the build's globals: text_solids, dish_outline,
# a_prism, at, FP, A, y_ff, z_txt, x_o, mg, zb, open_tags ...):
#   VEND_REPO = r"<repo>"; VEND_VARIANT = "B"; VEND_FAB = True; exec(open(VEND_REPO + "/scripts/build_vend.py").read())
#   exec(open(VEND_REPO + "/scripts/export_fab.py").read())
# It writes raw, full-size-positioned, scaled meshes + data to scripts/out/fab_raw/ (overwritten each run: intermediate).
# Then run   python3 scripts/fab_post.py   for the unions, the leaf mat, the paper PDF, the checks and the versioned files.
#
# Parts (Cassius's words next to what carries them out):
#   "wood" (oak)                     -> p1 cabinet (face + sides + rim, printed upright), p2 back (printed flat), p3 leaf mat
#   "silver"                         -> p4 dish insert, p5 open drawer + pouch, p6 base channel, p7 reveal sleeve
#   "printer paper ... interior"     -> the reveal facets, unrolled into bands (data only here; the PDF is made in fab_post)
#   "text ... leave it empty"        -> the name is cut (by the build, fab mode) to fab.name_depth_mm and left open;
#                                       no glyphs/numbers are exported. "enlarge the vending machine line" -> fab.name_line_scale
#   "printed leaf mat, no stems"     -> leaf positions only (the mat is a height field made in fab_post); no stems, no blooms

import json, os, math, struct

FB = P["fab"]
S = float(FB["model_scale"])
FIT = FB["fit_mm"]
RAW = os.path.join(REPO, "scripts", "out", "fab_raw")
if not os.path.isdir(RAW):
    os.makedirs(RAW)
for fn in os.listdir(RAW):                     # clear this script's own outputs (fab_post keeps presets/slices here too)
    if fn.endswith(".stl") or fn == "fab_data.json":
        os.remove(os.path.join(RAW, fn))

def full(mm):
    """Printed mm -> full-size model mm."""
    return mm / S

def objs_on(layer, prefix, skip_open=False):
    li = doc.Layers.FindByFullPath(layer, -1)
    if li < 0:
        raise RuntimeError("fab: no layer " + layer)
    out = []
    for o in doc.Objects.FindByLayer(doc.Layers[li]) or []:
        nm = o.Attributes.Name or ""
        if not nm.startswith(prefix):
            continue
        if skip_open and nm[:5] in open_tags:
            continue
        out.append(o)
    if not out:
        raise RuntimeError("fab: nothing on {0} named {1}*".format(layer, prefix))
    return out

def breps_on(layer, prefix, skip_open=False):
    return [(o.Attributes.Name, o.Geometry.DuplicateBrep()) for o in objs_on(layer, prefix, skip_open)]

def bb_of(items):
    bb = G.BoundingBox.Empty
    for _, b in items:
        bb.Union(b.GetBoundingBox(True))
    return bb

def wbox_(x0, x1, y0, y1, z0_, z1_, what):
    return solid(G.Box(G.Plane.WorldXY, G.Interval(x0, x1), G.Interval(y0, y1), G.Interval(z0_, z1_)).ToBrep(), what)

PARTS = {}   # part -> list of (name, brep), full-size coordinates
def put_part(part, name, b):
    if b is None or not b.IsValid:
        raise RuntimeError("fab: invalid brep for " + part + "/" + name)
    if not b.IsSolid:
        raise RuntimeError("fab: open brep for " + part + "/" + name)
    PARTS.setdefault(part, []).append((name, b))

REPORT = {"scale": S, "scale_label": FB["scale_label"], "version": P["option_b"]["version"], "notes": []}

# ================================================================ p1 cabinet (wood) and p2 back (wood)
back_frame = breps_on("VEND::Box", "back_frame")
bbf = bb_of(back_frame)
rim = breps_on("VEND::Box", "roof_rim")[0][1]
rim_bb = rim.GetBoundingBox(True)
back_zone = wbox_(bbf.Min.X, bbf.Max.X, bbf.Min.Y, rim_bb.Max.Y + 5.0, rim_bb.Min.Z - 1.0, rim_bb.Max.Z + 1.0, "rim back zone")
rim_back = inter(rim, back_zone, "rim: back segment")
rim_cab = diff(rim, [back_zone], "rim: cabinet segment")

# the name was cut by the build in fab mode (printed depth, model-only line sizes); here only its outlines are taken
face = breps_on("VEND::Box", "face_panel")[0][1]
ndf = full(FB["name_depth_mm"])
name_cut, name_lines = [], []
if not FAB_MODE:
    raise RuntimeError("fab: run the build with VEND_FAB = True first (the name is cut at the printed depth and size there)")
for (txt, h, dz) in NAME_LINES:
    tpl = G.Plane(P3(0, y_ff, z_txt + dz), VX, VZ)
    cs = text_solids(txt, tpl, h, -ndf, 0.5, OB["name_font"], 2 * x_o - 2 * mg, OB["name_bold"])
    name_cut += cs
    # letter outlines on the face plane, printed mm (x, z), for the stroke-width check in fab_post
    cut_pl = G.Plane(P3(0, y_ff + 0.05, 0), VX, VZ)
    loops = []
    for c in cs:
        ok, crvs, pts = G.Intersect.Intersection.BrepPlane(c, cut_pl, TOL)
        if not ok or not crvs:
            raise RuntimeError("fab: no outline for a letter of " + txt)
        for cv in G.Curve.JoinCurves(crvs, TOL):
            pl_ = cv.ToPolyline(0.02 / S, 0.05, 0.05 / S, 0)
            if pl_ is None:
                raise RuntimeError("fab: letter outline did not convert: " + txt)
            loops.append([[p.X * S, p.Z * S] for p in pl_.ToPolyline()])
    name_lines.append({"text": txt, "h_full": h, "loops": loops, "n_solids": len(cs)})
REPORT["name_depth_full_mm"] = ndf

# the reveal sleeve behind the face slab is hidden (paper inside, cabinet outside): it prints in silver as p7, flat on
# its front edge, so the wood cabinet needs no support under it (with it, wood came to 312 g against 260 g usable)
slab_zone = wbox_(-5000, 5000, -5000, y_fb, -5000, 5000, "face slab zone")
put_part("p1_cabinet", "face_slab", inter(face, slab_zone, "fab: face slab"))
put_part("p7_sleeve", "reveal_sleeve", diff(face, [slab_zone], "fab: reveal sleeve behind the face"))
put_part("p1_cabinet", "roof_rim_cab", rim_cab)
for pre in ("sideL_", "sideR_"):
    for nm, b in breps_on("VEND::Box", pre):
        put_part("p1_cabinet", nm, b)
for nm, b in breps_on("VEND::BoxPanel", "side"):
    keep = wbox_(-5000, 5000, -5000, bbf.Min.Y - full(FIT["glue"]), -5000, 5000, "front of the back frame")
    put_part("p1_cabinet", nm, inter(b, keep, "side backing stops at the back frame"))

put_part("p2_back", "roof_rim_back", rim_back)
for pre in ("back_frame", "door_", "rear_kick"):
    for nm, b in breps_on("VEND::Box", pre):
        put_part("p2_back", nm, b)
for nm, b in breps_on("VEND::BoxPanel", "door_backing"):
    put_part("p2_back", nm, b)
for pre in ("door_hinge", "door_lock_rose", "cable_gland"):
    for nm, b in breps_on("VEND::Drawers", pre):
        put_part("p2_back", nm, b)
# an inner skin so the back prints flat on its inside face (frames, door and backing start at different depths)
p2_bb = bb_of(PARTS["p2_back"])
side_bk = bb_of(breps_on("VEND::BoxPanel", "sideR_backing"))
xi_skin = min(side_bk.Min.X, abs(bbf.Min.X)) - full(FIT["slip"])  # stays inside the side backings
y_sk0 = p2_bb.Min.Y
put_part("p2_back", "inner_skin", wbox_(-xi_skin, xi_skin, y_sk0, bbf.Min.Y + 0.5, bbf.Min.Z, bbf.Max.Z, "back inner skin"))

# ================================================================ p4 dish insert (silver)
cells_fab = []
for lay in ("VEND::Mirror", "VEND::DarkAlu", "VEND::MidAlu", "VEND::SteelAlu", "VEND::NFC"):
    for nm, b in breps_on(lay, "", skip_open=True):
        bbp = b.GetBoundingBox(FP)            # plane coordinates: X = u, Y = v, Z = w (along A, toward the viewer)
        cells_fab.append((nm, b, bbp))
DFB = FB["dish"]
w_pf = min(c[2].Min.Z for c in cells_fab) - 1.0                 # front of the back plate: just behind the deepest cell
tp = full(DFB["plate_t_mm"])
plate = a_prism(dish_outline(P["field"]["gap_mm"] / 2.0 + 0.5), w_pf - tp, w_pf, "fab dish plate")   # hexes grown to touch
put_part("p4_dish", "back_plate", plate)
flat_post = P["field"]["cell_flat_mm"] - 2.0 * full(DFB["post_inset_mm"])
for nm, b, bbp in cells_fab:
    put_part("p4_dish", nm, b)
    uc, vc = bbp.Center.X, bbp.Center.Y
    put_part("p4_dish", nm + "_post", prism(G.Plane(at(FP, uc, vc, 0), X, U), flat_post, w_pf - 0.5, bbp.Min.Z + 0.75, nm + " post"))

# ================================================================ p5 open drawer + pouch (silver)
# the drawer stands out of its hex by the demo travel; in the print it runs back to the plate front and is glued there
dr = breps_on("VEND::Drawers", "pod39_drawer")[0][1]
dbb = dr.GetBoundingBox(FP)
mir39 = breps_on("VEND::Mirror", "pod39")
mbb = mir39[0][1].GetBoundingBox(FP)
ucd, vcd = mbb.Center.X, mbb.Center.Y                    # the mirror face is a true hex: its centre is the cell centre
dflat = P["cell"]["drawer_flat_mm"]
dw = full(FB["drawer"]["wall_mm"])
dpl = G.Plane(at(FP, ucd, vcd, 0), X, U)
w_d0, w_d1 = w_pf + full(FIT["glue"]), max(dbb.Max.Z, mbb.Min.Z + 0.5)
d_out = prism(dpl, dflat, w_d0, w_d1, "fab drawer outer")
# open-top trough between the drawer's vertical side walls (a pointy-top hex has vertical flats at u = +/- flat/2)
d_in = box(FP, ucd - dflat / 2.0 + dw, ucd + dflat / 2.0 - dw, vcd, vcd + 300.0, w_d0 + dw, w_d1 - dw,
           "fab drawer trough (open top)")
put_part("p5_drawer", "drawer_tray", diff(d_out, [d_in], "fab drawer tray"))
for nm, b in mir39:
    put_part("p5_drawer", nm, b)
put_part("p5_drawer", "pouch", breps_on("VEND::Pouch", "pod39_pouch")[0][1])   # thickened to the min wall in fab_post

# ================================================================ p6 base channel (silver) with a locating lip and leg collars
bc = breps_on("VEND::SteelBase", "base_channel")[0][1]
bcb = bc.GetBoundingBox(True)
z_oak = zb                                                        # the oak's underside
base = wbox_(bcb.Min.X, bcb.Max.X, bcb.Min.Y, bcb.Max.Y, bcb.Min.Z, z_oak, "fab base")
side_fr = bb_of(breps_on("VEND::Box", "sideR_frame"))
xi_in = side_fr.Min.X                                             # inside face of the side frames
y_in0 = y_fb                                                      # back of the face slab
y_in1 = min(bbf.Min.Y, y_sk0)                                    # front of the back panel (its inner skin)
BS = FB["base"]
sl, lw, lh = full(FIT["slip"]), full(BS["lip_w_mm"]), full(BS["lip_h_mm"])
lip_o = wbox_(-xi_in + sl, xi_in - sl, y_in0 + sl, y_in1 - sl, z_oak - 0.5, z_oak + lh, "lip outer")
lip_i = wbox_(-xi_in + sl + lw, xi_in - sl - lw, y_in0 + sl + lw, y_in1 - sl - lw, z_oak - 1.0, z_oak + lh + 1.0, "lip inner")
put_part("p6_base", "base_plate", base)
put_part("p6_base", "lip", diff(lip_o, [lip_i], "base lip"))

# legs: from the base top up to the dish plate's lower edge, on its mid-plane
plate_bb = plate.GetBoundingBox(True)
lx = DFB["leg_x_frac"] * W2
lgx, lgy = full(DFB["leg_mm"][0]), full(DFB["leg_mm"][1])
legs = []
def plate_bottom(x):
    """Lowest point of the plate's mid-plane above this x, probing up the slab's own 'up' direction U."""
    wm = w_pf - tp / 2.0
    ln = G.LineCurve(at(FP, x, -3000.0, wm), at(FP, x, 3000.0, wm))
    ok, oc, hits = G.Intersect.Intersection.CurveBrep(ln, plate, TOL)
    if not ok or not hits:
        raise RuntimeError("fab: leg at x={0:.0f} misses the dish plate".format(x))
    return min(hits, key=lambda h: h.Z)
for sx in (-1, 1):
    pb_ = plate_bottom(sx * lx)
    yc = pb_.Y
    z_leg_top = pb_.Z + full(DFB["leg_into_plate_mm"])
    # the leg stands on the base (printed with it); fab_post trims its top to the plate's edge, so the dish rests on it
    put_part("p6_base", "leg_{0}".format(sx),
             wbox_(sx * lx - lgx / 2.0, sx * lx + lgx / 2.0, yc - lgy / 2.0, yc + lgy / 2.0, z_oak - 0.5, z_leg_top, "leg"))
    legs.append((sx * lx, yc))

# ================================================================ meshes (scaled to printed mm, assembly position kept)
MP = Rhino.Geometry.MeshingParameters()
MP.Tolerance = full(FB["mesh_tol_mm"])
MP.MinimumTolerance = 0.0
MP.RelativeTolerance = 0.0
MP.JaggedSeams = False
MP.SimplePlanes = True
MP.RefineGrid = True
MP.GridAngle = math.radians(8.0)
SC = G.Transform.Scale(G.Point3d.Origin, S)

def write_stl(path, meshes):
    tri = []
    for m in meshes:
        m.Faces.ConvertQuadsToTriangles()
        v = m.Vertices
        for f in m.Faces:
            tri.append((v[f.A], v[f.B], v[f.C]))
    with open(path, "wb") as fh:
        fh.write(b"\0" * 80)
        fh.write(struct.pack("<I", len(tri)))
        for a, b, c in tri:
            fh.write(struct.pack("<12fH", 0.0, 0.0, 0.0, a.X, a.Y, a.Z, b.X, b.Y, b.Z, c.X, c.Y, c.Z, 0))
    return len(tri)

part_info = {}
for part, items in sorted(PARTS.items()):
    open_, ntri = [], 0
    for idx, (nm, b) in enumerate(items):
        ms = G.Mesh.CreateFromBrep(b, MP)
        if not ms:
            raise RuntimeError("fab: mesh failed " + nm)
        m = G.Mesh()
        for x in ms:
            m.Append(x)
        m.Vertices.CombineIdentical(True, True)
        m.Weld(math.pi)
        m.Transform(SC)
        if not m.IsClosed:
            open_.append(nm)
        # one STL per solid: touching solids in one file would weld into a non-manifold body
        ntri += write_stl(os.path.join(RAW, "{0}__{1:03d}__{2}.stl".format(part, idx, nm)), [m])
    part_info[part] = {"shells": len(items), "triangles": ntri, "open_shells": open_}
REPORT["parts"] = part_info

# ================================================================ data for fab_post: reveal facets, pollinators, leaves, name
fac = []
for o in objs_on("VEND::Reveal", "reveal_facet"):
    k = int(o.Attributes.Name[len("reveal_facet"):])
    b = o.Geometry
    # the two big wall faces of the liner strip are parallel to A; the visible one is nearer the dish axis
    walls = []
    for f in b.Faces:
        amp = G.AreaMassProperties.Compute(f)
        ok, uu, vv = f.ClosestPoint(amp.Centroid)
        if abs(f.NormalAt(uu, vv) * A) < 0.2:
            walls.append((amp.Area, amp.Centroid, f))
    walls = sorted(walls, key=lambda t: -t[0])[:2]
    if len(walls) < 2 or walls[1][0] < 0.5 * walls[0][0]:
        raise RuntimeError("fab: liner strip without two wall faces: " + o.Attributes.Name)
    def axis_dist(pt):
        q = pt - FP.Origin
        return math.hypot(q * X, q * U)
    best = min(walls, key=lambda t: axis_dist(t[1]))
    best = (best[0], best[2])
    loop = best[1].OuterLoop.To3dCurve().ToPolyline(0.05, 0.05, 0.5, 0)
    col = o.Attributes.ObjectColor
    fac.append({"k": k, "hex": "#{0:02X}{1:02X}{2:02X}".format(int(col.R), int(col.G), int(col.B)),
                "pts": [[p.X * S, p.Y * S, p.Z * S] for p in loop.ToPolyline()]})
pol = []
for o in objs_on("VEND::Pollinator", "pollinator_"):
    b = o.Geometry
    f = max(b.Faces, key=lambda ff: G.AreaMassProperties.Compute(ff).Area)
    loops = []
    for lp in f.Loops:
        pl_ = lp.To3dCurve().ToPolyline(0.05, 0.05, 0.3, 0)
        loops.append([[p.X * S, p.Y * S, p.Z * S] for p in pl_.ToPolyline()])
    col = o.Attributes.ObjectColor
    pol.append({"name": o.Attributes.Name, "hex": "#{0:02X}{1:02X}{2:02X}".format(int(col.R), int(col.G), int(col.B)), "loops": loops})
leaves = []
for o in objs_on("VEND::Leaf", ""):
    bb = o.Geometry.GetBoundingBox(True)
    ms = G.Mesh.CreateFromBrep(o.Geometry, Rhino.Geometry.MeshingParameters.FastRenderMesh)
    vs = [v for m in ms for v in m.Vertices]
    n = float(len(vs))
    mx = sum(v.X for v in vs) / n
    my = sum(v.Y for v in vs) / n
    sxx = sum((v.X - mx) ** 2 for v in vs) / n
    syy = sum((v.Y - my) ** 2 for v in vs) / n
    sxy = sum((v.X - mx) * (v.Y - my) for v in vs) / n
    ang = 0.5 * math.atan2(2 * sxy, sxx - syy)
    ca, sa = math.cos(ang), math.sin(ang)
    al = [(v.X - mx) * ca + (v.Y - my) * sa for v in vs]
    ac = [-(v.X - mx) * sa + (v.Y - my) * ca for v in vs]
    leaves.append([mx * S, my * S, bb.Max.Z * S, ang, (max(al) - min(al)) * S / 2.0, (max(ac) - min(ac)) * S / 2.0])
soil = breps_on("VEND::Soil", "roof_soil")[0][1].GetBoundingBox(True)
rim_hole = {"x": (x_o - OB["roof"]["rim_t_mm"]) * S, "y0": (y_ff + OB["roof"]["rim_t_mm"]) * S,
            "y1": (bbf.Max.Y - OB["roof"]["rim_t_mm"]) * S}

data = {
    "S": S, "A": [A.X, A.Y, A.Z], "X": [X.X, X.Y, X.Z], "U": [U.X, U.Y, U.Z], "C": [C.X * S, C.Y * S, C.Z * S],
    "facets": sorted(fac, key=lambda f: f["k"]), "pollinators": pol, "leaves": leaves,
    "soil": {"x0": soil.Min.X * S, "x1": soil.Max.X * S, "y0": soil.Min.Y * S, "y1": soil.Max.Y * S,
             "z0": soil.Min.Z * S, "z1": soil.Max.Z * S},
    "rim_hole": rim_hole, "rim_top_z": rim_bb.Max.Z * S,
    "name_lines": name_lines,
    "legs": [[x * S, y * S] for x, y in legs],
    "z_oak": z_oak * S,
    "back_axis": {"y_out": bbf.Max.Y * S},
    "report": REPORT,
}
with open(os.path.join(RAW, "fab_data.json"), "w") as fh:
    json.dump(data, fh)
print("fab export: " + ", ".join("{0} {1} shells{2}".format(p, i["shells"], " OPEN:" + ",".join(i["open_shells"]) if i["open_shells"] else "")
                                for p, i in sorted(part_info.items())))
print("fab data: {0} facets, {1} pollinators, {2} leaves, {3} name lines".format(len(fac), len(pol), len(leaves), len(name_lines)))
