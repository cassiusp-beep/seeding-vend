# SEEDING Vend, Option B (v47b): an upright oak cabinet; the concave hex dish tilts back inside it.
# Run by build_vend.py when variant == "B", exec'd in its globals (P, G, FP, X, U, A, C, W2, H2, w_of, at, box, add,
# solid, need, diff, biggest, TOL, hz1, fulls, cells, nfc, open_cells, hex_pts2d, text_breps, pipe, doc, LIDX, math,
# random). Every dimension comes from params.json option_b. The v46b leaning-wedge script is kept as build_box_b_v46b.py.
#
# Cassius's words, next to the code that carries them out (MISTAKES rule 2026-12-07):
#   "upright box, dish tilts"            -> vertical face, sides and back; the dish keeps its 8 deg lean and sits
#                                           behind a reveal that is deep at the top and shallow at the bottom
#   "remove the boxy base"               -> no plinth, no front vent
#   "oak runs to ground"                 -> face and sides run down to a 15 mm recessed steel base channel
#   "flat, follows hex edge"             -> one flat oak face; its opening is the union of the dish's own hex outlines
#                                           + clearance, extruded along the dish axis so the gap is even all round
#   "dish only, quiet slats"             -> hexes only in the dish; sides and back get plain vertical slats
#   "burnt into the bezel"               -> name cut 1 mm into the face, charred floor
#   "planted roof"                       -> shallow oak tray of native wildflowers on the roof
#   "remove the butterflies"             -> none
#   "realistic, as if it can function"   -> rear service door in a frame with a shut gap, knuckle hinges, a lock in
#                                           the stile, a solid rear kick with the cable gland, a roof scupper

OB = P["option_b"]
LAY, PAN, BURN, DARK, METAL, STEEL = "VEND::Box", "VEND::BoxPanel", "VEND::Burn", "VEND::Backer", "VEND::Drawers", "VEND::SteelBase"
mg, bcl, rw = OB["margin_mm"], OB["bezel_clear_mm"], OB["reveal_wall_mm"]
post, sw, sd, spitch, pt = OB["post_mm"], OB["slat_w_mm"], OB["slat_d_mm"], OB["slat_pitch_mm"], OB["panel_t_mm"]
zb = OB["base_gap_mm"]                                  # the oak stops this far above the ground, over a steel channel

P3 = G.Point3d
VX, VY, VZ = G.Vector3d.XAxis, G.Vector3d.YAxis, G.Vector3d.ZAxis
n_box = {"frame": 0, "slat": 0, "panel": 0, "face": 0, "hardware": 0, "burn": 0, "roof": 0, "plant": 0}

def wpt(u, v, w):
    return C + X * u + U * v + A * w

def put(b, name, kind, layer=LAY):
    if b is not None:
        add(b, layer, name)
        n_box[kind] += 1

def wbox(x0, x1, y0, y1, z0_, z1_, what):
    return solid(G.Box(G.Plane.WorldXY, G.Interval(x0, x1), G.Interval(y0, y1), G.Interval(z0_, z1_)).ToBrep(), what)

def beam(a, b, w, d, side, what):
    """Rectangular member from a to b; w across `side`, d across axis x side."""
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

def chamfer_cutter(pc, n1, n2, e, L0, L1, size):
    """Triangular prism cutting a chamfer `size` on the edge through pc, between faces with outward normals n1, n2."""
    tri = [pc + n1 * 1.0 - n2 * (size + 1.0), pc + n1 * 1.0 + n2 * 1.0, pc - n1 * (size + 1.0) + n2 * 1.0]
    crv = G.PolylineCurve([p + e * L0 for p in tri] + [tri[0] + e * L0])
    return solid(G.Surface.CreateExtrusion(crv, e * (L1 - L0)).ToBrep().CapPlanarHoles(TOL), "chamfer")

# ---------------------------------------------------------------- the dish outline, and prisms along the dish axis A
def dish_outline(grow):
    hp = hex_pts2d(P["field"]["cell_flat_mm"] + 2 * grow)
    hx = [G.PolylineCurve([at(FP, c["u"] + a, c["v"] + b, 0) for (a, b) in hp] + [at(FP, c["u"] + hp[0][0], c["v"] + hp[0][1], 0)])
          for c in cells]
    un = need(G.Curve.CreateBooleanUnion(hx, TOL), "dish outline union")
    return max(un, key=lambda cv: G.AreaMassProperties.Compute(cv).Area)

def a_prism(crv, w0, w1, what):
    c2 = crv.DuplicateCurve()
    c2.Translate(A * w0)
    return solid(G.Surface.CreateExtrusion(c2, A * (w1 - w0)).ToBrep().CapPlanarHoles(TOL), what)

def to_plane_y(p, y):
    """Slide p along A until it reaches world y."""
    return p + A * ((y - p.Y) / A.Y)

