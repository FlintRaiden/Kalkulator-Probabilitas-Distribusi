# Probability Distribution Calculator & Simulator
7 distribusi diskrit dan 8 kontinu: langkah perhitungan, grafik, simulasi Monte Carlo, dan AI.

## Jalankan lokal (Python 3.10+)
    python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
    pip install -r requirements-dev.txt
    uvicorn api.index:app --reload                      # buka http://localhost:8000
    python -m pytest -q

## Konfigurasi AI
Template Gemini sudah disiapkan. Salin `.env.example` ke `.env`:

    AI_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
    AI_API_KEY=ISI_API_KEY_GEMINI_ANDA
    AI_MODEL=gemini-3.8-flash

Ganti `AI_API_KEY` dengan key dari https://aistudio.google.com/apikey (tanpa tanda kutip), lalu jalankan `uvicorn api.index:app --reload --env-file .env`.
Di Vercel, masukkan tiga variabel itu di Settings → Environment Variables lalu redeploy.
Provider apa pun dengan endpoint `/chat/completions` bergaya OpenAI bisa dipakai lewat `AI_BASE_URL`.
Tanpa key, perhitungan tetap jalan dan AI memberi teks cadangan. Key hanya dibaca di server.

## Deploy ke Vercel
1. Push ke GitHub, lalu Import Project di Vercel.
2. Isi environment variable AI di Settings, lalu Deploy.
Batas yang perlu dicek: ukuran function (NumPy + SciPy cukup besar) dan durasi eksekusi (timeout AI 55 detik per percobaan).
`/api/ai` terbuka untuk publik; tambahkan rate limit sebelum dipakai luas agar kuota tidak habis.

## Arsitektur
- `calc/dists.py` definisi tiap distribusi; `calc/engine.py` validasi, perhitungan, grafik, simulasi
- `ai/llm.py` provider dan template (satu permintaan untuk rangkuman dan contoh soal (ubah lewat `AI_TEMPLATE`))
- `api/index.py` API FastAPI dan skema Pydantic
- `public/` UI: `index.html` (layout), `theme.css` (warna, font, dark mode), `app.js`
- `tests/` unit dan integrasi

## Konvensi parameter
Geometric: x = nomor percobaan (≥1). Negative Binomial: x = jumlah gagal. Exponential: λ = laju. Gamma: θ = scale.
