import os
import json
import re

os.makedirs("jsons", exist_ok=True)

# Choose whisper model: "tiny", "base", "small", "medium", "large-v2"
# "base" or "small" is recommended for fast CPU inference; "large-v2" for maximum accuracy.
WHISPER_MODEL = "base"

try:
    import whisper
    print(f"[INFO] Loading Whisper model '{WHISPER_MODEL}'...")
    model = whisper.load_model(WHISPER_MODEL)
except ImportError:
    print("[ERROR] OpenAI Whisper is not installed. To transcribe new audios, install with: pip install openai-whisper")
    model = None

audios_dir = "audios"
if os.path.exists(audios_dir) and model:
    audio_files = [f for f in os.listdir(audios_dir) if f.lower().endswith(('.mp3', '.wav', '.m4a', '.ogg'))]
    print(f"[INFO] Found {len(audio_files)} audio file(s) in '{audios_dir}'")

    for audio in audio_files:
        output_json = os.path.join("jsons", f"{audio}.json")
        if os.path.exists(output_json):
            print(f"[SKIP] '{output_json}' already exists. Skipping.")
            continue

        number = "01"
        title = os.path.splitext(audio)[0]
        if "_" in audio:
            number = audio.split("_")[0]
            title = "_".join(audio.split("_")[1:])
            title = os.path.splitext(title)[0]

        print(f"Transcribing [{number}] {title}...")
        result = model.transcribe(
            audio=os.path.join(audios_dir, audio),
            language="hi",
            task="translate",
            word_timestamps=False
        )

        chunks = []
        for segment in result.get("segments", []):
            chunks.append({
                "number": number,
                "title": title,
                "start": round(segment["start"], 2),
                "end": round(segment["end"], 2),
                "text": segment["text"]
            })

        chunks_with_metadata = {
            "chunks": chunks,
            "text": result.get("text", "")
        }

        with open(output_json, "w", encoding="utf-8") as f:
            json.dump(chunks_with_metadata, f, ensure_ascii=False, indent=2)

        print(f"[DONE] Saved {len(chunks)} chunks to '{output_json}'")
