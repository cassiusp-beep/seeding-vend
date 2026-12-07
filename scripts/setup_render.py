# SEEDING Vend: render setup for Rhino 8. Run after build_vend.py.
# Creates one PBR render material per entry in params.materials, assigns them by layer,
# turns on the sun (Berkeley, late afternoon) and the skylight, and saves named views.
# IronPython 2 and CPython 3 safe.

import json, os, datetime, math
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

def c4(h, a=1.0):
    h = h.lstrip("#")
    return Rhino.Display.Color4f(int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0, a)

LAYER_MAT = {
    "VEND::Mirror": "mirror", "VEND::Etch": "etch", "VEND::Etch_Light": "etch_light", "VEND::Signage": "signage_strip",
    "VEND::NFC": "graphite", "VEND::Drawers": "drawer",
    "VEND::Packet": "packet", "VEND::Body": "graphite", "VEND::Glow": "glow", "VEND::Glow_Select": "glow_select",
    "VEND::Structure": "structure", "VEND::Cloud": "cloud", "VEND::Backer": "graphite",
    "VEND::DarkAlu": "dark_alu", "VEND::MidAlu": "mid_alu", "VEND::SteelAlu": "steel_alu",
    "VEND::SurgicalLime": "surgical_lime", "VEND::Creatures": "graphite", "VEND::Box": "oak", "VEND::BoxPanel": "ash_panel", "VEND::Pouch": "pouch", "VEND::Label": "label", "VEND::Ink": "ink",
    "VEND::SteelBase": "steel_base", "VEND::Soil": "soil", "VEND::Leaf": "leaf", "VEND::Bloom_Orange": "bloom_orange",
    "VEND::Bloom_Violet": "bloom_violet", "VEND::Bloom_Lavender": "bloom_lavender", "VEND::Bloom_Yellow": "bloom_yellow",
    "CONTEXT::Figure": "figure", "CONTEXT::Ground": "ground",
    "CONTEXT::Lawn": "lawn", "CONTEXT::Foliage": "foliage", "CONTEXT::Trunk": "trunk", "CONTEXT::Sky": "sky",
}

made = {}
for key, spec in P["materials"].items():
    name = "SV_" + key
    for old in list(doc.RenderMaterials):
        if old.Name == name:
            doc.RenderMaterials.Remove(old)
    m = Rhino.DocObjects.Material()
    m.Name = name
    col = c4(spec["color"]).AsSystemColor()
    m.DiffuseColor = col
    metal = float(spec.get("metallic", 0.0))
    rough = float(spec.get("roughness", 0.5))
    m.Shine = Rhino.DocObjects.Material.MaxShine * max(0.0, 1.0 - rough) if rough < 0.7 else 0.0
    if metal > 0.5:
        # polished metal / mirror: mostly reflection, tinted by the base colour
        m.ReflectionColor = col
        m.Reflectivity = max(0.0, min(1.0, 1.0 - rough))
        m.SpecularColor = System.Drawing.Color.White
    else:
        m.Reflectivity = 0.0 if rough > 0.7 else (0.02 if rough > 0.5 else 0.08)
    if "emission" in spec:
        m.EmissionColor = c4(spec["emission"]).AsSystemColor()
    rm = Rhino.Render.RenderMaterial.CreateBasicMaterial(m, doc)
    rm.Name = name
    doc.RenderMaterials.Add(rm)
    made[key] = rm

_rm = P["render_mesh"]
_mp = Rhino.Geometry.MeshingParameters.QualityRenderMesh
_mp.MaximumEdgeLength = _rm["max_edge_mm"]; _mp.Tolerance = _rm["tolerance_mm"]
_mp.RefineAngle = math.radians(_rm["angle_deg"]); _mp.RelativeTolerance = 0
doc.SetCustomMeshingParameters(_mp)
doc.MeshingParameterStyle = Rhino.Geometry.MeshingParameterStyle.Custom

for path, key in LAYER_MAT.items():
    idx = doc.Layers.FindByFullPath(path, -1)
    if idx < 0:
        continue
    lay = doc.Layers[idx]
    lay.RenderMaterial = made[key]
    for o in doc.Objects.FindByLayer(lay) or []:
        o.RenderMaterial = made[key]   # per object: the layer assignment alone did not show in Rendered mode (v05)
        o.CommitChanges()

# sun at Berkeley, late afternoon in spring; skylight on
sun = doc.RenderSettings.Sun
try:
    sun.Enabled = True
    sun.ManualControl = False
    sun.Latitude = 37.8719
    sun.Longitude = -122.2585
    sun.TimeZone = -8.0
    sun.SetDateTime(System.DateTime(2026, 4, 15, 16, 30, 0), System.DateTimeKind.Local)
    sun.North = 90.0
except Exception as e:
    print("sun setup partial: {0}".format(e))
try:
    doc.RenderSettings.Skylight.Enabled = True
    doc.RenderSettings.BackgroundStyle = Rhino.Render.BackgroundStyle.Gradient
    doc.RenderSettings.BackgroundColorTop = System.Drawing.Color.FromArgb(175, 206, 232)
    doc.RenderSettings.BackgroundColorBottom = System.Drawing.Color.FromArgb(228, 224, 216)
except Exception as e:
    print("skylight/bg: {0}".format(e))

# named views
VIEWS = {   # camera, target, lens. Framed with ~5% margin round object + figure (good-quality v46b); "Front" is not
            # called "reflection" until the raytraced set actually shows one (antislop v46b)
    "Hero_3Q": ((-2600, -4300, 1500), (150, 0, 1050), 40),
    "Front": ((0, -5600, 1150), (0, 0, 1080), 45),
    "Eye_View": ((-1150, -2750, 1550), (100, 0, 1000), 38),       # eye-height close view (no figure in frame)
    "Rear_Top": ((900, 1250, 2150), (300, 300, 1840), 50),         # proof: scupper spout
    "Rear_Kick": ((450, 1450, 520), (0, 300, 120), 50),            # proof: cable gland on the rear kick
    "Side": ((-5200, -350, 1150), (0, -50, 1050), 40),
    "Rear": ((2600, 4600, 1550), (0, 100, 1050), 40),
    "Detail_Open": ((-60, -430, 1480), (-152, -95, 1080), 55),
    "Context_Wide": ((-4300, -6400, 1500), (150, 0, 1250), 35),
    "Detail_Name": ((-420, -1750, 640), (0, -205, 380), 45),  # Option B engraved name, below the dish
}
view = doc.Views.Find("Perspective", False) or doc.Views.ActiveView
for name, (loc, tgt, lens) in VIEWS.items():
    vp = view.ActiveViewport
    vp.ChangeToPerspectiveProjection(True, lens)
    vp.SetCameraLocations(G.Point3d(*tgt), G.Point3d(*loc))
    vp.CameraUp = G.Vector3d.ZAxis
    i = doc.NamedViews.FindByName(name)
    if i >= 0:
        doc.NamedViews.Delete(i)
    doc.NamedViews.Add(name, vp.Id)
doc.Views.Redraw()
print("materials={0} views={1}".format(len(made), list(VIEWS.keys())))
