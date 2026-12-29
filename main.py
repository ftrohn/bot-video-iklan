import os
import re
import shutil
import asyncio
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

from agents.creative import buat_prompt_flow, NEGATIVE_PROMPT_DEFAULT
from agents.producer import gabung_klip_video
from agents.publisher import upload_video

load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
ADMIN_CHAT_ID = int(os.getenv("ADMIN_CHAT_ID"))
WORKSPACE = "workspace"
os.makedirs(WORKSPACE, exist_ok=True)

sesi_aktif = {}


def cek_admin(update: Update) -> bool:
    return update.effective_chat and update.effective_chat.id == ADMIN_CHAT_ID


def buat_teks_status() -> str:
    if "ide" not in sesi_aktif:
        return "Belum ada proyek aktif. Mulai dengan `/buat <ide iklan>` atau langsung kirim foto produk."

    baris = ["📌 *Status Proyek:*"]
    baris.append(f"• Ide: {sesi_aktif.get('ide', '-')}")
    baris.append(
        f"• Foto referensi: {'✅ Ada' if sesi_aktif.get('foto') else '⬜ Tidak ada (opsional)'}"
    )

    data = sesi_aktif.get("data")
    if not data:
        baris.append("• Prompt: ⬜ Belum dibuat (ketik `/generate` atau klik tombol)")
        return "\n".join(baris)

    total_scene = len(data.get("scenes", []))
    klip = sesi_aktif.get("klip", {})
    baris.append(f"• Judul: *{data.get('judul', 'Storyboard')}*")
    baris.append("• Klip diterima:")
    for i in range(1, total_scene + 1):
        status = "✅ Tersimpan" if i in klip else "⬜ Belum dikirim"
        baris.append(f"   Scene {i}: {status}")

    ekstra = sorted([n for n in klip.keys() if n > total_scene])
    for n in ekstra:
        baris.append(f"   Scene {n}: ✅ Tersimpan")

    return "\n".join(baris)


def ekstrak_nomor_scene(teks: str | None) -> int | None:
    if not teks:
        return None
    cocok = re.search(r"\d+", teks)
    if cocok:
        angka = int(cocok.group())
        if angka >= 1:
            return angka
    return None