# ---------------------------------------------------------------- measure the dish's most forward point (closed cells only)
open_tags = set("pod{0:02d}".format(c["num"]) for c in fulls if id(c) in open_cells)
DISH_LAYERS = ["VEND::Mirror", "VEND::DarkAlu", "VEND::MidAlu", "VEND::SteelAlu", "VEND::NFC", "VEND::Glow_Select",
               "VEND::Etch", "VEND::Etch_Light", "VEND::Body"]
y_dish_min = 1e9
for lp in DISH_LAYERS:
    for o in doc.Objects.FindByLayer(doc.Layers[LIDX[lp]]) or []:
        if (o.Attributes.Name or "")[:5] in open_tags:
            continue
        y_dish_min = min(y_dish_min, o.Geometry.GetBoundingBox(True).Min.Y)
y_fb = y_dish_min - OB["face_clear_mm"]                 # back of the face panel
y_ff = y_fb - OB["face_t_mm"]                           # front of the face panel
print("face: dish front-most y={0:.1f} (measured, open drawer excluded) -> face back y={1:.1f}, front y={2:.1f}".format(
    y_dish_min, y_fb, y_ff))

# ---------------------------------------------------------------- box extents from the opening as it lands on the face
out_open = dish_outline(bcl)
pts_ff = [to_plane_y(out_open.PointAt(t), y_ff) for t in out_open.DivideByLength(4.0, True)]
x_o = max(abs(p.X) for p in pts_ff) + mg
z_top = max(p.Z for p in pts_ff) + mg
z_open_bot = min(p.Z for p in pts_ff)
w_lin_back = hz1 + P["cell"]["actuator"]["cap_w_mm"][0] - OB["batten_gap_mm"] - OB["batten_mm"][1] - 1.0 - OB["liner_t_mm"]
ext = W2 + bcl + rw
y_back = max([wpt(su * ext, sv * (H2 + bcl + rw), w).Y for su in (-1, 1) for sv in (-1, 1)
              for w in (OB["barrel_rear_w_mm"], w_lin_back)]) + OB["back_clear_mm"]
print("box: x +/-{0:.0f}, y {1:.0f}..{2:.0f}, z {3:.0f}..{4:.0f}; opening at the face z {5:.0f}..{6:.0f}".format(
    x_o, y_ff, y_back, zb, z_top, z_open_bot, z_top - mg))

# ---------------------------------------------------------------- face + reveal: one oak piece
sleeve = a_prism(dish_outline(bcl + rw), -80.0, 900.0, "reveal outer")
sleeve = biggest(need(G.Brep.CreateBooleanIntersection(sleeve, wbox(-x_o, x_o, y_ff + 1.0, y_back, zb, z_top, "keep behind face"), TOL),
                      "reveal trimmed to the face"))
# the reveal ends just behind the cells, following the dish's curve (so it never meets a tilted cell wall)
rb = OB["reveal_behind_cell_mm"]
nu_p, nv_p, gx, gy = 13, 21, W2 + 260.0, H2 + 260.0
grid = []
for i in range(nu_p):
    for j in range(nv_p):
        uu, vv = -gx + 2 * gx * i / (nu_p - 1), -gy + 2 * gy * j / (nv_p - 1)
        grid.append(at(FP, uu, vv, w_of(uu, vv) - rb))
psrf = G.NurbsSurface.CreateThroughPoints(grid, nu_p, nv_p, 3, 3, False, False)
if psrf is None:
    raise RuntimeError("Geometry failed: reveal cut surface")
nrm = psrf.NormalAt(psrf.Domain(0).Mid, psrf.Domain(1).Mid)
back_dir = -800.0 if nrm * A > 0 else 800.0
pcut = solid(G.Brep.CreateFromOffsetFace(psrf.ToBrep().Faces[0], back_dir, TOL, False, True), "reveal cutter")
sleeve = diff(sleeve, [pcut], "reveal back edge follows the dish")
# the planting tray is sunk into the top of the box (Cassius: "sink the tray"): its floor sits just above the reveal
RF = OB["roof"]
z_box = sleeve.GetBoundingBox(True).Max.Z + pt + RF["tray_floor_clear_mm"]   # top of face/sides/back; the rim runs on to z_top
if z_top - z_box < RF["soil_below_rim_mm"] + 15.0:
    raise RuntimeError("No room for the planting tray: {0:.0f} mm between the reveal and the oak top".format(z_top - z_box))
face = wbox(-x_o, x_o, y_ff, y_fb, zb, z_box, "face slab")
face = biggest(need(G.Brep.CreateBooleanUnion([face, sleeve], TOL), "face + reveal union"))
RC = OB["reveal_colour"]
lt = RC["liner_t_mm"]
face = diff(face, [a_prism(dish_outline(bcl + lt), -120.0, 1000.0, "opening")], "face opening")   # room for the colour liner

