"""SEEDING Vend: grow the three-density space frame (the "bush") from params.json.

Cassius 2026-12-07: a space frame, organised like a bush the mirror rises from, less dense with three levels of density.
Every member is a straight strut between ball nodes. Nothing organic or tubular.

  PRIMARY (heavy): thick struts (24-52 mm) and big nodes along branching paths grown by space colonization
     (Runions et al. 2007) from one root crown toward attractors in the bush volume and attach points up
     the panel back. Braced between neighbouring branches.
  SECONDARY (medium): triangulated structural bays (12-16 mm) around the heavy core and rear spine.
  TERTIARY (fine): sparse outer triangulated cloud (7-8.5 mm) grading out to the irregular edge.
  TIES: heavy -> medium -> fine, so all three densities read as one continuous space frame.

The front mirror face stays clear of crossing struts.
Output: scripts/out/bush_<version>.json, read by build_vend.py.
Run:  python3 scripts/grow_bush.py   (numpy + scipy; optional preview: --preview <png>)
"""
import json, math, os, sys
import numpy as np
from scipy.spatial import Delaunay, cKDTree

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = json.load(open(os.path.join(REPO, "params.json")))
B = P["bush"]
HV, MD, FN = B["heavy"], B["medium"], B["fine"]
rng = np.random.default_rng(B["seed"])

# ---------------------------------------------------------------- panel frame (same maths as build_vend.py)
D, FD, SL, CE = P["dish"], P["field"], P["slab"], P["cell"]
t = math.radians(D["tilt_back_deg"])
A = np.array([0.0, -math.cos(t), math.sin(t)])          # panel normal, toward the viewer
X = np.array([1.0, 0.0, 0.0])
U = np.cross(A, X)                                       # panel up, leaning back
C = np.array([0.0, 0.0, D["center_z_mm"]])
FU, FV = D["focal_length_u_mm"], D["focal_length_v_mm"]
W2, H2, rw = FD["width_mm"] / 2.0, FD["height_mm"] / 2.0, SL["rim_w_mm"]
w_front = W2 * W2 / (4 * FU) + H2 * H2 / (4 * FV) + SL["front_ahead_of_corner_mm"]
hz1 = -CE["housing_front_setback_mm"] - CE["housing_depth_mm"]
w_back = hz1 - SL["back_gap_mm"] - SL["back_plate_t_mm"]

def to_panel(p):
    d = p - C
    return (d * X).sum(axis=-1), (d * U).sum(axis=-1), (d * A).sum(axis=-1)

def from_panel(u, v, w):
    return C + X * u + U * v + A * w

# Active drawer + NFC cells (z >= drawer_min_z_mm): growth never crosses in front of these.
# Below drawer_min_z_mm and over the clipped edge panels/rim, the bush crawls onto the front of the panel.
SQ3 = math.sqrt(3.0)
flat, gap = FD["cell_flat_mm"], FD["gap_mm"]
pitch, rowsp = flat + gap, (flat + gap) * SQ3 / 2.0
rc = flat / SQ3
full_centres = []
for r in range(-int(math.ceil((H2 + flat) / rowsp)), int(math.ceil((H2 + flat) / rowsp)) + 1):
    for c in range(-int(math.ceil((W2 + flat) / pitch)), int(math.ceil((W2 + flat) / pitch)) + 1):
        u = (c + (0.5 if r % 2 else 0.0)) * pitch
        v = r * rowsp
        if abs(u) + flat / 2.0 <= W2 - gap / 2.0 + 1e-6 and abs(v) + rc <= H2 - gap / 2.0 + 1e-6:
            p_dish = from_panel(u, v, (u * u) / (4 * FU) + (v * v) / (4 * FV))
            if p_dish[2] >= B["drawer_min_z_mm"]:
                full_centres.append((u, v))
full_centres = np.array(full_centres)
keep_out_r = rc + gap + B["drawer_clearance_mm"]

