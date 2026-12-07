# SEEDING Vend, Option B: the same concave hex dish set in a pale-oak box.
# Run by build_vend.py when variant == "B", exec'd in its globals (P, G, FP, X, U, A, C, W2, H2, w_of, at, box, add,
# solid, need, TOL, hz1, fulls, cells, hex_pts2d, text_breps, math). Every dimension comes from params.json option_b.
#
# Cassius's choices (2026-12-07), quoted so the geometry can be checked against the words (MISTAKES rule):
#   "flat, follows hex edge"                    -> one flat oak face panel; opening = union of the dish's own hex
#                                                  outlines + clearance, with a small rebate at the edge
#   "dish only, quiet slats"                    -> hexes only in the dish; sides/back/plinth get plain vertical slats
#   "snug + base", "pale oak / ash"             -> margin_mm round the dish, box runs to the ground as a plinth
#   "burnt into the bezel"                      -> name burnt into the bottom face rail
#   "remove the butterflies"                    -> none in Option B
#   "realistic, as if it can function"         -> roof cap, levelling feet, rear service door, vented plinth,
#                                                  cable entry, solid panels behind the lattice

OB = P["option_b"]
LAY, PAN, BURN, VENT, DARK, METAL = "VEND::Box", "VEND::BoxPanel", "VEND::Burn", "VEND::Vent", "VEND::Backer", "VEND::Drawers"
mg, mgb, bcl = OB["margin_mm"], OB["margin_bottom_mm"], OB["bezel_clear_mm"]
post, sw, sd, spitch, pt = OB["post_mm"], OB["slat_w_mm"], OB["slat_d_mm"], OB["slat_pitch_mm"], OB["panel_t_mm"]
z0 = OB["foot_h_mm"]                                   # the box stands on levelling feet

P3 = G.Point3d
VX, VY, VZ = G.Vector3d.XAxis, G.Vector3d.YAxis, G.Vector3d.ZAxis
n_box = {"frame": 0, "slat": 0, "panel": 0, "face": 0, "hardware": 0, "burn": 0}

def wpt(u, v, w):
    return C + X * u + U * v + A * w

def put(b, name, kind, layer=LAY):
    if b is not None:
        add(b, layer, name)
        n_box[kind] += 1

def beam(a, b, w, d, side, what):
    """Rectangular member from a to b. Plane x = side (projected), y = axis x side, so z runs a -> b."""
    ax = b - a
    L = ax.Length
    if L < 1.0:
        return None
    ax.Unitize()
    xs = side - ax * (side * ax)
    xs.Unitize()
    bx = G.Box(G.Plane(a, xs, G.Vector3d.CrossProduct(ax, xs)), G.Interval(-w / 2.0, w / 2.0),
               G.Interval(-d / 2.0, d / 2.0), G.Interval(0, L))
    return solid(bx.ToBrep(), what)

# ---------------------------------------------------------------- the face: one flat oak panel, leaning with the dish
uo, v_top, v_bot = W2 + mg, H2 + mg, -H2 - mgb
wf = w_of(W2, H2) + OB["face_ahead_of_corner_mm"]            # just ahead of the dish's most forward corner
# the panel is thick enough that its opening walls reach back to the dish rim at mid-edges ("nestled", no see-through)
w_rim_min = min(w_of(W2, 0), w_of(0, H2), w_of(0, -H2))
face_t = wf - w_rim_min + 6.0
print("face: front w={0:.1f}, rim w min={1:.1f} -> face panel thickness {2:.1f} mm".format(wf, w_rim_min, face_t))

# ---------------------------------------------------------------- world extents of the box
top_f, bot_f = wpt(0, v_top, wf), wpt(0, v_bot, wf)
rear_w = OB["rear_depth_w_mm"]
y_back = max([wpt(su * W2, sv * H2, rear_w).Y for su in (-1, 0, 1) for sv in (-1, 0, 1)]) + OB["back_clear_mm"]
x_o = uo
z_top, y_top = top_f.Z, top_f.Y
z_fb, y_fb = bot_f.Z, bot_f.Y              # foot of the leaning face = top of the plinth
if not (y_back > y_top > y_fb):
    raise RuntimeError("Box section is not a forward-leaning wedge: y_fb={0:.0f} y_top={1:.0f} y_back={2:.0f}".format(y_fb, y_top, y_back))

# ---------------------------------------------------------------- face panel with the dish-shaped opening + rebate
def dish_outline(grow):
    hp = hex_pts2d(P["field"]["cell_flat_mm"] + 2 * grow)
    hx = [G.PolylineCurve([at(FP, c["u"] + a, c["v"] + b, 0) for (a, b) in hp] + [at(FP, c["u"] + hp[0][0], c["v"] + hp[0][1], 0)])
          for c in cells]
    un = need(G.Curve.CreateBooleanUnion(hx, TOL), "dish outline union")
    return max(un, key=lambda cv: G.AreaMassProperties.Compute(cv).Area)

