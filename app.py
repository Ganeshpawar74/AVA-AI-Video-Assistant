import os
os.environ.setdefault("TRANSFORMERS_NO_ADVISORY_WARNINGS", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Video Assistant",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:ital,wght@0,400;0,500;1,400&display=swap');

/* ── Root palette ── */
:root {
    --bg:        #0a0a0f;
    --surface:   #12121a;
    --card:      #1a1a26;
    --border:    #2a2a3d;
    --accent:    #6c63ff;
    --accent2:   #ff6584;
    --accent3:   #43d9ad;
    --text:      #e8e8f0;
    --muted:     #7878a0;
    --radius:    12px;
}

/* ── Global reset ── */
html, body, [class*="css"] {
    font-family: 'Syne', sans-serif !important;
    background-color: var(--bg) !important;
    color: var(--text) !important;
}

/* ── Hide Streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 2rem 2.5rem 4rem !important; max-width: 1300px; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border) !important;
}
section[data-testid="stSidebar"] * { color: var(--text) !important; }

/* ── Hero banner ── */
.hero {
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 40%, #0f3460 100%);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 3rem 3.5rem;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
}
.hero::before {
    content: '';
    position: absolute;
    top: -60px; right: -60px;
    width: 280px; height: 280px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(108,99,255,0.25) 0%, transparent 70%);
}
.hero::after {
    content: '';
    position: absolute;
    bottom: -40px; left: 30%;
    width: 200px; height: 200px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(67,217,173,0.15) 0%, transparent 70%);
}
.hero h1 {
    font-size: 2.8rem;
    font-weight: 800;
    margin: 0 0 0.5rem;
    background: linear-gradient(90deg, #fff 30%, var(--accent) 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.hero p {
    color: var(--muted);
    font-size: 1.05rem;
    margin: 0;
    font-family: 'DM Mono', monospace !important;
}

/* ── Cards ── */
.info-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1.4rem 1.6rem;
    margin-bottom: 1rem;
    transition: border-color .2s;
}
.info-card:hover { border-color: var(--accent); }
.card-label {
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: .12em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 0.5rem;
    font-family: 'DM Mono', monospace !important;
}
.card-value {
    font-size: 0.97rem;
    color: var(--text);
    line-height: 1.65;
}

/* ── Section titles ── */
.section-title {
    font-size: 1rem;
    font-weight: 700;
    letter-spacing: .08em;
    text-transform: uppercase;
    color: var(--accent);
    margin: 1.8rem 0 0.8rem;
    display: flex;
    align-items: center;
    gap: .5rem;
}

/* ── Pill badges ── */
.pill {
    display: inline-block;
    background: rgba(108,99,255,0.15);
    border: 1px solid rgba(108,99,255,0.4);
    color: #a89cff;
    border-radius: 999px;
    padding: .22rem .75rem;
    font-size: .78rem;
    font-family: 'DM Mono', monospace !important;
    margin: .2rem;
}
.pill-green {
    background: rgba(67,217,173,0.12);
    border-color: rgba(67,217,173,0.35);
    color: #43d9ad;
}
.pill-red {
    background: rgba(255,101,132,0.12);
    border-color: rgba(255,101,132,0.35);
    color: #ff6584;
}

/* ── Transcript box ── */
.transcript-box {
    background: #0d0d18;
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1.4rem 1.6rem;
    font-family: 'DM Mono', monospace !important;
    font-size: .88rem;
    line-height: 1.8;
    color: #b0b0d0;
    max-height: 320px;
    overflow-y: auto;
    white-space: pre-wrap;
}
.transcript-box::-webkit-scrollbar { width: 6px; }
.transcript-box::-webkit-scrollbar-track { background: transparent; }
.transcript-box::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }

/* ── Chat bubbles ── */
.chat-wrap { display: flex; flex-direction: column; gap: .75rem; margin-top: 1rem; }
.bubble {
    max-width: 80%;
    padding: .9rem 1.2rem;
    border-radius: 14px;
    font-size: .93rem;
    line-height: 1.6;
}
.bubble-user {
    background: rgba(108,99,255,0.2);
    border: 1px solid rgba(108,99,255,0.35);
    align-self: flex-end;
    color: #d0ccff;
}
.bubble-bot {
    background: var(--card);
    border: 1px solid var(--border);
    align-self: flex-start;
    color: var(--text);
}
.bubble-role {
    font-size: .7rem;
    font-family: 'DM Mono', monospace !important;
    color: var(--muted);
    margin-bottom: .3rem;
    letter-spacing: .05em;
}