def blocked(p, extra=0.0):
    """True if p is inside the panel solid, in front of an active drawer/NFC, or too far proud of the panel.
    Over the lower front (z < drawer_min_z_mm) and clipped edge panels, the frame crawls onto the front."""
    p = np.atleast_2d(p)
    u, v, w = to_panel(p)
    clr = B["keep_clear_in_front_of_panel_mm"] + extra
    side_clr = clr + 18.0
    inside = (np.abs(u) <= W2 + rw + side_clr) & (np.abs(v) <= H2 + rw + side_clr)
    behind = w <= w_back - clr
    w_face = (u * u) / (4 * FU) + (v * v) / (4 * FV)
    on_band = (np.abs(u) > W2 - 5) | (np.abs(v) > H2 - 5)
    w_face = np.where(on_band, w_front, w_face)
    in_front = w >= w_face + clr
    d = np.sqrt((u[:, None] - full_centres[None, :, 0]) ** 2 + (v[:, None] - full_centres[None, :, 1]) ** 2)
    over_drawer = d.min(axis=1) < (keep_out_r + extra)
    TR = P["transition"]
    over_title = (u > TR["title_u_mm"] - 140.0) & (u < TR["title_u_mm"] + 140.0) & (v > TR["title_v_mm"] - 60.0) & (v < TR["title_v_mm"] + 60.0)
    too_proud = w > w_front + B["max_proud_of_panel_mm"]
    in_solid = ~behind & ~in_front
    return (inside & (in_solid | (in_front & (over_drawer | over_title)))) | too_proud

def seg_blocked(a, b, every=2.0, extra=0.0):
    n = max(6, int(np.linalg.norm(b - a) / every))
    s = np.linspace(0, 1, n + 2)[1:-1]
    return bool(blocked(a[None, :] * (1 - s[:, None]) + b[None, :] * s[:, None], extra).any())

# ---------------------------------------------------------------- bush volume and density
blobs = [(np.array(b["c"], float), np.array(b["r"], float), b["w"]) for b in B["blobs"]]
phase = rng.uniform(0, 2 * math.pi, size=(6, 3))
freq = rng.uniform(0.7, 1.4, size=(6, 3)) / B["noise_scale_mm"]

def density(p):
    p = np.atleast_2d(p)
    f = np.zeros(len(p))
    for c, r, w in blobs:
        d2 = (((p - c) / r) ** 2).sum(axis=1)
        f = np.maximum(f, w * np.clip(1.0 - d2, 0.0, 1.0))
    zmax = max(c[2] + r[2] for c, r, _ in blobs)
    vb = B["vertical_bias"]
    f *= 1.0 + vb * (1.0 - np.clip(p[:, 2] / zmax, 0, 1)) - vb * 0.5
    s = np.zeros(len(p))
    for k in range(6):
        s += np.sin(p[:, 0] * freq[k, 0] + phase[k, 0]) * np.sin(p[:, 1] * freq[k, 1] + phase[k, 1]) * \
             np.sin(p[:, 2] * freq[k, 2] + phase[k, 2])
    f *= np.clip(1.0 + B["noise_amp"] * s / 3.0, 0.0, None)
    return np.clip(f, 0.0, 1.0)

lo = np.min([c - r for c, r, _ in blobs], axis=0)
hi = np.max([c + r for c, r, _ in blobs], axis=0)

def sample(n, gamma, zmin):
    out, got = [], 0
    while got < n:
        p = rng.uniform(lo, hi, size=(6000, 3))
        p = p[p[:, 2] >= zmin]
        p = p[rng.uniform(0, 1, len(p)) < density(p) ** gamma]
        p = p[~blocked(p)]
        out.append(p); got += len(p)
    return np.concatenate(out)[:n]

# ---------------------------------------------------------------- HEAVY tier: grown branching paths
attr = sample(HV["attractors"] * 3, HV["attractor_gamma"], B["ground_min_z_mm"])
attr = attr[density(attr) >= HV["attractor_min_density"]][: HV["attractors"]]   # heavy tier stays inside the cloud
attach = []
for i in range(HV["attach_cols"]):
    for j in range(HV["attach_rows"]):
        u = -W2 * 0.85 + i * (1.7 * W2) / (HV["attach_cols"] - 1)
        v = -H2 + j * (2 * H2 * HV["attach_up_to_v_frac"]) / max(1, HV["attach_rows"] - 1)
        attach.append(from_panel(u, v, w_back - HV["attach_behind_mm"]))
attach = np.array(attach)
attr = np.concatenate([attr, attach])

nodes = [np.array(r, float) for r in HV["roots"]]
parent = [-1] * len(nodes)
alive = np.ones(len(attr), bool)
step, R_inf, R_kill = HV["step_mm"], HV["influence_mm"], HV["kill_mm"]
up = np.array([0, 0, 1.0])
cos_turn = math.cos(math.radians(HV["max_turn_deg"]))

