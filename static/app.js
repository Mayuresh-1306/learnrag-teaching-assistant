// Application State
let activeCourse = 'webdev'; // 'webdev' or 'dsa'
let currentPersona = 'concise';
let currentTab = 'chunks';
let activeMedia = null;
let activeChunksForLecture = [];
let allLectures = [];

const videoEl = document.getElementById('main-video');
const audioEl = document.getElementById('main-audio');

const suggestions = {
  webdev: [
    { label: "CSS Box Model", query: "What is the CSS Box model?" },
    { label: "Where is HTML concluded?", query: "Where is HTML concluded in this course?" },
    { label: "ID vs Class in HTML", query: "What is the difference between Id and Class in HTML?" },
    { label: "Semantic Tags", query: "How to use semantic tags in HTML?" },
    { label: "How to install VS Code", query: "How to install VS Code and setup the environment?" }
  ],
  dsa: [
    { label: "4 Sliding Window Patterns", query: "What are the 4 templates of Sliding Window?" },
    { label: "Minimum Window Substring", query: "How to solve Minimum Window Substring using two pointers?" },
    { label: "Longest Substring Without Repeating", query: "Algorithm for Longest Substring Without Repeating Characters" },
    { label: "Fruit Into Baskets", query: "How does the Fruit Into Baskets problem work?" },
    { label: "Binary Subarrays With Sum", query: "Binary Subarrays With Sum using atMost technique" }
  ]
};

document.addEventListener('DOMContentLoaded', () => {
  if (window.lucide) lucide.createIcons();

  setupPlayerListeners();
  selectCourse('webdev'); // start with webdev, or default

  // Enter key in search box
  const queryInput = document.getElementById('query-input');
  queryInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      submitQuery();
    }
  });
});

function formatTime(seconds) {
  if (isNaN(seconds)) return "00:00";
  const m = Math.floor(seconds / 60);
  const s = Math.floor(seconds % 60);
  return `${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`;
}

function setupPlayerListeners() {
  const updateTimes = (el) => {
    const cur = el.currentTime;
    const dur = el.duration || 0;
    const formatted = `${formatTime(cur)} / ${formatTime(dur)}`;
    document.getElementById('player-time-badge').innerText = formatted;
    document.getElementById('stage-timestamp').innerText = formatted;

    // Live Subtitles Syncing
    if (activeChunksForLecture && activeChunksForLecture.length > 0) {
      const activeChunk = activeChunksForLecture.find(c => cur >= c.start && cur <= c.end);
      if (activeChunk) {
        document.getElementById('live-caption').innerText = `"${activeChunk.text}"`;
      }
    }
  };

  videoEl.addEventListener('timeupdate', () => updateTimes(videoEl));
  audioEl.addEventListener('timeupdate', () => updateTimes(audioEl));
}

function selectCourse(course) {
  activeCourse = course;
  
  const btnWebdev = document.getElementById('btn-course-webdev');
  const btnDsa = document.getElementById('btn-course-dsa');
  const statCourse = document.getElementById('stat-active-course');
  const statChunks = document.getElementById('stat-chunks-count');
  const queryInput = document.getElementById('query-input');
  const tabSyllabusTitle = document.getElementById('tab-syllabus-title');

  if (course === 'dsa') {
    btnDsa.className = "px-3 py-1.5 rounded-md transition flex items-center space-x-2 bg-blue-600 text-white shadow-sm";
    btnWebdev.className = "px-3 py-1.5 rounded-md transition flex items-center space-x-2 text-slate-400 hover:text-white";
    statCourse.innerText = "DSA (Sliding Window)";
    statChunks.innerText = "12 Real Videos";
    queryInput.placeholder = "Ask any DSA problem (e.g. 'How to solve Minimum Window Substring?')...";
    tabSyllabusTitle.innerText = "DSA Videos (12)";
  } else {
    btnWebdev.className = "px-3 py-1.5 rounded-md transition flex items-center space-x-2 bg-blue-600 text-white shadow-sm";
    btnDsa.className = "px-3 py-1.5 rounded-md transition flex items-center space-x-2 text-slate-400 hover:text-white";
    statCourse.innerText = "Web Development";
    statChunks.innerText = "7,252 Vectors (18 Lec)";
    queryInput.placeholder = "Ask any Web Dev concept (e.g. 'What is the CSS Box model?')...";
    tabSyllabusTitle.innerText = "Web Dev Lectures (18)";
  }

  renderSuggestions(course);
  loadLectures(course);

  // Clear previous query output
  document.getElementById('empty-state').classList.remove('hidden');
  document.getElementById('response-output').classList.add('hidden');
  document.getElementById('response-meta').classList.add('hidden');
  document.getElementById('chunks-placeholder').classList.remove('hidden');
  document.getElementById('chunks-list').innerHTML = '';

  if (window.lucide) lucide.createIcons();
}

