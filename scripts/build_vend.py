# SEEDING Vend: parametric build for Rhino 8.
# v08: narrower pod panel (100 mm pods, NFC at dead centre) rising from a two-tier space frame organised like an
# asymmetric bush: heavy struts/nodes along grown branching paths, embedded in a fine triangulated space frame whose
# cells grade from tight (core) to open (edge). Straight members and ball nodes only. The frame is grown by
# scripts/grow_bush.py (numpy + scipy, outside Rhino) into scripts/out/bush_<version>.json.
# Reads ../params.json and rebuilds everything on the VEND:: and CONTEXT:: layers.
# Run in Rhino:  VEND_REPO = r"<repo>"; exec(open(VEND_REPO + "/scripts/build_vend.py").read())
# Then:          exec(open(VEND_REPO + "/scripts/setup_render.py").read())   (materials, light, views)
# Units mm, Z up, the front of the machine faces -Y. IronPython 2 and CPython 3 safe (no f-strings).

import json, math, os, random
import Rhino
import Rhino.Geometry as G
import System

DEFAULT_REPO = r"/Users/cassiuspalacio/Documents/Simsarian Final Design"
try:
    REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
except NameError:
    REPO = globals().get("VEND_REPO", DEFAULT_REPO)

P = json.load(open(os.path.join(REPO, "params.json")))
VARIANT = globals().get("VEND_VARIANT", P.get("variant", "A"))   # "A" = v43 line (ribs, blue sign); "B" = oak box (scripts/build_box_b.py)
if VARIANT not in ("A", "B"):
    raise RuntimeError("variant must be A or B, got " + str(VARIANT))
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
LAYERS = [  # (path, material key in params.materials)
    ("VEND::Mirror", "mirror"), ("VEND::Etch", "etch"), ("VEND::Etch_Light", "etch_light"), ("VEND::Signage", "signage_strip"), ("VEND::NFC", "graphite"),
    ("VEND::Drawers", "drawer"), ("VEND::Packet", "packet"), ("VEND::Body", "graphite"),
    ("VEND::Glow", "glow"), ("VEND::Glow_Select", "glow_select"), ("VEND::Structure", "structure"), ("VEND::Cloud", "cloud"), ("VEND::Backer", "graphite"),
    ("VEND::DarkAlu", "dark_alu"), ("VEND::MidAlu", "mid_alu"), ("VEND::SteelAlu", "steel_alu"),
    ("VEND::SurgicalLime", "surgical_lime"), ("VEND::Creatures", "graphite"), ("VEND::Box", "oak"), ("VEND::BoxPanel", "ash_panel"), ("VEND::Reveal", "oak"), ("VEND::Pollinator", "oak"),
    ("VEND::Pouch", "pouch"), ("VEND::Label", "label"), ("VEND::Ink", "ink"),
    ("VEND::SteelBase", "steel_base"), ("VEND::Soil", "soil"), ("VEND::Leaf", "leaf"),
    ("VEND::Bloom_Orange", "bloom_orange"), ("VEND::Bloom_Violet", "bloom_violet"), ("VEND::Bloom_Lavender", "bloom_lavender"), ("VEND::Bloom_Yellow", "bloom_yellow"),
    ("CONTEXT::Figure", "figure"), ("CONTEXT::Ground", "ground"),
    ("CONTEXT::Lawn", "lawn"), ("CONTEXT::Foliage", "foliage"), ("CONTEXT::Trunk", "trunk"), ("CONTEXT::Sky", "sky"),
]
# The build owns the whole VEND:: tree: any VEND:: layer not in LAYERS is a leftover from an older
# version and is emptied and removed (v51b shipped stale Burn/NameInlay letters from a hand list).
_KEEP = set(p for p, _ in LAYERS)
LEGACY = [l.FullPath for l in doc.Layers if (not l.IsDeleted) and l.FullPath.startswith("VEND::") and l.FullPath not in _KEEP]

def ensure_layer(path, color):
    idx = doc.Layers.FindByFullPath(path, -1)
    if idx >= 0:
        doc.Layers[idx].Color = hexcolor(color)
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

for path in sorted(LEGACY, key=len, reverse=True):
    idx = doc.Layers.FindByFullPath(path, -1)
    if idx >= 0:
        for o in doc.Objects.FindByLayer(doc.Layers[idx]) or []:
            doc.Objects.Delete(o, True)
        doc.Layers.Delete(idx, True)
for path in LEGACY:
    if doc.Layers.FindByFullPath(path, -1) >= 0:
        raise RuntimeError("leftover layer could not be removed: " + path)
if LEGACY:
    print("removed leftover layers: " + ", ".join(LEGACY))

LIDX = {}
for path, mkey in LAYERS:
    LIDX[path] = ensure_layer(path, M[mkey]["color"])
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

def clip_if_outside(brep, pl, flat_s, w0, w1, what):
    """Clip brep to CLIP only if any prism corner reaches outside the inner panel bounds."""
    margin = 0.5
    for w in (w0, w1):
        for a, b in hex_pts2d(flat_s):
            pt = at(pl, a, b, w)
            d = pt - FP.Origin
            u_fp, v_fp = d * FP.XAxis, d * FP.YAxis
            if not (-W2 + g2 + margin < u_fp < W2 - g2 - margin and -H2 + g2 + margin < v_fp < H2 - g2 - margin):
                return inter(brep, CLIP, what)
    return brep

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
U = G.Vector3d.CrossProduct(A, X)                # slab "up", leaning back
C = G.Point3d(0, 0, D["center_z_mm"])
FU = float(D["focal_length_u_mm"])               # curvature across the width
FV = float(D["focal_length_v_mm"])               # gentler curvature along the height (keeps the slab slim)
FP = G.Plane(C, X, U)                            # slab plane; its normal is A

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
    return G.Plane(dish_point(u, v) + n * push, xa, G.Vector3d.CrossProduct(n, xa))


# ---------------------------------------------------------------- pod field, clipped to the rectangle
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
        if frac < 0.999:
            continue
        cells.append({"u": u, "v": v, "full": True, "frac": 1.0})

# NFC at dead centre of the panel (Cassius 2026-12-07); the field is centred so (0,0) is a full cell
nfc = min([c for c in cells if c["full"]], key=lambda c: c["u"] ** 2 + c["v"] ** 2)
if abs(nfc["u"]) > 1.0 or abs(nfc["v"]) > 1.0:
    raise RuntimeError("No pod at the panel centre; NFC would be off-centre at u={0:.0f} v={1:.0f}".format(nfc["u"], nfc["v"]))
