# SEEDING Vend: render setup for Rhino 8. Run after build_vend.py.
# Creates one PBR render material per entry in params.materials, assigns them by layer,
# turns on the sun (Berkeley, late afternoon) and the skylight, and saves named views.
# IronPython 2 and CPython 3 safe.

import json, os, datetime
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
    "VEND::Mirror": "mirror", "VEND::Etch": "etch", "VEND::NFC": "graphite", "VEND::Drawers": "drawer",
    "VEND::Packet": "packet", "VEND::Body": "body", "VEND::Glow": "glow", "VEND::Glow_Select": "glow_select",
    "VEND::Structure": "structure", "CONTEXT::Figure": "figure", "CONTEXT::Ground": "ground",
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
    m.Shine = Rhino.DocObjects.Material.MaxShine * max(0.0, 1.0 - rough)
    if metal > 0.5:
        # polished metal / mirror: mostly reflection, tinted by the base colour
        m.ReflectionColor = col
        m.Reflectivity = max(0.0, min(1.0, 1.0 - rough))
        m.SpecularColor = System.Drawing.Color.White
    else:
        m.Reflectivity = 0.02 if rough > 0.5 else 0.08
    if "emission" in spec:
        m.EmissionColor = c4(spec["emission"]).AsSystemColor()
    rm = Rhino.Render.RenderMaterial.CreateBasicMaterial(m, doc)
    rm.Name = name
    doc.RenderMaterials.Add(rm)
    made[key] = rm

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
except Exception as e:
    print("skylight: {0}".format(e))

# named views
VIEWS = {
    "Hero_3Q": ((-2300, -3800, 1450), (150, 0, 950), 40),
    "Front_Reflection": ((0, -3600, 1550), (0, 0, 1000), 45),
    "Side": ((4800, -700, 1100), (0, -300, 900), 35),
    "Detail_Open": ((-700, -1400, 1250), (-150, -60, 950), 50),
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
