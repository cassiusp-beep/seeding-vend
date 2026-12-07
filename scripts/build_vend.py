# SEEDING Vend: parametric build for Rhino 8 (v03: standing-mirror proportion, rectangular frame, clipped hex field).
# Reads ../params.json and rebuilds everything on the VEND:: and CONTEXT:: layers.
# Run in Rhino:  VEND_REPO = r"<repo>"; exec(open(VEND_REPO + "/scripts/build_vend.py").read())
# Units mm, Z up, the front of the machine faces -Y. IronPython 2 and CPython 3 safe (no f-strings).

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
TOL = max(doc.ModelAbsoluteTolerance, 0.01)
ATOL = doc.ModelAngleToleranceRadians
SQ3 = math.sqrt(3.0)


# ---------------------------------------------------------------- layers
def hexcolor(h):
    h = h.lstrip("#")
    return System.Drawing.Color.FromArgb(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

M = P["materials"]
LAYERS = [
    ("VEND::Mirror", M["mirror"]), ("VEND::Etch", M["lime"]), ("VEND::NFC", M["graphite"]),
    ("VEND::Drawers", "#8A8D91"), ("VEND::Packet", M["packet"]), ("VEND::Housings", M["graphite"]),
    ("VEND::Frame", M["graphite"]), ("VEND::Truss", M["graphite"]), ("VEND::Base", M["graphite"]),
    ("CONTEXT::Figure", M["figure"]), ("CONTEXT::Ground", M["ground"]),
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
    gid = doc.Objects.AddBrep(geo, a) if isinstance(geo, G.Brep) else doc.Objects.Add(geo, a)
    if gid == System.Guid.Empty:
        raise RuntimeError("Failed to add " + name)
    return gid


# ---------------------------------------------------------------- geometry helpers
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

def biggest(r):
    return sorted(r, key=lambda b: -abs(b.GetVolume()))[0]

def diff(a, cutters, what):
    return biggest(need(G.Brep.CreateBooleanDifference([a], cutters, TOL), what))

def inter(a, b, what):
    return biggest(need(G.Brep.CreateBooleanIntersection(a, b, TOL), what))

def at(plane, u, v, w=0.0):
    return plane.Origin + plane.XAxis * u + plane.YAxis * v + plane.ZAxis * w

def sub_plane(plane, u, v, w):
    return G.Plane(at(plane, u, v, w), plane.XAxis, plane.YAxis)

def hex_pts2d(flat):
    rc = flat / SQ3
    return [(rc * math.cos(math.radians(90 + 60 * k)), rc * math.sin(math.radians(90 + 60 * k))) for k in range(6)]

def hex_curve(plane, flat, w=0.0):
    pts = [at(plane, a, b, w) for (a, b) in hex_pts2d(flat)]
    return G.PolylineCurve(pts + [pts[0]])

def prism(plane, flat, w0, w1, what):
    srf = G.Surface.CreateExtrusion(hex_curve(plane, flat, w0), plane.ZAxis * (w1 - w0))
    return solid(srf.ToBrep().CapPlanarHoles(TOL), what)

def box(plane, u0, u1, v0, v1, w0, w1, what):
    bx = G.Box(G.Plane(plane), G.Interval(u0, u1), G.Interval(v0, v1), G.Interval(w0, w1))
    return solid(bx.ToBrep(), what)

def planar(curves, what):
    return list(need(G.Brep.CreatePlanarBreps(curves, TOL), what))

def pipe(a, b, d, what):
    return need(G.Brep.CreatePipe(G.LineCurve(a, b), d / 2.0, False, G.PipeCapMode.Round, True, TOL, ATOL), what)[0]

def poly_area(pts):
    s = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2.0

def clip_rect(pts, x0, x1, y0, y1):
    """Sutherland-Hodgman clip of a convex polygon to an axis-aligned rectangle."""
    def clip(poly, inside, cut):
        out = []
        for i in range(len(poly)):
            cur, prev = poly[i], poly[i - 1]
            if inside(cur):
                if not inside(prev):
                    out.append(cut(prev, cur))
                out.append(cur)
            elif inside(prev):
                out.append(cut(prev, cur))
        return out
    def cx(x):
        return lambda p, q: (x, p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]))
    def cy(y):
        return lambda p, q: (p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1]), y)
    for inside, cut in ((lambda p: p[0] >= x0, cx(x0)), (lambda p: p[0] <= x1, cx(x1)),
                        (lambda p: p[1] >= y0, cy(y0)), (lambda p: p[1] <= y1, cy(y1))):
        pts = clip(pts, inside, cut)
        if not pts:
            return []
    return pts


