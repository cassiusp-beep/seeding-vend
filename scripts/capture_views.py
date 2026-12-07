# Capture named views to renders/<version>_wip_<view>.png (Rendered display mode). Exec in Rhino after setup_render.py.
# Set CAPTURE_VIEWS = [...] and CAPTURE_TAG = "v47b" before exec to choose views and the file prefix.
import os, System, Rhino
doc = Rhino.RhinoDoc.ActiveDoc
REPO = globals().get("VEND_REPO")
tag = globals().get("CAPTURE_TAG")
names = globals().get("CAPTURE_VIEWS") or ["Hero_3Q", "Front", "Eye_View", "Side", "Rear", "Rear_Top", "Rear_Kick", "Detail_Open", "Context_Wide"]
px = int(globals().get("CAPTURE_PX", 2000))
# Build display meshes first: right after a rebuild Rhino has none yet and Rendered captures come out blank white.
_objs = [o for o in doc.Objects if isinstance(o.Geometry, (Rhino.Geometry.Brep, Rhino.Geometry.Extrusion))]
Rhino.DocObjects.RhinoObject.GetRenderMeshes(_objs, True, False)
_miss = [o.Name for o in _objs if not o.GetMeshes(Rhino.Geometry.MeshType.Render)]
if _miss:
    raise RuntimeError("{0} objects have no display mesh, e.g. {1}".format(len(_miss), _miss[:5]))
view = doc.Views.Find("Perspective", False) or doc.Views.ActiveView
mode = Rhino.Display.DisplayModeDescription.FindByName("Rendered")
view.ActiveViewport.DisplayMode = mode
for nm in names:
    i = doc.NamedViews.FindByName(nm)
    if i < 0:
        raise RuntimeError("No named view " + nm)
    doc.NamedViews.Restore(i, view.ActiveViewport)
    view.Redraw()
    bmp = view.CaptureToBitmap(System.Drawing.Size(px, px))
    out = os.path.join(REPO, "renders", "{0}_wip_{1}.png".format(tag, nm.lower()))
    bmp.Save(out, System.Drawing.Imaging.ImageFormat.Png)
    print("saved", out)