fulls = sorted([c for c in cells if c["full"] and c is not nfc], key=lambda c: (-round(c["v"], 1), c["u"]))
for i, c in enumerate(fulls):
    c["num"] = i + 1
CE = P["cell"]
open_cells = set()
for (ou, ov) in CE["open_demo_uv_mm"]:
    open_cells.add(id(min(fulls, key=lambda c: (c["u"] - ou) ** 2 + (c["v"] - ov) ** 2)))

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
    if kind == "bell3":     # shooting star: three swept reflexed petals
        return bunion([ell(pl, 0, -0.1 * s, 0.14 * s, 0.34 * s, math.radians(-28)),
                       ell(pl, 0, -0.1 * s, 0.14 * s, 0.34 * s, math.radians(28)),
                       circ(pl, 0, -0.32 * s, 0.09 * s)])
    if kind == "trumpet":   # sticky monkeyflower: bilabiate twin-lobed bloom
        return bunion([ell(pl, -0.16 * s, 0.14 * s, 0.20 * s, 0.12 * s, math.radians(25)),
                       ell(pl, 0.16 * s, 0.14 * s, 0.20 * s, 0.12 * s, math.radians(-25)),
                       ell(pl, 0, -0.16 * s, 0.18 * s, 0.22 * s, 0)])
    if kind == "spiral":    # california fuchsia: tubular calyx + flared mouth
        return bunion([ell(pl, 0, -0.05 * s, 0.11 * s, 0.36 * s, math.radians(15)),
                       circ(pl, 0.10 * s, 0.28 * s, 0.15 * s)])
    if kind == "cluster5":  # ceanothus: five-node panicle
        pts = [(0, 0.30), (-0.22, 0.10), (0.22, 0.10), (-0.14, -0.18), (0.14, -0.18), (0, -0.34)]
        return [circ(pl, a * s, b * s, 0.10 * s) for (a, b) in pts]
    if kind == "iris3":     # douglas iris: three-fold standard + falls
        return bunion([ell(pl, 0.22 * s * math.cos(a), 0.22 * s * math.sin(a), 0.26 * s, 0.11 * s, a)
                       for a in [math.radians(90 + 120 * i) for i in range(3)]])
    if kind == "curl":      # lacy phacelia: a coiled (scorpioid) flower head, buds shrinking into the curl
        out = []
        for i in range(7):
            a = math.radians(-60 + 52 * i)
            r = (0.34 - 0.035 * i) * s
            out.append(circ(pl, r * math.cos(a), r * math.sin(a) - 0.04 * s, (0.105 - 0.009 * i) * s))
        return bunion(out)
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


def text_breps(text, pl, height_mm, raise_mm=0.0, font=None):
    ds = doc.DimStyles.Current.Duplicate()
    ds.TextHeight = height_mm
    try:
        ds.Font = Rhino.DocObjects.Font(font or ET["font"])
    except Exception:
        pass
    te = G.TextEntity.Create(text, pl, ds, False, 0, 0)
    te.Justification = G.TextJustification.MiddleCenter
    te.TextHeight = height_mm
    srfs = te.CreateSurfaces(ds, 1.0, 0.0)
    if not srfs or len(srfs) == 0:
        srfs = planar(list(te.CreateCurves(ds, False, 1.0, 0.0)), "text " + text)
    if raise_mm <= 0.0:
        return list(srfs)
    out = []
    for s in srfs:
        b = G.Brep.CreateFromOffsetFace(s.Faces[0], raise_mm, TOL, False, True)
        if b is not None:
            out.append(b)
    return out if out else list(srfs)


def text_solids(txt, pl, h, d0, d1, font=None, fit_w=None, bold=False):
    """Text as solids on plane pl (reads along pl.XAxis, up pl.YAxis, seen from +pl.ZAxis), from d0 to d1 along pl.ZAxis.
    Made on WorldXY and mapped with PlaneToPlane: TextEntity on other planes came out turned or mirrored (v47b), and
    text_breps' offset dropped straight-stroke letters. Raises if a letter is lost. fit_w shrinks the line to that width."""
    ds = doc.DimStyles.Current.Duplicate()
    ds.TextHeight = h
    fam = font or ET["font"]
    if bold:   # a named family + weight must resolve, or the build stops (no silent fallback to the default font)
        f = Rhino.DocObjects.Font.FromQuartetProperties(fam, True, False)
        if f is None or not f.Bold or fam.lower() not in (f.QuartetName or "").lower():
            raise RuntimeError("font not found: {0} Bold (got {1})".format(fam, f.QuartetName if f else None))
        ds.Font = f
    else:
        try:
            ds.Font = Rhino.DocObjects.Font(fam)
        except Exception:
            pass
    te = G.TextEntity.Create(txt, G.Plane.WorldXY, ds, False, 0, 0)
    te.Justification = G.TextJustification.MiddleCenter
    te.TextHeight = h
    crvs = list(te.CreateCurves(ds, False, 1.0, 0.0))
    bb = G.BoundingBox.Empty
    for c in crvs:
        bb.Union(c.GetBoundingBox(True))
    xf = G.Transform.Translation(-bb.Center.X, -bb.Center.Y, 0)
    if fit_w and bb.Max.X - bb.Min.X > fit_w:
        xf = G.Transform.Scale(G.Point3d.Origin, fit_w / (bb.Max.X - bb.Min.X)) * xf
    for c in crvs:
        c.Transform(xf)
    out = []
    to_pl = G.Transform.PlaneToPlane(G.Plane.WorldXY, pl)
    for f in planar(crvs, "text " + txt):
        f.Translate(0, 0, d0)
        ex = solid(f.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d(0, 0, 0), G.Point3d(0, 0, d1 - d0)), True), "letters " + txt)
        ex.Transform(to_pl)
        out.append(ex)
    if not out:
        raise RuntimeError("Text '{0}' produced no solids".format(txt))
    return out


# ---------------------------------------------------------------- pods
thk = CE["mirror_thk_mm"]
sag = D["cell_sag_mm"]
R_cell = ((flat / SQ3 + 4.0) ** 2 + sag ** 2) / (2.0 * sag)

def dish_depth(r):
    """Height of the dimpled face at radius r from the pod centre (0 at the rim, -sag at the centre)."""
    return (R_cell - sag) - math.sqrt(R_cell ** 2 - r ** 2)