function renderSuggestions(course) {
  const container = document.getElementById('suggestion-chips');
  const list = suggestions[course] || [];
  
  container.innerHTML = `
    <span class="text-[11px] text-slate-500 mr-1">Suggested:</span>
    ${list.map(s => `
      <button onclick="setQuery('${s.query.replace(/'/g, "\\'")}')" class="text-[11px] px-2 py-0.5 rounded bg-surface-200 hover:bg-surface-300 text-slate-300 border border-slate-800 transition">
        ${s.label}
      </button>
    `).join('')}
  `;
}

async function loadLectures(course) {
  try {
    const res = await fetch(`/api/lectures?course=${course}`);
    allLectures = await res.json();
    renderLecturesList(allLectures);

    // Auto-load first lecture preview if available
    if (allLectures.length > 0) {
      const first = allLectures[0];
      previewLecture(first);
    }
  } catch (err) {
    console.warn("Failed to load lectures:", err);
  }
}

function previewLecture(lec) {
  const playerTitle = document.getElementById('player-title');
  const stageTitle = document.getElementById('stage-lecture-title');
  const stageCourseTag = document.getElementById('stage-course-tag');

  playerTitle.innerText = `${activeCourse === 'dsa' ? 'L' : 'Video '}${lec.number}: ${lec.title}`;
  stageTitle.innerText = lec.title;
  stageCourseTag.innerText = activeCourse === 'dsa' ? 'DSA Playlist' : 'Web Dev Masterclass';

  if (lec.video_url) {
    audioEl.pause();
    document.getElementById('lecture-stage').classList.add('hidden');
    videoEl.classList.remove('hidden');
    videoEl.src = lec.video_url;
    videoEl.muted = false;
    videoEl.volume = 1.0;
    activeMedia = videoEl;
    document.getElementById('player-media-badge').innerText = "NATIVE VIDEO (WEBM/MP4)";
  } else if (lec.audio_url) {
    videoEl.pause();
    videoEl.classList.add('hidden');
    document.getElementById('lecture-stage').classList.remove('hidden');
    audioEl.src = lec.audio_url;
    audioEl.muted = false;
    audioEl.volume = 1.0;
    activeMedia = audioEl;
    document.getElementById('player-media-badge').innerText = "AUDIO LECTURE STAGE";
  }
}

function renderLecturesList(lectures) {
  const container = document.getElementById('syllabus-list');
  if (!container) return;

  container.innerHTML = lectures.map(lec => {
    const isVideo = !!lec.video_url;
    const badgeType = isVideo ? '<span class="text-[10px] text-blue-400 font-mono">Video</span>' : '<span class="text-[10px] text-emerald-400 font-mono">Audio</span>';

    return `
      <div class="p-2.5 rounded-lg bg-surface-200 border border-slate-800/80 hover:border-slate-700 transition flex items-center justify-between group">
        <div class="flex items-center space-x-2.5 overflow-hidden">
          <span class="w-6 h-6 rounded bg-surface-300 font-mono text-[11px] text-slate-400 flex items-center justify-center shrink-0">
            ${lec.number}
          </span>
          <div class="truncate">
            <p class="text-xs font-medium text-slate-200 truncate group-hover:text-blue-400 transition">${lec.title}</p>
            <p class="text-[10px] text-slate-500 font-mono">${badgeType} • ${lec.duration_formatted} • ${lec.chunks_count} chunks</p>
          </div>
        </div>
        <button onclick="playTimestamp('${lec.audio_url || ''}', '${lec.video_url || ''}', 0, '${lec.title.replace(/'/g, "\\'")}', '00:00', '', '${lec.number}')" class="px-2 py-1 rounded bg-surface-300 hover:bg-blue-600 text-slate-300 hover:text-white font-mono text-[10px] flex items-center space-x-1 shrink-0 transition">
          <i data-lucide="play" class="w-3 h-3"></i>
          <span>Play</span>
        </button>
      </div>
    `;
  }).join('');

  if (window.lucide) lucide.createIcons();
}

