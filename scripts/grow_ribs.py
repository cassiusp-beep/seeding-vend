"""SEEDING Vend v22: Engineered S-curve chassis frame + curved dish backing + restrained organic tendrils.

Replaces the noisy 149-brace parametric web with:
  1. 3 S-curve load-bearing chassis rails (spine) that follow the concave dish curve up to the top row
     and sweep out in an inverse curve down to a unified grounded base ring.
  2. 4 horizontal parabolic subframe arches tying the dish housings to the chassis rails.
  3. 2 restrained lower-front botanical tendrils (tucked cleanly into hex seams, >= 8 mm dia).
  4. (removed v44) 2 right-side perch ribs that carried the butterflies.
  5. ~30 clean structural truss struts + 6 surgical lime node pins (< 2% surface).
"""
import json, math, os, sys
import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = json.load(open(os.path.join(REPO, "params.json")))
D, FD, SL, CE = P["dish"], P["field"], P["slab"], P["cell"]

t = math.radians(D["tilt_back_deg"])
A = np.array([0.0, -math.cos(t), math.sin(t)])          # panel normal toward viewer
X = np.array([1.0, 0.0, 0.0])
U = np.cross(A, X)                                       # panel up
C = np.array([0.0, 0.0, D["center_z_mm"]])
FU, FV = D["focal_length_u_mm"], D["focal_length_v_mm"]
W2, H2 = FD["width_mm"] / 2.0, FD["height_mm"] / 2.0
hz1 = -CE["housing_front_setback_mm"] - CE["housing_depth_mm"]
w_back = hz1 - SL["back_gap_mm"] - SL["back_plate_t_mm"]

def from_panel(u, v, w):
    return C + X * u + U * v + A * w

def w_dish(u, v):
    return (u * u) / (4.0 * FU) + (v * v) / (4.0 * FV)

def eval_bezier(pts, n=36):
    pts = np.array(pts, float)
    m = len(pts) - 1
    ts = np.linspace(0.0, 1.0, n)
    out = np.zeros((n, 3))
    for i in range(m + 1):
        coef = math.comb(m, i) * (ts ** i) * ((1.0 - ts) ** (m - i))
        out += coef[:, None] * pts[i][None, :]
    return out

def dish_back_pt(u, v, offset=-54.0):
    return from_panel(u, v, w_dish(u, v) + offset)

# 1. Primary S-curve chassis rails (follow dish curve on upper 2/3, inverse curve to wide grounded base)
RIB_SPECS = [
    # id 0: Left chassis rail (u = -165), cradling behind the rear actuator canisters with >= 10 mm clearance
    ("spine", [
        [-235, 225, 0],
        [-215, 270, 260],
        [-185, 245, 580],
        dish_back_pt(-165, -240, -134),
        dish_back_pt(-165, 160, -132),
        dish_back_pt(-165, 565, -126),
    ], 24.0, 10.5, 44),
    # id 1: Center primary spine (u = 0)
    ("spine", [
        [0, 255, 0],
        [0, 305, 290],
        [0, 265, 620],
        dish_back_pt(0, -240, -138),
        dish_back_pt(0, 160, -134),
        dish_back_pt(0, 565, -126),
    ], 28.0, 11.0, 46),
    # id 2: Right chassis rail (u = +165)
    ("spine", [
        [235, 225, 0],
        [215, 270, 260],
        [185, 245, 580],
        dish_back_pt(165, -240, -134),
        dish_back_pt(165, 160, -132),
        dish_back_pt(165, 565, -126),
    ], 24.0, 10.5, 44),

    # 2. Front-stabilizing inverse-curve struts (sweep cleanly INTO the left/right chassis rails at z ~ 840)
    ("front_leg", [
        [-255, -85, 0],
        [-245, 15, 240],
        [-195, 140, 540],
        dish_back_pt(-165, -240, -134),
    ], 20.0, 13.0, 32),
    ("front_leg", [
        [255, -85, 0],
        [245, 15, 240],
        [195, 140, 540],
        dish_back_pt(165, -240, -134),
    ], 20.0, 13.0, 32),

    # 3. Restrained front-left botanical tendrils (proud over lower-left DarkAlu hexes, wrapping cleanly into rear spine/backing)
    ("front", [
        [-275, -55, 0],
        [-295, -105, 290],
        from_panel(-255, -455, w_dish(-255, -455) + 26),
        from_panel(-W2 - 22, -240, w_dish(-W2 - 22, -240) - 24),
        dish_back_pt(-165, 160, -132),
    ], 16.0, 6.5, 38),
    ("front", [
        [-180, -110, 0],
        [-195, -180, 240],
        from_panel(-105, -545, w_dish(-105, -545) + 30),
        from_panel(-205, -455, w_dish(-205, -455) + 26),
        dish_back_pt(-165, -240, -134),
    ], 14.5, 6.0, 38),

    # 4. Right-side sweeping organic perch tendrils branching monotonically upward from the right chassis rail
    ("right", [
        dish_back_pt(165, -80, -132),
        [295, 80, 1140],
        [375, 15, 1340],
        from_panel(W2 + 64, 410, w_dish(W2 + 64, 410) + 10),
    ], 13.0, 5.0, 38),
    ("right", [
        dish_back_pt(165, -240, -134),
        [285, 70, 960],
        [370, 5, 1080],
        from_panel(W2 + 64, 15, w_dish(W2 + 64, 15) + 10),
    ], 12.5, 4.8, 36),
]