def prism_cutter(crv, w0, w1, what):
    c2 = crv.DuplicateCurve()
    c2.Translate(A * w0)
    return solid(G.Surface.CreateExtrusion(c2, A * (w1 - w0)).ToBrep().CapPlanarHoles(TOL), what)

face = solid(box(FP, -uo, uo, v_bot, v_top, wf - face_t, wf, "face panel"), "face panel")
rb_w, rb_d = OB["rebate_mm"]
face = need(G.Brep.CreateBooleanDifference(face, prism_cutter(dish_outline(bcl), wf - face_t - 50, wf + 50, "opening"), TOL), "face opening")[0]
face = need(G.Brep.CreateBooleanDifference(face, prism_cutter(dish_outline(bcl + rb_w), wf - rb_d, wf + 50, "rebate"), TOL), "face rebate")[0]
put(face, "face_panel", "face")
print("face: opening follows {0} cell outlines (+{1} mm clearance), rebate {2}x{3} mm".format(len(cells), bcl, rb_w, rb_d))

# ---------------------------------------------------------------- generic slatted panel: perimeter, vertical slats, backing
def inset_poly(poly, d):
    """Inset a convex CCW polygon by d (each edge moved inward, consecutive lines intersected)."""
    n = len(poly)
    lines = []
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        ex, ey = x2 - x1, y2 - y1
        L = math.hypot(ex, ey)
        nx, ny = -ey / L, ex / L                     # inward normal for CCW
        lines.append(((x1 + nx * d, y1 + ny * d), (ex, ey)))
    out = []
    for i in range(n):
        (p, r), (q, s) = lines[i - 1], lines[i]
        den = r[0] * s[1] - r[1] * s[0]
        tt = ((q[0] - p[0]) * s[1] - (q[1] - p[1]) * s[0]) / den
        out.append((p[0] + r[0] * tt, p[1] + r[1] * tt))
    return out

def clip_seg(a, b, poly):
    """Cyrus-Beck clip of segment a-b to a convex CCW polygon; None if outside."""
    t0, t1 = 0.0, 1.0
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        nx, ny = -(y2 - y1), (x2 - x1)              # inward
        num = nx * (a[0] - x1) + ny * (a[1] - y1)
        den = nx * dx + ny * dy
        if abs(den) < 1e-12:
            if num < 0:
                return None
            continue
        tt = -num / den
        if den > 0:
            t0 = max(t0, tt)
        else:
            t1 = min(t1, tt)
        if t0 > t1:
            return None
    return (a[0] + dx * t0, a[1] + dy * t0), (a[0] + dx * t1, a[1] + dy * t1)

def clip_poly_half(poly, k, val, keep_below):
    """Sutherland-Hodgman clip of a polygon by coordinate k (0 or 1) against val."""
    def inside(p):
        return p[k] <= val if keep_below else p[k] >= val
    out = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        if inside(p):
            out.append(p)
        if inside(p) != inside(q):
            tt = (val - p[k]) / (q[k] - p[k])
            out.append((p[0] + (q[0] - p[0]) * tt, p[1] + (q[1] - p[1]) * tt))
    return out

def lattice_panel(name, org, e1, e2, n_in, poly, skip_edges=(), backing=None):
    """Panel in the plane org + e1*s + e2*t; n_in points into the box. poly is convex CCW in (s, t).
    backing: list of (polygon, layer) solid panels set behind the lattice."""
    def P2(s, t, off=0.0):
        return org + e1 * s + e2 * t + n_in * off
    n = len(poly)
    for i in range(n):                                            # perimeter frame
        if i in skip_edges:
            continue
        a, b = poly[i], poly[(i + 1) % n]
        ex, ey = b[0] - a[0], b[1] - a[1]
        L = math.hypot(ex, ey)
        nx, ny = -ey / L, ex / L
        h = post / 2.0
        put(beam(P2(a[0] + nx * h, a[1] + ny * h), P2(b[0] + nx * h, b[1] + ny * h), post, post, n_in, name + " frame"),
            "{0}_frame{1}".format(name, i), "frame")
    inner = inset_poly(poly, post - 0.5)
    s_lo, s_hi = min(p[0] for p in inner), max(p[0] for p in inner)
    t_lo, t_hi = min(p[1] for p in inner), max(p[1] for p in inner)
    n_sl = int(math.floor((s_hi - s_lo) / spitch))
    off = s_lo + ((s_hi - s_lo) - (n_sl - 1) * spitch) / 2.0 if n_sl > 1 else (s_lo + s_hi) / 2.0
    for k in range(max(n_sl, 1)):                                  # quiet vertical slats, evenly spaced
        sc = off + k * spitch
        seg = clip_seg((sc, t_lo - 10), (sc, t_hi + 10), inner)
        if seg:
            put(beam(P2(seg[0][0], seg[0][1], sd / 2.0), P2(seg[1][0], seg[1][1], sd / 2.0), sd, sw, n_in, name + " slat"),
                "{0}_slat{1:02d}".format(name, k), "slat")
    for (bp, blay) in (backing or []):                              # solid panel behind the lattice
        crv = G.PolylineCurve([P2(s, t, sd + 1.0) for (s, t) in bp] + [P2(bp[0][0], bp[0][1], sd + 1.0)])
        face = need(G.Brep.CreatePlanarBreps(crv, TOL), name + " backing")[0]
        slab = G.Brep.CreateFromOffsetFace(face.Faces[0], pt, TOL, False, True)
        put(solid(slab, name + " backing"), name + "_backing", "panel", blay)