async function playTimestamp(audioUrl, videoUrl, startSec, title, timestampStr, chunkText, lectureNum) {
  const stage = document.getElementById('lecture-stage');
  const playerTitle = document.getElementById('player-title');
  const stageTitle = document.getElementById('stage-lecture-title');
  const captionEl = document.getElementById('live-caption');
  const toast = document.getElementById('jump-toast');
  const toastText = document.getElementById('jump-toast-text');
  const mediaBadge = document.getElementById('player-media-badge');

  playerTitle.innerText = `${activeCourse === 'dsa' ? 'L' : 'Video '}${lectureNum || ''}: ${title}`;
  stageTitle.innerText = title;
  if (chunkText) captionEl.innerText = `"${chunkText}"`;

  // Fetch full chunks for subtitle tracking
  if (lectureNum) {
    fetchLectureChunks(lectureNum);
  }

  const seekTarget = parseFloat(startSec) || 0;

  // PRIORITY: If video exists (like in DSA), play REAL video!
  if (videoUrl) {
    audioEl.pause();
    stage.classList.add('hidden');
    videoEl.classList.remove('hidden');

    if (!videoEl.src.endsWith(videoUrl)) {
      videoEl.src = videoUrl;
    }
    videoEl.muted = false;
    videoEl.volume = 1.0;
    activeMedia = videoEl;
    mediaBadge.innerText = "NATIVE VIDEO (WEBM/MP4)";

    videoEl.currentTime = seekTarget;
    videoEl.play().catch(e => console.log("Video playback interaction required:", e));
  } else if (audioUrl) {
    videoEl.pause();
    videoEl.classList.add('hidden');
    stage.classList.remove('hidden');

    if (!audioEl.src.endsWith(audioUrl)) {
      audioEl.src = audioUrl;
    }
    audioEl.muted = false;
    audioEl.volume = 1.0;
    activeMedia = audioEl;
    mediaBadge.innerText = "AUDIO LECTURE STAGE";

    audioEl.currentTime = seekTarget;
    audioEl.play().catch(e => console.log("Audio playback interaction required:", e));
  }

  // Flash confirmation toast
  toastText.innerText = `Seeked to ${timestampStr} (${seekTarget}s)`;
  toast.classList.remove('hidden');
  setTimeout(() => toast.classList.add('hidden'), 2500);
}

async function fetchLectureChunks(lectureNum) {
  try {
    const res = await fetch(`/api/lecture/${activeCourse}/${lectureNum}/chunks`);
    activeChunksForLecture = await res.json();
  } catch (e) {
    console.warn("Could not fetch chunks for subtitles:", e);
  }
}

function setPersona(persona) {
  currentPersona = persona;
  ['concise', 'detailed', 'quiz'].forEach(p => {
    const btn = document.getElementById(`btn-persona-${p}`);
    if (p === persona) {
      btn.className = "px-2.5 py-1 rounded text-xs font-medium bg-blue-600 text-white transition";
    } else {
      btn.className = "px-2.5 py-1 rounded text-xs font-medium text-slate-400 hover:text-white bg-surface-200 border border-slate-800 transition";
    }
  });
}

function setQuery(text) {
  document.getElementById('query-input').value = text;
  submitQuery();
}

function switchTab(tab) {
  currentTab = tab;
  ['chunks', 'prompt', 'syllabus'].forEach(t => {
    const btn = document.getElementById(`tab-btn-${t}`);
    const content = document.getElementById(`tab-${t}`);
    if (t === tab) {
      btn.className = "flex-1 py-1.5 font-medium rounded bg-blue-600 text-white transition flex items-center justify-center space-x-1.5";
      content.classList.remove('hidden');
    } else {
      btn.className = "flex-1 py-1.5 font-medium rounded text-slate-400 hover:text-white transition flex items-center justify-center space-x-1.5";
      content.classList.add('hidden');
    }
  });
  if (window.lucide) lucide.createIcons();
}

