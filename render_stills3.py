#!/usr/bin/env python3
"""DRIVER RENDER FIX3 di Simular Box — render still SATU-SATU (satu proses Blender
TERPISAH per frame, protokol FIX2) + verifikasi pita-tengah + REROLL otomatis.

Jalankan DETACHED:  setsid python3 render_stills3.py > render3.log 2>&1 < /dev/null &
Syarat di folder yang sama: e9.blend, bg_render_fix.py, frames194.json,
seq2_band.csv, box_verify3.py. Blender: /usr/bin/blender (4.0.2 terverifikasi di box).
Hasil: out-fix3/f_NNNN.png (hanya still yang PASS) + render3-results.json.
Frame yang habis 6 percobaan masih WEDGE dicatat "STUCK" (JANGAN dipasang paksa).
"""
import json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
BLENDER = os.environ.get("BLENDER_BIN", "/usr/bin/blender")
OUT = os.path.join(HERE, "out-fix3")
MAXTRY = 6
os.makedirs(OUT, exist_ok=True)

spec = json.load(open(os.path.join(HERE, "frames194.json")))
todo = spec["render_png_numbers"]
results = {}
done_file = os.path.join(HERE, "render3-results.json")
if os.path.exists(done_file):
    results = json.load(open(done_file))

for n in todo:
    if results.get(str(n), {}).get("status") == "PASS":
        print(f"[{n}] already PASS, skip", flush=True)
        continue
    out_png = os.path.join(OUT, f"f_{n:04d}.png")
    attempts = []
    ok = False
    for t in range(1, MAXTRY + 1):
        t0 = time.time()
        cmd = [BLENDER, "-b", os.path.join(HERE, "e9.blend"), "-P",
               os.path.join(HERE, "bg_render_fix.py"), "--",
               "mode=still", f"f={n}", f"out={out_png}", "pct=50", "shadows=on"]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0 or not os.path.exists(out_png):
            attempts.append({"try": t, "error": (r.stderr or r.stdout)[-300:]})
            print(f"[{n}] try {t}: RENDER ERROR", flush=True)
            continue
        v = subprocess.run([sys.executable, os.path.join(HERE, "box_verify3.py"),
                            os.path.join(HERE, "seq2_band.csv"), str(n), out_png],
                           capture_output=True, text=True)
        try:
            info = json.loads(v.stdout.strip().splitlines()[-1])
        except Exception:
            info = {"raw": v.stdout[-200:], "err": v.stderr[-200:]}
        info["try"] = t
        info["sec"] = round(time.time() - t0, 1)
        attempts.append(info)
        print(f"[{n}] try {t}: {info.get('verdict')} dev={info.get('dev')}", flush=True)
        if v.returncode == 0:
            ok = True
            break
    results[str(n)] = {"status": "PASS" if ok else "STUCK", "attempts": attempts}
    json.dump(results, open(done_file, "w"), indent=1)

stuck = [k for k, v in results.items() if v["status"] != "PASS"]
print(f"ALL DONE: {len(results) - len(stuck)}/{len(todo)} PASS; STUCK={stuck}", flush=True)