GL = P["glow"]
h_out = CE["housing_flat_outer_mm"]
h_in = h_out - 2 * CE["housing_wall_mm"]
hz0 = -CE["housing_front_setback_mm"]
hz1 = hz0 - CE["housing_depth_mm"]
species = P["species"]
count = {"full": 0, "edge": 0, "etch": 0, "glow": 0}

def glow_ring(pl, layer, name):
    w = -thk - GL["behind_plate_mm"]
    ring = planar([hex_curve(pl, flat + FD["gap_mm"] + GL["outer_extra_mm"], w),
                   hex_curve(pl, flat - GL["inner_inset_mm"], w)], "glow " + name)
    for b in ring:
        add(b, layer, name + "_glow")
    count["glow"] += 1

TR = P["transition"]
def pod_layer_for_zu(z, u, default_layer="VEND::Mirror"):
    # Diagonal/organic monochrome gradient following the left-to-right sweep of the skeletal ribs
    zg = z + 0.30 * u
    if zg < TR["dark_alu_max_z_mm"]:
        return "VEND::DarkAlu"
    if zg < TR["mid_alu_max_z_mm"]:
        return "VEND::MidAlu"
    if zg < TR["steel_alu_max_z_mm"]:
        return "VEND::SteelAlu"
    return default_layer

# seeded species layout: no neighbour (ring 1) shares a glyph, ring-2 repeats are kept to a minimum, and the
# species counts stay even. Replaces the (index*5) cycle that repeated the same glyph every 12 cells (antislop v43, v46b).
sp_map = {}
rng_sp = random.Random(ET["glyph_shuffle_seed"])
order = list(fulls)
rng_sp.shuffle(order)
used_n = [0] * len(species)
for cf in order:
    ring1, ring2 = set(), {}
    for cg in fulls:
        if cg is cf or id(cg) not in sp_map:
            continue
        dd = math.hypot(cg["u"] - cf["u"], cg["v"] - cf["v"])
        if dd < 1.3 * pitch:
            ring1.add(sp_map[id(cg)])
        elif dd < 2.3 * pitch:
            ring2[sp_map[id(cg)]] = ring2.get(sp_map[id(cg)], 0) + 1
    cand = [k for k in range(len(species)) if k not in ring1]
    if not cand:
        raise RuntimeError("Species layout: no glyph free of neighbours at pod {0}".format(cf["num"]))
    pick = min(cand, key=lambda k: (ring2.get(k, 0), used_n[k], rng_sp.random()))
    sp_map[id(cf)] = pick
    used_n[pick] += 1
print("species counts: " + ", ".join("{0} {1}".format(species[k]["code"], used_n[k]) for k in range(len(species))))