/* ── Inputs ── */
.stTextInput > div > div > input,
.stSelectbox > div > div,
.stTextArea textarea {
    background: var(--card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text) !important;
    font-family: 'DM Mono', monospace !important;
}
.stTextInput > div > div > input:focus,
.stTextArea textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 2px rgba(108,99,255,0.2) !important;
}

/* ── Buttons ── */
.stButton > button {
    background: var(--accent) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    letter-spacing: .05em !important;
    padding: .55rem 1.4rem !important;
    transition: opacity .2s, transform .1s !important;
}
.stButton > button:hover { opacity: .88 !important; transform: translateY(-1px) !important; }
.stButton > button:active { transform: translateY(0) !important; }

/* ── Progress / spinner ── */
.stProgress > div > div { background: var(--accent) !important; }
.stSpinner > div { border-top-color: var(--accent) !important; }

/* ── Expander ── */
.streamlit-expanderHeader {
    background: var(--card) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    color: var(--text) !important;
    font-weight: 600 !important;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] { background: var(--surface) !important; border-radius: 10px; padding: 4px; }
.stTabs [data-baseweb="tab"] { background: transparent !important; color: var(--muted) !important; border-radius: 8px !important; font-weight: 600 !important; }
.stTabs [aria-selected="true"] { background: var(--card) !important; color: var(--text) !important; }

