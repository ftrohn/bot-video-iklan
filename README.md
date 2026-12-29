# 🎬 Bot Telegram Pembuat Prompt Google Flow & Penggabung Video Iklan

Selamat datang! Panduan ini ditulis khusus untuk kamu yang **belum pernah menyentuh koding atau dunia IT sama sekali**. Ikuti langkahnya satu per satu dengan santai dari atas ke bawah — dijamin kamu bisa menyalakan bot ini dari nol sampai siap dipakai.

---

## 1. Gambaran Singkat & Daftar Persiapan

### Bot ini sebenarnya buat apa?
Secara sederhana, bot ini adalah **asisten pribadi di Telegram** yang membantu kamu bikin video iklan vertikal (`9:16`, cocok untuk TikTok, Reels, dan Shorts) secara **semi-otomatis**:

```text
Kamu kirim ide (+ foto produk opsional) di Telegram
        ↓
Bot memakai Gemini AI untuk menyusun 4 prompt iklan (Scene 1–4)
        ↓
Kamu salin (copy-paste) prompt itu ke Google Flow & download klip .mp4-nya
        ↓
Kamu kirim balik semua klip .mp4 ke Telegram (cukup beri caption angka 1–4)
        ↓
Bot memakai FFmpeg untuk menggabungkan semua klip jadi 1 video utuh 1080×1920!
```

> [!NOTE]
> Saat tombol **✅ Setuju & Upload** ditekan di akhir nanti, statusnya masih berupa **simulasi** (belum otomatis ter-posting ke TikTok/Instagram/YouTube). Kamu tetap bisa langsung men-download video hasil jadinya dari chat Telegram!

### Isi Folder Proyek (Biar Nggak Bingung)
Kamu **tidak perlu mengubah isi kode**. Ini sekadar pengenalan biar tahu mana file apa:
- **`main.py`** — File utama untuk menyalakan bot Telegram.
- **`agents/creative.py`** — Otak yang menghubungi Gemini AI untuk membuat 4 prompt scene Google Flow (secara default memakai model `gemini-3.5-flash-lite`, dan bisa membaca foto referensi produk JPG/PNG).
- **`agents/producer.py`** — Bagian yang menggabungkan klip `.mp4` memakai FFmpeg menjadi video vertikal **1080×1920 (30 fps)**.
- **`agents/publisher.py`** — Bagian simulasi upload video (masih menampilkan pesan simulasi di jendela Hitam/CMD).
- **`.env.example`** — Contoh cetakan tempat mengisi 3 kunci rahasia (nanti akan kita salin jadi file `.env`).
- **`requirements.txt`** — Daftar "bahan pendukung" Python (`google-genai`, `python-dotenv`, `python-telegram-bot`) yang akan dipasang otomatis.
- **`workspace/`** — Folder sementara yang otomatis dibuat bot untuk menyimpan foto produk, klip kiriman, dan video hasil akhir (`output_final.mp4`).

### Daftar Persiapan (Siapkan Sebelum Mulai)

| No | Yang Harus Disiapkan | Keterangan / Link |
| :-: | :--- | :--- |
| 1 | **PC / Laptop Windows 10 atau 11** | Pastikan masih ada ruang kosong minimal 1–2 GB. |
| 2 | **Koneksi internet stabil** | Untuk download aplikasi, menjalankan bot, dan mengakses Telegram/Gemini. |
| 3 | **File proyek (ZIP) dari GitHub** | Diambil pada **Tahap 1**. |
| 4 | **Python** | Gratis, versi 3.10 ke atas — dipasang pada **Tahap 2**. |
| 5 | **FFmpeg** | Gratis, alat penggabung video — dipasang pada **Tahap 2**. |
| 6 | **Akun Telegram** | Dipakai untuk membuat bot dan chatting dengan bot. |
| 7 | **Akun Google / Gmail** | Dipakai untuk mengambil kunci Gemini AI dan memakai Google Flow. |
| 8 | **Aplikasi Notepad** | Sudah ada bawaan di Windows, untuk mencatat kunci sementara. |