# staves: vertical joints at the slat pitch, so the face shares the sides' rhythm (no hex outside the dish)
gw, gd = OB["stave_groove_mm"]
stp = OB["stave_pitch_mm"]
n_st = int(math.floor(2 * x_o / stp))
x_st0 = -(n_st - 1) * stp / 2.0
grooves = [wbox(x_st0 + k * stp - gw / 2.0, x_st0 + k * stp + gw / 2.0, y_ff - 1.0, y_ff + gd, zb - 1.0, z_top + 1.0, "stave joint")
           for k in range(n_st)]
grooves += [chamfer_cutter(P3(sx * x_o, y_ff, 0), VX * sx, -VY, VZ, zb - 1.0, z_top + 1.0, OB["edge_chamfer_mm"]) for sx in (-1, 1)]
face = diff(face, grooves, "stave joints + corner chamfers")

# the name, cut into the oak below the dish and left empty: "the void creates an opportunity to read" (Cassius 2026-12-07)
nd = OB["name_depth_mm"]
z_txt = zb + (z_open_bot - zb) * OB["name_height_frac"]
# fab mode (VEND_FAB = True, set before the build by the export_fab run line): the name is cut once, at the printed
# depth and with the model-only line sizes in params fab (Cassius 2026-12-09: "enlarge the vending machine line")
FAB_MODE = bool(globals().get("VEND_FAB", False))
NAME_LINES = [list(l) for l in OB["name_text"]]
if FAB_MODE:
    nd = P["fab"]["name_depth_mm"] / P["fab"]["model_scale"]
    for l, k in zip(NAME_LINES, P["fab"]["name_line_scale"]):
        l[1] = l[1] * k
cutters = []
for (txt, h, dz) in NAME_LINES:
    tpl = G.Plane(P3(0, y_ff, z_txt + dz), VX, VZ)                 # +Z of this plane is -Y: towards the viewer
    cutters += text_solids(txt, tpl, h, -nd, 0.5, OB["name_font"], 2 * x_o - 2 * mg, OB["name_bold"])
face = diff(face, cutters, "cut name")
put(face, "face_panel", "face")
print("face: {0} staves, opening follows {1} cell outlines (+{2} mm), reveal {3} mm wall ending {4} mm behind the cells".format(
    n_st, len(cells), bcl, rw, rb))

# ---------------------------------------------------------------- coloured reveal liner ("gradient collage") + pollinator inlays
def mk_mat(name, hexc, rough, metal=0.0):
    for old in list(doc.RenderMaterials):
        if old.Name == name:
            doc.RenderMaterials.Remove(old)
    m = Rhino.DocObjects.Material()
    m.Name = name
    m.DiffuseColor = System.Drawing.ColorTranslator.FromHtml(hexc)
    m.Reflectivity = 0.03 if rough > 0.5 else 0.1
    rm = Rhino.Render.RenderMaterial.CreateBasicMaterial(m, doc)
    rm.Name = name
    doc.RenderMaterials.Add(rm)
    return rm

for old in list(doc.RenderMaterials):                               # clear last build's per-facet colours
    if old.Name and (old.Name.startswith("SV_rev_") or old.Name.startswith("SV_pol_")):
        doc.RenderMaterials.Remove(old)
MATS = {}
def put_col(b, name, layer, hexc):
    if hexc not in MATS:
        MATS[hexc] = mk_mat(("SV_rev_" if layer == "VEND::Reveal" else "SV_pol_") + hexc.lstrip("#"), hexc, RC["roughness"])
    gid = add(b, layer, name)
    o = doc.Objects.FindId(gid)
    o.RenderMaterial = MATS[hexc]
    o.Attributes.ColorSource = Rhino.DocObjects.ObjectColorSource.ColorFromObject
    o.Attributes.ObjectColor = System.Drawing.ColorTranslator.FromHtml(hexc)
    o.CommitChanges()

def hex2rgb(h):
    h = h.lstrip("#")
    return [int(h[k:k + 2], 16) for k in (0, 2, 4)]

anc = sorted([(a % 360.0, hex2rgb(h)) for (a, h) in RC["anchors"]])
def colour_at(deg):
    deg %= 360.0
    for k in range(len(anc)):
        a0, c0 = anc[k]
        a1, c1 = anc[(k + 1) % len(anc)]
        span = (a1 - a0) % 360.0
        if (deg - a0) % 360.0 <= span:
            f = ((deg - a0) % 360.0) / span
            return [c0[n] + (c1[n] - c0[n]) * f for n in range(3)], (k if f < 0.5 else (k + 1) % len(anc))
    return anc[0][1], 0