# ---------------------------------------------------------------- sides (wedge: vertical plinth, leaning face, flat top, vertical back)
side_poly = [(y_fb, z0), (y_back, z0), (y_back, z_top), (y_top, z_top), (y_fb, z_fb)]
inner_side = inset_poly(side_poly, post - 0.5)
upper = clip_poly_half(inner_side, 1, z_fb, False)
lower = clip_poly_half(inner_side, 1, z_fb, True)
for sx in (-1, 1):
    tag = "side" + ("L" if sx < 0 else "R")
    org = P3(sx * (x_o - post / 2.0), 0, 0)
    if sx > 0:
        lattice_panel(tag, org, VY, VZ, -VX, side_poly, skip_edges=(3,), backing=[(upper, PAN), (lower, VENT)])
    else:   # mirror: s = -y keeps the polygon CCW as seen from outside on the left
        flip = lambda poly: [(-p[0], p[1]) for p in reversed(poly)]
        lattice_panel(tag, org, -VY, VZ, VX, flip(side_poly), skip_edges=(0,), backing=[(flip(upper), PAN), (flip(lower), VENT)])
    put(beam(P3(sx * (x_o - post / 2.0), y_fb, z_fb - post / 2.0), P3(sx * (x_o - post / 2.0), y_back, z_fb - post / 2.0),
             post, post, VX, "crease rail"), tag + "_crease_rail", "frame")

# ---------------------------------------------------------------- back = the service door (hinged left, locked right)
back_poly = [(-x_o + post, z0), (x_o - post, z0), (x_o - post, z_top), (-x_o + post, z_top)]
flipx = lambda poly: [(-p[0], p[1]) for p in reversed(poly)]
lattice_panel("back", P3(0, y_back - post / 2.0, 0), -VX, VZ, -VY, flipx(back_poly),
              backing=[(flipx(inset_poly(back_poly, post - 0.5)), PAN)])
for k, hz in enumerate(OB["hinge_z_mm"]):
    put(G.Cylinder(G.Circle(G.Plane(P3(-x_o + post, y_back + 6.0, hz - 45.0), VZ), 9.0), 90.0).ToBrep(True, True),
        "door_hinge{0}".format(k), "hardware", METAL)
lock_p = P3(x_o - post - 40.0, y_back, 1050.0)
put(G.Cylinder(G.Circle(G.Plane(lock_p, VY), 16.0), 8.0).ToBrep(True, True), "door_lock_rose", "hardware", METAL)
put(G.Cylinder(G.Circle(G.Plane(lock_p + VY * 8.0, VY), 9.0), 6.0).ToBrep(True, True), "door_lock_barrel", "hardware", DARK)

# ---------------------------------------------------------------- plinth front (vertical, vented: dark mesh behind the lattice)
pl_poly = [(-x_o + post, z0), (x_o - post, z0), (x_o - post, z_fb), (-x_o + post, z_fb)]
lattice_panel("plinth", P3(0, y_fb + post / 2.0, 0), VX, VZ, VY, pl_poly,   # full perimeter: top rail closes the gap under the face
              backing=[(inset_poly(pl_poly, post - 0.5), VENT)])

# ---------------------------------------------------------------- roof cap: solid oak, overhangs all round to shed rain
oh, ct = OB["cap_overhang_mm"], OB["cap_t_mm"]
put(solid(G.Box(G.Plane.WorldXY, G.Interval(-x_o - oh, x_o + oh), G.Interval(y_top - oh - 20.0, y_back + oh),
                G.Interval(z_top, z_top + ct)).ToBrep(), "roof cap"), "roof_cap", "frame")