# ---------------------------------------------------------------- dish frame
D = P["dish"]
t = math.radians(D["tilt_back_deg"])
A = G.Vector3d(0, -math.cos(t), math.sin(t))   # dish axis, toward the viewer and slightly up
X = G.Vector3d(1, 0, 0)                          # viewer's right
U = G.Vector3d.CrossProduct(A, X)                # dish "up", tipped back
C = G.Point3d(0, 0, D["center_z_mm"])
FU = float(D["focal_length_u_mm"])   # curvature across the width
FV = float(D["focal_length_v_mm"])   # gentler curvature along the height (keeps the frame slim)
FP = G.Plane(C, X, U)                            # frame plane; its normal is A

def w_of(u, v):
    return u * u / (4.0 * FU) + v * v / (4.0 * FV)

def dish_point(u, v):
    return C + X * u + U * v + A * w_of(u, v)

def dish_normal(u, v):
    n = X * (-u / (2 * FU)) + U * (-v / (2 * FV)) + A
    n.Unitize()
    return n

def tile_plane(u, v, push=0.0):
    n = dish_normal(u, v)
    xa = X - n * (X * n)
    xa.Unitize()
    pl = G.Plane(dish_point(u, v) + n * push, xa, G.Vector3d.CrossProduct(n, xa))
    return pl


# ---------------------------------------------------------------- hex field, clipped to the rectangle
FD = P["field"]
W2, H2 = FD["width_mm"] / 2.0, FD["height_mm"] / 2.0
flat = FD["cell_flat_mm"]
pitch = flat + FD["gap_mm"]
rowsp = pitch * SQ3 / 2.0
g2 = FD["gap_mm"] / 2.0
full_area = poly_area(hex_pts2d(flat))

cells = []
rmax = int(math.ceil((H2 + flat) / rowsp))
cmax = int(math.ceil((W2 + flat) / pitch))
for r in range(-rmax, rmax + 1):
    for c in range(-cmax, cmax + 1):
        u = (c + (0.5 if r % 2 else 0.0)) * pitch
        v = r * rowsp
        poly = [(u + a, v + b) for (a, b) in hex_pts2d(flat)]
        clipped = clip_rect(poly, -W2 + g2, W2 - g2, -H2 + g2, H2 - g2)
        frac = poly_area(clipped) / full_area if clipped else 0.0
        if frac < FD["min_partial_area_frac"]:
            continue
        cells.append({"u": u, "v": v, "full": frac > 0.999, "frac": frac})

nfc = min([c for c in cells if c["full"]],
          key=lambda c: abs(dish_point(c["u"], c["v"]).Z - D["nfc_target_z_mm"]) + 2.0 * abs(c["u"]))
fulls = sorted([c for c in cells if c["full"] and c is not nfc], key=lambda c: (-round(c["v"], 1), c["u"]))
for i, c in enumerate(fulls):
    c["num"] = i + 1
CE = P["cell"]
open_cells = set()
for (ou, ov) in CE["open_demo_uv_mm"]:
    open_cells.add(id(min(fulls, key=lambda c: (c["u"] - ou) ** 2 + (c["v"] - ov) ** 2)))

# clip volume: the frame opening, extruded along the dish axis
CLIP = box(FP, -W2 + g2, W2 - g2, -H2 + g2, H2 - g2, -3000, 3000, "clip box")


# ---------------------------------------------------------------- etch glyphs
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

ET = P["etch"]
DS = doc.DimStyles.Current.Duplicate()
DS.TextHeight = ET["number_height_mm"]
try:
    DS.Font = Rhino.DocObjects.Font(ET["font"])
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
thk = CE["mirror_thk_mm"]
sag = D["cell_sag_mm"]
R_cell = ((flat / SQ3 + 4.0) ** 2 + sag ** 2) / (2.0 * sag)