rng_c = random.Random(RC["seed"])
segs = list(out_open.DuplicateSegments())
uv = lambda p: ((p - FP.Origin) * X, (p - FP.Origin) * U)
area2 = sum(uv(sg.PointAtStart)[0] * uv(sg.PointAtEnd)[1] - uv(sg.PointAtEnd)[0] * uv(sg.PointAtStart)[1] for sg in segs)
facets = []
for k, sg in enumerate(segs):
    pa, pb = sg.PointAtStart, sg.PointAtEnd
    (ua, va), (ub, vb_) = uv(pa), uv(pb)
    du, dv = ub - ua, vb_ - va
    L = math.hypot(du, dv)
    if L < 1.0:
        continue
    nu_, nv_ = (dv / L, -du / L) if area2 > 0 else (-dv / L, du / L)     # outward, away from the dish
    n_w = X * nu_ + U * nv_
    fa, fb = to_plane_y(pa, y_ff + 0.2), to_plane_y(pb, y_ff + 0.2)
    ba, bb_ = at(FP, ua, va, w_of(ua, va) - rb), at(FP, ub, vb_, w_of(ub, vb_) - rb)
    quad = need(G.Brep.CreatePlanarBreps(G.PolylineCurve([ba, bb_, fb, fa, ba]), TOL), "liner facet")[0]
    strip = solid(quad.Faces[0].CreateExtrusion(G.LineCurve(P3(0, 0, 0), P3(0, 0, 0) + n_w * (lt + 0.3)), True), "liner strip")
    um, vm = (ua + ub) / 2.0, (va + vb_) / 2.0
    deg = math.degrees(math.atan2(vm / H2, um / W2))
    rgb, near = colour_at(deg + 360.0 * RC["jitter_turn"] * rng_c.uniform(-1, 1))
    lf = 1.0 + RC["jitter_light"] * rng_c.uniform(-1, 1)
    hexc = "#{0:02X}{1:02X}{2:02X}".format(*[int(max(0, min(255, c * lf))) for c in rgb])
    put_col(strip, "reveal_facet{0:03d}".format(k), "VEND::Reveal", hexc)
    depth = abs(((fa - ba) * A + (fb - bb_) * A) / 2.0)
    facets.append({"k": k, "deg": deg % 360.0, "near": near, "L": L, "depth": depth, "a": pa, "b": pb, "n": n_w,
                   "mid_front": (fa + fb) / 2.0, "mid_back": (ba + bb_) / 2.0})
print("reveal liner: {0} coloured facets, {1} tones".format(len(facets), len(MATS)))

PO = OB["pollinators"]
def pollinator(kind, pl, s):
    if kind == "bee":
        return bunion([ell(pl, 0, 0, 0.22 * s, 0.34 * s, 0), circ(pl, 0, 0.42 * s, 0.14 * s),
                       ell(pl, -0.27 * s, 0.14 * s, 0.25 * s, 0.12 * s, math.radians(-25)), ell(pl, 0.27 * s, 0.14 * s, 0.25 * s, 0.12 * s, math.radians(25))])
    if kind == "butterfly":
        parts = [ell(pl, 0, 0, 0.05 * s, 0.32 * s, 0)]
        for sx in (-1, 1):
            parts += [ell(pl, sx * 0.26 * s, 0.16 * s, 0.30 * s, 0.17 * s, sx * math.radians(30)),
                      ell(pl, sx * 0.20 * s, -0.16 * s, 0.20 * s, 0.16 * s, -sx * math.radians(30)),
                      ell(pl, sx * 0.24 * s, -0.36 * s, 0.045 * s, 0.13 * s, sx * math.radians(15))]
        return bunion(parts)
    if kind == "hummingbird":
        return bunion([ell(pl, 0, 0, 0.14 * s, 0.30 * s, math.radians(-20)), circ(pl, 0.10 * s, 0.30 * s, 0.11 * s),
                       ell(pl, 0.27 * s, 0.43 * s, 0.025 * s, 0.17 * s, math.radians(-50)),
                       ell(pl, -0.17 * s, 0.14 * s, 0.10 * s, 0.30 * s, math.radians(40)),
                       ell(pl, -0.06 * s, -0.36 * s, 0.07 * s, 0.15 * s, math.radians(10))])
    raise RuntimeError("Unknown pollinator " + kind)

cand = sorted([f for f in facets if f["depth"] >= PO["min_depth_mm"] and f["L"] >= 40.0], key=lambda f: f["deg"])
n_pol = PO["each"] * len(PO["kinds"])
if len(cand) < n_pol:
    raise RuntimeError("Only {0} reveal facets deep enough for {1} pollinators".format(len(cand), n_pol))
for i in range(n_pol):
    f = cand[int((i + 0.5) * len(cand) / n_pol)]
    kind = PO["kinds"][i % len(PO["kinds"])]
    d_ = f["b"] - f["a"]
    d_.Unitize()
    if (G.Vector3d.CrossProduct(d_, A) * f["n"]) > 0:              # plane normal must face into the opening (-n)
        d_ = -d_
    org = (f["mid_front"] + f["mid_back"]) / 2.0
    ipl = G.Plane(org, d_, A)
    s_ = min(PO["size_mm_max"], f["L"] * PO["fit"][0], f["depth"] * PO["fit"][1])
    inv = anc[(f["near"] + 2) % len(anc)][1]                       # the opposite colour on the wheel
    hexc = "#{0:02X}{1:02X}{2:02X}".format(*[int(c) for c in inv])
    for b in planar(pollinator(kind, ipl, s_), kind):
        ex = solid(b.Faces[0].CreateExtrusion(G.LineCurve(org, org + ipl.ZAxis * PO["inlay_mm"]), True), kind + " inlay")
        put_col(ex, "pollinator_{0}_{1}".format(kind, i), "VEND::Pollinator", hexc)
    print("pollinator {0}: facet {1} at {2:.0f} deg, {3:.0f} mm, colour {4}".format(kind, f["k"], f["deg"], s_, hexc))

