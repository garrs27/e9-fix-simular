# FIX3 E9 — render still di Simular Box (instruksi browser task)

Konteks: 193 frame PNG E9 harus dirender ulang SATU-SATU (wedge bayangan Workbench
di pita tengah frame). Semua bahan sudah di repo ini: `e9.blend`, `bg_render_fix.py`
(sudah ada dari staging FIX-1), `frames194.json`, `render_stills3.py`,
`box_verify3.py`, `seq2_band.csv`.

## Langkah di terminal box "main" (cb-3f105ecfe75c)

1. Masuk folder clone repo ini (clone baru bila belum ada):
   `cd /workspace && git clone https://github.com/garrs27/e9-fix-simular.git || (cd e9-fix-simular && git pull)`
   Kerja di root repo hasil clone.
2. Cek cepat: `blender --version` (harus 4.0.2), `python3 -c "import PIL, numpy"`.
3. Jalanin driver DETACHED (wajib setsid, jangan foreground — terminal yang nutup
   membunuh proses):
   `setsid python3 render_stills3.py > render3.log 2>&1 < /dev/null &`
   Driver me-render tiap frame sebagai proses Blender TERPISAH (shadows=on, pct=50),
   memverifikasi tiap still pakai metrik pita-tengah (`box_verify3.py`), dan me-REROLL
   otomatis still yang masih wedge (maks 6×). Progres: `tail -f render3.log`;
   selesai bila log memuat baris `ALL DONE: ...`.
4. Sesudah ALL DONE: paketkan hasil + push balik ke repo ini (gh di box sudah login
   sebagai garrs27):
   `tar czf e9-fix3-frames.tar.gz out-fix3 render3-results.json render3.log`
   `git add e9-fix3-frames.tar.gz && git commit -m "FIX3 stills dari Simular Box" && git push`
   Laporkan: baris ALL DONE (berapa PASS / STUCK), ukuran + md5 tarball, commit hash.
5. JANGAN hapus apa pun di box. JANGAN pasang proxy/tunnel/VPN apa pun. Box scope =
   compute/render saja. Bila ada frame STUCK, laporkan nomornya apa adanya — jangan
   render paksa dengan setting lain.

Catatan: PNG 194 SENGAJA tidak ada di daftar render (slot duplikat ECU di sequence —
ditangani di sisi VM). Total yang dirender = 193 frame.
