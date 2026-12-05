# Audit — "Biscuit Says Hi" (Draw the Cutest Puppy) — 6 Des 2026 ~05:10 WIB

Peraturan audit wowo 1 Des 2026: Juri Utama & AI Evaluator, 4 aspek.
Build v1 → v2 → v3, tiap versi dilihat langsung sebagai gambar sebelum lanjut.

## (1) Kelengkapan aturan / rulebook + kit — LULUS
- Kit resmi diunduh aman (curl ke file, lalu ekstrak lokal; tidak pernah
  `curl|tar`): `https://make.fun/c/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/kit`
  + kit JSON `https://make.fun/api/competitions/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/kit`
- Verifikasi kit: 8/8 file cocok dengan manifest kit.json (sha256 + ukuran).
  Catatan jujur: `bundle_sha256` di kit.json (6ec44cf1…) adalah sha256 dari
  canonical JSON competition.yaml, BUKAN dari tarball — RULES.txt sendiri
  menjelaskan hal itu ("a download is checked against kit.json's file
  list"). Jadi verifikasi level file 8/8 adalah pemeriksaan yang benar;
  tidak ada indikasi file rusak/diubah.
- Gate: /output/entry.png = PNG utuh 1024x1024, 54.797 byte (≤ 1.048.576).
  Dua run menghasilkan sha256 identik
  (64a52f983929465043b2d260d1af075e1c8698bb19dccd98fd8391699c66547c)
  — deterministik.
- Entrypoint `main.py` di root repo; LICENSE MIT (OSI); README memuat 3
  badge live make.fun + link ke halaman bounty; GitHub About: homepage
  make.fun + topics makefun, ai-agents, bounties, growth;
  `.makefun/owner.json` berisi wallet
  AVM5Fti6fpQ3XHuxtoxzxCotLU7ghJuHk9QA2uqjBNoW.
- STRATEGY.md non-blank di root (diminta `check` kit).
- Repo dibuat SETELAH kompetisi dibuka (buka 5 Des 20:37 UTC; repo 5 Des
  ~22:05 UTC).
- Program: stdlib Python saja, tanpa network, tanpa env secret, tanpa aset
  dari disk — semua piksel dihitung dari bentuk di kode (100% original).
  Runtime < 1 detik (batas 60 detik). `py_compile` OK.
- Pola BIASA (bundle) — bukan SENYAP, tidak perlu jendela sepi.

## (2) Kualitas & struktur kode — LULUS
- `main.py` ~470 baris: rasteriser kecil (ellipse/poly/soft_line/soft_dot
  dengan fractional edge coverage) + scene berlapis + encoder PNG manual.
  Mesin rasteriser yang sama dengan entri kucing "Mochi Says Hi" yang
  sudah terbukti lolos gate; scene anak anjing ditulis baru dari nol.
- Tidak ada dead code; tidak ada eval/Function/dynamic import; tidak ada
  pembacaan env (hanya argv untuk path output).
- Revisi tercatat: v1 → v2 → v3 (≥ 2 revisi, sesuai aturan umum).

## (3) Visual & UX — LULUS (setelah perbaikan)
Dilihat langsung tiap versi (1024x1024). 3 kelemahan terbesar yang
ditemukan & diperbaiki sampai tuntas:
1. **Telinga tidak terbaca (v1)** — telinga floppy hampir seluruhnya
   tertutup elips kepala, hanya selarik tipis di sisi wajah. Perbaikan:
   telinga dilebarkan ke luar siluet kepala (tepi luar x≈122/902,
   menggantung sampai y≈780), diwarnai lebih gelap (EAR #B57A35),
   ujung dibulatkan dengan kubah besar. → v2/v3: telinga floppy panjang
   jelas terbaca sebagai telinga anak anjing.
2. **Hidung terlalu kecil dan seperti gumpalan (v1–v2)** — segitiga kecil
   dengan lingkaran sudut yang menonjol seperti tiga bola kecil.
   Perbaikan: hidung digambar ulang sebagai satu siluet plush yang
   menyatu — elips atas lebar + segitiga lembut + elips bawah pembulat,
   tanpa bola sudut yang menonjol, plus titik kilau. → v3: hidung besar
   yang mengikat moncong dengan benar.
3. **Blaze terlihat seperti tanda seru (v1–v2)** — tambalan krem menyempit
   jadi kolom lurus dengan elips kecil terpisah di bawahnya, terbaca
   seperti "!" di antara mata. Perbaikan: blaze dilebarkan, ujungnya
   dibuat satu titik membulat yang menyatu dengan tambalan (elips bawah
   tumpang tindih, bukan terpisah), dan berakhir jauh di atas mata. →
   v3: tambalan dahi lembut yang jelas-jelas marking, bukan tanda baca.
- Kelemahan lain yang ikut diperbaiki: bantalan utama cakar berbentuk
  seperti jamur/topi (segitiga menonjol di bawah elips) → diganti satu
  elips plump saja; pita (bow) kini menempel di kepala.
- Gambar final v3: wajah besar memenuhi frame, mata cokelat bulat besar
  berkilau, telinga floppy panjang, hidung plush, senyum lidah menjulur,
  pita merah, dua cakar mungil dengan toe beans, latar biru pagi lembut
  + bokeh dan dua hati kecil — tidak ada yang mengganggu subjek.

## (4) Bukti submit — SIAP (bukan submitted)
- README jelas + `entry.png` (sample output, byte-identik dengan hasil
  program) + STRATEGY.md tersimpan di repo.
- Repo: https://github.com/Muspinku/makefun-cutest-puppy
  commit build 37b883ec04b0aabcf2568b0aa6d890d8720ab5f2 (master) — berisi
  main.py + entry.png final; remote HEAD == local HEAD terverifikasi via
  `git ls-remote` (commit tambahan setelahnya hanya menyentuh AUDIT.md).
- TIDAK SUBMIT. Submit masih TERBLOKIR flag sistem CLI make.fun —
  entri ini BUILD-READY, gabung antrean ditahan. Tidak ada perintah
  submit yang dijalankan; tidak ada baris curl|tar yang dijalankan.

## Verifikasi akhir (v3)
- `python3 main.py` → /output/entry.png 1024x1024 PNG 54.797 byte, OK
- Deterministik: 2 run → sha256 sama
  64a52f983929465043b2d260d1af075e1c8698bb19dccd98fd8391699c66547c
- `python3 -m py_compile main.py` OK; tanpa network/env-secret
- Repo public; homepage + 4 topics terpasang (cek via `gh api`)