def dish_depth(r):
    return (R_cell - sag) - math.sqrt(R_cell ** 2 - r ** 2)

h_out = CE["housing_flat_outer_mm"]
h_in = h_out - 2 * CE["housing_wall_mm"]
hz0 = -CE["housing_front_setback_mm"]
hz1 = hz0 - CE["housing_depth_mm"]
species = P["species"]
count = {"full": 0, "edge": 0, "etch": 0}

for c in cells:
    pl = tile_plane(c["u"], c["v"])
    is_nfc = c is nfc
    tag = "nfc" if is_nfc else ("cell{0:02d}".format(c["num"]) if c["full"] else
                                "edge_u{0:.0f}_v{1:.0f}".format(c["u"], c["v"]))

    hs = diff(prism(pl, h_out, hz1, hz0, "housing outer"),
              [prism(pl, h_in, hz1 + CE["housing_wall_mm"], hz0 + 1.0, "housing inner")], "housing " + tag)
    if not c["full"]:
        hs = inter(hs, CLIP, "clip housing " + tag)
    add(hs, "VEND::Housings", tag + "_housing")

    if is_nfc:
        NF = P["nfc"]
        add(prism(pl, flat, -thk, 0, "nfc plate"), "VEND::NFC", "nfc_plate")
        rz = NF["raise_mm"]
        for b in planar([G.Circle(sub_plane(pl, 0, 0, rz), NF["ring_r_outer_mm"]).ToNurbsCurve(),
                         G.Circle(sub_plane(pl, 0, 0, rz), NF["ring_r_inner_mm"]).ToNurbsCurve()], "nfc ring"):
            add(b, "VEND::Etch", "nfc_ring")
        for j, r in enumerate(NF["arc_radii_mm"]):
            apl = sub_plane(pl, -NF["arc_radii_mm"][0] * 0.9, 0, rz)
            hb = NF["arc_band_mm"] / 2.0
            dom = G.Interval(-math.radians(45), math.radians(45))
            a_out = G.Arc(G.Circle(apl, r + hb), dom).ToNurbsCurve()
            a_in = G.Arc(G.Circle(apl, r - hb), dom).ToNurbsCurve()
            a_in.Reverse()
            band = G.Curve.JoinCurves([a_out, G.LineCurve(a_out.PointAtEnd, a_in.PointAtStart),
                                       a_in, G.LineCurve(a_in.PointAtEnd, a_out.PointAtStart)], TOL)
            for b in planar(list(band), "nfc arc"):
                add(b, "VEND::Etch", "nfc_arc{0}".format(j))
        continue

    if not c["full"]:
        # edge panel: fixed mirror, clipped flush to the frame
        plate = prism(pl, flat, -thk, 0, "edge plate")
        sph = G.Sphere(at(pl, 0, 0, R_cell - sag), R_cell).ToBrep()
        plate = inter(diff(plate, [sph], "edge dish"), CLIP, "clip " + tag)
        add(plate, "VEND::Mirror", tag + "_mirror", {"role": "edge panel", "area_frac": round(c["frac"], 2)})
        count["edge"] += 1
        continue

    sp = species[(c["num"] - 1) % len(species)]
    user = {"cell": c["num"], "species": sp["name"], "latin": sp["latin"], "code": sp["code"]}
    mp = tile_plane(c["u"], c["v"], CE["drawer_travel_mm"] if id(c) in open_cells else 0.0)

    plate = prism(mp, flat, -thk, 0, "plate " + tag)
    plate = diff(plate, [G.Sphere(at(mp, 0, 0, R_cell - sag), R_cell).ToBrep()], "dish " + tag)
    add(plate, "VEND::Mirror", tag + "_mirror", user)

    body = prism(mp, CE["drawer_flat_mm"], -thk - CE["drawer_depth_mm"], -thk + 1.0, "drawer " + tag)
    tr = CE["tray"]
    body = diff(body, [box(mp, -tr["half_width_mm"], tr["half_width_mm"], tr["y_from_mm"], 400,
                           tr["z_back_mm"], tr["z_front_mm"], "tray")], "tray " + tag)
    add(body, "VEND::Drawers", tag + "_drawer", user)
    pk = CE["packet"]
    add(box(mp, -pk["w_mm"] / 2.0, pk["w_mm"] / 2.0, pk["y_from_mm"], pk["y_from_mm"] + pk["h_mm"],
            pk["z_mm"] - pk["t_mm"], pk["z_mm"], "packet"), "VEND::Packet", tag + "_packet", user)

    gv, nv = ET["glyph_center_v_mm"], ET["number_center_v_mm"]
    for b in planar(glyph(sp["glyph"], sub_plane(mp, 0, gv, dish_depth(abs(gv)) + ET["raise_mm"]),
                          ET["glyph_size_mm"]), "glyph " + tag):
        add(b, "VEND::Etch", tag + "_glyph", user)
        count["etch"] += 1
    for b in number_breps("{0:02d}".format(c["num"]), sub_plane(mp, 0, nv, dish_depth(abs(nv)) + ET["raise_mm"])):
        add(b, "VEND::Etch", tag + "_number", user)
    count["full"] += 1