---

## 2. Tahap 1 — Cara Download dari GitHub (ZIP)

Kamu tidak perlu mengerti Git. Cukup download sebagai file ZIP biasa:

1. Buka halaman repositori ini di browser:
   **https://github.com/ftrohn/bot-video-iklan**
2. Cari dan klik tombol hijau **`<> Code`** di bagian kanan atas daftar file.
3. Di menu yang muncul, klik **`Download ZIP`**.
4. Tunggu sampai proses download selesai, lalu buka **File Explorer** dan masuk ke folder **`Downloads`**.
5. Cari file bernama **`bot-video-iklan-main.zip`**, lalu **klik kanan** → pilih **`Extract All...`**.
6. Klik tombol **`Extract`** di jendela yang muncul.
7. Supaya mudah ditemukan nanti, **pindahkan** folder hasil ekstrak (bernama **`bot-video-iklan-main`**) ke **`Desktop`** atau **`Documents`**.

> [!TIP]
> Pastikan di dalam folder **`bot-video-iklan-main`** kamu langsung melihat file **`main.py`**, folder **`agents`**, **`.env.example`**, dan **`requirements.txt`** (jangan sampai dobel folder `bot-video-iklan-main\bot-video-iklan-main\`).

### Antisipasi Jika Gagal Download / Ekstrak
- **Tombol hijau `<> Code` tidak muncul:** Pastikan kamu sudah membuka link halaman utama repo dengan benar dan halaman sudah selesai dimuat (coba tekan **`F5`** untuk refresh).
- **Muncul error `404` / Halaman Tidak Ditemukan:** Kemungkinan repositori sedang diset *Private* atau link salah ketik. Jika repo *Private*, kamu harus **Sign in** ke akun GitHub yang punya akses terlebih dahulu.
- **File gagal diekstrak / muncul pesan *corrupt* atau *invalid*:** Biasanya koneksi sempat putus saat download. Hapus file ZIP lama di `Downloads`, lalu ulangi klik **`Download ZIP`** sampai selesai 100%.

---

## 3. Tahap 2 — Instalasi Python & FFmpeg

Dua alat ini wajib terpasang di Windows agar bot bisa berjalan dan bisa menggabungkan video.

### A. Cara Install Python

1. Buka browser dan kunjungi: **https://www.python.org/downloads/**
2. Klik tombol kuning **`Download Python ...`** (pilih versi stabil terbaru, minimal **Python 3.10** ke atas).
3. Setelah selesai di-download, buka file instalasinya.

> [!CAUTION]
> **WAJIB DIPERHATIKAN!** Pada layar pertama installer Python, **CENTANG** kotak di bagian bawah yang bertuliskan:
>
> **`☑ Add python.exe to PATH`**
>
> Kalau lupa mencentang kotak ini, Windows tidak akan mengenali perintah `python` nanti!

4. Setelah dicentang, klik **`Install Now`** dan tunggu sampai muncul tulisan **`Setup was successful`**, lalu klik **`Close`**.

#### Cara Cek Apakah Python Sudah Terpasang
1. Tekan tombol **`Windows`** di keyboard, ketik **`cmd`**, lalu tekan **`Enter`** (akan muncul layar hitam).
2. Ketik perintah berikut lalu tekan **`Enter`**:
   ```cmd
   python --version
   ```
3. Jika berhasil, akan muncul tulisan seperti **`Python 3.12.x`** atau **`Python 3.14.x`**.

#### Antisipasi Error Python
- **Muncul pesan `'python' is not recognized as an internal or external command`:**
  Artinya kotak **`Add python.exe to PATH`** tadi lupa dicentang, **atau** jendela `cmd` belum ditutup-buka ulang setelah install.
  - Coba **tutup `cmd` dan buka `cmd` baru**, lalu ketik `python --version` lagi.
  - Jika masih sama, jalankan ulang installer Python → pilih **`Modify`** (atau uninstall lalu install ulang) dan pastikan **`Add python.exe to PATH`** dicentang.
- **Saat ketik `python` malah terbuka Microsoft Store:**
  Windows mengarahkan perintah `python` ke pintasan palsu.
  1. Buka **`Settings`** Windows → cari **`Manage app execution aliases`** (kelola alias eksekusi aplikasi).
  2. Matikan (**Off**) tombol **`App Installer` untuk `python.exe`** dan **`python3.exe`**.
  3. Tutup lalu buka ulang **`cmd`**, kemudian coba `python --version` lagi.

---

### B. Cara Install FFmpeg

FFmpeg bertugas menggabungkan potongan klip `.mp4` dari Google Flow menjadi 1 video iklan utuh.

#### Cara 1 — Otomatis (Paling Mudah, Disarankan)
1. Buka **`cmd`** (layar hitam) baru.
2. Salin dan jalankan perintah ini:
   ```cmd
   winget install Gyan.FFmpeg
   ```
3. Jika muncul pertanyaan persetujuan (`Do you agree...`), ketik **`Y`** lalu tekan **`Enter`**.
4. Tunggu proses download dan pemasangan sampai muncul **`Successfully installed`**.
5. **Tutup jendela `cmd`**, lalu **buka `cmd` baru** (penting supaya Windows membaca pengaturan terbaru).
6. Cek dengan mengetik:
   ```cmd
   ffmpeg -version
   ```
   Jika muncul banyak baris tulisan yang diawali **`ffmpeg version ...`**, berarti **SUKSES!**

#### Cara 2 — Manual (Jika `winget` Gagal / Tidak Ditemukan / Error)
Jika perintah `winget` error, ikuti cara manual ini:
1. Buka browser ke: **https://www.gyan.dev/ffmpeg/builds/**
2. Pada bagian **release builds**, klik download **`ffmpeg-release-essentials.zip`**.
3. Setelah selesai, buka folder **`Downloads`**, klik kanan file ZIP itu → **`Extract All...`**.
4. Buka folder hasil ekstrak sampai ketemu folder bernama **`ffmpeg-xxx-essentials_build`** yang di dalamnya ada folder **`bin`**.
5. Ubah nama (rename) folder **`ffmpeg-xxx-essentials_build`** menjadi **`ffmpeg`**, lalu pindahkan langsung ke **`C:\`** sehingga alamatnya menjadi **`C:\ffmpeg\bin`** (pastikan di dalamnya ada file `ffmpeg.exe`).
6. Sekarang daftarkan ke Windows:
   - Tekan tombol **`Windows`**, ketik **`Edit the system environment variables`**, lalu tekan **`Enter`**.
   - Klik tombol **`Environment Variables...`** di bagian bawah.
   - Pada kotak **User variables** (kotak atas), cari baris **`Path`**, klik sekali, lalu klik **`Edit...`**.
   - Klik **`New`**, lalu ketik:
     ```text
     C:\ffmpeg\bin
     ```
   - Klik **`OK`** → **`OK`** → **`OK`** untuk menutup semua jendela.
7. **Tutup semua `cmd` lama**, buka **`cmd` baru**, lalu tes dengan:
   ```cmd
   ffmpeg -version
   ```

---

## 4. Tahap 3 — Cara Mendapatkan 3 Kunci Wajib

Bot memerlukan 3 "kunci akses" supaya bisa terhubung ke Telegram dan Gemini AI.

> [!IMPORTANT]
> Buka aplikasi **Notepad** dulu. Setiap kali berhasil mendapat 1 kunci di bawah ini, **langsung tempel (paste) ke Notepad** supaya tidak hilang.
>
> **Jangan pernah membagikan ketiga kunci ini ke orang lain** atau mengunggahnya ke internet/sosial media!

### 1. `TELEGRAM_BOT_TOKEN` (dari `@BotFather`)
1. Buka Telegram, lalu cari akun resmi **`@BotFather`** (ada tanda centang biru).
2. Klik **`Start`** (atau kirim `/start`).
3. Kirim pesan: **`/newbot`**
4. BotFather akan meminta **nama tampilan bot** (bebas, boleh pakai spasi). Contoh: `Asisten Video Iklan`.
5. Berikutnya, BotFather meminta **username bot** — wajib unik, tidak boleh ada spasi, dan **wajib diakhiri kata `bot`**. Contoh: `iklan_toko_saya_bot`.
   - **Antisipasi jika ditolak (*"Sorry, this username is already taken"*):** Berarti nama itu sudah dipakai orang lain. Coba tambahkan angka atau nama unik lain di depannya, misalnya `iklan_kopibudi2026_bot`.
6. Jika berhasil, BotFather mengirim pesan berisi **HTTP API token** yang bentuknya mirip seperti ini:
   ```text
   1234567890:ABCdefGHIjklMNOpqrsTUVwxyz123456789
   ```
7. **Salin token itu** dan simpan di Notepad sebagai `TELEGRAM_BOT_TOKEN`.
8. Sekalian klik link bot baru kamu (`t.me/username_bot_kamu`) di pesan BotFather tadi, lalu klik **`Start`** supaya bot siap diajak mengobrol nanti.

### 2. `ADMIN_CHAT_ID` (dari `@userinfobot`)
Kunci ini berfungsi supaya **hanya akun Telegram kamu sendiri** yang bisa mengendalikan bot (orang lain tidak bisa ikut pakai kuota AI kamu).

1. Di kolom pencarian Telegram, cari **`@userinfobot`**.
2. Klik **`Start`** (atau kirim `/start`).
3. Bot akan membalas data akunmu. Cari baris **`Id:`** yang isinya **deretan angka saja** (contoh: `1234567890`).
4. **Salin angkanya saja** (tanpa huruf/spasi) dan simpan di Notepad sebagai `ADMIN_CHAT_ID`.

### 3. `GEMINI_API_KEY` (dari Google AI Studio)
1. Buka browser dan kunjungi: **https://aistudio.google.com/apikey**
2. Masuk (**Sign in**) menggunakan akun Google/Gmail kamu. Jika muncul persetujuan ketentuan layanan, centang lalu klik **`Continue`**.
3. Klik tombol **`Create API key`** (pilih membuat key di project baru jika diminta).
4. Salin kode panjang yang muncul (biasanya diawali huruf seperti `AIza...` atau `AQ...`), lalu simpan di Notepad sebagai `GEMINI_API_KEY`.

> [!NOTE]
> Ada 1 baris tambahan di `.env.example` yaitu **`GEMINI_MODEL`**. Ini **opsional** — nilai bawaannya sudah diisi **`gemini-3.5-flash-lite`** dan langsung bisa dipakai tanpa perlu kamu ubah.

---

## 5. Tahap 4 — Membuat & Mengisi File `.env`

File `.env` adalah tempat kita menaruh 3 kunci dari Notepad tadi agar bisa dibaca oleh bot.

> [!WARNING]
> **JEBAKAN PALING SERING TERJADI DI WINDOWS!**
>
> Secara bawaan, Windows menyembunyikan akhiran nama file (ekstensi). Akibatnya, saat kamu mengganti nama file menjadi `.env`, Windows diam-diam menyimpannya sebagai **`.env.txt`** — dan bot **tidak akan bisa membacanya**!
>
> **Wajib aktifkan tampilan ekstensi file dulu:**
> - **Windows 11:** Buka File Explorer → klik **`View`** di bagian atas → arahkan ke **`Show`** → klik **`File name extensions`** sampai ada tanda centang.
> - **Windows 10:** Buka File Explorer → klik tab **`View`** di bagian atas → centang kotak **`File name extensions`**.

### Langkah Membuat `.env`
1. Buka folder proyek **`bot-video-iklan-main`** di File Explorer.
2. Klik kanan file **`.env.example`** → pilih **`Copy`**, lalu klik kanan area kosong di folder yang sama → pilih **`Paste`**. (Akan muncul file salinan bernama `.env.example - Copy` atau semacamnya.)
3. Klik kanan file salinan itu → pilih **`Rename`** (ubah nama), lalu hapus semuanya dan ketik persis:
   ```text
   .env
   ```
4. Tekan **`Enter`**. Jika Windows bertanya *"If you change a file name extension..."*, klik **`Yes`**.
   - Pastikan namanya benar-benar **`.env`** (bukan `.env.txt` dan bukan `.env.example`).
5. Klik kanan file **`.env`** → pilih **`Open with`** → **`Notepad`**.
6. Ganti isinya dengan 3 kunci asli milik kamu dari Notepad tadi. **Contoh format yang BENAR** (ganti nilai contohnya dengan milikmu sendiri):
   ```env
   GEMINI_API_KEY=AIzaSyContohKunciGeminiKamuDisini
   GEMINI_MODEL=gemini-3.5-flash-lite
   TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz123456789
   ADMIN_CHAT_ID=9876543210
   ```
7. **Aturan penulisan penting:**
   - **JANGAN** pakai tanda kutip (`"` atau `'`).
   - **JANGAN** ada spasi di kiri atau kanan tanda `=`.
   - `ADMIN_CHAT_ID` harus **angka saja** (tanpa koma, titik, atau huruf).
8. Simpan file dengan menekan **`Ctrl + S`**, lalu tutup Notepad.

---

## 6. Tahap 5 — Instalasi Library & Menjalankan Bot Pertama Kali

Bagian ini hanya perlu dilakukan **sekali di awal**.

### Langkah 1: Buka `cmd` Langsung di Dalam Folder Proyek
1. Buka folder **`bot-video-iklan-main`** di File Explorer (tempat file `main.py` berada).
2. Klik satu kali pada **bilah alamat (address bar)** di bagian atas jendela Explorer (tempat tulisan lokasi folder berada, misalnya `Documents > bot-video-iklan-main`).
3. Hapus teksnya, ketik **`cmd`**, lalu tekan **`Enter`**.
4. Jendela hitam (`cmd`) akan langsung terbuka mengarah ke folder proyek kamu!

### Langkah 2: Jalankan 4 Perintah Ini Satu Per Satu

Ketik (atau copy-paste) perintah di bawah ini **satu per satu**, tunggu sampai selesai sebelum lanjut ke perintah berikutnya:

1. **Buat ruang khusus Python (`venv`):**
   ```cmd
   python -m venv venv
   ```
   *(Tunggu beberapa detik sampai baris perintah muncul kembali. Akan terbentuk folder baru bernama `venv`.)*

2. **Aktifkan ruang khusus tersebut:**
   ```cmd
   venv\Scripts\activate
   ```
   > [!TIP]
   > **Tanda berhasil:** Di bagian paling kiri baris perintah akan muncul tulisan **`(venv)`**, contohnya:
   > ```text
   > (venv) C:\Users\NamaKamu\Documents\bot-video-iklan-main>
   > ```

3. **Pasang semua library yang dibutuhkan bot:**
   ```cmd
   pip install -r requirements.txt
   ```
   *(Tunggu sekitar 1–2 menit sampai semua paket `google-genai`, `python-dotenv`, dan `python-telegram-bot` selesai terpasang. Abaikan jika ada tulisan kuning pemberitahuan update pip.)*

4. **Nyalakan bot!**
   ```cmd
   python main.py
   ```

### Tanda Bot Sudah Hidup & Normal
Jika semua beres, di jendela `cmd` akan muncul tulisan ini dan kursor akan diam menunggu:
```text
Bot Telegram Interaktif Google Flow berjalan... Tekan Ctrl+C untuk berhenti.
```

> [!IMPORTANT]
> **Jangan tutup jendela hitam (`cmd`) ini selama kamu memakai bot!**
>
> Jendela `cmd` inilah "mesin" bot yang sedang bekerja. Kamu boleh mengecilkannya (*minimize*), tapi jangan klik tombol **`X`** kecuali memang sudah selesai dan ingin mematikan bot (untuk mematikan dengan rapi, tekan **`Ctrl + C`**).

### Antisipasi Error di Tahap 5
- **`ModuleNotFoundError: No module named 'telegram'` (atau `'dotenv'` / `'google'`):**
  Biasanya karena **`(venv)` belum aktif** saat menjalankan `python main.py`, atau `pip install -r requirements.txt` belum selesai. Pastikan ada tulisan **`(venv)`** di kiri baris perintah, lalu jalankan ulang `pip install -r requirements.txt` dan `python main.py`.
- **Timeout / gagal koneksi saat `pip install`:**
  Koneksi internet sedang tidak stabil. Cek Wi-Fi/hotspot kamu, lalu ulangi lagi perintah `pip install -r requirements.txt`.
- **Error `InvalidToken` saat `python main.py`:**
  Isi `TELEGRAM_BOT_TOKEN` di file `.env` ada yang salah, kurang karakter, atau masih berisi tulisan contoh. Cek ulang token dari `@BotFather` lalu simpan (`Ctrl + S`).
- **Error `TypeError` / `ValueError: invalid literal for int()` saat `python main.py`:**
  File `.env` belum terbaca (cek apakah namanya ternyata `.env.txt`!) **atau** nilai `ADMIN_CHAT_ID` kosong / mengandung huruf/spasi. Pastikan `ADMIN_CHAT_ID` hanya berisi angka dari `@userinfobot`.
- **Error `TimedOut` / `ConnectTimeout` saat `python main.py`:**
  Koneksi ke server Telegram (`api.telegram.org`) sedang lambat atau terganggu jaringan/ISP. Coba tunggu sebentar lalu jalankan `python main.py` lagi, atau tes pakai hotspot HP / periksa koneksi/VPN.

### 🔁 Cara Menyalakan Bot Kembali Besok-Besok
Kalau laptop habis dimatikan atau jendela `cmd` kemarin sudah ditutup, kamu **TIDAK perlu mengulang instalasi dari awal!** Cukup:
1. Buka folder **`bot-video-iklan-main`** → klik address bar → ketik **`cmd`** → tekan **`Enter`**.
2. Jalankan 2 perintah ini saja:
   ```cmd
   venv\Scripts\activate
   python main.py
   ```

---

## 7. Tahap 6 — Panduan Lengkap Pemakaian di Telegram

Pastikan jendela `cmd` bot sedang menyala, lalu buka **chat bot kamu sendiri di Telegram**.

### Daftar Perintah yang Tersedia
| Perintah | Fungsi |
| :--- | :--- |
| **`/start`** | Menampilkan sambutan dan daftar panduan perintah bot. |
| **`/buat <ide iklan>`** | Memulai proyek iklan baru (otomatis membersihkan file proyek sebelumnya). |
| **`/generate`** | Meminta Gemini membuat 4 prompt Google Flow dari ide (dan foto produk jika ada). |
| **`/status`** | Mengecek ide aktif, status foto referensi, dan scene mana saja yang videonya sudah masuk. |
| **`/proses`** | Menggabungkan semua klip `.mp4` yang sudah masuk sesuai urutan angka menjadi 1 video utuh. |
| **`/batal`** | Membatalkan/mereset proyek dan menghapus semua file sementara di folder `workspace/`. |

### Alur Pemakaian Langkah demi Langkah

1. **Mulai proyek baru (`/buat`)**
   Kirim perintah diikuti ide iklan kamu, misalnya:
   ```text
   /buat Iklan VGTnutrisi untuk kolam udang agar air bersih dan udang cepat besar
   ```
   Bot akan membalas dengan 2 tombol:
   - **`🎬 Langsung Buat Prompt`** — langsung bikin prompt tanpa foto referensi.
   - **`❌ Batal`** — membatalkan proyek.

2. **Kirim foto produk sebagai referensi (opsional, tapi sangat disarankan!)**
   Kirim **1 foto produk** langsung ke chat bot agar Gemini membaca bentuk kemasan, warna, tutup, dan labelnya supaya prompt tetap akurat dan konsisten di setiap scene.
   - Setelah foto diterima, klik tombol **`🎬 Buat Prompt Sekarang`** atau ketik **`/generate`**.
   - *Trik cepat:* Kamu juga bisa langsung mengirim **foto produk dulu** (tulis ide iklan di kolom caption fotonya) — bot akan otomatis menyimpan foto **sekaligus** langsung membuatkan prompt-nya! Jika fotonya dikirim tanpa caption, cukup balas chat biasa dengan ide iklannya.

3. **Salin (copy) prompt ke Google Flow**
   Bot akan mengirimkan **4 kotak prompt terpisah** (Scene 1 sampai Scene 4), masing-masing berisi:
   - `Visual` (deskripsi adegan, karakter, kamera, pencahayaan)
   - `Voice Over` (profil suara & dialog pendek Bahasa Indonesia, maksimal 10–13 kata agar tidak kepotong)
   - `Gesture` (ekspresi & jeda hening 1,5 detik di akhir klip)
   - `Negative Prompt` (mencegah musik, subtitle, blur, dll.)

   **Cara pakai di Google Flow:**
   - **Tap/klik satu kali** kotak prompt di Telegram untuk langsung menyalin (copy) isinya.
   - Buka **Google Flow**, pilih rasio vertikal **`9:16`**.
   - Jika kamu memakai foto referensi, **upload ulang foto produk yang diingatkan bot ke Google Flow di setiap scene** (supaya botol, warna, dan label tetap konsisten).
   - Tempel prompt Scene 1, generate, lalu download klip `.mp4`-nya. Ulangi untuk Scene 2, 3, dan 4.

4. **Kirim balik semua video `.mp4` dengan caption angka**
   Kirim setiap file `.mp4` hasil Google Flow kembali ke chat bot, dan **WAJIB tulis angka scene di kolom keterangan (caption)** video saat mengirim:
   - Klip Scene 1 → tulis **`1`**
   - Klip Scene 2 → tulis **`2`**
   - Klip Scene 3 → tulis **`3`**
   - Klip Scene 4 → tulis **`4`**

   > [!TIP]
   > - **Boleh kirim acak!** Misalnya Scene 3 selesai duluan, langsung kirim pakai caption `3` — nanti bot tetap menggabungkannya berurutan (`Scene 1 → Scene 2 → Scene 3 → Scene 4`).
   > - **Salah kirim atau mau revisi 1 scene?** Tinggal kirim ulang video baru dengan caption angka yang sama (misal `2`), maka Scene 2 otomatis diperbarui.

5. **Cek kelengkapan dengan `/status` (opsional)**
   Ketik **`/status`** untuk melihat scene mana yang sudah `✅ Tersimpan` dan mana yang masih `⬜ Belum dikirim`.

6. **Gabungkan video dengan `/proses`**
   Kalau semua klip sudah masuk, klik tombol **`⚙️ Gabungkan Sekarang (/proses)`** atau ketik **`/proses`**.
   - Bot akan menggabungkan semua klip sesuai urutan angka menggunakan FFmpeg menjadi 1 video vertikal **`1080×1920`** (`30 fps`, audio stereo `44100 Hz`).
   - Bot lalu mengirimkan video hasil jadinya beserta **Judul, Urutan Scene, Caption, dan Hashtag**, plus 2 tombol:
     - **`✅ Setuju & Upload`** — saat ini masih berupa **simulasi** (mencatat log di jendela `cmd` dan mereset sesi). Kamu bisa simpan/download videonya langsung dari chat Telegram untuk di-upload ke TikTok/Reels/Shorts!
     - **`❌ Batal`** — menghapus file sementara dan membatalkan proyek.

---

## 8. Tabel Troubleshooting / Solusi Cepat

| Masalah yang Muncul | Penyebab Paling Umum | Solusi Cepat |
| :--- | :--- | :--- |
| **Bot diam saja, tidak membalas `/start`** | 1) Jendela `cmd` sudah tertutup / bot mati.<br>2) `ADMIN_CHAT_ID` di `.env` salah (bot sengaja mengabaikan akun selain admin). | Pastikan jendela `cmd` menampilkan `Bot Telegram Interaktif Google Flow berjalan...`. Cek ulang `ADMIN_CHAT_ID` dari `@userinfobot`, pastikan hanya angka, lalu restart bot (`Ctrl + C` lalu `python main.py`). |
| **Video dikirim, tapi tidak tersimpan (diminta caption angka)** | Lupa mengisi angka (`1`/`2`/`3`/`4`) di kolom keterangan/caption saat mengirim video. | Kirim ulang video sambil mengetik angka scene-nya di kolom caption (misalnya **`1`**). |
| **Gagal menggabungkan video / error FFmpeg saat `/proses`** | 1) FFmpeg belum terpasang atau belum terbaca di `PATH`.<br>2) Salah satu klip `.mp4` korup/gagal terunduh. | Tutup & buka ulang `cmd`, tes `ffmpeg -version`. Jika tidak dikenali, ulangi **Tahap 2 bagian B**. Jika FFmpeg normal, coba kirim ulang klip yang bermasalah lalu `/proses` lagi. |
| **Error `API key not valid` / gagal membuat prompt dari Gemini** | `GEMINI_API_KEY` di `.env` salah ketik, ada spasi/tanda kutip, atau key sudah dihapus/dibatasi. | Cek kembali key di **https://aistudio.google.com/apikey**, pastikan menempelkannya di `.env` tanpa spasi & tanpa tanda kutip, simpan (`Ctrl + S`), lalu restart bot. |
| **`ModuleNotFoundError: No module named 'telegram'`** | Perintah `python main.py` dijalankan tanpa mengaktifkan `venv`. | Jalankan **`venv\Scripts\activate`** dulu sampai muncul **`(venv)`**, baru ketik **`python main.py`**. |
| **Error `TimedOut` / `ConnectTimeout` saat menyalakan bot** | Koneksi internet lambat atau jaringan/ISP mengganggu akses ke Telegram (`api.telegram.org`). | Tunggu sebentar lalu jalankan `python main.py` lagi. Jika terus gagal, coba pindah ke jaringan lain (misalnya hotspot HP) atau periksa pengaturan VPN/firewall. |
| **Error `InvalidToken` atau `invalid literal for int()` saat startup** | Nama file masih `.env.txt`, atau isi `TELEGRAM_BOT_TOKEN` / `ADMIN_CHAT_ID` salah. | Aktifkan **`File name extensions`** di File Explorer, pastikan nama file tepat **`.env`**, cek ulang ketiga nilainya, simpan (`Ctrl + S`), dan jalankan ulang. |
| **Ingin reset proyek / mulai dari nol karena macet** | Masih ada data atau klip proyek lama yang tersangkut. | Ketik **`/batal`** di Telegram (atau langsung **`/buat <ide baru>`**). Semua file sementara di `workspace/` akan otomatis dibersihkan! |

---

Selamat mencoba! Semoga membantu bikin konten video iklan makin cepat dan praktis. 🚀