for c in cells:
    pl = tile_plane(c["u"], c["v"])
    pod_z = dish_point(c["u"], c["v"]).Z
    is_nfc = c is nfc
    tag = "nfc" if is_nfc else ("pod{0:02d}".format(c["num"]) if c["full"] else
                                "edge_u{0:.0f}_v{1:.0f}".format(c["u"], c["v"]))

    if c["full"] and not is_nfc and pod_z < P["bush"]["drawer_min_z_mm"]:
        rng_pod = random.Random(P["bush"]["seed"] * 1000 + c["num"])
        near_title = (c["u"] > 40.0) and (c["v"] < -360.0)
        s_lo, s_hi = TR["fixed_scale_range"]
        sc = 1.0 if near_title else rng_pod.uniform(s_lo, s_hi)
        p_lo, p_hi = TR["fixed_push_range_mm"]
        t_g = max(0.0, min(1.0, (TR["mid_alu_max_z_mm"] - pod_z) / 300.0))
        push = 0.0 if near_title else rng_pod.uniform(p_lo, p_hi) * t_g
        mp = tile_plane(c["u"], c["v"], push)
        plate = prism(mp, flat * sc, -thk - push, 0, "fixed lower " + tag)
        plate = diff(plate, [G.Sphere(at(mp, 0, 0, R_cell - sag), R_cell).ToBrep()], "dimple " + tag)
        add(plate, pod_layer_for_zu(pod_z, c["u"]), tag + "_fixed_grad", {"role": "fixed lower gradient", "pod": c["num"]})
        # individual dark graphite rear housing pod (no outer rectangular box)
        hs_fixed = prism(pl, h_out, hz1, hz0, "fixed housing " + tag)
        add(hs_fixed, "VEND::Body", tag + "_housing")
        count["edge"] += 1
        continue

    hs = diff(prism(pl, h_out, hz1, hz0, "housing outer"),
              [prism(pl, h_in, hz1 + CE["housing_wall_mm"], hz0 + 1.0, "housing inner")], "housing " + tag)
    if not c["full"]:
        hs = inter(hs, CLIP, "clip housing " + tag)
    add(hs, "VEND::Body", tag + "_housing")

    if is_nfc:
        NF = P["nfc"]
        add(prism(pl, flat, -thk, 0, "nfc plate"), "VEND::NFC", "nfc_plate")
        glow_ring(pl, "VEND::Glow", "nfc")
        rz = NF["raise_mm"]
        for b in planar([G.Circle(sub_plane(pl, 0, 0, rz), NF["ring_r_outer_mm"]).ToNurbsCurve(),
                         G.Circle(sub_plane(pl, 0, 0, rz), NF["ring_r_inner_mm"]).ToNurbsCurve()], "nfc ring"):
            add(b, "VEND::Glow_Select", "nfc_ring")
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
        plate = prism(pl, flat, -thk, 0, "edge plate")
        sph = G.Sphere(at(pl, 0, 0, R_cell - sag), R_cell).ToBrep()
        plate = inter(diff(plate, [sph], "edge dimple"), CLIP, "clip " + tag)
        add(plate, pod_layer_for_zu(pod_z, c["u"]), tag + "_edge", {"role": "edge panel", "area_frac": round(c["frac"], 2)})
        count["edge"] += 1
        continue

    sp = species[sp_map.get(id(c), 0)]
    user = {"pod": c["num"], "species": sp["name"], "latin": sp["latin"], "code": sp["code"]}
    # Rear actuator barrel + motor cap behind every active drawer pod (102 mm total housing depth, clearing rear frame)
    AC = CE["actuator"]
    add(prism(pl, AC["barrel_flat_mm"], hz1 + AC["barrel_w_mm"][0], hz1 + AC["barrel_w_mm"][1], "actuator barrel " + tag), "VEND::Body", tag + "_actuator_barrel", user)
    add(prism(pl, AC["cap_flat_mm"], hz1 + AC["cap_w_mm"][0], hz1 + AC["cap_w_mm"][1], "actuator cap " + tag), "VEND::Structure", tag + "_actuator_cap", user)
    is_open = id(c) in open_cells
    travel = CE["open_demo_travel_mm"] if is_open else 0.0
    mp = tile_plane(c["u"], c["v"], travel)

    plate = prism(mp, flat, -thk, 0, "plate " + tag)
    plate = diff(plate, [G.Sphere(at(mp, 0, 0, R_cell - sag), R_cell).ToBrep()], "dimple " + tag)
    add(plate, pod_layer_for_zu(pod_z, c["u"]), tag + "_mirror", user)
    # seam glow stays at the closed position; the selected pod glows green
    glow_ring(pl, "VEND::Glow", tag)          # the mouth ring stays the quiet seam glow; the selection lives on the plate
    if is_open:
        # a full-hex green band inlaid in the front face, so the selection reads from any angle
        o_ = flat - 2 * GL["select_band_inset_mm"]
        for b in planar([hex_curve(mp, o_, GL["select_band_raise_mm"]),
                         hex_curve(mp, o_ - 2 * GL["select_band_w_mm"], GL["select_band_raise_mm"])], "select band"):
            add(b, "VEND::Glow_Select", tag + "_band")

    tr = CE["tray"]
    pk = CE["packet"]
    if is_open:
        # pulled-out drawer: the body runs back into the housing; an open-topped well holds a standing packet
        # pulled-out drawer: a full hex prism (fits the housing) running back inside it, with an open-topped well
        of_ = h_in - 1.0
        body = prism(mp, of_, -thk - CE["drawer_depth_mm"] - travel, -thk + 1.0, "drawer " + tag)
        y0 = -float(pk["pouch"]["sink_mm"])
        body = diff(body, [box(mp, -28.0, 28.0, y0 - 4.0, 400,
                               -thk - travel + 4.0, -thk + 0.2, "well")], "well " + tag)
        add(body, "VEND::Drawers", tag + "_drawer", user)
        # twin telescoping linear slide rails tucked neatly along the side bevels of the drawer sleeve
        for sx in (-1, 1):
            add(pipe(at(mp, sx * 38.5, -8.0, -thk - travel - 12.0), at(mp, sx * 38.5, -8.0, -thk - 3.0),
                     4.0, "slide rod"), "VEND::Structure", tag + "_slide_rod", user)
        # machined dark-graphite cavity mouth bezel around the open pod
        bezel = diff(prism(pl, h_in + 1.0, -thk - 6.0, -thk + 0.5, "bezel outer"),
                     [prism(pl, h_in - 3.5, -thk - 7.0, -thk + 1.5, "bezel inner")], "bezel " + tag)
        add(bezel, "VEND::Body", tag + "_cavity_bezel", user)
        # the seed pouch (Cassius's reference, 2026-12-07): stands in the open well, rising above the drawer lip so it shows
        PU = pk["pouch"]
        pk_pl = G.Plane(at(mp, 0, 0.0, -thk - travel * PU["behind_face_frac"]), mp.XAxis, mp.YAxis)
        pk_pl.Rotate(math.radians(PU["tilt_deg"]), pk_pl.XAxis)
        hw, ys0 = PU["w_mm"] / 2.0, -float(PU["sink_mm"])
        ys1 = ys0 + PU["h_mm"]
        ysh, nw, cr = ys1 - PU["shoulder_mm"], hw * PU["neck_w_frac"], PU["corner_mm"]
        outline = [(-hw + cr, ys0), (hw - cr, ys0), (hw, ys0 + cr), (hw, ysh), (nw, ys1), (-nw, ys1), (-hw, ysh), (-hw, ys0 + cr)]
        crv = G.PolylineCurve([at(pk_pl, a, b, -PU["t_mm"] / 2.0) for (a, b) in outline] + [at(pk_pl, outline[0][0], outline[0][1], -PU["t_mm"] / 2.0)])
        pouch = solid(G.Surface.CreateExtrusion(crv, pk_pl.ZAxis * PU["t_mm"]).ToBrep().CapPlanarHoles(TOL), "pouch " + tag)
        add(pouch, "VEND::Pouch", tag + "_pouch", user)
        add(G.Cylinder(G.Circle(G.Plane(at(pk_pl, 0, ys1 - 1.0, 0), pk_pl.YAxis), PU["spout_r_mm"]), PU["spout_h_mm"] + 1.0).ToBrep(True, True),
            "VEND::Label", tag + "_pouch_spout", user)
        add(G.Cylinder(G.Circle(G.Plane(at(pk_pl, 0, ys1 + PU["spout_h_mm"], 0), pk_pl.YAxis), PU["cap_r_mm"]), PU["cap_h_mm"]).ToBrep(True, True),
            "VEND::Label", tag + "_pouch_cap", user)
        LB = PU["label"]
        lw, (ly0, ly1) = PU["w_mm"] * LB["w_frac"], LB["y_mm"]
        zl = PU["t_mm"] / 2.0
        add(box(pk_pl, -lw / 2.0, lw / 2.0, ly0, ly1, zl - 0.2, zl + 0.4, "label"), "VEND::Label", tag + "_label", user)
        tpl = G.Plane(at(pk_pl, 0, ly1 - 3.0 - LB["name_h_mm"] / 2.0, 0), pk_pl.XAxis, pk_pl.YAxis)
        for b in text_solids(sp["name"].upper(), tpl, LB["name_h_mm"], zl + 0.3, zl + 0.7, LB["font"], lw - 4.0):
            add(b, "VEND::Ink", tag + "_label_name", user)
        tpl = G.Plane(at(pk_pl, -lw / 2.0 + 2.0 + (lw - 4.0 - LB["glyph_mm"]) / 2.0, ly1 - 6.0 - LB["name_h_mm"] - LB["sub_h_mm"], 0), pk_pl.XAxis, pk_pl.YAxis)
        for b in text_solids("NATIVE SEED  No.{0:02d}".format(c["num"]), tpl, LB["sub_h_mm"], zl + 0.3, zl + 0.7, LB["font"], lw - 6.0 - LB["glyph_mm"]):
            add(b, "VEND::Ink", tag + "_label_sub", user)
        gpl = G.Plane(at(pk_pl, lw / 2.0 - 2.0 - LB["glyph_mm"] / 2.0, ly0 + LB["bar_h_mm"] + 4.0 + LB["glyph_mm"] / 2.0, zl + 0.5), pk_pl.XAxis, pk_pl.YAxis)
        for b in planar(glyph(sp["glyph"], gpl, LB["glyph_mm"]), "label glyph " + tag):
            add(b, "VEND::Ink", tag + "_label_glyph", user)
        rb_ = random.Random(c["num"])
        xb = -lw / 2.0 + 3.0
        for k in range(LB["bars"]):
            bw_ = rb_.choice([0.6, 0.6, 1.0, 1.6])
            add(box(pk_pl, xb, xb + bw_, ly0 + 2.0, ly0 + 2.0 + LB["bar_h_mm"], zl + 0.3, zl + 0.6, "bar"), "VEND::Ink", tag + "_label_bar", user)
            xb += bw_ + rb_.choice([0.6, 1.0, 1.4])
    else:
        body = prism(mp, CE["drawer_flat_mm"], -thk - CE["drawer_depth_mm"], -thk + 1.0, "drawer " + tag)
        body = diff(body, [box(mp, -tr["half_width_mm"], tr["half_width_mm"], tr["y_from_mm"], 400,
                               tr["z_back_mm"], tr["z_front_mm"], "tray")], "tray " + tag)
        add(body, "VEND::Drawers", tag + "_drawer", user)
        add(box(mp, -pk["w_mm"] / 2.0, pk["w_mm"] / 2.0, pk["y_from_mm"], pk["y_from_mm"] + pk["h_mm"],
                pk["z_mm"] - pk["t_mm"], pk["z_mm"], "packet"), "VEND::Packet", tag + "_packet", user)

    gv, nv = ET["glyph_center_v_mm"], ET["number_center_v_mm"]
    g_r = abs(gv) + ET["glyph_size_mm"] / 2.0
    n_r = abs(nv) + ET["number_height_mm"]
    pod_mat_layer = pod_layer_for_zu(pod_z, c["u"])
    etch_layer = "VEND::Etch_Light" if pod_mat_layer == "VEND::DarkAlu" else "VEND::Etch"
    for b in planar(glyph(sp["glyph"], sub_plane(mp, 0, gv, dish_depth(g_r) + ET["raise_mm"]),
                          ET["glyph_size_mm"]), "glyph " + tag):
        add(b, etch_layer, tag + "_glyph", user)
        count["etch"] += 1
    for b in number_breps("{0:02d}".format(c["num"]), sub_plane(mp, 0, nv, dish_depth(n_r) + ET["raise_mm"])):
        add(b, etch_layer, tag + "_number", user)
    count["full"] += 1