async def kirim_semua_prompt(message_target, ide: str, foto_ref: str | None):
    await message_target.reply_text(
        "🧠 Menyusun prompt per scene untuk Google Flow..."
        + (" (sambil membaca foto referensi produk 📸)" if foto_ref else "")
    )
    try:
        data = await asyncio.to_thread(buat_prompt_flow, ide, 4, foto_ref)
        sesi_aktif["data"] = data
        sesi_aktif["klip"] = {}

        await message_target.reply_text(
            f"🎬 *{data.get('judul', 'Storyboard Iklan')}*\n\n"
            "Tap kotak prompt di bawah untuk sekali copy, lalu tempel ke Google Flow:",
            parse_mode="Markdown",
        )

        for sc in data.get("scenes", []):
            neg_prompt = sc.get("negative_prompt", NEGATIVE_PROMPT_DEFAULT)
            isi_prompt = (
                f"Scene {sc['nomor']}\n\n"
                f'- Visual : "{sc["visual"]}"\n\n'
                f'- Voice Over {sc["voice_over_profile"]}: "{sc["voice_over_text"]}"\n\n'
                f'- Gesture : "{sc["gesture"]}"\n\n'
                f'- Negative Prompt : "{neg_prompt}"'
            )
            await message_target.reply_text(f"```\n{isi_prompt}\n```", parse_mode="Markdown")

        if foto_ref and os.path.exists(foto_ref):
            with open(foto_ref, "rb") as f:
                await message_target.reply_photo(
                    photo=f,
                    caption=(
                        "📌 *Pengingat Penting:*\n"
                        "Jangan lupa **upload ulang foto produk ini ke Google Flow** sebagai gambar referensi di setiap scene "
                        "(supaya botol, warna, dan labelnya tetap konsisten dengan prompt di atas)."
                    ),
                    parse_mode="Markdown",
                )
            teks_langkah = (
                "👉 *Langkah berikutnya:*\n"
                "1. Buka Google Flow, pilih rasio **9:16**, lalu **upload ulang foto produk di atas** sebagai referensi.\n"
                "2. Tempel prompt tiap scene (Scene 1–4) dan generate.\n"
                "3. Kirim balik klip `.mp4`-nya ke sini **dengan caption angka** (`1`, `2`, `3`, atau `4`).\n"
                "   _Boleh kirim acak, misalnya Scene 3 duluan._\n"
                "4. Cek dengan `/status`, lalu ketik `/proses` untuk menggabungkan!"
            )
        else:
            teks_langkah = (
                "👉 *Langkah berikutnya:*\n"
                "1. Generate tiap scene di Google Flow (pakai rasio **9:16**).\n"
                "2. Kirim balik klip `.mp4`-nya ke sini **dengan caption angka** (`1`, `2`, `3`, atau `4`).\n"
                "   _Boleh kirim acak, misalnya Scene 3 duluan._\n"
                "3. Cek dengan `/status`, lalu ketik `/proses` untuk menggabungkan!"
            )

        await message_target.reply_text(teks_langkah, parse_mode="Markdown")
    except Exception as e:
        await message_target.reply_text(
            f"❌ Maaf, gagal membuat prompt dari Gemini.\nDetail: `{e}`\n\n"
            "Coba ulangi dengan /generate atau /buat.",
            parse_mode="Markdown",
        )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not cek_admin(update):
        return
    await update.message.reply_text(
        "Halo! Saya *AI Agent Prompt Google Flow & Video Merger*.\n\n"
        "📋 *Perintah yang tersedia:*\n"
        "• `/buat <ide iklan>` — Mulai proyek baru\n"
        "• Kirim *foto produk* — Sebagai referensi visual agar prompt akurat\n"
        "• `/generate` — Buat prompt Google Flow dari ide & foto\n"
        "• Kirim *video .mp4* + *caption angka* (`1`, `2`, `3`, `4`) — Simpan klip (boleh acak)\n"
        "• `/status` — Cek klip mana saja yang sudah masuk\n"
        "• `/proses` — Gabungkan semua klip sesuai urutan angka\n"
        "• `/batal` — Reset proyek & hapus file sementara",
        parse_mode="Markdown",
    )