# ---------------------------------------------------------------- rectangular frame
FR = P["frame"]
mw = FR["member_w_mm"]
w_front = w_of(W2, H2) + FR["front_ahead_of_corner_mm"]
w_back = w_front - FR["depth_mm"]
frame = diff(box(FP, -W2 - mw, W2 + mw, -H2 - mw, H2 + mw, w_back, w_front, "frame outer"),
             [box(FP, -W2, W2, -H2, H2, w_back - 5, w_front + 5, "frame inner")], "frame")
add(frame, "VEND::Frame", "frame")


# ---------------------------------------------------------------- space frame behind the dish
TR = P["truss"]
cols, rows = TR["front_cols_u_mm"], TR["front_rows_v_mm"]
def front_node(u, v):
    return dish_point(u, v) - dish_normal(u, v) * TR["front_node_behind_surface_mm"]
def rear_node(u, v):
    return dish_point(u, v) - dish_normal(u, v) * (TR["front_node_behind_surface_mm"] + TR["rear_layer_offset_mm"])

FN = {}
for i, u in enumerate(cols):
    for j, v in enumerate(rows):
        FN[(i, j)] = front_node(u, v)
RN = {}
for i in range(len(cols) - 1):
    for j in range(len(rows) - 1):
        RN[(i, j)] = rear_node((cols[i] + cols[i + 1]) / 2.0, (rows[j] + rows[j + 1]) / 2.0)

tubes = []
for (i, j) in FN:
    if (i + 1, j) in FN: tubes.append((FN[(i, j)], FN[(i + 1, j)]))
    if (i, j + 1) in FN: tubes.append((FN[(i, j)], FN[(i, j + 1)]))
for (i, j) in RN:
    for (a, b) in ((i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)):
        tubes.append((RN[(i, j)], FN[(a, b)]))
    if (i + 1, j) in RN: tubes.append((RN[(i, j)], RN[(i + 1, j)]))
    if (i, j + 1) in RN: tubes.append((RN[(i, j)], RN[(i, j + 1)]))
# struts from the perimeter front nodes out to the back of the frame members
mid = mw / 2.0
for (i, j), p in FN.items():
    u, v = cols[i], rows[j]
    if i in (0, len(cols) - 1):
        tubes.append((p, at(FP, math.copysign(W2 + mid, u), v, w_back)))
    if j in (0, len(rows) - 1):
        tubes.append((p, at(FP, u, math.copysign(H2 + mid, v), w_back)))
for k, (a, b) in enumerate(tubes):
    add(pipe(a, b, TR["tube_d_mm"], "tube"), "VEND::Truss", "tube{0:03d}".format(k))
for key, p in list(FN.items()) + list(RN.items()):
    add(G.Sphere(p, TR["node_d_mm"] / 2.0).ToBrep(), "VEND::Truss", "node")