# ---------------------------------------------------------------- generic slatted panel: perimeter, vertical slats, backing
def inset_poly(poly, d):
    n = len(poly)
    lines = []
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        ex, ey = x2 - x1, y2 - y1
        L = math.hypot(ex, ey)
        lines.append(((x1 - ey / L * d, y1 + ex / L * d), (ex, ey)))
    out = []
    for i in range(n):
        (p, r), (q, s) = lines[i - 1], lines[i]
        den = r[0] * s[1] - r[1] * s[0]
        tt = ((q[0] - p[0]) * s[1] - (q[1] - p[1]) * s[0]) / den
        out.append((p[0] + r[0] * tt, p[1] + r[1] * tt))
    return out

def lattice_panel(name, org, e1, e2, n_in, poly, fr=None, skip_edges=(), slats=True, backing=None):
    """Panel in the plane org + e1*s + e2*t (n_in points into the box); poly is a CCW rectangle in (s, t).
    fr: frame member size. Slats run tight between the frame members' inner faces (0.5 mm overlap)."""
    fr = fr or post
    def P2(s, t, off=0.0):
        return org + e1 * s + e2 * t + n_in * off
    n = len(poly)
    for i in range(n):
        if i in skip_edges:
            continue
        a, b = poly[i], poly[(i + 1) % n]
        ex, ey = b[0] - a[0], b[1] - a[1]
        L = math.hypot(ex, ey)
        nx, ny = -ey / L, ex / L
        h = fr / 2.0
        put(beam(P2(a[0] + nx * h, a[1] + ny * h), P2(b[0] + nx * h, b[1] + ny * h), fr, fr, n_in, name + " frame"),
            "{0}_frame{1}".format(name, i), "frame")
    inner = inset_poly(poly, fr)
    s_lo, s_hi = min(p[0] for p in inner), max(p[0] for p in inner)
    t_lo, t_hi = min(p[1] for p in inner), max(p[1] for p in inner)
    if slats:
        n_sl = int(math.floor((s_hi - s_lo) / spitch))
        off = s_lo + ((s_hi - s_lo) - (n_sl - 1) * spitch) / 2.0
        for k in range(n_sl):
            sc = off + k * spitch
            put(beam(P2(sc, t_lo - 0.5, sd / 2.0), P2(sc, t_hi + 0.5, sd / 2.0), sd, sw, n_in, name + " slat"),
                "{0}_slat{1:02d}".format(name, k), "slat")
    for (bp, blay) in (backing or []):
        crv = G.PolylineCurve([P2(s, t, sd + 1.0) for (s, t) in bp] + [P2(bp[0][0], bp[0][1], sd + 1.0)])
        f0 = need(G.Brep.CreatePlanarBreps(crv, TOL), name + " backing")[0]
        slab = G.Brep.CreateFromOffsetFace(f0.Faces[0], pt, TOL, False, True)
        put(solid(slab, name + " backing"), name + "_backing", "panel", blay)
    return inner

flipx = lambda poly: [(-p[0], p[1]) for p in reversed(poly)]

# ---------------------------------------------------------------- sides: upright rectangles behind the face
side_poly = [(y_fb, zb), (y_back, zb), (y_back, z_box), (y_fb, z_box)]
for sx in (-1, 1):
    tag = "side" + ("L" if sx < 0 else "R")
    org = P3(sx * (x_o - post / 2.0), 0, 0)
    bk = inset_poly(side_poly, post - 0.5)
    if sx > 0:
        lattice_panel(tag, org, VY, VZ, -VX, side_poly, backing=[(bk, PAN)])
    else:
        lattice_panel(tag, org, -VY, VZ, VX, flipx(side_poly), backing=[(flipx(bk), PAN)])