async def buat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not cek_admin(update):
        return
    ide = " ".join(context.args).strip()
    if not ide:
        await update.message.reply_text(
            "Tolong tulis idenya sekalian ya.\n"
            "Contoh:\n`/buat Iklan VGTnutrisi untuk kolam udang agar air bersih dan udang cepat besar`",
            parse_mode="Markdown",
        )
        return

    shutil.rmtree(WORKSPACE, ignore_errors=True)
    os.makedirs(WORKSPACE, exist_ok=True)

    sesi_aktif.clear()
    sesi_aktif["ide"] = ide
    sesi_aktif["foto"] = None
    sesi_aktif["data"] = None
    sesi_aktif["klip"] = {}
    sesi_aktif["hasil"] = None

    keyboard = [
        [InlineKeyboardButton("🎬 Langsung Buat Prompt", callback_data="gen_now")],
        [InlineKeyboardButton("❌ Batal", callback_data="reset_now")],
    ]
    await update.message.reply_text(
        f"💡 *Ide diterima:*\n{ide}\n\n"
        "Kalau mau hasil promptnya akurat sesuai produk asli, **kirim 1 foto produk sekarang** (opsional).\n"
        "Kalau tanpa foto, langsung klik tombol di bawah atau ketik `/generate`.",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def terima_foto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not cek_admin(update):
        return

    os.makedirs(WORKSPACE, exist_ok=True)
    foto_obj = update.message.photo[-1]
    file = await foto_obj.get_file()
    path_simpan = os.path.join(WORKSPACE, "referensi_produk.jpg")
    await file.download_to_drive(path_simpan)

    sesi_aktif["foto"] = path_simpan
    caption = (update.message.caption or "").strip()

    if caption and "ide" not in sesi_aktif:
        sesi_aktif["ide"] = caption
        sesi_aktif["data"] = None
        sesi_aktif["klip"] = {}
        await update.message.reply_text("📸 Foto referensi & ide diterima!")
        await kirim_semua_prompt(update.message, caption, path_simpan)
        return

    if "ide" not in sesi_aktif:
        await update.message.reply_text(
            "📸 Foto referensi produk tersimpan!\n\n"
            "Sekarang kirim **ide iklannya** dengan perintah:\n"
            "`/buat <ide iklan>` atau langsung balas dengan ide singkat di sini.",
            parse_mode="Markdown",
        )
        return

    keyboard = [
        [InlineKeyboardButton("🎬 Buat Prompt Sekarang", callback_data="gen_now")],
        [InlineKeyboardButton("❌ Batal", callback_data="reset_now")],
    ]
    await update.message.reply_text(
        "📸 Foto referensi produk berhasil disimpan & akan dibaca Gemini!\n"
        "Klik tombol di bawah atau ketik `/generate` untuk membuat prompt.",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def generate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not cek_admin(update):
        return
    if "ide" not in sesi_aktif:
        await update.message.reply_text(
            "Belum ada ide iklan. Mulai dulu dengan `/buat <ide iklan>` ya.",
            parse_mode="Markdown",
        )
        return
    await kirim_semua_prompt(update.message, sesi_aktif["ide"], sesi_aktif.get("foto"))


async def terima_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not cek_admin(update):
        return
    if "data" not in sesi_aktif or not sesi_aktif["data"]:
        await update.message.reply_text(
            "⚠️ Belum ada storyboard aktif.\n"
            "Mulai dulu dengan `/buat <ide iklan>` lalu `/generate` sebelum mengirim klip video.",
            parse_mode="Markdown",
        )
        return

    caption = update.message.caption
    nomor = ekstrak_nomor_scene(caption)
    if nomor is None:
        await update.message.reply_text(
            "🔢 Tolong tulis **nomor scene di caption video** saat mengirimnya ya.\n"
            "Contoh: kirim video sambil menulis `1`, `2`, `3`, atau `4` di kolom keterangan.\n\n"
            "Dengan begitu kamu bebas kirim scene mana pun duluan, dan nanti tetap terurut otomatis!",
            parse_mode="Markdown",
        )
        return

    try:
        vid_obj = update.message.video
        file = await vid_obj.get_file()
        path_simpan = os.path.join(WORKSPACE, f"scene_{nomor}.mp4")
        await file.download_to_drive(path_simpan)

        mengganti = nomor in sesi_aktif.setdefault("klip", {})
        sesi_aktif["klip"][nomor] = path_simpan

        info = f"♻️ *Scene {nomor}* berhasil diperbarui!" if mengganti else f"🎞️ *Scene {nomor}* tersimpan!"
        keyboard = [[InlineKeyboardButton("⚙️ Gabungkan Sekarang (/proses)", callback_data="merge_now")]]
        await update.message.reply_text(
            f"{info}\n\n{buat_teks_status()}",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )
    except Exception as e:
        await update.message.reply_text(
            f"❌ Gagal menyimpan video Scene {nomor}.\nDetail: `{e}`\nSilakan coba kirim ulang.",
            parse_mode="Markdown",
        )


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not cek_admin(update):
        return
    await update.message.reply_text(buat_teks_status(), parse_mode="Markdown")


async def jalankan_proses(message_target):
    klip_dict = sesi_aktif.get("klip", {})
    if not klip_dict:
        await message_target.reply_text(
            "Belum ada klip `.mp4` yang diterima.\n"
            "Kirim minimal 1 klip dengan caption angka (misal `1`) dulu ya.",
            parse_mode="Markdown",
        )
        return

    urutan_nomor = sorted(klip_dict.keys())
    daftar_video = [klip_dict[n] for n in urutan_nomor]
    label_urutan = " → ".join([f"Scene {n}" for n in urutan_nomor])

    try:
        await message_target.reply_text(
            f"⚙️ Menggabungkan klip sesuai urutan: *{label_urutan}*...",
            parse_mode="Markdown",
        )
        output_final = os.path.join(WORKSPACE, "output_final.mp4")
        await asyncio.to_thread(gabung_klip_video, daftar_video, output_final)

        data = sesi_aktif.get("data", {})
        sesi_aktif["hasil"] = {
            "video": output_final,
            "judul": data.get("judul", "Video Iklan"),
            "caption": data.get("caption", ""),
            "hashtag": data.get("hashtag", ""),
        }

        keyboard = [
            [
                InlineKeyboardButton("✅ Setuju & Upload", callback_data="approve"),
                InlineKeyboardButton("❌ Batal", callback_data="cancel"),
            ]
        ]
        with open(output_final, "rb") as vid:
            await message_target.reply_video(
                video=vid,
                caption=(
                    f"*{sesi_aktif['hasil']['judul']}*\n"
                    f"Urutan: {label_urutan}\n\n"
                    f"{sesi_aktif['hasil']['caption']}\n\n"
                    f"{sesi_aktif['hasil']['hashtag']}"
                ),
                parse_mode="Markdown",
                reply_markup=InlineKeyboardMarkup(keyboard),
            )
    except Exception as e:
        await message_target.reply_text(
            f"❌ Gagal menggabungkan video dengan FFmpeg.\nDetail: `{e}`",
            parse_mode="Markdown",
        )


async def proses(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not cek_admin(update):
        return
    await jalankan_proses(update.message)


async def batal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not cek_admin(update):
        return
    shutil.rmtree(WORKSPACE, ignore_errors=True)
    os.makedirs(WORKSPACE, exist_ok=True)
    sesi_aktif.clear()
    await update.message.reply_text(
        "🗑️ Proyek direset & file sementara dibersihkan.\nSiap mulai baru dengan `/buat <ide iklan>`.",
        parse_mode="Markdown",
    )


async def handle_teks_biasa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not cek_admin(update):
        return
    teks = (update.message.text or "").strip()

    if sesi_aktif.get("foto") and "ide" not in sesi_aktif and teks:
        sesi_aktif["ide"] = teks
        sesi_aktif["data"] = None
        sesi_aktif["klip"] = {}
        await kirim_semua_prompt(update.message, teks, sesi_aktif["foto"])
        return

    await update.message.reply_text(
        "Halo! Saya belum mengerti pesan itu.\n\n"
        "• Mau mulai proyek baru? Ketik `/buat <ide iklan>`\n"
        "• Mau cek progres klip? Ketik `/status`\n"
        "• Mau gabungkan klip? Ketik `/proses`\n"
        "• Mau lihat panduan lengkap? Ketik `/start`",
        parse_mode="Markdown",
    )


async def handle_tombol(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "gen_now":
        if "ide" not in sesi_aktif:
            await query.message.reply_text("Ide tidak ditemukan. Mulai lagi dengan /buat.")
            return
        await kirim_semua_prompt(query.message, sesi_aktif["ide"], sesi_aktif.get("foto"))

    elif query.data == "merge_now":
        await jalankan_proses(query.message)

    elif query.data == "reset_now":
        shutil.rmtree(WORKSPACE, ignore_errors=True)
        os.makedirs(WORKSPACE, exist_ok=True)
        sesi_aktif.clear()
        await query.edit_message_text("❌ Proyek dibatalkan. Siap mulai lagi dengan /buat.")

    elif query.data == "approve":
        hasil = sesi_aktif.get("hasil")
        if not hasil:
            await query.edit_message_caption("Data proyek tidak ditemukan.")
            return
        pesan = upload_video(hasil["video"], hasil["judul"], hasil["caption"], hasil["hashtag"])
        await query.edit_message_caption(caption=f"{pesan}\n\nSiap untuk proyek baru dengan /buat")
        sesi_aktif.clear()

    elif query.data == "cancel":
        shutil.rmtree(WORKSPACE, ignore_errors=True)
        os.makedirs(WORKSPACE, exist_ok=True)
        sesi_aktif.clear()
        await query.edit_message_caption(caption="❌ Proyek dibatalkan & file sementara dibersihkan.")


def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("buat", buat))
    app.add_handler(CommandHandler("generate", generate))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CommandHandler("proses", proses))
    app.add_handler(CommandHandler("batal", batal))
    app.add_handler(MessageHandler(filters.PHOTO, terima_foto))
    app.add_handler(MessageHandler(filters.VIDEO, terima_video))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_teks_biasa))
    app.add_handler(CallbackQueryHandler(handle_tombol))

    print("Bot Telegram Interaktif Google Flow berjalan... Tekan Ctrl+C untuk berhenti.")
    app.run_polling()


if __name__ == "__main__":
    main()
