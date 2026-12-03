"""Render still/range dari e9.blend dengan opsi shadows on/off.
Argumen sesudah --: mode=still f=<frame> out=<path.png> pct=<res%> shadows=on|off
mode=range f0=<a> f1=<b> outdir=<dir> pct=<res%> shadows=on|off"""
import bpy, sys, os
argv = sys.argv[sys.argv.index("--") + 1:]
A = dict(x.split("=", 1) for x in argv)
sc = bpy.context.scene
pct = int(A.get("pct", "50"))
sc.render.resolution_percentage = pct
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = ""
sh = A.get("shadows", "on")
try:
    sc.display.shading.show_shadows = (sh == "on")
    print("SHADOWS SET:", sc.display.shading.show_shadows, "light:", sc.display.shading.light,
          "shadow_intensity:", sc.display.shading.shadow_intensity)
except Exception as e:
    print("SHADOW SET FAIL:", e)
if A["mode"] == "still":
    sc.frame_set(int(A["f"]))
    sc.render.filepath = A["out"]
    bpy.ops.render.render(write_still=True)
    print("STILL OK", A["out"])
else:
    outdir = A["outdir"]; os.makedirs(outdir, exist_ok=True)
    for f in range(int(A["f0"]), int(A["f1"]) + 1):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(outdir, f"f_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
    print("RANGE OK", A["f0"], A["f1"])
