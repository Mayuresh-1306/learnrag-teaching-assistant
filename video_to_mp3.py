# Converts the videos to mp3 
import os 
import subprocess
import re

os.makedirs("audios", exist_ok=True)

video_dir = "Videos" if os.path.exists("Videos") else "videos"
files = [f for f in os.listdir(video_dir) if f.lower().endswith(('.mkv', '.webm', '.mp4', '.avi', '.mov', '.ts'))]

def extract_metadata(filename):
    match = re.match(r"^L?(\d+)[\.\s_-]+(.+?)(?:\s*-\s*2 Pointers.*|\s*-\s*Sliding Window.*|\.mkv|\.webm|\.mp4)", filename, re.IGNORECASE)
    if match:
        number = match.group(1).zfill(2)
        title = match.group(2).strip(" -_")
        return number, title

    if " #" in filename and (" ｜ " in filename or " | " in filename):
        sep = " ｜ " if " ｜ " in filename else " | "
        number = filename.split(" [")[0].split(" #")[1].strip().zfill(2)
        title = filename.split(sep)[0].strip()
        return number, title

    base = os.path.splitext(filename)[0]
    return "01", base

for file in files: 
    number, title = extract_metadata(file)
    print(f"Converting: {number} | {title}")
    subprocess.run([
        "ffmpeg", "-y",
        "-i", os.path.join(video_dir, file),
        "-vn",
        "-acodec", "libmp3lame",
        "-q:a", "2",
        f"audios/{number}_{title}.mp3"
    ], check=True)