async function submitQuery() {
  const input = document.getElementById('query-input');
  const submitBtn = document.getElementById('submit-btn');
  const query = input.value.trim();

  if (!query) return;

  submitBtn.disabled = true;
  document.getElementById('empty-state').classList.add('hidden');
  document.getElementById('response-output').classList.add('hidden');
  document.getElementById('loading-state').classList.remove('hidden');
  document.getElementById('response-meta').classList.add('hidden');

  try {
    const res = await fetch('/api/query', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        query: query,
        course: activeCourse,
        top_k: 5,
        persona: currentPersona
      })
    });

    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();

    // Render Answer Markdown
    const output = document.getElementById('response-output');
    output.innerHTML = marked.parse(data.response);
    output.classList.remove('hidden');

    // Update Meta Tag
    const meta = document.getElementById('response-meta');
    meta.innerHTML = `
      <span class="px-2 py-0.5 rounded bg-surface-200 border border-slate-800 text-blue-400 font-mono text-[11px]">
        ⚡ ${data.retrieval_latency_ms}ms • ${data.llm_source}
      </span>
    `;
    meta.classList.remove('hidden');

    // Render Evidence Chunks
    renderChunks(data.chunks);

    // Update Prompt Trace
    document.getElementById('prompt-code').innerText = data.prompt_preview;

  } catch (err) {
    const output = document.getElementById('response-output');
    output.innerHTML = `<p class="text-rose-400 font-mono text-xs">Error querying RAG backend: ${err.message}</p>`;
    output.classList.remove('hidden');
  } finally {
    submitBtn.disabled = false;
    document.getElementById('loading-state').classList.add('hidden');
    if (window.lucide) lucide.createIcons();
  }
}

function renderChunks(chunks) {
  const container = document.getElementById('chunks-list');
  const placeholder = document.getElementById('chunks-placeholder');
  if (placeholder) placeholder.classList.add('hidden');

  if (!chunks || chunks.length === 0) {
    container.innerHTML = '<p class="text-xs text-slate-500 text-center py-4">No matching chunks found.</p>';
    return;
  }

  container.innerHTML = chunks.map((c) => {
    let scoreColor = "text-emerald-400 bg-emerald-500/10 border-emerald-500/20";
    if (c.similarity_percent < 40) scoreColor = "text-amber-400 bg-amber-500/10 border-amber-500/20";
    else if (c.similarity_percent < 70) scoreColor = "text-blue-400 bg-blue-500/10 border-blue-500/20";

    const safeText = c.text.replace(/'/g, "\\'").replace(/"/g, '&quot;');
    const prefix = c.course === 'dsa' ? 'L' : 'Video ';

    return `
      <div class="p-3 rounded-lg bg-surface-100 border border-slate-800/90 hover:border-slate-700 transition flex flex-col space-y-2">
        <div class="flex items-center justify-between">
          <div class="flex items-center space-x-2">
            <span class="px-1.5 py-0.5 rounded text-[10px] font-mono font-medium ${scoreColor} border">
              ${c.similarity_percent}% Match
            </span>
            <span class="text-xs font-semibold text-slate-200 truncate max-w-[210px]" title="${c.title}">
              ${prefix}${c.number}: ${c.title}
            </span>
          </div>

          <!-- Deep-Linking Action Button -->
          <button onclick="playTimestamp('${c.audio_url || ''}', '${c.video_url || ''}', ${c.start}, '${c.title.replace(/'/g, "\\'")}', '${c.start_formatted}', '${safeText}', '${c.number}')" class="px-2 py-0.5 rounded bg-blue-600 hover:bg-blue-500 text-white font-mono text-[11px] flex items-center space-x-1 shadow-sm transition active:scale-95 shrink-0">
            <i data-lucide="play" class="w-3 h-3 fill-white"></i>
            <span>${c.start_formatted}</span>
          </button>
        </div>

        <p class="text-xs text-slate-300 bg-surface-200/90 p-2.5 rounded border border-slate-800/80 font-sans leading-relaxed">
          "${c.text}"
        </p>

        <div class="flex items-center justify-between text-[10px] text-slate-500 font-mono">
          <span>${c.course === 'dsa' ? 'DSA Video' : 'Web Dev Audio'}</span>
          <span>Window: ${c.start_formatted} → ${c.end_formatted} (${c.start}s - ${c.end}s)</span>
        </div>
      </div>
    `;
  }).join('');

  if (window.lucide) lucide.createIcons();
}

function copyPrompt() {
  const code = document.getElementById('prompt-code').innerText;
  navigator.clipboard.writeText(code).then(() => {
    alert("Context Prompt copied to clipboard!");
  });
}