crown = np.mean([np.array(r, float) for r in HV["roots"]], axis=0)
for r in range(len(HV["roots"])):
    out = nodes[r] - crown
    out[2] = 0.0
    out = out / (np.linalg.norm(out) + 1e-9)
    g = up + out * HV["crown_splay"]
    g /= np.linalg.norm(g)
    nodes.append(nodes[r] + g * step); parent.append(r)

def limit_turn(prev, g):
    c = float(np.dot(prev, g))
    if c >= cos_turn:
        return g
    perp = g - prev * c
    n = np.linalg.norm(perp)
    if n < 1e-9:
        return prev
    a = math.radians(HV["max_turn_deg"])
    return prev * math.cos(a) + perp / n * math.sin(a)

for it in range(HV["max_iter"]):
    N = np.array(nodes)
    a = attr[alive]
    if len(a) == 0:
        break
    d = np.linalg.norm(a[:, None, :] - N[None, :, :], axis=2)
    nearest = d.argmin(axis=1)
    pull = d[np.arange(len(a)), nearest] < R_inf
    grew = False
    for n in np.unique(nearest[pull]):
        dirs = a[pull & (nearest == n)] - N[n]
        dirs /= np.linalg.norm(dirs, axis=1)[:, None]
        g = dirs.sum(axis=0)
        g /= np.linalg.norm(g)
        g = g + up * HV["up_bias"] + rng.normal(0, HV["jitter"], 3)
        g /= np.linalg.norm(g)
        if parent[n] >= 0:
            prev = N[n] - N[parent[n]]
            g = limit_turn(prev / np.linalg.norm(prev), g)
        q = N[n] + g * (step * rng.uniform(0.82, 1.18))
        if q[2] < B["ground_min_z_mm"] or blocked(q, HV["node_clear_mm"])[0] or seg_blocked(N[n], q, extra=HV["node_clear_mm"] / 2):
            continue
        if np.linalg.norm(N - q, axis=1).min() < step * 0.45:
            continue                                  # no two heavy nodes almost on top of each other
        nodes.append(q); parent.append(int(n)); grew = True
    N = np.array(nodes)
    idx = np.where(alive)[0]
    dk = np.linalg.norm(attr[idx][:, None, :] - N[None, :, :], axis=2).min(axis=1)
    alive[idx[dk < R_kill]] = False
    if not grew:
        break

HN = np.array(nodes)
parent = np.array(parent)
children = [[] for _ in nodes]
for i, p in enumerate(parent):
    if p >= 0:
        children[p].append(i)
e = HV["pipe_exponent"]
radius = np.zeros(len(nodes))
for i in range(len(nodes) - 1, -1, -1):
    radius[i] = HV["r_tip_mm"] if not children[i] else \
        min(HV["r_max_mm"], sum(radius[c] ** e for c in children[i]) ** (1.0 / e))

heavy_members = []                                     # (a, b, diameter, kind)
for i, p in enumerate(parent):
    if p >= 0:
        dd_ = 2 * radius[i]
        cls = [c_ for c_ in HV["strut_classes_mm"] if c_ <= dd_ + 1e-6]
        heavy_members.append((int(p), int(i), float(max(cls) if cls else min(HV["strut_classes_mm"])), "branch"))
pairs = set((min(a_, b_), max(a_, b_)) for a_, b_, _, _ in heavy_members)
# bracing between neighbouring branches: Delaunay edges of the heavy nodes under a length limit
n_brace = 0
if len(HN) >= 5:
    tri = Delaunay(HN)
    cand = set()
    for s in tri.simplices:
        for x in range(4):
            for y in range(x + 1, 4):
                cand.add((int(min(s[x], s[y])), int(max(s[x], s[y]))))
    nb = np.zeros(len(HN), int)
    for a_, b_ in sorted(cand, key=lambda ab: np.linalg.norm(HN[ab[0]] - HN[ab[1]])):
        L = np.linalg.norm(HN[a_] - HN[b_])
        if (a_, b_) in pairs or L > HV["brace_max_mm"]:
            continue
        if min(HN[a_][2], HN[b_][2]) < HV["brace_min_z_mm"]:
            continue                                  # the crown stays a clear set of stems
        if nb[a_] >= HV["brace_per_node"] or nb[b_] >= HV["brace_per_node"]:
            continue
        nb[a_] += 1; nb[b_] += 1
        if seg_blocked(HN[a_], HN[b_]):
            continue
        heavy_members.append((a_, b_, HV["brace_d_mm"], "brace")); pairs.add((a_, b_)); n_brace += 1
