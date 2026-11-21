import os
import time
import json
import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
import joblib
import requests
from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

app = FastAPI(title="LearnRAG - AI Teaching Assistant", version="3.0.0")

# Load Web Dev corpus & vectorizer
df_webdev = None
vec_webdev = None
if os.path.exists("embeddings.joblib"):
    df_webdev = joblib.load("embeddings.joblib")
if os.path.exists("vectorizer.joblib"):
    vec_webdev = joblib.load("vectorizer.joblib")

# Load DSA corpus & vectorizer
df_dsa = None
vec_dsa = None
if os.path.exists("embeddings_dsa.joblib"):
    df_dsa = joblib.load("embeddings_dsa.joblib")
if os.path.exists("vectorizer_dsa.joblib"):
    vec_dsa = joblib.load("vectorizer_dsa.joblib")

OLLAMA_URL = "http://localhost:11434"

def is_ollama_available() -> bool:
    try:
        r = requests.get(OLLAMA_URL, timeout=1)
        return r.status_code == 200
    except Exception:
        return False

def get_audio_filename_for_lecture(lecture_number: str) -> Optional[str]:
    if not os.path.exists("audios"):
        return None
    target_num = str(int(lecture_number)) if str(lecture_number).isdigit() else str(lecture_number)
    for a in os.listdir("audios"):
        if not a.endswith(".mp3"):
            continue
        parts = a.split("_")
        if len(parts) > 1:
            try:
                num = str(int(parts[0]))
                if num == target_num:
                    return a
            except ValueError:
                pass
    return None

def get_video_filename_for_dsa(lecture_number: str) -> Optional[str]:
    video_dir = "Videos" if os.path.exists("Videos") else "videos"
    if not os.path.exists(video_dir):
        return None
    target_num = str(int(lecture_number)) if str(lecture_number).isdigit() else str(lecture_number)
    for v in os.listdir(video_dir):
        if not v.lower().endswith(('.mp4', '.webm')):
            continue
        if v.startswith(f"L{target_num}.") or v.startswith(f"L{target_num} "):
            return v
    return None

