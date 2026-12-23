"""Klien API chat-completions (OpenAI-compatible). Angka selalu berasal dari backend."""
import json, os, random, time, urllib.error, urllib.request

SYSTEM = "Anda tutor statistika. Jawab dalam bahasa Indonesia yang mudah dipahami mahasiswa. Jangan mengubah, mengarang, atau menghitung ulang angka."
FORMAT = "\n\nFormat: judul bagian pakai ###, paragraf pendek. Tulis notasi matematika dengan simbol biasa (≤, ≥, λ, μ, σ), tanpa LaTeX, tanpa tanda $, tanpa tabel."
TEMPLATE = """Tulis tepat dua bagian dari data hasil perhitungan berikut.

### Rangkuman
Maksimal 4 kalimat: hasil, makna peluangnya di kehidupan nyata, dan kesimpulan.

### Contoh Soal
Variasi ke-{seed}. SATU paragraf singkat (maksimal 4 kalimat) berupa soal cerita yang memuat nilai parameter dan menanyakan {expr}. Tanpa judul kasus, tanpa subbagian, tanpa daftar, tanpa jawaban atau penyelesaian.

Notasi matematika pakai simbol biasa (≤, ≥, λ, μ, σ), tanpa LaTeX, tanpa tanda $, tanpa tabel.

Data: {data}"""

def ask(prompt):
    """Kembalikan (teks, None) atau (None, penyebab gagal)."""
    key, model = os.getenv("AI_API_KEY"), os.getenv("AI_MODEL")
    if not key or not model: return None, "AI_API_KEY atau AI_MODEL belum diisi."
    url = os.getenv("AI_BASE_URL", "https://api.openai.com/v1").rstrip("/") + "/chat/completions"
    body = {"model": model, "messages": [{"role": "system", "content": os.getenv("AI_SYSTEM_PROMPT", SYSTEM)}, {"role": "user", "content": prompt}]}
    if effort := os.getenv("AI_REASONING_EFFORT"): body["reasoning_effort"] = effort
    req = urllib.request.Request(url, json.dumps(body).encode(), {"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    for attempt in (1, 2):
        try:
            with urllib.request.urlopen(req, timeout=55) as r:
                return json.load(r)["choices"][0]["message"]["content"], None
        except urllib.error.HTTPError as e:
            if attempt == 1 and e.code in (429, 500, 503):
                time.sleep(5); continue
            hint = {429: "batas kuota tercapai, coba lagi beberapa saat", 503: "server AI sedang sibuk", 404: "nama model atau URL salah", 401: "API key ditolak", 403: "API key ditolak"}
            return None, f"AI gagal (HTTP {e.code}): {hint.get(e.code, 'periksa konfigurasi')}."
        except Exception as e:
            return None, f"AI gagal: {type(e).__name__} (koneksi atau waktu habis)."

def generate(r):
    data = json.dumps({k: r[k] for k in ("distribution","params","expression","probability","mean","variance","std")}, ensure_ascii=False)
    text, error = ask(os.getenv("AI_TEMPLATE", TEMPLATE).format(seed=random.randint(1, 999), expr=r["expression"], data=data))
    if not text:
        params = ", ".join(f"{k} = {v}" for k, v in r["params"].items())
        text = (f"### Rangkuman\n(AI tidak tersedia) {r['interpretation']}\n\n"
                f"### Contoh Soal\nSebuah proses mengikuti distribusi {r['distribution']} dengan {params}. Tentukan {r['expression']}.")
    return {"text": text, "error": error}