# ---------------------------------------------------------------- back: fixed frame, solid kick with the cable gland, framed service door
DR = OB["door"]
dg, dfr, kick = DR["gap_mm"], DR["frame_mm"], DR["kick_h_mm"]
xi = x_o - post                                          # inner face of the side posts
back_poly = flipx([(-xi, zb), (xi, zb), (xi, z_box), (-xi, z_box)])
bottom = [i for i in range(4) if back_poly[i][1] == zb and back_poly[(i + 1) % 4][1] == zb]   # the kick replaces the bottom rail
lattice_panel("back", P3(0, y_back - post / 2.0, 0), -VX, VZ, -VY, back_poly, skip_edges=bottom, slats=False)
put(wbox(-xi + post, xi - post, y_back - post, y_back, zb, zb + kick, "rear kick"), "rear_kick", "frame")
d_poly = [(-xi + post + dg, zb + kick + dg), (xi - post - dg, zb + kick + dg), (xi - post - dg, z_box - post - dg), (-xi + post + dg, z_box - post - dg)]
lattice_panel("door", P3(0, y_back - dfr / 2.0 - 4.0, 0), -VX, VZ, -VY, flipx(d_poly), fr=dfr,   # door face 4 mm inside the frame
              backing=[(flipx(inset_poly(d_poly, dfr - 0.5)), PAN)])
kr, kl = DR["hinge_knuckle_mm"]
for k, hz in enumerate(DR["hinge_z_mm"]):
    put(G.Cylinder(G.Circle(G.Plane(P3(-xi + post + dg / 2.0, y_back - 4.0, hz - kl / 2.0), VZ), kr / 2.0), kl).ToBrep(True, True),
        "door_hinge_knuckle{0}".format(k), "hardware", METAL)
lx = xi - post - dg - dfr / 2.0
rr, rt_ = DR["lock_rose_mm"]
br_, bt_ = DR["lock_barrel_mm"]
if rr > dfr - 2.0:
    raise RuntimeError("Lock rose ({0} mm) does not fit on the {1} mm door stile".format(rr, dfr))
put(G.Cylinder(G.Circle(G.Plane(P3(lx, y_back - 4.0, DR["lock_z_mm"]), VY), rr / 2.0), rt_).ToBrep(True, True), "door_lock_rose", "hardware", METAL)
put(G.Cylinder(G.Circle(G.Plane(P3(lx, y_back - 4.0 + rt_, DR["lock_z_mm"]), VY), br_ / 2.0), bt_).ToBrep(True, True), "door_lock_barrel", "hardware", DARK)
cdd, cgd = OB["cable_gland_mm"]
zg = zb + kick / 2.0
put(G.Cylinder(G.Circle(G.Plane(P3(0, y_back, zg), VY), cgd / 2.0), 6.0).ToBrep(True, True), "cable_gland", "hardware", METAL)
# the cable runs inside: in through the gland, down behind the kick and out through the steel base channel into the ground
yc = y_back - post - cdd / 2.0 - 4.0
put(pipe(P3(0, y_back - 2.0, zg), P3(0, yc, zg), cdd, "conduit in"), "conduit_in", "hardware", DARK)
put(pipe(P3(0, yc, zg), P3(0, yc, -OB["conduit_below_ground_mm"]), cdd, "conduit down"), "conduit_down", "hardware", DARK)

# ---------------------------------------------------------------- recessed steel base channel (the oak never touches the paving)
rcs = OB["base_recess_mm"]
put(wbox(-x_o + rcs, x_o - rcs, y_ff + rcs, y_back - rcs, 0.0, zb + 1.0, "base channel"), "base_channel", "hardware", STEEL)

# ---------------------------------------------------------------- planted roof: oak tray, soil, native wildflowers
rt = RF["rim_t_mm"]
put(wbox(-xi, xi, y_fb, y_back - post, z_box - pt, z_box, "tray floor"), "tray_floor", "panel", PAN)
rim = diff(wbox(-x_o, x_o, y_ff, y_back, z_box, z_top, "rim"),
           [wbox(-x_o + rt, x_o - rt, y_ff + rt, y_back - rt, z_box - 1.0, z_top + 1.0, "rim hole")], "rim")
zr = z_top
cc = RF["chamfer_mm"]
rim = diff(rim, [chamfer_cutter(P3(0, y_ff, zr), -VY, VZ, VX, -x_o - 1, x_o + 1, cc),
                 chamfer_cutter(P3(0, y_back, zr), VY, VZ, VX, -x_o - 1, x_o + 1, cc),
                 chamfer_cutter(P3(-x_o, 0, zr), -VX, VZ, VY, y_ff - 1, y_back + 1, cc),
                 chamfer_cutter(P3(x_o, 0, zr), VX, VZ, VY, y_ff - 1, y_back + 1, cc)], "rim chamfers")
put(rim, "roof_rim", "roof")
z_soil = zr - RF["soil_below_rim_mm"]
put(wbox(-x_o + rt + 0.5, x_o - rt - 0.5, y_ff + rt + 0.5, y_back - rt - 0.5, z_box, z_soil, "soil"), "roof_soil", "roof", "VEND::Soil")
# scupper: a dark-steel spout at the rear-right corner, just above the tray floor, with a drip lip at its end
sw_, sh_, sp_ = RF["scupper_mm"]
st_, sdrop = RF["scupper_sheet_mm"], RF["scupper_lip_drop_mm"]
xs_ = xi - sw_
zs_ = z_box + st_
put(wbox(xs_ - sw_ / 2.0, xs_ + sw_ / 2.0, y_back - rt - 1.0, y_back + sp_, zs_, zs_ + st_, "spout floor"), "scupper_floor", "hardware", STEEL)
for sx_ in (-1, 1):
    x_in, x_out = xs_ + sx_ * (sw_ / 2.0 - st_), xs_ + sx_ * sw_ / 2.0
    put(wbox(min(x_in, x_out), max(x_in, x_out), y_back - rt - 1.0, y_back + sp_, zs_, zs_ + sh_, "spout cheek"), "scupper_cheek", "hardware", STEEL)