# where a heavy tip reached an attach point: a straight member onto the panel back (a pad in build_vend)
attach_links = []
for ap in attach:
    j = int(np.linalg.norm(HN - ap, axis=1).argmin())
    if np.linalg.norm(HN[j] - ap) <= R_kill * 1.5:
        attach_links.append((j, ap.round(2).tolist()))
# 6. no dangling heavy arms: a heavy leaf outside the core that carries nothing is pruned (repeat a few passes)
attached_nodes = set(j for j, _ in attach_links)
pruned_heavy = 0
for _ in range(4):
    hdeg = np.zeros(len(HN), int)
    for a_, b_, _, _ in heavy_members:
        hdeg[a_] += 1; hdeg[b_] += 1
    hd_dens = density(HN)
    drop = set(i for i in range(len(HN)) if hdeg[i] == 1 and i not in attached_nodes and HN[i][2] > 1.0)
    if not drop:
        break
    heavy_members = [m for m in heavy_members if m[0] not in drop and m[1] not in drop]
    pruned_heavy += len(drop)
# every heavy node sits inside the cloud envelope (or carries the panel, or stands on the ground)
outside = set(i for i in range(len(HN)) if i not in attached_nodes and HN[i][2] > 1.0
              and density(HN[i])[0] < HV["inside_cloud_min_density"])
heavy_members = [m for m in heavy_members if m[0] not in outside and m[1] not in outside]
pruned_heavy += len(outside)
# any heavy leaf still carrying nothing is braced to its nearest heavy node, or dropped
for _ in range(3):
    hdeg = np.zeros(len(HN), int)
    for a_, b_, _, _ in heavy_members:
        hdeg[a_] += 1; hdeg[b_] += 1
    leaves = [i for i in range(len(HN)) if hdeg[i] == 1 and i not in attached_nodes and HN[i][2] > 1.0]
    if not leaves:
        break
    have = set((min(a_, b_), max(a_, b_)) for a_, b_, _, _ in heavy_members)
    drop = set()
    for i in leaves:
        order_ = np.argsort(np.linalg.norm(HN - HN[i], axis=1))[1:]
        ok_ = False
        for j in order_[:8]:
            j = int(j)
            if hdeg[j] == 0 or (min(i, j), max(i, j)) in have:
                continue
            if np.linalg.norm(HN[i] - HN[j]) > HV["brace_max_mm"] * 1.4 or seg_blocked(HN[i], HN[j]):
                continue
            heavy_members.append((min(i, j), max(i, j), HV["brace_d_mm"], "brace")); have.add((min(i, j), max(i, j)))
            ok_ = True; break
        if not ok_:
            drop.add(i)
    heavy_members = [m for m in heavy_members if m[0] not in drop and m[1] not in drop]
    pruned_heavy += len(drop)
# every heavy piece must reach the ground: drop components without a foot
adj = [[] for _ in range(len(HN))]
for a_, b_, _, _ in heavy_members:
    adj[a_].append(b_); adj[b_].append(a_)
grounded = set(i for i in range(len(HN)) if HN[i][2] < 1.0)
stack = list(grounded)
while stack:
    k_ = stack.pop()
    for j_ in adj[k_]:
        if j_ not in grounded:
            grounded.add(j_); stack.append(j_)
n_float = len(set(m[0] for m in heavy_members) | set(m[1] for m in heavy_members)) - len(
    grounded & (set(m[0] for m in heavy_members) | set(m[1] for m in heavy_members)))
heavy_members = [m for m in heavy_members if m[0] in grounded and m[1] in grounded]
attach_links = [al for al in attach_links if al[0] in grounded]
hdeg = np.zeros(len(HN), int)
for a_, b_, _, _ in heavy_members:
    hdeg[a_] += 1; hdeg[b_] += 1
live = hdeg > 0
heavy_node_d = []
for i in range(len(HN)):
    inc = [m[2] for m in heavy_members if m[0] == i or m[1] == i]
    heavy_node_d.append(round(HV["node_scale"] * max(inc + [2 * radius[i]]), 1) if live[i] else 0.0)

# ---------------------------------------------------------------- SECONDARY + TERTIARY tiers: graded triangulated space frames
HT = cKDTree(HN)