/* ── Status pill ── */
.status-idle   { color: var(--muted); }
.status-running{ color: #ffd166; }
.status-done   { color: var(--accent3); }

/* ── Custom pipeline progress card ── */
.pipeline-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 2rem 2.4rem;
    margin: 1rem 0 1.5rem;
    position: relative;
    overflow: hidden;
}
.pipeline-card::before {
    content: '';
    position: absolute;
    inset: 0;
    background: radial-gradient(ellipse at top left, rgba(108,99,255,0.07) 0%, transparent 60%);
    pointer-events: none;
}
.pipeline-title {
    font-size: .72rem;
    font-weight: 700;
    letter-spacing: .14em;
    text-transform: uppercase;
    color: var(--muted);
    font-family: 'DM Mono', monospace;
    margin-bottom: 1.4rem;
}
.pipeline-stage-label {
    font-size: 1rem;
    font-weight: 700;
    color: #fff;
    margin-bottom: .25rem;
}
.pipeline-stage-sub {
    font-size: .78rem;
    color: var(--muted);
    font-family: 'DM Mono', monospace;
    margin-bottom: 1.1rem;
}
/* track */
.prog-track {
    width: 100%;
    height: 6px;
    background: rgba(255,255,255,0.06);
    border-radius: 99px;
    overflow: hidden;
    margin-bottom: 1.6rem;
}
/* fill with animated shimmer */
.prog-fill {
    height: 100%;
    border-radius: 99px;
    background: linear-gradient(90deg, #6c63ff, #43d9ad, #6c63ff);
    background-size: 200% 100%;
    animation: shimmer 1.8s linear infinite;
    transition: width .5s cubic-bezier(.4,0,.2,1);
}
@keyframes shimmer {
    0%   { background-position: 200% 0; }
    100% { background-position: -200% 0; }
}
/* step dots row */
.step-row {
    display: flex;
    align-items: flex-start;
    gap: 0;
}
.step-item {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    position: relative;
}
/* connector line between dots */
.step-item:not(:last-child)::after {
    content: '';
    position: absolute;
    top: 13px;
    left: 50%;
    width: 100%;
    height: 2px;
    background: var(--border);
    z-index: 0;
}
.step-item.done:not(:last-child)::after,
.step-item.active:not(:last-child)::after {
    background: linear-gradient(90deg, #6c63ff, #43d9ad);
}
.step-dot {
    width: 26px;
    height: 26px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: .75rem;
    border: 2px solid var(--border);
    background: var(--surface);
    color: var(--muted);
    position: relative;
    z-index: 1;
    transition: all .3s;
}
.step-dot.done {
    background: linear-gradient(135deg,#6c63ff,#43d9ad);
    border-color: transparent;
    color: #fff;
    box-shadow: 0 0 12px rgba(108,99,255,.5);
}
.step-dot.active {
    border-color: #6c63ff;
    color: #6c63ff;
    background: rgba(108,99,255,.12);
    box-shadow: 0 0 0 4px rgba(108,99,255,.15);
    animation: pulse-dot 1.2s ease-in-out infinite;
}
@keyframes pulse-dot {
    0%,100% { box-shadow: 0 0 0 4px rgba(108,99,255,.15); }
    50%      { box-shadow: 0 0 0 8px rgba(108,99,255,.05); }
}
.step-label {
    margin-top: .45rem;
    font-size: .62rem;
    font-family: 'DM Mono', monospace;
    color: var(--muted);
    text-align: center;
    line-height: 1.3;
    letter-spacing: .03em;
}
.step-label.done   { color: #43d9ad; }
.step-label.active { color: #a89cff; }
</style>
""", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────
for key, default in {
    "pipeline_result": None,
    "processing": False,
    "chat_history": [],
    "rag_chain": None,
    "status": "idle",
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding:1rem 0 .5rem">
        <div style="font-size:1.6rem;font-weight:800;letter-spacing:-.01em">🎬 AV<span style="color:#6c63ff">A</span></div>
        <div style="font-size:.72rem;color:#7878a0;font-family:'DM Mono',monospace;margin-top:.15rem">AI VIDEO ASSISTANT</div>
    </div>
    """, unsafe_allow_html=True)
    st.divider()

    st.markdown("#### ⚙️ Configuration")
    source = st.text_input(
        "YouTube URL or File Path",
        placeholder="https://youtube.com/watch?v=... or /path/to/file.mp4",
        help="Paste a YouTube link or a local video/audio file path.",
    )
    language = st.selectbox(
        "Transcription Language",
        ["english", "hinglish", "hindi", "spanish", "french", "german", "auto"],
        index=0,
    )

    st.markdown("<br>", unsafe_allow_html=True)
    run_btn = st.button("🚀  Run Pipeline", use_container_width=True)

    st.divider()
    st.markdown("""
    <div style="font-size:.75rem;color:#7878a0;line-height:1.7;font-family:'DM Mono',monospace">
    <b style="color:#e8e8f0">Pipeline stages</b><br>
    1 · Audio extraction<br>
    2 · Transcription (Whisper)<br>
    3 · Summarisation (LLM)<br>
    4 · Action / decision mining<br>
    5 · RAG index build<br>
    6 · Chat interface
    </div>
    """, unsafe_allow_html=True)

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <h1>AI Video Assistant</h1>
    <p>Transcribe · Summarise · Extract · Chat &mdash; all from a single URL or file path.</p>
</div>
""", unsafe_allow_html=True)

# ── Pipeline trigger ──────────────────────────────────────────────────────────
PIPELINE_STEPS = [
    ("🎵", "Audio",       "Extracting audio chunks"),
    ("📝", "Transcribe",  "Running Whisper transcription"),
    ("🧠", "Summarise",   "LLM title & summary"),
    ("🔍", "Extract",     "Action items · decisions · questions"),
    ("🗂️", "RAG Index",   "Building vector store"),
    ("✅", "Done",        "Pipeline complete"),
]

def _progress_html(pct: int, step_idx: int, label: str, sub: str) -> str:
    dots = ""
    for i, (icon, name, _) in enumerate(PIPELINE_STEPS):
        if i < step_idx:
            cls = "done"; dot_inner = "✓"
        elif i == step_idx:
            cls = "active"; dot_inner = icon
        else:
            cls = ""; dot_inner = str(i + 1)
        dots += f"""
        <div class="step-item {cls}">
            <div class="step-dot {cls}">{dot_inner}</div>
            <div class="step-label {cls}">{name}</div>
        </div>"""

    return f"""
    <div class="pipeline-card">
        <div class="pipeline-title">⚡ Pipeline running</div>
        <div class="pipeline-stage-label">{label}</div>
        <div class="pipeline-stage-sub">{sub}</div>
        <div class="prog-track">
            <div class="prog-fill" style="width:{pct}%"></div>
        </div>
        <div class="step-row">{dots}</div>
    </div>"""

if run_btn:
    if not source.strip():
        st.error("⚠️  Please enter a YouTube URL or local file path in the sidebar.")
    else:
        st.session_state.processing = True
        st.session_state.pipeline_result = None
        st.session_state.chat_history = []
        st.session_state.rag_chain = None
        st.session_state.status = "running"

        prog_slot = st.empty()

        def update_progress(pct, step_idx, label, sub):
            prog_slot.markdown(_progress_html(pct, step_idx, label, sub), unsafe_allow_html=True)

        try:
            from utils.audio_processor import process_input
            from core.transcriber import transcribe_all
            from core.summarize import summarize, generate_title
            from core.extractor import extract_action_items, extract_key_decisions, extract_questions
            from core.rag_engine import build_rag_chain

            update_progress(5,  0, "🎵 Extracting audio chunks…", "Downloading / reading media file")
            chunks = process_input(source.strip())

            update_progress(25, 1, "📝 Transcribing audio…", f"Language: {language}")
            transcript = transcribe_all(chunks, language=language)

            update_progress(50, 2, "🧠 Generating title & summary…", "Calling LLM — this may take a moment")
            title   = generate_title(transcript)
            summary = summarize(transcript)

            update_progress(68, 3, "🔍 Extracting structured insights…", "Action items · key decisions · open questions")
            action_items = extract_action_items(transcript)
            decisions    = extract_key_decisions(transcript)
            questions    = extract_questions(transcript)

            update_progress(88, 4, "🗂️ Building RAG index…", "Chunking & embedding transcript")
            rag_chain = build_rag_chain(transcript)

            update_progress(100, 5, "✅ Pipeline complete!", "All stages finished successfully")

            st.session_state.pipeline_result = {
                "title":          title,
                "transcript":     transcript,
                "summary":        summary,
                "action_items":   action_items,
                "key_decisions":  decisions,
                "open_questions": questions,
            }
            st.session_state.rag_chain = rag_chain
            st.session_state.status    = "done"

            import time; time.sleep(1.2)
            prog_slot.empty()

        except Exception as e:
            prog_slot.empty()
            st.error(f"❌ Pipeline failed: {e}")
            st.session_state.status = "idle"
        finally:
            st.session_state.processing = False

# ── Results ───────────────────────────────────────────────────────────────────
result = st.session_state.pipeline_result

if result is None and st.session_state.status == "idle":
    # Empty state
    col1, col2, col3 = st.columns(3)
    for col, icon, label, desc in [
        (col1, "🔗", "Paste a URL", "YouTube link or local file path"),
        (col2, "⚙️", "Choose language", "Select transcription language"),
        (col3, "🚀", "Run pipeline", "Hit the button and wait for magic"),
    ]:
        with col:
            st.markdown(f"""
            <div class="info-card" style="text-align:center;padding:2rem 1rem">
                <div style="font-size:2rem;margin-bottom:.6rem">{icon}</div>
                <div style="font-weight:700;margin-bottom:.3rem">{label}</div>
                <div style="font-size:.83rem;color:#7878a0">{desc}</div>
            </div>""", unsafe_allow_html=True)

elif result:
    # ── Title ──
    st.markdown(f"""
    <div class="info-card" style="border-color:#6c63ff55">
        <div class="card-label">🎯 Detected Title</div>
        <div style="font-size:1.4rem;font-weight:700;color:#fff">{result['title']}</div>
    </div>""", unsafe_allow_html=True)

    # ── Tabs ──
    tab_sum, tab_trans, tab_extract, tab_chat = st.tabs([
        "📋  Summary", "📜  Transcript", "🔍  Extractions", "💬  Chat"
    ])

    # ─── Summary tab ─────────────────────────────────────────────────────────
    with tab_sum:
        st.markdown('<div class="section-title">📋 Meeting / Video Summary</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="info-card"><div class="card-value">{result["summary"]}</div></div>',
                    unsafe_allow_html=True)

        # Quick stats row
        words = len(result["transcript"].split())
        st.markdown("<br>", unsafe_allow_html=True)
        m1, m2, m3 = st.columns(3)
        for col, icon, num, label in [
            (m1, "📝", f"{words:,}", "Transcript words"),
            (m2, "✅", str(len(result["action_items"]) if isinstance(result["action_items"], list) else "—"), "Action items"),
            (m3, "🔑", str(len(result["key_decisions"]) if isinstance(result["key_decisions"], list) else "—"), "Key decisions"),
        ]:
            with col:
                st.markdown(f"""
                <div class="info-card" style="text-align:center">
                    <div style="font-size:1.8rem">{icon}</div>
                    <div style="font-size:1.5rem;font-weight:800;color:#fff;margin:.2rem 0">{num}</div>
                    <div class="card-label" style="margin:0">{label}</div>
                </div>""", unsafe_allow_html=True)

    # ─── Transcript tab ───────────────────────────────────────────────────────
    with tab_trans:
        st.markdown('<div class="section-title">📜 Full Transcript</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="transcript-box">{result["transcript"]}</div>', unsafe_allow_html=True)
        st.download_button(
            label="⬇️  Download Transcript",
            data=result["transcript"],
            file_name="transcript.txt",
            mime="text/plain",
        )

    # ─── Extractions tab ─────────────────────────────────────────────────────
    with tab_extract:
        col_a, col_b = st.columns(2)

        with col_a:
            st.markdown('<div class="section-title">✅ Action Items</div>', unsafe_allow_html=True)
            items = result["action_items"]
            if isinstance(items, list):
                for i, item in enumerate(items, 1):
                    st.markdown(f"""
                    <div class="info-card">
                        <span class="pill pill-green"># {i}</span>
                        <div class="card-value" style="margin-top:.5rem">{item}</div>
                    </div>""", unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="info-card"><div class="card-value">{items}</div></div>',
                            unsafe_allow_html=True)

            st.markdown('<div class="section-title">❓ Open Questions</div>', unsafe_allow_html=True)
            qs = result["open_questions"]
            if isinstance(qs, list):
                for q in qs:
                    st.markdown(f'<div class="pill pill-red" style="display:block;margin:.3rem 0;border-radius:8px;padding:.5rem .9rem">{q}</div>',
                                unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="info-card"><div class="card-value">{qs}</div></div>',
                            unsafe_allow_html=True)

        with col_b:
            st.markdown('<div class="section-title">🔑 Key Decisions</div>', unsafe_allow_html=True)
            decisions = result["key_decisions"]
            if isinstance(decisions, list):
                for d in decisions:
                    st.markdown(f"""
                    <div class="info-card">
                        <span style="color:#ffd166;font-size:1rem">◆</span>
                        <span class="card-value" style="margin-left:.5rem">{d}</span>
                    </div>""", unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="info-card"><div class="card-value">{decisions}</div></div>',
                            unsafe_allow_html=True)

    # ─── Chat tab ─────────────────────────────────────────────────────────────
    with tab_chat:
        st.markdown('<div class="section-title">💬 Chat with your Video</div>', unsafe_allow_html=True)

        # Render history
        if st.session_state.chat_history:
            bubbles = ""
            for msg in st.session_state.chat_history:
                if msg["role"] == "user":
                    bubbles += f"""
                    <div style="display:flex;justify-content:flex-end">
                        <div>
                            <div class="bubble-role" style="text-align:right">YOU</div>
                            <div class="bubble bubble-user">{msg["content"]}</div>
                        </div>
                    </div>"""
                else:
                    bubbles += f"""
                    <div>
                        <div class="bubble-role">🤖 ASSISTANT</div>
                        <div class="bubble bubble-bot">{msg["content"]}</div>
                    </div>"""
            st.markdown(f'<div class="chat-wrap">{bubbles}</div>', unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style="text-align:center;padding:3rem 1rem;color:#7878a0;font-family:'DM Mono',monospace;font-size:.88rem">
                Ask anything about the video content above ↑
            </div>""", unsafe_allow_html=True)

        # Input row
        st.markdown("<br>", unsafe_allow_html=True)
        with st.container():
            q_col, btn_col = st.columns([5, 1])
            with q_col:
                user_q = st.text_input(
                    "Your question",
                    placeholder="e.g. What was agreed on the budget?",
                    label_visibility="collapsed",
                    key="chat_input",
                )
            with btn_col:
                ask_btn = st.button("Ask →", use_container_width=True)

        if ask_btn and user_q.strip():
            st.session_state.chat_history.append({"role": "user", "content": user_q.strip()})
            try:
                from core.rag_engine import ask_question
                with st.spinner("Thinking…"):
                    answer = ask_question(st.session_state.rag_chain, user_q.strip())
                st.session_state.chat_history.append({"role": "assistant", "content": answer})
            except Exception as e:
                st.session_state.chat_history.append({"role": "assistant", "content": f"Error: {e}"})
            st.rerun()

        if st.session_state.chat_history:
            if st.button("🗑️  Clear chat"):
                st.session_state.chat_history = []
                st.rerun()