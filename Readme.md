# CourseSense / LearnRAG — AI Video Teaching Assistant

An autonomous, multi-course Retrieval-Augmented Generation (RAG) platform that indexes video and audio lectures and provides sub-second semantic retrieval with timestamp deep-linking.

🌐 **Live Demo:** [https://learnrag-teaching-assistant.onrender.com/](https://learnrag-teaching-assistant.onrender.com/)  
*(Note: Hosted on Render's free tier—initial wake-up may take ~30 seconds if inactive.)*

---

## 📚 Supported Course Curriculums

The platform is divided into two distinct sections:

1. **🌐 Web Development (HTML & CSS)**
   - **Lectures:** 18 comprehensive tutorials (from Installing VS Code to CSS Box Model).
   - **Data:** 7,252 timestamped transcript chunks with high-fidelity audio streams.
   - **Sample Topics:** CSS Box model, HTML semantic tags, forms, tables, SEO & Core Web Vitals.

2. **⚡ DSA (Sliding Window & Two Pointers)**
   - **Lectures:** 12 full-length video recordings (`L1` to `L12` in `.mp4` / `.webm`).
   - **Data:** 51 detailed pattern chunks, complexity breakdowns, and algorithm templates.
   - **Sample Topics:** 4 Sliding Window Templates, Minimum Window Substring, Fruit Into Baskets, Longest Substring Without Repeating Characters, Binary Subarrays With Sum.

---

## 🎬 Native Video & Audio Deep-Linking

- **Native Video Player:** When browsing DSA, the video player streams the **actual `.mp4` and `.webm` video files** directly in the browser with full video and audio controls.
- **Synchronized Audio Lecture Stage:** When browsing Web Development, the player streams the lecture audio with synchronized live closed captions.
- **Timestamp Deep-Linking:** Clicking any timestamp badge (e.g., `05:30`) automatically seeks the video or audio player to that exact second and begins playback.

---

## 🚀 How to Run the Web Application

```bash
python app.py
```
*(Or double-click `run_app.bat`)*

Then open **[http://localhost:8000](http://localhost:8000)** in your browser!


---

## 🚀 How to Run the Project

### Option A: Launch Interactive Web UI (Recommended for Demos & Interviews ⭐)
Run the application server:
```bash
python app.py
```
*(Or simply double-click `run_app.bat`)*
Then open **[http://localhost:8000](http://localhost:8000)** in your browser!

#### 🌟 Key Frontend Features to Demo to Interviewers:
1. **Interactive Audio/Video Player with Deep-Linking**:
   - Ask any question (e.g. *"What is the CSS Box model?"*).
   - Click any **"▶ Jump to Timestamp"** button (e.g. `02:09`) on the retrieved chunks to instantly play that exact section of the lecture!
2. **"Under-the-Hood" RAG Observability**:
   - **Similarity Match %**: Real-time cosine similarity confidence score for each chunk.
   - **Grounding Prompt Inspector**: One-click tab to view the exact structured JSON prompt sent to the LLM.
   - **Latency Metrics**: Retrieval search time (typically under ~80ms across 7,252 chunks).
3. **Multi-Persona Teaching Modes**:
   - 🎓 **Concise TA**: Crisp bullet points + timestamp recommendations.
   - 🧑‍🏫 **In-Depth Professor**: Detailed conceptual breakdown with quotes and study paths.
   - 🎯 **Interview Quiz**: Dynamically generates a technical interview question + revealable answer key based on the retrieved video topic!
4. **Course Syllabus & Corpus Explorer**:
   - Browse all 18 lectures, chunk counts, durations, and listen directly.

---

### Option B: Terminal CLI Mode
```bash
python process_incoming.py
```