# Horizontal parabolic subframe arches graded by height (13 -> 8.0 mm), reaching top row (v = 565)
ARCH_VS = [-420, -140, 160, 420, 565]
ARCH_RS = [13.0, 11.5, 10.0, 9.0, 8.0]
ARCH_US = [-165, -80, 0, 80, 165]
for av, ar in zip(ARCH_VS, ARCH_RS):
    cpts = [dish_back_pt(au, av, -130.0) for au in ARCH_US]
    RIB_SPECS.append(("arch", cpts, ar, ar, 24))

ribs = []
for idx, (grp, cpts, r0, r1, n) in enumerate(RIB_SPECS):
    n_smooth = max(24, n)
    if grp == "arch":
        us = np.linspace(ARCH_US[0], ARCH_US[-1], n_smooth)
        av = ARCH_VS[idx - 9]
        pts = np.array([dish_back_pt(u, av, -130.0) for u in us])
        radii = np.full(n_smooth, r0)
    else:
        pts = eval_bezier(cpts, n_smooth)
        pts[:, 2] = np.maximum(pts[:, 2], 0.0)
        t_param = np.linspace(0.0, 1.0, n_smooth)
        radii = r0 + (r1 - r0) * (t_param ** 0.85)
    ribs.append({
        "id": idx,
        "group": grp,
        "pts": pts.round(2).tolist(),
        "r": radii.round(2).tolist(),
    })

# Clean, engineered structural truss struts (toned down from 149 -> ~32 purposeful members)
braces = []
def add_truss(i, j, fracs_i, fracs_j, d=12.0):
    pa = np.array(ribs[i]["pts"])
    pb = np.array(ribs[j]["pts"])
    for fi, fj in zip(fracs_i, fracs_j):
        p0 = pa[min(len(pa) - 1, max(0, int(fi * (len(pa) - 1))))]
        p1 = pb[min(len(pb) - 1, max(0, int(fj * (len(pb) - 1))))]
        if 30.0 < np.linalg.norm(p0 - p1) < 420.0:
            braces.append([p0.round(2).tolist(), p1.round(2).tolist(), d])

# Spine triangular trussing (0-1, 1-2, front legs 3-0 and 4-2; right tendrils branch directly off rail 2 with zero ladder rungs)
add_truss(0, 1, [0.10, 0.25, 0.42, 0.60, 0.78, 0.94, 0.99], [0.22, 0.38, 0.56, 0.74, 0.90, 0.99, 0.88], 12.5)
add_truss(2, 1, [0.10, 0.25, 0.42, 0.60, 0.78, 0.94, 0.99], [0.22, 0.38, 0.56, 0.74, 0.90, 0.99, 0.88], 12.5)
add_truss(3, 0, [0.20, 0.55, 0.88], [0.12, 0.28, 0.45], 12.0)
add_truss(4, 2, [0.20, 0.55, 0.88], [0.12, 0.28, 0.45], 12.0)
# Left-rib tie + upper outriggers. (The right-side butterfly perch ribs and their 2 tie struts were removed in v44:
# Cassius 2026-12-07, "Remove both", after the butterflies went. Their specs stay above so the arch indices hold.)
add_truss(5, 0, [0.45, 0.72], [0.42, 0.68], 11.0)

