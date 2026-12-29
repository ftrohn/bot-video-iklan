import os
import subprocess


def gabung_klip_video(daftar_video: list[str], output_video: str) -> str:
    """Menggabungkan klip .mp4 dari Google Flow sesuai urutan menjadi 1 video 1080x1920."""
    if not daftar_video:
        raise ValueError("Tidak ada klip video yang dikirim.")

    list_file = os.path.join(os.path.dirname(output_video), "videos.txt")
    with open(list_file, "w", encoding="utf-8") as f:
        for vid in daftar_video:
            path_aman = os.path.abspath(vid).replace("\\", "/")
            f.write(f"file '{path_aman}'\n")

    cmd_ffmpeg = [
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0", "-i", list_file,
        "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black,fps=30,format=yuv420p",
        "-c:v", "libx264", "-preset", "fast", "-crf", "23",
        "-c:a", "aac", "-ar", "44100", "-ac", "2",
        output_video,
    ]
    subprocess.run(cmd_ffmpeg, check=True)
    return output_video