def format_timestamp(seconds: float) -> str:
    m = int(seconds // 60)
    s = int(seconds % 60)
    return f"{m:02d}:{s:02d}"

class QueryRequest(BaseModel):
    query: str
    course: str = "webdev" # "webdev" or "dsa"
    top_k: int = 5
    persona: str = "concise" # "concise", "detailed", "quiz"

@app.get("/api/stats")
def get_stats():
    ollama_ok = is_ollama_available()
    webdev_chunks = len(df_webdev) if df_webdev is not None else 0
    dsa_chunks = len(df_dsa) if df_dsa is not None else 0
    
    return {
        "status": "ready",
        "webdev": {
            "title": "Web Development (HTML & CSS)",
            "lectures_count": 18,
            "chunks_count": webdev_chunks,
            "media_type": "audio"
        },
        "dsa": {
            "title": "DSA (Sliding Window & Two Pointers)",
            "lectures_count": 12,
            "chunks_count": dsa_chunks,
            "media_type": "video"
        },
        "ollama_online": ollama_ok,
        "embedding_dim": 768
    }

@app.get("/api/lectures")
def get_lectures(course: str = Query("webdev", pattern="^(webdev|dsa)$")):
    lectures = []
    
    if course == "dsa":
        if df_dsa is None:
            raise HTTPException(status_code=500, detail="DSA corpus not loaded")
        
        grouped = df_dsa.groupby(['number', 'title'])
        sorted_groups = sorted(grouped, key=lambda x: int(x[0][0]) if str(x[0][0]).isdigit() else 999)
        
        for (num, title), group in sorted_groups:
            duration_sec = float(group['end'].max())
            video_file = group.iloc[0].get('video_file') or get_video_filename_for_dsa(str(num))
            lectures.append({
                "number": str(num),
                "title": str(title),
                "course": "dsa",
                "chunks_count": int(len(group)),
                "duration_sec": round(duration_sec, 1),
                "duration_formatted": format_timestamp(duration_sec),
                "video_url": f"/videos/{video_file}" if video_file else None,
                "audio_url": None,
                "media_type": "video",
                "preview_snippet": str(group.iloc[0]['text'][:100]) + "..." if len(group) > 0 else ""
            })
    else: # webdev
        if df_webdev is None:
            raise HTTPException(status_code=500, detail="Web Dev corpus not loaded")
        
        grouped = df_webdev.groupby(['number', 'title'])
        sorted_groups = sorted(grouped, key=lambda x: int(x[0][0]) if str(x[0][0]).isdigit() else 999)
        
        for (num, title), group in sorted_groups:
            duration_sec = float(group['end'].max())
            audio_file = get_audio_filename_for_lecture(str(num))
            lectures.append({
                "number": str(num),
                "title": str(title),
                "course": "webdev",
                "chunks_count": int(len(group)),
                "duration_sec": round(duration_sec, 1),
                "duration_formatted": format_timestamp(duration_sec),
                "audio_url": f"/audios/{audio_file}" if audio_file else None,
                "video_url": None,
                "media_type": "audio",
                "preview_snippet": str(group.iloc[0]['text'][:100]) + "..." if len(group) > 0 else ""
            })
            
    return lectures

@app.get("/api/lecture/{course}/{lecture_number}/chunks")
def get_lecture_chunks(course: str, lecture_number: str):
    df_active = df_dsa if course == "dsa" else df_webdev
    if df_active is None:
        raise HTTPException(status_code=500, detail="Corpus not loaded")
    
    target_num = str(int(lecture_number)) if str(lecture_number).isdigit() else str(lecture_number)
    matched = df_active[df_active['number'] == target_num]
    
    chunks = []
    for _, row in matched.iterrows():
        chunks.append({
            "chunk_id": int(row.get('chunk_id', 0)),
            "start": float(row['start']),
            "end": float(row['end']),
            "start_formatted": format_timestamp(float(row['start'])),
            "end_formatted": format_timestamp(float(row['end'])),
            "text": str(row['text']).strip()
        })
    return chunks

@app.post("/api/query")
def run_query(req: QueryRequest):
    start_time = time.time()
    query = req.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    course = req.course.lower()
    if course == "dsa":
        df_active = df_dsa
        vec_active = vec_dsa
        course_name = "DSA (Sliding Window & 2 Pointers)"
    else:
        df_active = df_webdev
        vec_active = vec_webdev
        course_name = "Sigma Web Development"

    if df_active is None or vec_active is None:
        raise HTTPException(status_code=500, detail=f"Corpus for {course} is not available")

    # 1. Question Embedding via Vectorizer
    q_emb = vec_active.transform([query]).toarray()[0]

    # 2. Similarity Search
    corpus_embs = np.vstack(df_active['embedding'].values)
    similarities = cosine_similarity(corpus_embs, [q_emb]).flatten()
    
    top_k = min(max(req.top_k, 1), 10)
    top_indices = similarities.argsort()[::-1][:top_k]
    matched_df = df_active.iloc[top_indices].copy()
    matched_df['similarity_score'] = similarities[top_indices]

    retrieval_latency_ms = round((time.time() - start_time) * 1000, 2)

    # 3. Build Chunks Metadata
    retrieved_chunks = []
    for _, row in matched_df.iterrows():
        audio_file = get_audio_filename_for_lecture(str(row['number'])) if course == "webdev" else None
        video_file = row.get('video_file') if course == "dsa" else None
        if course == "dsa" and not video_file:
            video_file = get_video_filename_for_dsa(str(row['number']))

        retrieved_chunks.append({
            "chunk_id": int(row.get('chunk_id', 0)),
            "number": str(row['number']),
            "title": str(row['title']),
            "course": course,
            "start": float(row['start']),
            "end": float(row['end']),
            "start_formatted": format_timestamp(float(row['start'])),
            "end_formatted": format_timestamp(float(row['end'])),
            "text": str(row['text']).strip(),
            "similarity": round(float(row['similarity_score']), 4),
            "similarity_percent": round(float(row['similarity_score']) * 100, 1),
            "video_url": f"/videos/{video_file}" if video_file else None,
            "audio_url": f"/audios/{audio_file}" if audio_file else None,
            "media_type": "video" if video_file else "audio"
        })

    # 4. Construct Prompt
    prompt_context = matched_df[["title", "number", "start", "end", "text"]].to_json(orient="records")
    full_prompt = f"""I am teaching {course_name}. Here are video subtitle chunks containing video title, video number, start time in seconds, end time in seconds, the text at that time:

{prompt_context}
---------------------------------
"{query}"
User asked this question related to the video chunks. Answer in a human teaching assistant way explaining which video and timestamp to watch, and explain the key concept concisely."""

    # 5. Synthesize Response
    top_vid = retrieved_chunks[0]
    llm_source = "Contextual Synthesis Engine"

    if req.persona == "quiz":
        response_text = f"""### 🎯 Technical Interview Quiz ({course_name})
**Question:** In **Video {top_vid['number']} ({top_vid['title']})**, how is the topic **"{query}"** approached?

<details class="mt-3 p-3 bg-slate-900 border border-slate-700 rounded-lg">
<summary class="font-semibold text-blue-400 cursor-pointer">👉 Click to Reveal Answer & Interview Key</summary>

**Instructor Explanation (Timestamp {top_vid['start_formatted']}):**
> *"{top_vid['text']}"*

**Key Takeaway for Technical Interviews:**
Watch **Video {top_vid['number']}** around `{top_vid['start_formatted']}` to master this concept and time/space complexity analysis.
</details>"""
    elif req.persona == "detailed":
        bullets = "\n".join([f"- **Video {c['number']}: {c['title']}** at `{c['start_formatted']}` - `{c['end_formatted']}`\n  > *\"{c['text']}\"*" for c in retrieved_chunks[:3]])
        response_text = f"""Here is a detailed guide on how **"{query}"** is taught in the **{course_name}** curriculum:

#### Primary Video Coverage:
- **Video {top_vid['number']}: {top_vid['title']}**
- **Exact Timestamp Window:** `{top_vid['start_formatted']}` to `{top_vid['end_formatted']}`
- **Context:** *"{top_vid['text']}"*

#### Related Lecture Moments:
{bullets}

💡 **Action:** Click the **Jump to Timestamp ({top_vid['start_formatted']})** button in the video player above to review the live code explanation directly!"""
    else: # concise
        bullets = "\n".join([f"- **Video {c['number']} ({c['title']})** at `{c['start_formatted']}`: *\"{c['text']}\"*" for c in retrieved_chunks[:3]])
        response_text = f"""This concept is covered in **{course_name}** at the following timestamps:

{bullets}

👉 **Recommendation:** Open **Video {top_vid['number']}** at `{top_vid['start_formatted']}` for the most direct solution."""

    total_latency_ms = round((time.time() - start_time) * 1000, 2)

    return {
        "query": query,
        "course": course,
        "persona": req.persona,
        "llm_source": llm_source,
        "retrieval_latency_ms": retrieval_latency_ms,
        "total_latency_ms": total_latency_ms,
        "prompt_preview": full_prompt,
        "response": response_text,
        "chunks": retrieved_chunks
    }

# Mount static and media directories
os.makedirs("static", exist_ok=True)
os.makedirs("audios", exist_ok=True)
os.makedirs("Videos", exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/audios", StaticFiles(directory="audios"), name="audios")
app.mount("/videos", StaticFiles(directory="Videos"), name="videos")

@app.get("/")
def index():
    return FileResponse("static/index.html")

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("app:app", host="0.0.0.0", port=port, reload=False)
