# SEEDING Vend: parametric build for Rhino 8.
# Reads ../params.json and rebuilds everything on the VEND:: and CONTEXT:: layers.
# Run in Rhino:  exec(open(r"<repo>/scripts/build_vend.py").read())
# Units mm, Z up, the front of the machine faces -Y.
# Works in both IronPython 2 and CPython 3 (no f-strings).

import json, math, os
import Rhino
import Rhino.Geometry as G
import System

DEFAULT_REPO = r"/Users/cassiuspalacio/Documents/Simsarian Final Design"
try:
    REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
except NameError:
    REPO = globals().get("VEND_REPO", DEFAULT_REPO)

P = json.load(open(os.path.join(REPO, "params.json")))
doc = Rhino.RhinoDoc.ActiveDoc
if doc is None:
    raise RuntimeError("No active Rhino document. Open a new millimetre document first.")
if doc.ModelUnitSystem != Rhino.UnitSystem.Millimeters:
    raise RuntimeError("Document units must be millimetres, found {0}".format(doc.ModelUnitSystem))
TOL = doc.ModelAbsoluteTolerance
ATOL = doc.ModelAngleToleranceRadians
SQ3 = math.sqrt(3.0)


# ---------------------------------------------------------------- layers
def hexcolor(h):
    h = h.lstrip("#")
    return System.Drawing.Color.FromArgb(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

M = P["materials"]
LAYERS = [
    ("VEND::Mirror", M["mirror"]), ("VEND::Etch", M["lime"]), ("VEND::NFC", M["graphite"]),
    ("VEND::Drawers", "#8A8D91"), ("VEND::Housings", M["graphite"]), ("VEND::Truss", M["graphite"]),
    ("VEND::Base", M["graphite"]), ("CONTEXT::Figure", M["figure"]), ("CONTEXT::Ground", M["ground"]),
]

def ensure_layer(path, color):
    idx = doc.Layers.FindByFullPath(path, -1)
    if idx >= 0:
        return idx
    parent_name, child_name = path.split("::")
    pidx = doc.Layers.FindByFullPath(parent_name, -1)
    if pidx < 0:
        pl = Rhino.DocObjects.Layer()
        pl.Name = parent_name
        pidx = doc.Layers.Add(pl)
    lay = Rhino.DocObjects.Layer()
    lay.Name = child_name
    lay.ParentLayerId = doc.Layers[pidx].Id
    lay.Color = hexcolor(color)
    return doc.Layers.Add(lay)

LIDX = {}
for path, col in LAYERS:
    LIDX[path] = ensure_layer(path, col)
    for o in doc.Objects.FindByLayer(doc.Layers[LIDX[path]]) or []:
        doc.Objects.Delete(o, True)

def add(geo, layer, name, user=None):
    a = Rhino.DocObjects.ObjectAttributes()
    a.LayerIndex = LIDX[layer]
    a.Name = name
    if user:
        for k in user:
            a.SetUserString(k, str(user[k]))
    if isinstance(geo, G.Brep):
        gid = doc.Objects.AddBrep(geo, a)
    else:
        gid = doc.Objects.Add(geo, a)
    if gid == System.Guid.Empty:
        raise RuntimeError("Failed to add " + name)
    return gid


# ---------------------------------------------------------------- helpers
def need(result, what):
    if result is None or len(result) == 0:
        raise RuntimeError("Geometry failed: " + what)
    return result

def solid(b, what):
    if b is None:
        raise RuntimeError("Null brep: " + what)
    if b.IsSolid and b.SolidOrientation == G.BrepSolidOrientation.Inward:
        b.Flip()
    return b

def diff(a, cutters, what):
    r = need(G.Brep.CreateBooleanDifference([a], cutters, TOL), what)
    if len(r) != 1:
        r = sorted(r, key=lambda b: -b.GetVolume())
    return r[0]

def union(breps, what):
    r = need(G.Brep.CreateBooleanUnion(breps, TOL), what)
    return r[0] if len(r) == 1 else r

def at(plane, u, v, w=0.0):
    return plane.Origin + plane.XAxis * u + plane.YAxis * v + plane.ZAxis * w

def hex_curve(plane, flat, w=0.0):
    rc = flat / SQ3
    pts = [at(plane, rc * math.cos(math.radians(90 + 60 * k)), rc * math.sin(math.radians(90 + 60 * k)), w)
           for k in range(7)]
    return G.PolylineCurve(pts)

def prism(plane, flat, w0, w1, what):
    crv = hex_curve(plane, flat, w0)
    srf = G.Surface.CreateExtrusion(crv, plane.ZAxis * (w1 - w0))
    b = srf.ToBrep().CapPlanarHoles(TOL)
    return solid(b, what)

def box(plane, u0, u1, v0, v1, w0, w1, what):
    pl = G.Plane(plane)
    bx = G.Box(pl, G.Interval(u0, u1), G.Interval(v0, v1), G.Interval(w0, w1))
    return solid(bx.ToBrep(), what)

def planar(curves, what):
    return list(need(G.Brep.CreatePlanarBreps(curves, TOL), what))

def pipe(a, b, d, what):
    r = need(G.Brep.CreatePipe(G.LineCurve(a, b), d / 2.0, False, G.PipeCapMode.Round, True, TOL, ATOL), what)
    return r[0]

def sub_plane(plane, u, v, w):
    return G.Plane(at(plane, u, v, w), plane.XAxis, plane.YAxis)


# ---------------------------------------------------------------- dish frame
D = P["dish"]
t = math.radians(D["tilt_back_deg"])
A = G.Vector3d(0, -math.cos(t), math.sin(t))   # dish axis, toward the viewer and slightly up
X = G.Vector3d(1, 0, 0)                          # viewer's right
U = G.Vector3d.CrossProduct(A, X)                # dish "up", tipped back
C = G.Point3d(0, 0, D["center_z_mm"])
F = float(D["focal_length_mm"])

GR = P["grid"]
pitch = GR["cell_flat_mm"] + GR["gap_mm"]
DIRS = [(pitch * math.cos(math.radians(60 * i)), pitch * math.sin(math.radians(60 * i))) for i in range(6)]

def ring_cells(k):
    if k == 0:
        return [(0.0, 0.0)]
    out = []
    for i in range(6):
        cu, cv = k * DIRS[i][0], k * DIRS[i][1]
        su, sv = DIRS[(i + 1) % 6][0] - DIRS[i][0], DIRS[(i + 1) % 6][1] - DIRS[i][1]
        for j in range(k):
            out.append((cu + j * su, cv + j * sv))
    # clockwise from the top, as seen from the front
    out.sort(key=lambda p: (math.atan2(p[0], p[1]) + 2 * math.pi) % (2 * math.pi))
    return out

CELLS = []  # dicts: idx (0 = NFC), ring, u, v, plane
n_id = 0
for k in range(GR["rings"] + 1):
    for (pu, pv) in ring_cells(k):
        w = (pu * pu + pv * pv) / (4.0 * F)
        P0 = C + X * pu + U * pv + A * w
        nrm = X * (-pu / (2 * F)) + U * (-pv / (2 * F)) + A
        nrm.Unitize()
        xa = X - nrm * (X * nrm)
        xa.Unitize()
        ya = G.Vector3d.CrossProduct(nrm, xa)
        CELLS.append({"idx": n_id, "ring": k, "u": pu, "v": pv, "plane": G.Plane(P0, xa, ya)})
        n_id += 1


# ---------------------------------------------------------------- etch glyphs (2D, in tile plane)
def circ(pl, u, v, r):
    return G.Circle(sub_plane(pl, u, v, 0), r).ToNurbsCurve()

def ell(pl, u, v, r1, r2, ang):
    sp = sub_plane(pl, u, v, 0)
    sp.Rotate(ang, sp.ZAxis)
    return G.Ellipse(sp, r1, r2).ToNurbsCurve()

def bunion(curves):
    r = G.Curve.CreateBooleanUnion(curves, TOL)
    return list(r) if r else curves

def glyph(kind, pl, s):
    if kind == "cup4":      # poppy: four overlapping cupped petals
        return bunion([ell(pl, 0.2 * s * math.cos(a), 0.2 * s * math.sin(a), 0.26 * s, 0.17 * s, a)
                       for a in [math.radians(45 + 90 * i) for i in range(4)]])
    if kind == "spike":     # lupine: tapering stack of whorls
        return [ell(pl, 0, -0.38 * s + i * 0.19 * s, 0.17 * s * (1 - 0.15 * i), 0.07 * s, 0) for i in range(5)]
    if kind == "umbel":     # yarrow: flat-topped cluster
        pts = [(-0.3, 0.05), (0, 0.12), (0.3, 0.05), (-0.15, -0.12), (0.15, -0.12), (0, -0.33)]
        return [circ(pl, a * s, b * s, 0.11 * s) for (a, b) in pts]
    if kind == "fan4":      # clarkia: four fan petals
        return bunion([ell(pl, 0.22 * s * math.cos(a), 0.22 * s * math.sin(a), 0.24 * s, 0.13 * s, a)
                       for a in [math.radians(90 * i) for i in range(4)]] + [circ(pl, 0, 0, 0.1 * s)])
    if kind == "ray":       # tidy tips: disc plus rays
        return bunion([circ(pl, 0, 0, 0.15 * s)] +
                      [ell(pl, 0.3 * s * math.cos(a), 0.3 * s * math.sin(a), 0.16 * s, 0.05 * s, a)
                       for a in [math.radians(45 * i) for i in range(8)]])
    if kind == "star6":     # blue-eyed grass: six-point star
        pts = []
        for i in range(13):
            a = math.radians(90 + 30 * i)
            r = 0.45 * s if i % 2 == 0 else 0.2 * s
            pts.append(at(pl, r * math.cos(a), r * math.sin(a)))
        return [G.PolylineCurve(pts)]
    raise RuntimeError("Unknown glyph " + kind)

DS = doc.DimStyles.Current.Duplicate()
DS.TextHeight = P["etch"]["number_height_mm"]
try:
    DS.Font = Rhino.DocObjects.Font(P["etch"]["font"])
except Exception as e:
    print("font fallback (default font used): {0}".format(e))   # cosmetic only

def number_breps(text, pl):
    te = G.TextEntity.Create(text, pl, DS, False, 0, 0)
    te.Justification = G.TextJustification.MiddleCenter
    te.TextHeight = DS.TextHeight
    srfs = te.CreateSurfaces(DS, 1.0, 0.0)
    if srfs and len(srfs) > 0:
        return list(srfs)
    return planar(list(te.CreateCurves(DS, False, 1.0, 0.0)), "number " + text)


# ---------------------------------------------------------------- cells
CE = P["cell"]
ET = P["etch"]
rc_plate = GR["cell_flat_mm"] / SQ3
sag = D["cell_sag_mm"]
r_edge = rc_plate + 4.0
R_dish = (r_edge ** 2 + sag ** 2) / (2.0 * sag)

def dish_depth(r):
    """Height of the dished face at radius r from the tile centre (0 at the rim, -sag at the centre)."""
    return (R_dish - sag) - math.sqrt(R_dish ** 2 - r ** 2)

h_out = CE["housing_flat_outer_mm"]
h_in = h_out - 2 * CE["housing_wall_mm"]
hz0 = -CE["housing_front_setback_mm"]
hz1 = hz0 - CE["housing_depth_mm"]
thk = CE["mirror_thk_mm"]
species = P["species"]
open_ids = set(CE["open_demo_cells"])
built = {"mirror": [], "drawer": [], "etch": 0, "housing": 0}

for c in CELLS:
    pl = c["plane"]
    i = c["idx"]
    tag = "cell{0:02d}".format(i)

    # housing: fixed sleeve with a back cap
    hs = diff(prism(pl, h_out, hz1, hz0, "housing outer"),
              [prism(pl, h_in, hz1 + CE["housing_wall_mm"], hz0 + 1.0, "housing inner")], "housing " + tag)
    add(hs, "VEND::Housings", tag + "_housing")
    built["housing"] += 1

    if i == 0:
        # NFC hex: flat matte graphite plate with a lime ring and NFC arcs
        NF = P["nfc"]
        add(prism(pl, GR["cell_flat_mm"], -thk, 0, "nfc plate"), "VEND::NFC", "nfc_plate")
        rz = NF["raise_mm"]
        ring = planar([G.Circle(sub_plane(pl, 0, 0, rz), NF["ring_r_outer_mm"]).ToNurbsCurve(),
                       G.Circle(sub_plane(pl, 0, 0, rz), NF["ring_r_inner_mm"]).ToNurbsCurve()], "nfc ring")
        for b in ring:
            add(b, "VEND::Etch", "nfc_ring")
        for j, r in enumerate([16, 28, 40]):
            arc_pl = sub_plane(pl, -14, 0, rz)
            a_out = G.Arc(G.Circle(arc_pl, r + 2.5), G.Interval(-math.radians(45), math.radians(45))).ToNurbsCurve()
            a_in = G.Arc(G.Circle(arc_pl, r - 2.5), G.Interval(-math.radians(45), math.radians(45))).ToNurbsCurve()
            a_in.Reverse()
            band = G.Curve.JoinCurves([a_out, G.LineCurve(a_out.PointAtEnd, a_in.PointAtStart),
                                       a_in, G.LineCurve(a_in.PointAtEnd, a_out.PointAtStart)], TOL)
            for b in planar(list(band), "nfc arc"):
                add(b, "VEND::Etch", "nfc_arc{0}".format(j))
        continue

    sp = species[(i - 1) % len(species)]
    off = CE["drawer_travel_mm"] if i in open_ids else 0.0
    mp = G.Plane(pl)
    mp.Origin = pl.Origin + pl.ZAxis * off   # the moving frame of this drawer

    # mirror plate with a shallow dished face
    plate = prism(mp, GR["cell_flat_mm"], -thk, 0, "plate " + tag)
    sphere = G.Sphere(at(mp, 0, 0, R_dish - sag), R_dish).ToBrep()
    plate = diff(plate, [sphere], "dish " + tag)
    user = {"cell": i, "species": sp["name"], "latin": sp["latin"], "code": sp["code"]}
    built["mirror"].append(add(plate, "VEND::Mirror", tag + "_mirror", user))

    # drawer body with a tray pocket open to the top, plus a seed packet
    body = prism(mp, CE["drawer_flat_mm"], -thk - CE["drawer_depth_mm"], -thk + 1.0, "drawer " + tag)
    tr = CE["tray"]
    body = diff(body, [box(mp, -tr["half_width_mm"], tr["half_width_mm"], tr["y_from_mm"], 400,
                           tr["z_back_mm"], tr["z_front_mm"], "tray")], "tray " + tag)
    built["drawer"].append(add(body, "VEND::Drawers", tag + "_drawer", user))
    pk = CE["packet"]
    add(box(mp, -pk["w_mm"] / 2.0, pk["w_mm"] / 2.0, pk["y_from_mm"], pk["y_from_mm"] + pk["h_mm"],
            pk["z_mm"] - pk["t_mm"], pk["z_mm"], "packet"), "VEND::Drawers", tag + "_packet", user)

    # etched species glyph + number, sitting on the dished face
    gv, nv = ET["glyph_center_v_mm"], ET["number_center_v_mm"]
    gpl = sub_plane(mp, 0, gv, dish_depth(abs(gv)) + ET["raise_mm"])
    for b in planar(glyph(sp["glyph"], gpl, ET["glyph_size_mm"]), "glyph " + tag):
        add(b, "VEND::Etch", tag + "_glyph", user)
        built["etch"] += 1
    npl = sub_plane(mp, 0, nv, dish_depth(abs(nv)) + ET["raise_mm"])
    for b in number_breps("{0:02d}".format(i), npl):
        add(b, "VEND::Etch", tag + "_number", user)


# ---------------------------------------------------------------- truss
TR = P["truss"]
front = {}
rear = {}
for c in CELLS:
    pl = c["plane"]
    front[c["idx"]] = pl.Origin - pl.ZAxis * TR["front_node_offset_mm"]
    if c["ring"] <= TR["rear_rings"]:
        rear[c["idx"]] = pl.Origin - pl.ZAxis * TR["rear_node_offset_mm"]

def neighbours(a, b):
    return abs(math.hypot(a["u"] - b["u"], a["v"] - b["v"]) - pitch) < 1.0

edges = []
for a in CELLS:
    for b in CELLS:
        if a["idx"] < b["idx"] and neighbours(a, b):
            edges.append(("F", a["idx"], "F", b["idx"]))
            if a["idx"] in rear and b["idx"] in rear:
                edges.append(("R", a["idx"], "R", b["idx"]))
            if a["idx"] in rear and b["ring"] > a["ring"]:
                edges.append(("R", a["idx"], "F", b["idx"]))
            if b["idx"] in rear and a["ring"] > b["ring"]:
                edges.append(("R", b["idx"], "F", a["idx"]))
for i in rear:
    edges.append(("R", i, "F", i))

def node(kind, i):
    return front[i] if kind == "F" else rear[i]

tube_n = 0
for (ka, ia, kb, ib) in edges:
    add(pipe(node(ka, ia), node(kb, ib), TR["tube_d_mm"], "tube"), "VEND::Truss",
        "tube_{0}{1:02d}_{2}{3:02d}".format(ka, ia, kb, ib))
    tube_n += 1
for d, pts in (("F", front), ("R", rear)):
    for i in pts:
        add(G.Sphere(pts[i], TR["node_d_mm"] / 2.0).ToBrep(), "VEND::Truss", "node_{0}{1:02d}".format(d, i))

# legs: two splayed front legs from the lowest outer nodes, one rear leg from the rear centre node
BA = P["base"]
top_z = BA["plate_t_mm"] + BA["foot_pad_t_mm"]
outer = [c for c in CELLS if c["ring"] == GR["rings"]]
low = sorted(outer, key=lambda c: front[c["idx"]].Z)[:2]
feet = []
for c in low:
    s = 1 if front[c["idx"]].X > 0 else -1
    foot = G.Point3d(s * TR["front_leg_foot_x_mm"], TR["front_leg_foot_y_mm"], top_z)
    add(pipe(front[c["idx"]], foot, TR["leg_d_mm"], "front leg"), "VEND::Truss", "leg_front_{0}".format("R" if s > 0 else "L"))
    feet.append(foot)
rfoot = G.Point3d(0, TR["rear_leg_foot_y_mm"], top_z)
add(pipe(rear[0], rfoot, TR["leg_d_mm"], "rear leg"), "VEND::Truss", "leg_rear")
feet.append(rfoot)

# base plate and foot pads
cy = (min(f.Y for f in feet) + max(f.Y for f in feet)) / 2.0
bpl = G.Plane(G.Point3d(0, cy, 0), G.Vector3d.XAxis, G.Vector3d.YAxis)
add(box(bpl, -BA["plate_w_mm"] / 2.0, BA["plate_w_mm"] / 2.0, -BA["plate_d_mm"] / 2.0, BA["plate_d_mm"] / 2.0,
        0, BA["plate_t_mm"], "base"), "VEND::Base", "base_plate")
for k, f in enumerate(feet):
    cyl = G.Cylinder(G.Circle(G.Plane(G.Point3d(f.X, f.Y, BA["plate_t_mm"]), G.Vector3d.ZAxis),
                              BA["foot_pad_d_mm"] / 2.0), BA["foot_pad_t_mm"])
    add(cyl.ToBrep(True, True), "VEND::Base", "foot_pad{0}".format(k))


# ---------------------------------------------------------------- context: ground and an abstract figure
CX = P["context"]
gs = CX["ground_size_mm"] / 2.0
add(G.PlaneSurface(G.Plane.WorldXY, G.Interval(-gs, gs), G.Interval(-gs, gs)).ToBrep(), "CONTEXT::Ground", "ground")

H = float(CX["figure_height_mm"])
fx, fy = CX["figure_x_mm"], CX["figure_y_mm"]
def fp(x, z, y=0.0):
    return G.Point3d(fx + x * H, fy + y * H, z * H)
limbs = [  # (from, to, diameter as a fraction of height), proportions of a 1750 mm adult
    (fp(-0.055, 0.04, -0.01), fp(-0.06, 0.50), 0.075), (fp(0.055, 0.04, -0.01), fp(0.06, 0.50), 0.075),
    (fp(-0.13, 0.81), fp(-0.155, 0.50), 0.05), (fp(0.13, 0.81), fp(0.155, 0.50), 0.05),
    (fp(0, 0.53), fp(0, 0.79), 0.17), (fp(0, 0.82), fp(0, 0.87), 0.06),
]
for k, (a, b, d) in enumerate(limbs):
    add(pipe(a, b, d * H, "figure"), "CONTEXT::Figure", "figure_part{0}".format(k))
add(G.Sphere(fp(0, 0.935), 0.062 * H).ToBrep(), "CONTEXT::Figure", "figure_head")
for s in (-1, 1):
    add(box(G.Plane(fp(s * 0.058, 0.0, -0.03), G.Vector3d.XAxis, G.Vector3d.YAxis),
            -0.03 * H, 0.03 * H, -0.06 * H, 0.08 * H, 0, 0.04 * H, "foot"), "CONTEXT::Figure", "figure_foot")


# ---------------------------------------------------------------- report
doc.Views.Redraw()
def layer_count(path):
    return len(doc.Objects.FindByLayer(doc.Layers[LIDX[path]]) or [])

bb = G.BoundingBox.Empty
for path in [l[0] for l in LAYERS if l[0].startswith("VEND")]:
    for o in doc.Objects.FindByLayer(doc.Layers[LIDX[path]]) or []:
        bb.Union(o.Geometry.GetBoundingBox(True))
print("REPORT {0}".format(P["version"]))
print("cells: mirrors={0} drawers={1} housings={2} glyph_breps={3}".format(
    len(built["mirror"]), len(built["drawer"]), built["housing"], built["etch"]))
for path, _ in LAYERS:
    print("  {0}: {1}".format(path, layer_count(path)))
print("tubes={0} front_nodes={1} rear_nodes={2}".format(tube_n, len(front), len(rear)))
print("VEND bbox min=({0:.0f},{1:.0f},{2:.0f}) max=({3:.0f},{4:.0f},{5:.0f}) height={6:.0f}".format(
    bb.Min.X, bb.Min.Y, bb.Min.Z, bb.Max.X, bb.Max.Y, bb.Max.Z, bb.Max.Z - bb.Min.Z))
print("NFC centre z={0:.1f}".format(CELLS[0]["plane"].Origin.Z))
print("dish R_cell={0:.0f} focal={1:.0f} edge_forward={2:.1f}".format(R_dish, F, max((c["u"]**2 + c["v"]**2) / (4 * F) for c in CELLS)))
