import os
import json
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
import joblib
import requests

OLLAMA_URL = "http://localhost:11434"

def is_ollama_available():
    """Checks if a local Ollama instance is running and reachable."""
    try:
        r = requests.get(OLLAMA_URL, timeout=1)
        return r.status_code == 200
    except Exception:
        return False

def create_embedding(text_list, model="bge-m3"):
    """Generates embeddings using Ollama api."""
    r = requests.post(f"{OLLAMA_URL}/api/embed", json={
        "model": model,
        "input": text_list
    })
    return r.json()["embeddings"]

def main():
    use_ollama = is_ollama_available()
    if use_ollama:
        print("[INFO] Ollama service detected at http://localhost:11434. Using 'bge-m3' embeddings.")
    else:
        print("[INFO] Ollama not running locally. Using built-in TF-IDF Vectorizer fallback.")

    jsons_dir = "jsons"
    if not os.path.exists(jsons_dir):
        print(f"[ERROR] Directory '{jsons_dir}' not found.")
        return

    json_files = sorted([f for f in os.listdir(jsons_dir) if f.endswith(".json")])
    print(f"[INFO] Loading {len(json_files)} json files from '{jsons_dir}'...")

    my_dicts = []
    chunk_id = 0
    all_texts = []

    for json_file in json_files:
        filepath = os.path.join(jsons_dir, json_file)
        with open(filepath, "r", encoding="utf-8") as f:
            content = json.load(f)

        chunks = content.get("chunks", [])
        for chunk in chunks:
            chunk["chunk_id"] = chunk_id
            chunk_id += 1
            all_texts.append(chunk.get("text", ""))
            my_dicts.append(chunk)

    print(f"[INFO] Successfully loaded {len(my_dicts)} chunks.")

    if use_ollama:
        batch_size = 50
        all_embeddings = []
        for i in range(0, len(all_texts), batch_size):
            batch = all_texts[i:i + batch_size]
            emb_batch = create_embedding(batch)
            all_embeddings.extend(emb_batch)
            print(f"Processed {len(all_embeddings)}/{len(all_texts)} chunks...")

        for i, chunk in enumerate(my_dicts):
            chunk["embedding"] = all_embeddings[i]
    else:
        print("[INFO] Fitting TF-IDF Vectorizer (max_features=768, ngram=(1,2))...")
        vectorizer = TfidfVectorizer(max_features=768, ngram_range=(1, 2), stop_words="english")
        tfidf_matrix = vectorizer.fit_transform(all_texts).toarray()

        joblib.dump(vectorizer, "vectorizer.joblib")
        print("[INFO] Saved vectorizer model to 'vectorizer.joblib'")

        for i, chunk in enumerate(my_dicts):
            chunk["embedding"] = tfidf_matrix[i].astype(np.float32)

    df = pd.DataFrame.from_records(my_dicts)
    joblib.dump(df, "embeddings.joblib")
    print(f"[SUCCESS] DataFrame with {len(df)} embeddings saved to 'embeddings.joblib'!")

if __name__ == "__main__":
    main()
