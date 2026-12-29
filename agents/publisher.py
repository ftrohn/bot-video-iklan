def upload_video(video_path: str, judul: str, caption: str, hashtag: str) -> str:
    # Simulasi upload (nanti bisa diganti ke YouTube Data API / Instagram Graph API)
    print(f"[PUBLISHER] Mengunggah: {video_path}")
    print(f"[PUBLISHER] Judul: {judul}")
    print(f"[PUBLISHER] Caption: {caption} {hashtag}")
    return f"✅ Berhasil (simulasi) mengunggah video: '{judul}'"
