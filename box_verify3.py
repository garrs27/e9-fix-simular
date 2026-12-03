#!/usr/bin/env python3
"""Verifikasi still FIX3 pakai metrik PITA-TENGAH forensik putaran 3 (BUKAN separuh-bawah).
Bandingkan band-Y (baris 29-54%) still kandidat vs seq2_band.csv (indeks pita seq2):
  dev  = band(kandidat) - median shot (jendela +-10, terbatas tepi shot, posisi sendiri dikecualikan)
  din  = band(kandidat) - band(seq2[video-1]);  dout = band(seq2[video+1]) - band(kandidat)
WEDGE (gagal) bila: (dev < -1.8 dan din < -1.5 dan dout > +1.5) ATAU dev < -3.0.
Usage: box_verify3.py <seq2_band.csv> <png_no> <candidate_png>
Exit 0 = PASS, 1 = WEDGE/gagal, 2 = error. Cetak satu baris JSON.
"""
import sys, json
import numpy as np
from PIL import Image

EDGES_V = [0, 193, 238, 775, 1257, 1968, 2672, 2717]  # tepi shot (frame video)

def band_of(path):
    a = np.asarray(Image.open(path).convert("L"), dtype=np.float32)
    h = a.shape[0]
    return float(a[int(0.29 * h):int(0.54 * h)].mean())

def main():
    csv, png_no, cand = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    idx = np.loadtxt(csv)  # array[i] = PNG i+1 = video i
    v = png_no - 1
    band = band_of(cand)
    # median shot terbatas, kecualikan posisi sendiri
    a = next(e for e in EDGES_V if e <= v)
    b = next(e for e in EDGES_V if e > v)
    seg = idx[a:b]
    pos = v - a
    lo, hi = max(0, pos - 10), min(len(seg), pos + 11)
    win = np.concatenate([seg[lo:pos], seg[pos + 1:hi]])
    med = float(np.nanmedian(win))
    dev = band - med
    din = band - float(idx[v - 1]) if v > 0 else 0.0
    dout = float(idx[v + 1]) - band if v < len(idx) - 1 else 0.0
    wedge = (dev < -1.8 and din < -1.5 and dout > 1.5) or dev < -3.0
    print(json.dumps({"png": png_no, "video": v, "band": round(band, 3), "med": round(med, 3),
                      "dev": round(dev, 3), "din": round(din, 3), "dout": round(dout, 3),
                      "verdict": "WEDGE" if wedge else "PASS"}))
    sys.exit(1 if wedge else 0)

if __name__ == "__main__":
    main()
