import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

NEGATIVE_PROMPT_DEFAULT = (
    "music, backsound, background music, sound effects, subtitle, text, "
    "blur, text on the screen, pop up, logo, shaky camera, low resolution, "
    "nsfw, distorted, cut off speech, abrupt ending"
)


def buat_prompt_flow(
    ide: str,
    jumlah_adegan: int = 4,
    foto_referensi: str | None = None,
) -> dict:
    instruksi_foto = ""
    if foto_referensi and os.path.exists(foto_referensi):
        instruksi_foto = (
            "\nPENTING: Sebuah foto referensi produk dilampirkan. "
            "Amati bentuk kemasan, warna, tutup, dan teks/label produk yang terlihat di foto tersebut, "
            "lalu deskripsikan secara akurat dan KONSISTEN di bagian `visual` dan `gesture` setiap adegan "
            "agar cocok saat foto yang sama diunggah ke Google Flow.\n"
        )

    prompt = f"""
Kamu adalah Creative Director iklan video vertikal (9:16) untuk TikTok/Reels/Shorts yang output-nya siap ditempel ke Google Flow (Veo).
Buatkan storyboard {jumlah_adegan} adegan berdasarkan ide berikut: "{ide}"
{instruksi_foto}
Struktur wajib:
- Adegan 1: Hook & Masalah
- Adegan 2: Solusi & Menampilkan Produk dengan jelas
- Adegan 3: Bukti / Hasil (Before-After / B-Roll)
- Adegan 4: Ajakan / Call to Action (CTA)

ATURAN ANTI-KEPOTONG (SANGAT PENTING):
- Setiap klip Google Flow berdurasi sekitar 6-8 detik.
- `voice_over_text` WAJIB pendek, padat, dan natural dalam Bahasa Indonesia: MAKSIMAL 10-13 KATA saja per adegan! Jangan lebih dari 13 kata agar presenter selesai bicara sebelum detik ke-6.
- Di akhir kalimat `voice_over_text`, selalu tutup dengan tanda baca selesai (titik atau tanda tanya), jangan menggantung.
- Di bagian `gesture`, WAJIB tambahkan instruksi jeda akhir dalam bahasa Inggris, misalnya: "After finishing the final sentence, the presenter stops speaking, closes his mouth, smiles naturally, and holds a calm silent pause for 1.5 seconds before the clip ends."
- Di bagian `visual`, sebutkan secara natural bahwa tempo video tenang dengan ruang jeda singkat di akhir klip (smooth pacing, brief natural pause at the end of the shot).

Aturan field lainnya:
- `visual`: Bahasa Inggris, detail (karakter, pakaian, lokasi, pencahayaan, aksi, framing vertikal 9:16). Pastikan ciri fisik presenter, pakaian, dan kemasan produk KONSISTEN di semua adegan.
- `voice_over_profile`: Profil suara singkat dalam format seperti: Male (Adult, deep) (Indonesian) with tone Informative & Educational, calm natural pace
- `negative_prompt`: Gunakan persis teks ini: "{NEGATIVE_PROMPT_DEFAULT}"

Kembalikan HANYA JSON valid dengan format:
{{
  "judul": "...",
  "caption": "...",
  "hashtag": "...",
  "scenes": [
    {{
      "nomor": 1,
      "visual": "...",
      "voice_over_profile": "...",
      "voice_over_text": "...",
      "gesture": "...",
      "negative_prompt": "{NEGATIVE_PROMPT_DEFAULT}"
    }}
  ]
}}
"""
    contents = [prompt]
    if foto_referensi and os.path.exists(foto_referensi):
        with open(foto_referensi, "rb") as f:
            image_bytes = f.read()
        mime_type = (
            "image/png"
            if foto_referensi.lower().endswith(".png")
            else "image/jpeg"
        )
        contents.append(
            types.Part.from_bytes(data=image_bytes, mime_type=mime_type)
        )

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=contents,
        config=types.GenerateContentConfig(
            response_mime_type="application/json"
        ),
    )
    return json.loads(response.text)