if VARIANT == "A":   # Option B burns the name into the oak face instead (Cassius 2026-12-07)
    # architectural concave-flush rectangular metal signage strip, curved to match the dish & bolted at 4 corners
    SS = TR["signage_strip"]
    su0, su1 = SS["u_mm"] - SS["w_mm"] * 0.5, SS["u_mm"] + SS["w_mm"] * 0.5
    sv0, sv1 = SS["v_mm"] - SS["h_mm"] * 0.5, SS["v_mm"] + SS["h_mm"] * 0.5
    so = SS["standoff_mm"]
    nu_s, nv_s = 7, 5
    s_grid = []
    for iu in range(nu_s):
        uu = su0 + (su1 - su0) * iu / (nu_s - 1)
        for iv in range(nv_s):
            vv = sv0 + (sv1 - sv0) * iv / (nv_s - 1)
            s_grid.append(at(FP, uu, vv, w_of(uu, vv) + so))
    s_srf = G.NurbsSurface.CreateThroughPoints(s_grid, nu_s, nv_s, 3, 3, False, False)
    if s_srf is not None:
        s_solid = G.Brep.CreateFromOffsetFace(s_srf.ToBrep().Faces[0], -SS["t_mm"], TOL, False, True)
        if s_solid is not None:
            add(solid(s_solid, "signage_strip"), "VEND::Signage", "signage_strip")

    # 4 through-bored corner standoff barrels seated squarely inside DarkAlu hex flats (smooth NURBS caps)
    for cu in (30.0, 236.0):
        for cv in (-470.0, -524.0):
            wc = w_of(cu, cv)
            add(pipe(at(FP, cu, cv, wc - 18.0), at(FP, cu, cv, wc + so + 0.3), 12.0, "corner_standoff"),
                "VEND::Drawers", "signage_standoff")
            b_cyl = G.Cylinder(G.Circle(G.Plane(at(FP, cu, cv, wc + so - 0.2), A), 2.8), 1.4).ToBrep(True, True)
            add(b_cyl, "VEND::Etch_Light", "signage_bolt")

    spl_mid = tile_plane(SS["u_mm"], SS["v_mm"], so)
    w_mid = w_of(SS["u_mm"], SS["v_mm"])
    for line_txt, line_y, line_h, tag_s in (
        (SS["primary"], 9.0, SS["primary_h_mm"], "signage_primary"),
        (SS["secondary"], -13.0, SS["secondary_h_mm"], "signage_secondary"),
    ):
        breps = list(text_breps(line_txt, sub_plane(spl_mid, 0, line_y, -1.5), line_h, SS["raise_mm"] + 1.5))
        if breps:
            lbb = breps[0].GetBoundingBox(True)
            for b in breps[1:]:
                lbb.Union(b.GetBoundingBox(True))
            dx = spl_mid.Origin.X - lbb.Center.X
            for b in breps:
                b.Translate(G.Vector3d(dx, 0, 0))
                bc = b.GetBoundingBox(True).Center
                bu = (bc - FP.Origin) * FP.XAxis
                bv = (bc - FP.Origin) * FP.YAxis
                b.Translate(A * (w_of(bu, bv) - w_mid))
                add(b, "VEND::Etch_Light", tag_s)

# ---------------------------------------------------------------- bezelless stepped-hex dish: individual pod housings + curved dark-graphite backing shell
SL = P["slab"]
rw = SL["rim_w_mm"]
w_front = w_of(W2, H2) + SL["front_ahead_of_corner_mm"]
back_front = hz1 - SL["back_gap_mm"]
w_back = back_front - SL["back_plate_t_mm"]

