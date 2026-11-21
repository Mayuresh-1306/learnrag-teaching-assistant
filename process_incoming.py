import os
import json
import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
import joblib
import requests

OLLAMA_URL = "http://localhost:11434"

def is_ollama_available():
    try:
        r = requests.get(OLLAMA_URL, timeout=1)
        return r.status_code == 200
    except Exception:
        return False

def create_embedding(text_list, use_ollama=False, vectorizer=None):
    if use_ollama:
        r = requests.post(f"{OLLAMA_URL}/api/embed", json={
            "model": "bge-m3",
            "input": text_list
        })
        return r.json()["embeddings"]
    else:
        if vectorizer is None:
            vectorizer = joblib.load("vectorizer.joblib")
        matrix = vectorizer.transform(text_list).toarray()
        return matrix

def format_timestamp(seconds):
    mins = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{mins:02d}:{secs:02d}"

def generate_local_response(query, top_chunks):
    """Fallback generator when external LLM is offline."""
    response = []
    response.append(f"Hello! Here is where '{query}' is covered in the course videos:\n")
    
    seen_videos = {}
    for _, row in top_chunks.iterrows():
        vid_key = (row['number'], row['title'])
        if vid_key not in seen_videos:
            seen_videos[vid_key] = []
        seen_videos[vid_key].append(row)
        
    for (number, title), chunks in seen_videos.items():
        response.append(f"▶ **Video {number}: {title}**")
        for chunk in chunks:
            start_fmt = format_timestamp(chunk['start'])
            end_fmt = format_timestamp(chunk['end'])
            snippet = chunk['text'].strip()
            response.append(f"   • Timestamp {start_fmt} - {end_fmt} ({chunk['start']:.1f}s - {chunk['end']:.1f}s): \"{snippet}\"")
        response.append("")

    response.append("💡 Recommendation: Watch the relevant sections above to get a complete understanding of this concept!")
    return "\n".join(response)

def inference(prompt, top_chunks=None, query="", use_ollama=False):
    if use_ollama:
        try:
            r = requests.post(f"{OLLAMA_URL}/api/generate", json={
                "model": "llama3.2",
                "prompt": prompt,
                "stream": False
            })
            return r.json().get("response", "")
        except Exception as e:
            print(f"[WARN] Ollama generation failed: {e}. Falling back to contextual response.")
    
    # Check if Gemini API key exists
    gemini_key = os.environ.get("GEMINI_API_KEY")
    if gemini_key:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={gemini_key}"
            payload = {"contents": [{"parts": [{"text": prompt}]}]}
            r = requests.post(url, json=payload, timeout=30)
            res = r.json()
            return res['candidates'][0]['content']['parts'][0]['text']
        except Exception as e:
            print(f"[WARN] Gemini API failed: {e}")

    return generate_local_response(query, top_chunks)

def main():
    if not os.path.exists("embeddings.joblib"):
        print("[ERROR] 'embeddings.joblib' not found. Please run preprocess_json.py first.")
        return

    use_ollama = is_ollama_available()
    print(f"[INFO] Ollama status: {'ONLINE' if use_ollama else 'OFFLINE (Using local pipeline)'}")
    
    vectorizer = None if use_ollama else joblib.load("vectorizer.joblib")
    df = joblib.load('embeddings.joblib')

    incoming_query = input("Ask a Question: ").strip()
    if not incoming_query:
        incoming_query = "where is html concluded in this course"
        print(f"Using default question: '{incoming_query}'")

    if use_ollama:
        question_embedding = create_embedding([incoming_query], use_ollama=True)[0]
    else:
        question_embedding = create_embedding([incoming_query], use_ollama=False, vectorizer=vectorizer)[0]

    # Calculate cosine similarity
    similarities = cosine_similarity(np.vstack(df['embedding'].values), [question_embedding]).flatten()
    top_results = 5
    max_indx = similarities.argsort()[::-1][0:top_results]
    new_df = df.iloc[max_indx]

    prompt = f'''I am teaching web development in my Sigma web development course. Here are video subtitle chunks containing video title, video number, start time in seconds, end time in seconds, the text at that time:

{new_df[["title", "number", "start", "end", "text"]].to_json(orient="records")}
---------------------------------
"{incoming_query}"
User asked this question related to the video chunks, you have to answer in a human way (dont mention the above format, its just for you) where and how much content is taught in which video (in which video and at what timestamp) and guide the user to go to that particular video. If user asks unrelated question, tell him that you can only answer questions related to the course
'''

    with open("prompt.txt", "w", encoding="utf-8") as f:
        f.write(prompt)

    print("\nRetrieving relevant chunks and generating response...\n" + "="*50)
    response = inference(prompt, top_chunks=new_df, query=incoming_query, use_ollama=use_ollama)
    print(response)
    print("="*50)

    with open("response.txt", "w", encoding="utf-8") as f:
        f.write(response)
    print("\n[SUCCESS] Response saved to 'response.txt' and prompt saved to 'prompt.txt'.")

if __name__ == "__main__":
    main()