def build_lattice_tier(cfg, tie_sources, clear_trees):
    def spacing(p):
        dens = density(p)
        dh = HT.query(np.atleast_2d(p))[0]
        dens = np.maximum(dens, cfg["near_heavy_density"] * np.exp(-(dh / cfg["near_heavy_mm"]) ** 2) * (dens > 0))
        return cfg["s_core_mm"] + (cfg["s_fringe_mm"] - cfg["s_core_mm"]) * (1.0 - dens) ** cfg["spacing_gamma"]

    cand = rng.uniform(lo, hi, size=(cfg["candidates"], 3))
    cand = cand[cand[:, 2] >= cfg["min_z_mm"]]
    cand = cand[density(cand) > cfg["density_cut"]]
    cand = cand[~blocked(cand)]
    cs = spacing(cand)
    for tr_tree, clr_mm in clear_trees:
        if tr_tree is not None and clr_mm > 0:
            hd = tr_tree.query(cand)[0]
            cand, cs = cand[hd > clr_mm], cs[hd > clr_mm]
    order = rng.permutation(len(cand))
    acc, acc_s, recent = [], [], []
    tree = None
    for k in order:
        p, s = cand[k], cs[k] * cfg["accept_frac"]
        if tree is not None and tree.query_ball_point(p, s, return_length=True) > 0:
            continue
        if recent and (np.linalg.norm(np.array(recent) - p, axis=1) < s).any():
            continue
        acc.append(p); acc_s.append(cs[k]); recent.append(p)
        if len(recent) >= 128:
            tree = cKDTree(np.array(acc)); recent = []
    pts = np.array(acc)
    fs = np.array(acc_s)
    tri = Delaunay(pts)
    fe = set()
    for s in tri.simplices:
        for x in range(4):
            for y in range(x + 1, 4):
                fe.add((int(min(s[x], s[y])), int(max(s[x], s[y]))))
    fdens = density(pts)
    members = []
    for a_, b_ in fe:
        L = np.linalg.norm(pts[a_] - pts[b_])
        if L > cfg["keep_edge_factor"] * 0.5 * (fs[a_] + fs[b_]):
            continue
        if seg_blocked(pts[a_], pts[b_]):
            continue
        dm = 0.5 * (fdens[a_] + fdens[b_])
        members.append([a_, b_, round(cfg["rod_d_fringe_mm"] + (cfg["rod_d_core_mm"] - cfg["rod_d_fringe_mm"]) * dm, 2)])
    ties = []
    ft = cKDTree(pts)
    for src_tag, src_pts, src_live, tk, tmax in tie_sources:
        for i in range(len(src_pts)):
            if not src_live[i]:
                continue
            dists, js = ft.query(src_pts[i], k=tk)
            for dist, j in zip(np.atleast_1d(dists), np.atleast_1d(js)):
                if dist < tmax and not seg_blocked(src_pts[i], pts[j]):
                    ties.append([src_tag, int(i), int(j), cfg["rod_d_core_mm"]])
    def deg_fn():
        dg = np.zeros(len(pts), int)
        for a_, b_, _ in members:
            dg[a_] += 1; dg[b_] += 1
        for _, _, j, _ in ties:
            dg[j] += 1
        return dg
    closed_, pruned_ = 0, 0
    for _ in range(6):
        dg = deg_fn()
        ones = np.where(dg == 1)[0]
        if len(ones) == 0:
            break
        linked = set((a_, b_) for a_, b_, _ in members)
        drop = set()
        for i in ones:
            ds_, js_ = ft.query(pts[i], k=8)
            done = False
            for dist, j in zip(ds_[1:], js_[1:]):
                key = (int(min(i, j)), int(max(i, j)))
                if key in linked or dg[j] == 0 or dist > cfg["keep_edge_factor"] * fs[i] * 1.3:
                    continue
                if seg_blocked(pts[i], pts[j]):
                    continue
                members.append([key[0], key[1], cfg["rod_d_fringe_mm"]]); linked.add(key); closed_ += 1; done = True
                break
            if not done:
                drop.add(int(i))
        if drop:
            members[:] = [m for m in members if m[0] not in drop and m[1] not in drop]
            ties[:] = [m for m in ties if m[2] not in drop]
            pruned_ += len(drop)
    dg = deg_fn()
    nodes_out = [[int(i), round(cfg["node_factor"] * max([m[2] for m in members if i in (m[0], m[1])] + [cfg["rod_d_fringe_mm"]]), 2)]
                 for i in range(len(pts)) if dg[i] > 0]
    return pts, nodes_out, members, ties, dg, fdens, closed_, pruned_