# Recessed parabolic dark-graphite backing shell behind internal hex gaps (inset 52 mm from outer silhouette so bezelless step remains pure, while blocking rear light leaks)
nu_b, nv_b = 11, 17
bu_vals = [-W2 + 52.0 + (2.0 * (W2 - 52.0)) * i / (nu_b - 1) for i in range(nu_b)]
bv_vals = [-H2 + 64.0 + (2.0 * (H2 - 64.0)) * j / (nv_b - 1) for j in range(nv_b)]
b_grid = []
for u in bu_vals:
    for v in bv_vals:
        b_grid.append(at(FP, u, v, w_of(u, v) + hz1 - 2.0))
b_srf = G.NurbsSurface.CreateThroughPoints(b_grid, nu_b, nv_b, 3, 3, False, False)
if b_srf is not None:
    b_off = G.Brep.CreateFromOffsetFace(b_srf.ToBrep().Faces[0], -10.0, TOL, False, True)
    if b_off is not None:
        add(solid(b_off, "dish_backing_shell"), "VEND::Backer", "dish_backing_shell")


if VARIANT == "A":
    # ---------------------------------------------------------------- Westworld skeletal ribs + straight fine cross-bracing
    RIB_PATH = os.path.join(REPO, "scripts", "out", "ribs_{0}.json".format(P["version"]))
    if not os.path.exists(RIB_PATH):
        raise RuntimeError("Missing " + RIB_PATH + ". Run: python3 scripts/grow_ribs.py")
    RJ = json.load(open(RIB_PATH))

    def loft_tapered_rib(pts_xyz, radii, name, cap_dome=True):
        pts = [G.Point3d(*p) for p in pts_xyz]
        circles = []
        prev_x = None
        for i, p in enumerate(pts):
            if i == 0:
                tan = pts[1] - pts[0]
            elif i == len(pts) - 1:
                tan = pts[-1] - pts[-2]
            else:
                tan = pts[i + 1] - pts[i - 1]
            tan.Unitize()
            if prev_x is None:
                ref = G.Vector3d.XAxis if abs(tan * G.Vector3d.XAxis) < 0.9 else G.Vector3d.YAxis
                x_ax = ref - tan * (ref * tan)
            else:
                x_ax = prev_x - tan * (prev_x * tan)
                if x_ax.Length < 1e-6:
                    ref = G.Vector3d.YAxis
                    x_ax = ref - tan * (ref * tan)
            x_ax.Unitize()
            y_ax = G.Vector3d.CrossProduct(tan, x_ax)
            y_ax.Unitize()
            prev_x = x_ax
            circles.append(G.Circle(G.Plane(p, x_ax, y_ax), radii[i]).ToNurbsCurve())
        lofts = need(G.Brep.CreateFromLoft(circles, G.Point3d.Unset, G.Point3d.Unset, G.LoftType.Normal, False), name)
        capped = lofts[0].CapPlanarHoles(TOL)
        res = solid(capped if capped is not None else lofts[0], name)
        add(res, "VEND::Structure", name)
        if cap_dome and radii[-1] >= 2.5:
            add(G.Sphere(pts[-1], radii[-1]).ToBrep(), "VEND::Structure", name + "_tip")
        return res

    for rb in RJ["ribs"]:
        loft_tapered_rib(rb["pts"], rb["r"], "rib_{0}_{1:02d}".format(rb["group"], rb["id"]),
                         cap_dome=(rb["group"] not in ("arch", "front")))

    # smooth flat-bar dark-graphite base shoe tying all rib feet together (1:4 laser-cuttable / printable footprint)
    if "base_ring" in RJ and len(RJ["base_ring"]) >= 4:
        br_pts = [G.Point3d(*p) for p in RJ["base_ring"]]
        br_crv = G.Curve.CreateInterpolatedCurve(br_pts + [br_pts[0]], 3, G.CurveKnotStyle.ChordPeriodic)
        if br_crv is not None:
            c_out = br_crv.Offset(G.Plane.WorldXY, 16.0, TOL, G.CurveOffsetCornerStyle.Round)
            c_in = br_crv.Offset(G.Plane.WorldXY, -16.0, TOL, G.CurveOffsetCornerStyle.Round)
            if c_out and c_in:
                shoe_breps = G.Brep.CreatePlanarBreps([c_out[0], c_in[0]], TOL)
                if shoe_breps:
                    shoe_solid = G.Brep.CreateFromOffsetFace(shoe_breps[0].Faces[0], 14.0, TOL, False, True)
                    if shoe_solid is not None:
                        add(solid(shoe_solid, "base_shoe"), "VEND::Structure", "base_ring")

    for k, ft in enumerate(RJ["feet"]):
        p = G.Point3d(*ft["p"])
        foot = G.Cylinder(G.Circle(G.Plane(G.Point3d(p.X, p.Y, 0), G.Vector3d.ZAxis), ft["d"] * 0.65), 8.0)
        add(foot.ToBrep(True, True), "VEND::Structure", "rib_foot_{0:02d}".format(k))

    for k, ap in enumerate(RJ["attach_links"]):
        q = FP.ClosestPoint(G.Point3d(*ap))
        u, v = (q - FP.Origin) * FP.XAxis, (q - FP.Origin) * FP.YAxis
        add(pipe(G.Point3d(*ap), at(FP, u, v, w_of(u, v) + hz1 + 4.0), 16.0, "rib cradle"), "VEND::Structure", "rib_cradle_{0:02d}".format(k))

    # straight fine cross-bracing mesh (8-9 mm full scale -> >= 2 mm at 1:4)
    brace_mesh = G.Mesh()
    for p0, p1, d in RJ["braces"]:
        a, b = G.Point3d(*p0), G.Point3d(*p1)
        if a.DistanceTo(b) < 2.0:
            continue
        m = G.Mesh.CreateFromCurvePipe(G.LineCurve(a, b), d / 2.0, 10, 1, G.MeshPipeCapStyle.Dome, False, None)
        if m is not None:
            brace_mesh.Append(m)
    brace_mesh.Normals.ComputeNormals(); brace_mesh.Compact()
    add(brace_mesh, "VEND::Cloud", "cross_bracing")

    # tiny surgical lime pins at select rib joints (< 3% of total surface)
    for k, pin in enumerate(RJ["pins"]):
        add(G.Sphere(G.Point3d(*pin["p"]), pin["r"]).ToBrep(), "VEND::SurgicalLime", "surgical_pin_{0:02d}".format(k))

    for k, fc in enumerate(RJ.get("front_collars", [])):
        add(G.Sphere(G.Point3d(*fc), 8.0).ToBrep(), "VEND::Structure", "seam_collar_{0:02d}".format(k))

    # Smooth cylindrical flanged motor housing nested at the rear spine base + radial tie struts to spine roots
    hub_pl = G.Plane(G.Point3d(0, 165, 14), G.Vector3d.XAxis, G.Vector3d.YAxis)
    add(G.Cylinder(G.Circle(hub_pl, 74.0), 68.0).ToBrep(True, True), "VEND::Body", "power_hub")
    add(G.Cylinder(G.Circle(G.Plane(G.Point3d(0, 165, 82), G.Vector3d.XAxis, G.Vector3d.YAxis), 58.0), 16.0).ToBrep(True, True),
        "VEND::Structure", "power_hub_cap")
    for sx in (-1, 1):
        add(pipe(G.Point3d(sx * 55, 175, 52), G.Point3d(sx * 225, 235, 36), 16.0, "hub_strut_{0}".format(sx)),
            "VEND::Structure", "hub_strut_{0}".format(sx))
        add(pipe(G.Point3d(sx * 28, 165, 92), G.Point3d(*RJ["ribs"][1]["pts"][14]), 12.0, "conduit_{0}".format(sx)),
            "VEND::Structure", "spine_conduit_{0}".format(sx))

    print("ribs={0} braces={1} pins={2} feet={3}".format(
        len(RJ["ribs"]), len(RJ["braces"]), len(RJ["pins"]), len(RJ["feet"])))