# legs: front pair from the frame's bottom corners, rear pair (an A-frame) from the middle rear nodes
BA = P["base"]
top_z = BA["foot_pad_t_mm"]
feet = []
for s in (-1, 1):
    corner = at(FP, s * (W2 + mid), -(H2 + mid), w_back)
    foot = G.Point3d(s * TR["front_leg_foot_x_mm"], TR["front_leg_foot_y_mm"], top_z + TR["leg_d_mm"] / 2.0)
    add(pipe(corner, foot, TR["leg_d_mm"], "front leg"), "VEND::Truss", "leg_front_{0}".format("R" if s > 0 else "L"))
    feet.append(foot)
    jm = (len(rows) - 1) // 2
    attach = RN[(0 if s < 0 else len(cols) - 2, jm)]
    rfoot = G.Point3d(s * TR["rear_leg_foot_x_mm"], TR["rear_leg_foot_y_mm"], top_z + TR["leg_d_mm"] / 2.0)
    add(pipe(attach, rfoot, TR["leg_d_mm"], "rear leg"), "VEND::Truss", "leg_rear_{0}".format("R" if s > 0 else "L"))
    feet.append(rfoot)
for k, f in enumerate(feet):
    cyl = G.Cylinder(G.Circle(G.Plane(G.Point3d(f.X, f.Y, 0), G.Vector3d.ZAxis), BA["foot_pad_d_mm"] / 2.0),
                     BA["foot_pad_t_mm"])
    add(cyl.ToBrep(True, True), "VEND::Base", "foot_pad{0}".format(k))


# ---------------------------------------------------------------- context: ground and an abstract figure
CX = P["context"]
gs = CX["ground_size_mm"] / 2.0
add(G.PlaneSurface(G.Plane.WorldXY, G.Interval(-gs, gs), G.Interval(-gs, gs)).ToBrep(), "CONTEXT::Ground", "ground")
H = float(CX["figure_height_mm"])
fx, fy = CX["figure_x_mm"], CX["figure_y_mm"]
def fp(x, z, y=0.0):
    return G.Point3d(fx + x * H, fy + y * H, z * H)
limbs = [
    (fp(-0.055, 0.04, -0.01), fp(-0.06, 0.50), 0.075), (fp(0.055, 0.04, -0.01), fp(0.06, 0.50), 0.075),
    (fp(-0.13, 0.81), fp(-0.155, 0.50), 0.05), (fp(0.13, 0.81), fp(0.155, 0.50), 0.05),
    (fp(0, 0.53), fp(0, 0.79), 0.17), (fp(0, 0.82), fp(0, 0.87), 0.06),
]
for k, (a, b, d) in enumerate(limbs):
    add(pipe(a, b, d * H, "figure"), "CONTEXT::Figure", "figure_part{0}".format(k))
add(G.Sphere(fp(0, 0.935), 0.062 * H).ToBrep(), "CONTEXT::Figure", "figure_head")


# ---------------------------------------------------------------- report
doc.Views.Redraw()
bb = G.BoundingBox.Empty
for path, _ in LAYERS:
    if path.startswith("VEND"):
        for o in doc.Objects.FindByLayer(doc.Layers[LIDX[path]]) or []:
            bb.Union(o.Geometry.GetBoundingBox(True))
print("REPORT {0}".format(P["version"]))
print("cells: drawers={0} edge_panels={1} nfc=1 glyph_breps={2}".format(count["full"], count["edge"], count["etch"]))
for path, _ in LAYERS:
    print("  {0}: {1}".format(path, len(doc.Objects.FindByLayer(doc.Layers[LIDX[path]]) or [])))
print("VEND bbox min=({0:.0f},{1:.0f},{2:.0f}) max=({3:.0f},{4:.0f},{5:.0f}) height={6:.0f}".format(
    bb.Min.X, bb.Min.Y, bb.Min.Z, bb.Max.X, bb.Max.Y, bb.Max.Z, bb.Max.Z - bb.Min.Z))
print("NFC centre z={0:.1f}  corner_forward={1:.0f}  frame_front_w={2:.0f} back_w={3:.0f}".format(
    dish_point(nfc["u"], nfc["v"]).Z, w_of(W2, H2), w_front, w_back))