# 6 clean surgical lime node pins at primary spine-truss junctions
pins = []
for b_idx in (1, 3, 7, 9, 13, 16):
    if b_idx < len(braces):
        pins.append({"p": braces[b_idx][0], "r": 10.0})

# Ground feet (where grounded ribs meet z = 0)
feet = [{"p": rb["pts"][0], "d": round(rb["r"][0] * 2.4, 1)}
        for rb in ribs if rb["group"] in ("spine", "front_leg", "front")]

# Rear attach points along the 3 spine rails to tie cleanly into pod housings
attach_links = []
for rb in ribs:
    if rb["group"] == "spine":
        for frac in (0.45, 0.62, 0.78, 0.92, 1.0):
            k = min(len(rb["pts"]) - 1, int(frac * (len(rb["pts"]) - 1)))
            attach_links.append(rb["pts"][k])

# Machined dark-graphite junction collars ONLY at rear branch junctions (no ball caps on front tendril tips)
front_collars = []   # these sat on the right perch ribs, removed in v44
ribs = [rb for rb in ribs if rb["group"] != "right"]   # v44: drop the 2 bare perch ribs (after braces and pins are made)

# Unified dark-graphite base ring polygon (ties all ground feet into a single engineered footprint)
base_ring = [
    [-295, -85, 0],
    [-190, -110, 0],
    [0, -118, 0],
    [195, -105, 0],
    [280, -40, 0],
    [275, 115, 0],
    [235, 225, 0],
    [115, 265, 0],
    [0, 275, 0],
    [-125, 265, 0],
    [-245, 225, 0],
    [-305, 95, 0],
]

out = {
    "version": P["version"],
    "ribs": ribs,
    "braces": braces,
    "pins": pins,
    "feet": feet,
    "attach_links": attach_links,
    "front_collars": front_collars,
    "base_ring": base_ring,
    "stats": {
        "ribs": len(ribs),
        "braces": len(braces),
        "pins": len(pins),
        "feet": len(feet),
        "attach_links": len(attach_links),
        "min_brace_d_mm": min(b[2] for b in braces),
    },
}
os.makedirs(os.path.join(REPO, "scripts", "out"), exist_ok=True)
out_path = os.path.join(REPO, "scripts", "out", "ribs_{0}.json".format(P["version"]))
json.dump(out, open(out_path, "w"))
print(json.dumps(out["stats"], indent=1))
print("wrote", out_path)

if "--preview" in sys.argv:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 3, figsize=(15, 6), dpi=150)
    cols = {"spine": "#1D2228", "front_leg": "#2A3038", "arch": "#3A424D", "front": "#4A525D", "right": "#252A30"}
    for ax, (xi, yi, title) in zip(axs, [(0, 2, "front (x,z)"), (1, 2, "side (y,z)"), (0, 1, "top (x,y)")]):
        for rb in ribs:
            p = np.array(rb["pts"])
            ax.plot(p[:, xi], p[:, yi], color=cols.get(rb["group"], "#333"), lw=1.8)
        for p0, p1, d in braces:
            ax.plot([p0[xi], p1[xi]], [p0[yi], p1[yi]], color="#5B636E", lw=0.9, alpha=0.8)
        for pin in pins:
            ax.scatter([pin["p"][xi]], [pin["p"][yi]], color="#C8DA3A", s=24, zorder=5)
        br = np.array(base_ring + [base_ring[0]])
        ax.plot(br[:, xi], br[:, yi], color="#111", lw=2.2, ls="--")
        ax.set_aspect("equal"); ax.set_title(title); ax.grid(True, alpha=0.25)
    idx_out = sys.argv.index("--preview") + 1
    out_png = sys.argv[idx_out] if idx_out < len(sys.argv) else os.path.join(REPO, "renders", "v22_frame_diagram.png")
    fig.tight_layout(); fig.savefig(out_png); plt.close(fig)
    print("wrote", out_png)