else:
    exec(open(os.path.join(REPO, "scripts", "build_box_b.py")).read())


# ---------------------------------------------------------------- right-side Berkeley Pipevine Swallowtail butterflies perched on the right skeletal ribs
def add_swallowtail_on_rib(rib_idx, frac, wingspan_mm=135.0, yaw_deg=-28.0, dihedral_deg=24.0, tag="bf1", perch=None):
    """Westworld-style Pipevine Swallowtail (Battus philenor) perched directly on a right-side skeletal rib."""
    pts_r = perch if perch is not None else RJ["ribs"][rib_idx]["pts"]
    k = min(len(pts_r) - 2, max(1, int(frac * (len(pts_r) - 1))))
    anchor = G.Point3d(*pts_r[k])
    tan = G.Point3d(*pts_r[k + 1]) - G.Point3d(*pts_r[k - 1])
    tan.Unitize()
    s = wingspan_mm / 130.0
    bp = G.Plane(anchor + G.Vector3d(14.0 * s, -10.0 * s, 6.0 * s), G.Vector3d.XAxis, G.Vector3d.ZAxis)
    bp.Rotate(math.radians(yaw_deg), G.Vector3d.ZAxis)
    bp.Rotate(math.radians(-18.0), bp.XAxis)
    # Articulated dark gunmetal legs clasping the rib directly
    for ly in (-10, 10):
        add(pipe(at(bp, 0, ly * s, 0), anchor + tan * (ly * 0.6 * s), 4.8 * s, tag + " leg"),
            "VEND::Creatures", tag + "_leg")
    # Slender segmented body + antennae
    body_a = at(bp, 0, -28 * s, 0)
    body_b = at(bp, 0, 24 * s, 4 * s)
    add(pipe(body_a, body_b, 8.5 * s, tag + " body"), "VEND::Creatures", tag + "_body")
    add(G.Sphere(at(bp, 0, 26 * s, 5 * s), 5.0 * s).ToBrep(), "VEND::Creatures", tag + "_head")
    for sx in (-1, 1):
        add(pipe(at(bp, 0, 26 * s, 5 * s), at(bp, sx * 12 * s, 46 * s, 16 * s), 3.2 * s, tag + " ant"), "VEND::Creatures", tag + "_ant")
    # Curved, scalloped forewing + tailed hindwing (4.5 mm thick dark gunmetal plates + subtle surgical lime veins)
    for sx in (-1, 1):
        wp = G.Plane(at(bp, sx * 3 * s, 4 * s, 4 * s), bp.XAxis, bp.YAxis)
        wp.Rotate(math.radians(sx * dihedral_deg), bp.YAxis)
        fw_pts = [at(wp, 0, 12 * s, 0), at(wp, sx * 34 * s, 30 * s, 0), at(wp, sx * 65 * s, 34 * s, 0),
                  at(wp, sx * 62 * s, 12 * s, 0), at(wp, sx * 50 * s, -6 * s, 0), at(wp, sx * 18 * s, -12 * s, 0), at(wp, 0, -4 * s, 0)]
        fw_crv = G.Curve.CreateInterpolatedCurve(fw_pts + [fw_pts[0]], 3)
        fw_srf = G.Surface.CreateExtrusion(fw_crv, wp.ZAxis * (4.5 * s))
        add(solid(fw_srf.ToBrep().CapPlanarHoles(TOL), tag + " fw"), "VEND::DarkAlu", tag + "_fw")
        hw_pts = [at(wp, 0, -4 * s, 0), at(wp, sx * 36 * s, -12 * s, 0), at(wp, sx * 40 * s, -30 * s, 0),
                  at(wp, sx * 29 * s, -44 * s, 0), at(wp, sx * 25 * s, -68 * s, 0), at(wp, sx * 17 * s, -46 * s, 0),
                  at(wp, sx * 8 * s, -36 * s, 0), at(wp, 0, -28 * s, 0)]
        hw_crv = G.Curve.CreateInterpolatedCurve(hw_pts + [hw_pts[0]], 3)
        hw_srf = G.Surface.CreateExtrusion(hw_crv, wp.ZAxis * (4.5 * s))
        add(solid(hw_srf.ToBrep().CapPlanarHoles(TOL), tag + " hw"), "VEND::MidAlu", tag + "_hw")
        add(pipe(at(wp, 0, 4 * s, 4.7 * s), at(wp, sx * 48 * s, 20 * s, 4.7 * s), 1.6 * s, tag + " vein1"),
            "VEND::SurgicalLime", tag + "_vein1")
        add(pipe(at(wp, sx * 18 * s, 10 * s, 4.7 * s), at(wp, sx * 42 * s, 4 * s, 4.7 * s), 1.3 * s, tag + " vein1b"),
            "VEND::SurgicalLime", tag + "_vein1b")
        add(pipe(at(wp, 0, -10 * s, 4.7 * s), at(wp, sx * 26 * s, -38 * s, 4.7 * s), 1.5 * s, tag + " vein2"),
            "VEND::SurgicalLime", tag + "_vein2")