put(wbox(xs_ - sw_ / 2.0, xs_ + sw_ / 2.0, y_back + sp_ - st_, y_back + sp_, zs_ - sdrop, zs_ + st_, "drip lip"), "scupper_lip", "hardware", STEEL)

PL = OB["plants"]
rng = random.Random(PL["seed"])
BLOOM = {"bloom_orange": "VEND::Bloom_Orange", "bloom_violet": "VEND::Bloom_Violet",
         "bloom_lavender": "VEND::Bloom_Lavender", "bloom_yellow": "VEND::Bloom_Yellow"}
ec = rt + PL["edge_clear_mm"]

def ellipsoid(c, rx, ry, rz, yaw, tilt):
    s = G.Sphere(G.Point3d.Origin, 1.0).ToNurbsSurface()
    s.Transform(G.Transform.Scale(G.Plane.WorldXY, rx, ry, rz))
    s.Transform(G.Transform.Rotation(tilt, VY, G.Point3d.Origin))
    s.Transform(G.Transform.Rotation(yaw, VZ, G.Point3d.Origin))
    s.Transform(G.Transform.Translation(G.Vector3d(c)))
    return s.ToBrep()

# a low leaf mat over the whole tray: tufts on a jittered grid, leaves mounding just above the flush rim
tsp = PL["tuft_spacing_mm"]
tufts = []
nx_t, ny_t = int((2 * (x_o - ec)) // tsp), int((y_back - y_ff - 2 * ec) // tsp)
for i in range(nx_t + 1):
    for j in range(ny_t + 1):
        tufts.append((-x_o + ec + i * (2 * (x_o - ec)) / max(nx_t, 1) + rng.uniform(-tsp / 4, tsp / 4),
                      y_ff + ec + j * (y_back - y_ff - 2 * ec) / max(ny_t, 1) + rng.uniform(-tsp / 4, tsp / 4)))
lx_, ly_, lz_ = PL["leaf_mm"]
for k, (px, py) in enumerate(tufts):
    base = P3(px, py, z_soil)
    for j in range(rng.randint(*PL["tuft_leaves"])):
        yaw = rng.uniform(0, 2 * math.pi)
        c_ = base + G.Vector3d(math.cos(yaw) * PL["leaf_out_mm"], math.sin(yaw) * PL["leaf_out_mm"], rng.uniform(*PL["leaf_rise_mm"]))
        put(ellipsoid(c_, lx_, ly_, lz_, yaw, -math.radians(PL["leaf_tilt_deg"])), "tuft{0:03d}_leaf{1}".format(k, j), "plant", "VEND::Leaf")

# fewer flowering stems, rising from random tufts
HD = PL["heads"]
for s_, (px, py) in enumerate(rng.sample(tufts, min(PL["stems"], len(tufts)))):
    kind, mat, code = PL["kinds"][rng.randrange(len(PL["kinds"]))]
    lay = BLOOM[mat]
    base = P3(px, py, z_soil)
    lean = PL["lean_mm"]
    top = base + G.Vector3d(rng.uniform(-lean, lean), rng.uniform(-lean, lean), rng.uniform(*PL["h_mm"]))
    put(pipe(base + G.Vector3d(0, 0, 4.0), top, PL["stem_d_mm"], "stem"), "stem{0:02d}".format(s_), "plant", "VEND::Leaf")
    nm = "bloom{0:02d}_{1}".format(s_, code)
    if kind == "cup":                                     # poppy: four cupped petals
        h_ = HD["cup"]
        for i in range(4):
            a = math.radians(90 * i + 45)
            put(ellipsoid(top + G.Vector3d(math.cos(a) * h_["ring_mm"], math.sin(a) * h_["ring_mm"], h_["petal_mm"][1] - 1.0),
                          h_["petal_mm"][0], h_["petal_mm"][1], h_["petal_mm"][2], a, -math.radians(h_["tilt_deg"])), nm, "plant", lay)
    elif kind == "spike":                                 # lupine: whorled spike, buds shrinking upward
        h_ = HD["spike"]
        d = top - base
        d.Unitize()
        n_ = h_["buds"]
        for i in range(n_):
            f_ = i / float(n_ - 1)
            put(G.Sphere(top - d * h_["len_mm"] * (1.0 - f_), h_["bud_r_mm"][0] + (h_["bud_r_mm"][1] - h_["bud_r_mm"][0]) * f_).ToBrep(), nm, "plant", lay)
    elif kind == "curl":                                  # phacelia: coiled head
        h_ = HD["curl"]
        yaw = rng.uniform(0, 2 * math.pi)
        n_ = h_["buds"]
        for i in range(n_):
            f_ = i / float(n_ - 1)
            a = math.radians(-30 + 45 * i)
            r = h_["r_mm"][0] + (h_["r_mm"][1] - h_["r_mm"][0]) * f_
            put(G.Sphere(top + G.Vector3d(math.cos(yaw) * r * math.cos(a), math.sin(yaw) * r * math.cos(a), r * math.sin(a)),
                         h_["bud_r_mm"][0] + (h_["bud_r_mm"][1] - h_["bud_r_mm"][0]) * f_).ToBrep(), nm, "plant", lay)
    else:                                                 # tidy tips: flat rayed disc
        put(ellipsoid(top, HD["ray"]["r_mm"], HD["ray"]["r_mm"], HD["ray"]["t_mm"], 0.0, 0.0), nm, "plant", lay)
spots = tufts

# ---------------------------------------------------------------- battens + standoffs carry the dish's backing shell (dark: invisible through seams)
bwid, bdep = OB["batten_mm"]
cap_back = hz1 + P["cell"]["actuator"]["cap_w_mm"][0]
w_bat = cap_back - OB["batten_gap_mm"] - bdep / 2.0
cell_uv = [(c["u"], c["v"]) for c in fulls]
so = OB["standoff_mm"]
for vb in OB["batten_v_mm"]:
    put(beam(wpt(-xi, vb, w_bat), wpt(xi, vb, w_bat), bdep, bwid, A, "batten"), "batten_v{0:.0f}".format(vb), "hardware", DARK)
    for su in (-1, 1):
        best, best_d = None, -1.0
        for i in range(-12, 13):
            for j in range(-12, 13):
                uu, vv = su * W2 * 0.5 + i * 4.0, vb + j * 4.0
                d_min = min(math.hypot(uu - cu, vv - cv) for (cu, cv) in cell_uv)
                if d_min > best_d:
                    best, best_d = (uu, vv), d_min
        if best_d < P["cell"]["actuator"]["barrel_flat_mm"] / math.sqrt(3.0) + so / 2.0 + 5.0:
            raise RuntimeError("No standoff gap between barrels near batten v={0}: {1:.1f} mm".format(vb, best_d))
        uu, vv = best
        put(beam(wpt(uu, vv, w_bat + bdep / 2.0 - 1.0), wpt(uu, vv, w_of(uu, vv) + hz1 - 11.0), so, so, X, "standoff"),
            "standoff_{0}_{1:.0f}".format("L" if su < 0 else "R", vb), "hardware", DARK)
w_lin = w_bat - bdep / 2.0 - 1.0
put(solid(box(FP, -ext, ext, -H2 - bcl - rw, H2 + bcl + rw, w_lin - OB["liner_t_mm"], w_lin, "liner"), "liner"), "pocket_liner", "panel", DARK)

# ---------------------------------------------------------------- check: the face/reveal touches no outer-ring cell part
ring = set()
for c in cells:
    if abs(c["u"]) > W2 - 1.15 * pitch or abs(c["v"]) > H2 - 1.05 * pitch:   # outer ring of cells
        ring.add("nfc" if c is nfc else "pod{0:02d}".format(c["num"]))
hits, checked = [], 0
for lp in DISH_LAYERS + ["VEND::Drawers", "VEND::Packet"]:
    for o in doc.Objects.FindByLayer(doc.Layers[LIDX[lp]]) or []:
        nm = o.Attributes.Name or ""
        if nm.split("_")[0] not in ring and nm[:5] not in open_tags:
            continue
        g = o.Geometry
        if not isinstance(g, G.Brep):
            continue
        checked += 1
        ok, crvs, pts_ = G.Intersect.Intersection.BrepBrep(face, g, TOL)
        if ok and ((crvs and len(crvs) > 0) or (pts_ and len(pts_) > 0)):
            hits.append(nm)
print("clash check: {0} outer-ring / open-drawer parts against the face + reveal: {1} touching {2}".format(checked, len(hits), hits[:8]))
if hits:
    raise RuntimeError("Face/reveal clashes with: {0}".format(hits[:8]))

print("BOX {0}: outer {1:.0f} W x {2:.0f} D; oak z {3:.0f}..{4:.0f}, rim to {5:.0f} (tray floor {8:.0f}); reveal depth top {6:.0f} / bottom {7:.0f} mm".format(
    OB["version"], 2 * x_o, y_back - y_ff, zb, z_top, zr,
    wpt(0, H2, w_of(0, H2)).Y - y_fb, wpt(0, -H2, w_of(0, -H2)).Y - y_fb, z_box))
print("BOX parts: {0}; plants {1}".format(n_box, len(spots)))