MP_, med_nodes, med_members, med_ties, mdg, mdens, m_closed, m_pruned = build_lattice_tier(
    MD, [("heavy", HN, live, MD["tie_k"], MD["tie_max_mm"])], [(HT, MD["clear_of_heavy_mm"])]
)
MT = cKDTree(MP_)
FP_, fine_nodes, fine_members, fine_ties, fdg, fdens, f_closed, f_pruned = build_lattice_tier(
    FN, [("heavy", HN, live, HV["tie_k"], HV["tie_max_mm"]), ("medium", MP_, mdg > 0, 2, HV["tie_max_mm"])],
    [(HT, FN["clear_of_heavy_mm"]), (MT, FN["clear_of_medium_mm"])]
)

hx = float(np.mean(HN[:, 0]))
out = {
    "version": P["version"], "seed": B["seed"],
    "heavy": {"nodes": HN.round(2).tolist(), "node_d": heavy_node_d,
              "members": [[a_, b_, d_, k_] for a_, b_, d_, k_ in heavy_members],
              "attach_links": attach_links},
    "medium": {"nodes": MP_.round(2).tolist(), "node_d": med_nodes, "members": med_members, "ties": med_ties},
    "fine": {"nodes": FP_.round(2).tolist(), "node_d": fine_nodes, "members": fine_members, "ties": fine_ties},
    "stats": {"heavy_nodes": int(live.sum()), "heavy_pruned_leaves": pruned_heavy,
              "heavy_floating_nodes_dropped": n_float,
              "branch_members": len(heavy_members) - n_brace, "brace_members": n_brace,
              "iterations": it + 1, "attach_links": len(attach_links), "attach_points": len(attach),
              "max_member_d": round(float(2 * radius.max()), 1),
              "medium_nodes": len(med_nodes), "medium_members": len(med_members), "medium_ties": len(med_ties),
              "fine_nodes": len(fine_nodes), "fine_dangling_closed": f_closed, "fine_dangling_pruned": f_pruned,
              "fine_degree1_left": int((fdg == 1).sum()), "fine_members": len(fine_members), "fine_ties": len(fine_ties),
              "bbox_min": np.minimum(HN.min(axis=0), np.minimum(MP_.min(axis=0), FP_.min(axis=0))).round(0).tolist(),
              "bbox_max": np.maximum(HN.max(axis=0), np.maximum(MP_.max(axis=0), FP_.max(axis=0))).round(0).tolist()},
}
os.makedirs(os.path.join(REPO, "scripts", "out"), exist_ok=True)
path = os.path.join(REPO, "scripts", "out", "bush_{0}.json".format(P["version"]))
json.dump(out, open(path, "w"))
print(json.dumps(out["stats"], indent=1))
print("wrote", path)

# ---------------------------------------------------------------- optional preview (front + side + top)
if "--preview" in sys.argv:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    png = sys.argv[sys.argv.index("--preview") + 1]
    corners = np.array([from_panel(su * (W2 + rw), sv * (H2 + rw), w_front)
                        for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))])
    fig, axs = plt.subplots(1, 3, figsize=(20, 8))
    for ax, (i, j, name) in zip(axs, ((0, 2, "front (x,z)"), (1, 2, "side (y,z)"), (0, 1, "top (x,y)"))):
        for a_, b_, d_ in fine_members:
            ax.plot([FP_[a_, i], FP_[b_, i]], [FP_[a_, j], FP_[b_, j]], color="#9aa83a", lw=d_ / 6.0, alpha=0.65)
        for a_, b_, d_ in med_members:
            ax.plot([MP_[a_, i], MP_[b_, i]], [MP_[a_, j], MP_[b_, j]], color="#6d7c1e", lw=d_ / 6.0, alpha=0.85)
        for a_, b_, d_, k_ in heavy_members:
            ax.plot([HN[a_, i], HN[b_, i]], [HN[a_, j], HN[b_, j]], color="#3d4a10", lw=d_ / 6.0)
        ax.plot(HN[live, i], HN[live, j], "o", color="#3d4a10", ms=3)
        ax.plot(corners[:, i], corners[:, j], color="#444", lw=1.2)
        if i == 0 and j == 2:
            for (u, v) in full_centres:
                q = from_panel(u, v, 0)
                ax.plot(q[0], q[2], ".", color="#bbb", ms=2)
        ax.set_aspect("equal"); ax.set_title(name); ax.grid(alpha=0.2)
    plt.tight_layout(); plt.savefig(png, dpi=100)
    print("preview", png)