# Butterflies removed from A and B (Cassius 2026-12-07). add_swallowtail_on_rib() is kept, unused, in case they return.


# (the flat "sky reflection panel" card was removed in v47b/v44: it showed as a cyan card in the rear view;
#  the final raytraced set reflects a real sky image instead)

# ---------------------------------------------------------------- context: outdoor Berkeley campus (ground, lawn, trees, sky) and architectural figure
CX = P["context"]
gs = CX["ground_size_mm"] / 2.0
add(G.PlaneSurface(G.Plane.WorldXY, G.Interval(-gs, gs), G.Interval(-gs, gs)).ToBrep(), "CONTEXT::Ground", "ground")
# flanking campus lawn beds (stay clear of the central paved plaza x in [-2600, 2600], y in [-8000, 2000])
add(G.PlaneSurface(G.Plane.WorldXY, G.Interval(-gs, gs), G.Interval(2400, gs)).ToBrep().Faces[0].ToBrep(), "CONTEXT::Lawn", "lawn_back")
# lift lawn 2 mm to avoid z-fighting with ground
for o in doc.Objects.FindByLayer(doc.Layers[LIDX["CONTEXT::Lawn"]]) or []:
    doc.Objects.Transform(o, G.Transform.Translation(0, 0, 2.0), True)
# campus trees behind the viewer (y = -5500..-9500) so the concave mirror reflects real foliage & sky
TREES = [
    (-5200, 7200, 4200, 1300), (-2600, 9400, 4800, 1500), (3400, 8200, 4400, 1400),
    (-3800, -7200, 4400, 1400), (1800, -8200, 4600, 1500), (4800, -6800, 4100, 1300),
]
for k, (tx, ty, th, tr) in enumerate(TREES):
    add(G.Cylinder(G.Circle(G.Plane(G.Point3d(tx, ty, 0), G.Vector3d.ZAxis), tr * 0.10), th * 0.55).ToBrep(True, True),
        "CONTEXT::Trunk", "tree_trunk{0}".format(k))
    for j, (dx, dy, dz, sc) in enumerate([(0, 0, 0.1, 0.85), (-0.45, 0.25, -0.05, 0.65), (0.42, -0.22, 0.12, 0.62), (0.1, 0.38, -0.08, 0.58)]):
        add(G.Sphere(G.Point3d(tx + dx * tr, ty + dy * tr, th * 0.68 + dz * tr), tr * sc).ToBrep(),
            "CONTEXT::Foliage", "tree_canopy{0}_{1}".format(k, j))
# soft afternoon sky dome (flipped inward so the interior face renders sky blue)
sky_sph = G.Sphere(G.Point3d(0, 0, 0), 32000.0).ToBrep()
sky_trim = G.Brep.CreateBooleanDifference([sky_sph], [G.Box(G.Plane.WorldXY, G.Interval(-40000, 40000), G.Interval(-40000, 40000), G.Interval(-40000, -100)).ToBrep()], TOL)
if sky_trim and len(sky_trim) > 0:
    sky_trim[0].Flip()
    add(sky_trim[0], "CONTEXT::Sky", "sky_dome")

H = float(CX["figure_height_mm"])
fx, fy = CX["figure_x_mm"], CX["figure_y_mm"]
def fp(x, z, y=0.0):
    return G.Point3d(fx + x * H, fy + y * H, z * H)
# architectural silhouette figure (joined torso, shoulders, neck, head, legs, arms — no floating gaps)
limbs = [
    (fp(-0.052, 0.0, -0.005), fp(-0.055, 0.50), 0.078), (fp(0.052, 0.0, -0.005), fp(0.055, 0.50), 0.078),
    (fp(-0.092, 0.77), fp(-0.118, 0.48, -0.01), 0.054), (fp(0.092, 0.77), fp(0.118, 0.48, -0.01), 0.054),
    (fp(0, 0.47), fp(0, 0.80), 0.178), (fp(0, 0.78), fp(0, 0.90), 0.064),
]
for k, (a, b, d) in enumerate(limbs):
    add(pipe(a, b, d * H, "figure"), "CONTEXT::Figure", "figure_part{0}".format(k))
add(G.Sphere(fp(0, 0.938), 0.060 * H).ToBrep(), "CONTEXT::Figure", "figure_head")
add(G.Sphere(fp(-0.092, 0.77), 0.036 * H).ToBrep(), "CONTEXT::Figure", "figure_sh_l")
add(G.Sphere(fp(0.092, 0.77), 0.036 * H).ToBrep(), "CONTEXT::Figure", "figure_sh_r")


# ---------------------------------------------------------------- report
doc.Views.Redraw()
bb_all = G.BoundingBox.Empty
for path, _ in LAYERS:
    if path.startswith("VEND"):
        for o in doc.Objects.FindByLayer(doc.Layers[LIDX[path]]) or []:
            bb_all.Union(o.Geometry.GetBoundingBox(True))
print("REPORT {0} variant {1}".format(P["option_b"]["version"] if VARIANT == "B" else P["version"], VARIANT))
print("pods: drawers={0} edge_panels={1} nfc=1 glow_rings={2} glyph_breps={3}".format(
    count["full"], count["edge"], count["glow"], count["etch"]))
for path, _ in LAYERS:
    print("  {0}: {1}".format(path, len(doc.Objects.FindByLayer(doc.Layers[LIDX[path]]) or [])))
print("VEND bbox min=({0:.0f},{1:.0f},{2:.0f}) max=({3:.0f},{4:.0f},{5:.0f}) height={6:.0f}".format(
    bb_all.Min.X, bb_all.Min.Y, bb_all.Min.Z, bb_all.Max.X, bb_all.Max.Y, bb_all.Max.Z, bb_all.Max.Z - bb_all.Min.Z))
hi_reach = [c for c in fulls if dish_point(c["u"], c["v"]).Z > P["reach"]["side_reach_max_mm"]]
print("drawers above {0} mm side reach: {1} of {2}".format(P["reach"]["side_reach_max_mm"], len(hi_reach), len(fulls)))
print("NFC centre z={0:.1f}  corner_forward={1:.0f}  slab front_w={2:.0f} back_w={3:.0f} depth={4:.0f}".format(
    dish_point(nfc["u"], nfc["v"]).Z, w_of(W2, H2), w_front, w_back, w_front - w_back))