# ---------------------------------------------------------------- levelling feet + cable entry
fd = OB["foot_d_mm"]
for (fx_, fy_) in [(-x_o + post / 2, y_fb + post / 2), (x_o - post / 2, y_fb + post / 2),
                   (-x_o + post / 2, y_back - post / 2), (x_o - post / 2, y_back - post / 2)]:
    put(G.Cylinder(G.Circle(G.Plane(P3(fx_, fy_, 0), VZ), fd / 2.0), 8.0).ToBrep(True, True), "foot_pad", "hardware", METAL)
    put(G.Cylinder(G.Circle(G.Plane(P3(fx_, fy_, 8.0), VZ), 8.0), z0 - 8.0 + 1.0).ToBrep(True, True), "foot_rod", "hardware", METAL)
    put(G.Cylinder(G.Circle(G.Plane(P3(fx_, fy_, 14.0), VZ), 13.0), 7.0).ToBrep(True, True), "foot_nut", "hardware", DARK)
cd_ = OB["conduit_d_mm"]
put(G.Cylinder(G.Circle(G.Plane(P3(0, y_back - post - 60.0, -200.0), VZ), cd_ / 2.0), 200.0 + z0 + 60.0).ToBrep(True, True),
    "cable_conduit", "hardware", DARK)
put(G.Cylinder(G.Circle(G.Plane(P3(0, y_back - post - 60.0, 0.5), VZ), cd_), 6.0).ToBrep(True, True), "conduit_escutcheon", "hardware", METAL)

# ---------------------------------------------------------------- battens + standoffs carry the dish's backing shell (dark: invisible through seams)
bwid, bdep = OB["batten_mm"]
cap_back = hz1 - 72.0
w_bat = cap_back - 12.0 - bdep / 2.0
cell_uv = [(c["u"], c["v"]) for c in fulls]
for vb in OB["batten_v_mm"]:
    put(beam(wpt(-x_o + post, vb, w_bat), wpt(x_o - post, vb, w_bat), bdep, bwid, A, "batten"), "batten_v{0:.0f}".format(vb), "hardware", DARK)
    for su in (-1, 1):
        best, best_d = None, -1.0
        for i in range(-12, 13):
            for j in range(-12, 13):
                uu, vv = su * W2 * 0.5 + i * 4.0, vb + j * 4.0
                d_min = min(math.hypot(uu - cu, vv - cv) for (cu, cv) in cell_uv)
                if d_min > best_d:
                    best, best_d = (uu, vv), d_min
        if best_d < 37.0 + 10.0:
            raise RuntimeError("No standoff gap between barrels near batten v={0}: {1:.1f} mm".format(vb, best_d))
        uu, vv = best
        put(beam(wpt(uu, vv, w_bat + bdep / 2.0 - 1.0), wpt(uu, vv, w_of(uu, vv) + hz1 - 11.0), 22.0, 22.0, X, "standoff"),
            "standoff_{0}_{1:.0f}".format("L" if su < 0 else "R", vb), "hardware", DARK)
        print("standoff {0} v={1}: barrel clearance {2:.1f} mm (barrel circumradius 37)".format(su, vb, best_d))
w_lin = w_bat - bdep / 2.0 - 1.0
put(solid(box(FP, -W2 - 2 * bcl, W2 + 2 * bcl, -H2 - 2 * bcl, H2 + 2 * bcl, w_lin - OB["liner_t_mm"], w_lin, "liner"), "liner"), "pocket_liner", "panel", DARK)

# ---------------------------------------------------------------- name burnt into the face, centred below the dish opening
v_hole_bot = -H2 - bcl - OB["rebate_mm"][0]
rail_mid = (v_bot + v_hole_bot) / 2.0
for (txt, h, dv) in OB["burn_text"]:
    tp = G.Plane(at(FP, 0, rail_mid + dv, wf - 0.3), X, U)
    breps = list(text_breps(txt, tp, h, 0.6))
    bb = G.BoundingBox.Empty
    for b in breps:
        bb.Union(b.GetBoundingBox(True))
    shift = tp.Origin - bb.Center
    shift = X * (shift * X) + U * (shift * U)                  # centre in the face plane only
    for b in breps:
        b.Translate(shift)
        put(b, "burn_" + txt.replace(" ", "_").lower(), "burn", BURN)
    bb.Transform(G.Transform.Translation(shift))
    if bb.Max.X > uo - 20 or bb.Min.X < -uo + 20:
        raise RuntimeError("Burnt text '{0}' is wider than the face ({1:.0f}..{2:.0f})".format(txt, bb.Min.X, bb.Max.X))

print("BOX {0}: outer {1:.0f} W x {2:.0f} D x {3:.0f} H mm (cap to {4:.0f}); y_fb={5:.0f} y_top={6:.0f} y_back={7:.0f}; plinth top z={8:.0f}; on {9:.0f} mm feet".format(
    OB["version"], 2 * x_o, y_back - y_fb, z_top, z_top + ct, y_fb, y_top, y_back, z_fb, z0))
print("BOX parts: {0}".format(n_box))
