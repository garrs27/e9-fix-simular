"""Render daftar frame dari rerender-frames.json dalam SATU sesi Blender.
Argumen sesudah --: list=<json> outdir=<dir> pct=<res%> shadows=on|off"""
import bpy, sys, os, json
argv = sys.argv[sys.argv.index("--") + 1:]
A = dict(x.split("=", 1) for x in argv)
sc = bpy.context.scene
pct = int(A.get("pct", "50"))
sc.render.resolution_percentage = pct
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = ""
sh = A.get("shadows", "off")
try:
    sc.display.shading.show_shadows = (sh == "on")
    print("SHADOWS SET:", sc.display.shading.show_shadows, flush=True)
except Exception as e:
    print("SHADOW SET FAIL:", e, flush=True)
frames = json.load(open(A["list"]))["png_frames_rerender"]
outdir = A["outdir"]; os.makedirs(outdir, exist_ok=True)
for f in frames:
    sc.frame_set(int(f))
    sc.render.filepath = os.path.join(outdir, f"f_{int(f):04d}.png")
    bpy.ops.render.render(write_still=True)
    print("DONE", f, flush=True)
print("ALL DONE", len(frames), flush=True)
