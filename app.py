"""
AI Video Assistant — Premium Streamlit UI

Assumption (unchanged from before): your pipeline code (the run_pipeline
function) lives in a file called pipeline.py in the same project root as
this app.py, and exposes run_pipeline(source, language) -> dict plus
ask_question(rag_chain, question) importable from core.rag_engine,
exactly as in your original CLI script. Nothing about that backend logic has
been changed, moved, or renamed here — only the frontend has been redesigned.

Run with:
    streamlit run app.py
"""

import os
import time
import threading
import traceback

import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv

from main import run_pipeline

load_dotenv()

st.set_page_config(
    page_title="AI Video Assistant",
    page_icon="🎥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==============================================================================
# DESIGN TOKENS
# Palette: #0F172A (bg), #111827 (bg-alt), #1E293B (surface), #2563EB (blue),
# #6366F1 (indigo), #8B5CF6 (violet). Accent gradient: blue -> violet.
# Display font: Space Grotesk. Body font: Inter. Mono: JetBrains Mono.
# ==============================================================================

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

:root{
  --bg:#0F172A; --bg-alt:#111827; --surface:#1E293B;
  --surface-glass: rgba(30,41,59,0.55);
  --border: rgba(148,163,184,0.14);
  --border-soft: rgba(148,163,184,0.08);
  --text: #E5E9F0; --text-dim:#94A3B8; --text-faint:#64748B;
  --blue:#2563EB; --indigo:#6366F1; --violet:#8B5CF6;
  --grad: linear-gradient(120deg, #2563EB 0%, #6366F1 50%, #8B5CF6 100%);
  --grad-soft: linear-gradient(120deg, rgba(37,99,235,0.16) 0%, rgba(139,92,246,0.16) 100%);
  --shadow-lg: 0 20px 60px -20px rgba(0,0,0,0.55);
  --shadow-sm: 0 8px 24px -12px rgba(0,0,0,0.45);
  --radius: 18px;
}

html, body, [class*="css"]{ font-family: 'Inter', sans-serif; }
.stApp{
  background:
    radial-gradient(1100px 500px at 15% -10%, rgba(37,99,235,0.16), transparent 60%),
    radial-gradient(900px 500px at 100% 0%, rgba(139,92,246,0.14), transparent 55%),
    var(--bg);
  color: var(--text);
}
#MainMenu, footer, header{ visibility:hidden; }
.block-container{ padding-top: 2rem; padding-bottom: 3rem; max-width: 1200px; }

h1,h2,h3,h4{ font-family:'Space Grotesk', sans-serif; letter-spacing:-0.02em; color:var(--text); }

/* ---------- Hero ---------- */
.hero-wrap{
  position:relative; text-align:center; padding: 2.6rem 1rem 2.2rem 1rem;
  animation: fadeUp .7s ease both;
}
.hero-badge{
  display:inline-flex; align-items:center; gap:.4rem; font-size:.78rem; font-weight:600;
  color:var(--indigo); background:rgba(99,102,241,0.12); border:1px solid rgba(99,102,241,0.35);
  padding:.35rem .9rem; border-radius:999px; margin-bottom:1.1rem; letter-spacing:.02em;
}
.hero-title{
  font-size:3rem; font-weight:700; margin:0; line-height:1.08;
  background:var(--grad); -webkit-background-clip:text; background-clip:text; color:transparent;
}
.hero-sub{ color:var(--text-dim); font-size:1.08rem; margin-top:.9rem; max-width:640px; margin-left:auto; margin-right:auto; }
.hero-glow{
  position:absolute; top:-40px; left:50%; transform:translateX(-50%);
  width:520px; height:180px; border-radius:50%;
  background: radial-gradient(closest-side, rgba(99,102,241,0.28), transparent 70%);
  filter: blur(10px); z-index:-1;
}

/* ---------- Glass cards ---------- */
.glass-card{
  background: var(--surface-glass);
  border:1px solid var(--border);
  border-radius: var(--radius);
  padding: 1.4rem 1.5rem;
  box-shadow: var(--shadow-sm);
  backdrop-filter: blur(10px);
  animation: slideUp .5s ease both;
  transition: transform .25s ease, box-shadow .25s ease, border-color .25s ease;
}
.glass-card:hover{ transform: translateY(-3px); border-color: rgba(99,102,241,0.35); box-shadow: var(--shadow-lg); }

.card-header{ display:flex; align-items:center; gap:.55rem; margin-bottom:.7rem; }
.card-header .emoji{ font-size:1.3rem; }
.card-header .title{ font-family:'Space Grotesk',sans-serif; font-weight:600; font-size:1.05rem; }
.card-pill-blue .card-header .title{ color:#93C5FD; }
.card-pill-violet .card-header .title{ color:#C4B5FD; }
.card-pill-green .card-header .title{ color:#86EFAC; }
.card-pill-amber .card-header .title{ color:#FCD34D; }
.card-body{ color: var(--text-dim); font-size:.94rem; line-height:1.65; white-space:pre-wrap; }

/* ---------- KPI stat cards ---------- */
.kpi-row{ display:flex; gap:1rem; flex-wrap:wrap; margin: 1.2rem 0 1.6rem 0; }
.kpi-card{
  flex:1; min-width:150px; background:var(--surface-glass); border:1px solid var(--border);
  border-radius:14px; padding:1rem 1.1rem; box-shadow: var(--shadow-sm);
  animation: slideUp .5s ease both;
}
.kpi-label{ font-size:.72rem; text-transform:uppercase; letter-spacing:.08em; color:var(--text-faint); font-weight:600; }
.kpi-value{ font-family:'Space Grotesk',sans-serif; font-size:1.5rem; font-weight:700; margin-top:.25rem;
  background:var(--grad); -webkit-background-clip:text; background-clip:text; color:transparent; }

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"]{
  background: linear-gradient(180deg, #0B1220 0%, #10192E 100%);
  border-right:1px solid var(--border);
}
.sb-logo{ display:flex; align-items:center; gap:.6rem; padding: .2rem 0 1rem 0; }
.sb-logo .mark{
  width:36px; height:36px; border-radius:11px; background:var(--grad);
  display:flex; align-items:center; justify-content:center; font-size:1.1rem; box-shadow:0 6px 18px -6px rgba(99,102,241,0.6);
}
.sb-logo .name{ font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:1.05rem; color:var(--text); }
.sb-logo .sub{ font-size:.7rem; color:var(--text-faint); margin-top:-2px; }
.sb-section-label{ font-size:.72rem; text-transform:uppercase; letter-spacing:.09em; color:var(--text-faint);
  font-weight:700; margin: 1.1rem 0 .5rem 0; }

/* ---------- Buttons ---------- */
.stButton>button, .stDownloadButton>button{
  background: var(--grad); color:white; border:none; border-radius:12px;
  padding:.55rem 1.1rem; font-weight:600; letter-spacing:.01em;
  box-shadow: 0 8px 22px -8px rgba(99,102,241,0.55);
  transition: transform .18s ease, box-shadow .18s ease, filter .18s ease;
}
.stButton>button:hover, .stDownloadButton>button:hover{
  transform: translateY(-2px); filter:brightness(1.08);
  box-shadow: 0 12px 28px -8px rgba(99,102,241,0.75);
}
.stButton>button:disabled{ background:#334155; box-shadow:none; color:#64748B; }

/* secondary / ghost button variant (reset) */
button[kind="secondary"]{
  background: transparent !important; border:1px solid var(--border) !important; color:var(--text-dim) !important;
  box-shadow:none !important;
}

/* ---------- Inputs ---------- */
.stTextInput>div>div>input, .stTextArea textarea, .stSelectbox>div>div{
  background: var(--surface) !important; color:var(--text) !important;
  border:1px solid var(--border) !important; border-radius:10px !important;
}
.stRadio label, .stSelectbox label, .stTextInput label{ color:var(--text-dim) !important; font-weight:500; }

/* ---------- Tabs ---------- */
.stTabs [data-baseweb="tab-list"]{ gap:.4rem; border-bottom:1px solid var(--border); }
.stTabs [data-baseweb="tab"]{
  color:var(--text-dim); font-weight:600; border-radius:10px 10px 0 0; padding:.6rem 1.1rem;
}
.stTabs [aria-selected="true"]{ color:white !important; background: var(--grad-soft); }

/* ---------- Progress stages ---------- */
.stage-row{ display:flex; align-items:center; gap:.65rem; padding:.35rem 0; font-size:.92rem; }
.stage-icon{ width:22px; text-align:center; }
.stage-done{ color:#86EFAC; }
.stage-active{ color:#93C5FD; font-weight:600; }
.stage-pending{ color:var(--text-faint); }

/* ---------- Transcript console ---------- */
.console-wrap{
  background:#0B1120; border:1px solid var(--border); border-radius:16px; overflow:hidden;
  box-shadow: var(--shadow-sm);
}
.console-bar{
  display:flex; align-items:center; justify-content:space-between; padding:.6rem 1rem;
  background:#0E1626; border-bottom:1px solid var(--border);
}
.console-dots{ display:flex; gap:6px; }
.console-dots span{ width:10px; height:10px; border-radius:50%; display:inline-block; }
.dot-r{background:#F87171;} .dot-y{background:#FBBF24;} .dot-g{background:#4ADE80;}
.console-meta{ color:var(--text-faint); font-size:.78rem; font-family:'JetBrains Mono',monospace; }
.console-body{
  font-family:'JetBrains Mono', monospace; font-size:.86rem; color:#CBD5E1; line-height:1.7;
  padding:1.1rem 1.3rem; max-height:480px; overflow-y:auto; white-space:pre-wrap;
}
mark{ background: rgba(99,102,241,0.35); color:#fff; border-radius:3px; padding:0 2px; }

/* ---------- Chat ---------- */
.chat-scroll{ max-height:520px; overflow-y:auto; padding: .3rem .2rem 1rem .2rem; }
.chat-row{ display:flex; gap:.65rem; margin:.55rem 0; animation: fadeUp .35s ease both; }
.chat-row.user{ flex-direction:row-reverse; }
.avatar{
  width:34px; height:34px; border-radius:10px; flex-shrink:0; display:flex; align-items:center;
  justify-content:center; font-size:1rem;
}
.avatar.user{ background: var(--grad); }
.avatar.bot{ background:#1E293B; border:1px solid var(--border); }
.bubble{
  max-width:72%; padding:.75rem 1rem; border-radius:16px; font-size:.93rem; line-height:1.55;
  border:1px solid var(--border);
}
.bubble.user{ background: linear-gradient(120deg, rgba(37,99,235,0.25), rgba(139,92,246,0.25)); color:#F1F5F9; border-color:rgba(99,102,241,0.35); }
.bubble.bot{ background: var(--surface); color:var(--text); }

/* ---------- Animations ---------- */
@keyframes fadeUp{ from{opacity:0; transform:translateY(10px);} to{opacity:1; transform:translateY(0);} }
@keyframes slideUp{ from{opacity:0; transform:translateY(16px);} to{opacity:1; transform:translateY(0);} }
@media (prefers-reduced-motion: reduce){ *{ animation:none !important; transition:none !important; } }

hr{ border-color: var(--border); }
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ==============================================================================
# SESSION STATE
# ==============================================================================
if "result" not in st.session_state:
    st.session_state.result = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "processing_time" not in st.session_state:
    st.session_state.processing_time = None


def reset_state():
    st.session_state.result = None
    st.session_state.chat_history = []
    st.session_state.processing_time = None


# ==============================================================================
# SIDEBAR
# ==============================================================================
with st.sidebar:
    st.markdown(
        """
        <div class="sb-logo">
            <div class="mark">🎥</div>
            <div>
                <div class="name">VideoAssistant</div>
                <div class="sub">AI meeting intelligence</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="sb-section-label">Source</div>', unsafe_allow_html=True)
    input_mode = st.radio(
        "Source type", ["YouTube URL", "Upload a file"], horizontal=False, label_visibility="collapsed"
    )

    source = None
    uploaded_path = None

    if input_mode == "YouTube URL":
        source = st.text_input(
            "YouTube URL", placeholder="https://www.youtube.com/watch?v=...", label_visibility="collapsed"
        )
    else:
        uploaded_file = st.file_uploader(
            "Upload audio/video file",
            type=["mp4", "mp3", "wav", "m4a", "mov", "mkv", "webm"],
            label_visibility="collapsed",
        )
        if uploaded_file is not None:
            import tempfile

            suffix = os.path.splitext(uploaded_file.name)[1]
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
            tmp.write(uploaded_file.read())
            tmp.close()
            uploaded_path = tmp.name
            source = uploaded_path
            st.success(f"✓ {uploaded_file.name}")

    st.markdown('<div class="sb-section-label">Language</div>', unsafe_allow_html=True)
    language = st.selectbox("Language", ["english", "hinglish"], index=0, label_visibility="collapsed")

    st.markdown('<div class="sb-section-label">Run</div>', unsafe_allow_html=True)
    run_clicked = st.button("🚀  Run Pipeline", type="primary", use_container_width=True, disabled=not bool(source))

    progress_slot = st.empty()

    if st.session_state.result is not None:
        st.markdown('<div class="sb-section-label">Session</div>', unsafe_allow_html=True)
        if st.button("🔄  Start over", use_container_width=True, type="secondary"):
            reset_state()
            st.rerun()

    st.markdown("<div style='height:1.4rem'></div>", unsafe_allow_html=True)
    st.markdown(
        """
        <a href="https://github.com" target="_blank" style="text-decoration:none;">
            <div style="display:flex;align-items:center;gap:.5rem;padding:.6rem .8rem;
                        border:1px solid var(--border); border-radius:10px; color:var(--text-dim);
                        font-size:.85rem; font-weight:600;">
                ⭐ &nbsp;View on GitHub
            </div>
        </a>
        """,
        unsafe_allow_html=True,
    )

# ==============================================================================
# PIPELINE EXECUTION WITH STAGED PROGRESS UI
# Note: run_pipeline is one blocking backend call — we run it on a background
# thread purely so the sidebar can show a rotating "what's likely happening"
# progress indicator. The stage list is illustrative UX, not a hook into real
# backend events, since the backend function itself is not modified.
# ==============================================================================
STAGES = [
    ("📥", "Loading source"),
    ("🎧", "Extracting / converting audio"),
    ("📝", "Transcribing"),
    ("🧠", "Generating summary"),
    ("✅", "Extracting action items & decisions"),
    ("📚", "Building knowledge base"),
    ("✨", "Ready"),
]

if run_clicked and source:
    reset_state()

    result_box = {}
    error_box = {}

    def _worker():
        try:
            result_box["result"] = run_pipeline(source, language)
        except Exception as e:
            error_box["error"] = e
            error_box["trace"] = traceback.format_exc()

    start_time = time.time()
    thread = threading.Thread(target=_worker, daemon=True)
    thread.start()

    stage_idx = 0
    approx_stage_seconds = 4
    while thread.is_alive():
        lines = []
        for i, (icon, label) in enumerate(STAGES[:-1]):
            if i < stage_idx:
                lines.append(f'<div class="stage-row stage-done"><span class="stage-icon">✔️</span>{label}</div>')
            elif i == stage_idx:
                lines.append(f'<div class="stage-row stage-active"><span class="stage-icon">{icon}</span>{label}…</div>')
            else:
                lines.append(f'<div class="stage-row stage-pending"><span class="stage-icon">{icon}</span>{label}</div>')
        progress_slot.markdown(
            f'<div class="glass-card" style="margin-top:.8rem;">{"".join(lines)}</div>', unsafe_allow_html=True
        )
        time.sleep(approx_stage_seconds)
        stage_idx = min(stage_idx + 1, len(STAGES) - 2)

    thread.join()
    elapsed = time.time() - start_time

    if uploaded_path and os.path.exists(uploaded_path):
        try:
            os.remove(uploaded_path)
        except OSError:
            pass

    if "error" in error_box:
        progress_slot.empty()
        st.error(f"Pipeline failed: {error_box['error']}")
        st.code(error_box["trace"])
    else:
        done_lines = "".join(
            f'<div class="stage-row stage-done"><span class="stage-icon">✔️</span>{label}</div>'
            for _, label in STAGES
        )
        progress_slot.markdown(
            f'<div class="glass-card" style="margin-top:.8rem;">{done_lines}</div>', unsafe_allow_html=True
        )
        st.session_state.result = result_box["result"]
        st.session_state.processing_time = elapsed

# ==============================================================================
# MAIN CONTENT
# ==============================================================================
result = st.session_state.result

st.markdown(
    """
    <div class="hero-wrap">
        <div class="hero-glow"></div>
        <div class="hero-badge">✨ AI-powered meeting intelligence</div>
        <h1 class="hero-title">🎥 AI Video Assistant</h1>
        <p class="hero-sub">Upload videos, generate AI summaries, extract action items and chat with your content.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if result is None:
    st.markdown(
        """
        <div class="glass-card" style="text-align:center; max-width:640px; margin:0 auto;">
            <div class="card-header" style="justify-content:center;">
                <span class="emoji">👋</span><span class="title">Get started</span>
            </div>
            <div class="card-body">
                Paste a YouTube URL or upload a file in the sidebar, choose a language,
                then click <b>Run Pipeline</b>. You'll get a transcript, summary, action items,
                key decisions, open questions — and a chat interface to ask follow-up questions.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    transcript = result.get("transcript", "") or ""
    word_count = len(transcript.split())
    char_count = len(transcript)
    reading_minutes = max(1, round(word_count / 200))
    proc_time = st.session_state.processing_time
    proc_time_str = f"{proc_time:.1f}s" if proc_time else "—"

    st.markdown(f"### 📌 {result.get('title', 'Untitled')}")

    st.markdown(
        f"""
        <div class="kpi-row">
            <div class="kpi-card"><div class="kpi-label">Transcript length</div><div class="kpi-value">{char_count:,} chars</div></div>
            <div class="kpi-card"><div class="kpi-label">Words</div><div class="kpi-value">{word_count:,}</div></div>
            <div class="kpi-card"><div class="kpi-label">Processing time</div><div class="kpi-value">{proc_time_str}</div></div>
            <div class="kpi-card"><div class="kpi-label">Language</div><div class="kpi-value">{language.title()}</div></div>
            <div class="kpi-card"><div class="kpi-label">Reading time</div><div class="kpi-value">~{reading_minutes} min</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_summary, tab_transcript, tab_chat = st.tabs(["📋  Summary & Insights", "📝  Transcript", "💬  Chat"])

    # ---------------- Summary tab ----------------
    with tab_summary:
        st.markdown(
            f"""
            <div class="glass-card card-pill-blue">
                <div class="card-header"><span class="emoji">📋</span><span class="title">Summary</span></div>
                <div class="card-body">{result.get('summary', '—')}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(
                f"""
                <div class="glass-card card-pill-green" style="height:100%;">
                    <div class="card-header"><span class="emoji">✅</span><span class="title">Action Items</span></div>
                    <div class="card-body">{result.get('action_items', '—')}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with c2:
            st.markdown(
                f"""
                <div class="glass-card card-pill-violet" style="height:100%;">
                    <div class="card-header"><span class="emoji">🔑</span><span class="title">Key Decisions</span></div>
                    <div class="card-body">{result.get('key_decisions', '—')}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with c3:
            st.markdown(
                f"""
                <div class="glass-card card-pill-amber" style="height:100%;">
                    <div class="card-header"><span class="emoji">❓</span><span class="title">Open Questions</span></div>
                    <div class="card-body">{result.get('open_questions', '—')}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown("<div style='height:1.2rem'></div>", unsafe_allow_html=True)
        report_text = (
            f"Title: {result.get('title', '')}\n\n"
            f"Summary:\n{result.get('summary', '')}\n\n"
            f"Action Items:\n{result.get('action_items', '')}\n\n"
            f"Key Decisions:\n{result.get('key_decisions', '')}\n\n"
            f"Open Questions:\n{result.get('open_questions', '')}\n"
        )
        st.download_button(
            "⬇️  Download summary report (.txt)",
            data=report_text,
            file_name=f"{result.get('title', 'meeting')}_summary.txt",
            mime="text/plain",
        )

    # ---------------- Transcript tab ----------------
    with tab_transcript:
        search_term = st.text_input("🔍 Search transcript", placeholder="Search for a word or phrase…")

        display_text = transcript
        if search_term:
            import re

            pattern = re.compile(re.escape(search_term), re.IGNORECASE)
            display_text = pattern.sub(lambda m: f"<mark>{m.group(0)}</mark>", transcript)
            match_count = len(pattern.findall(transcript))
            st.caption(f"Found *{match_count}* match(es)")

        # escape everything except our <mark> tags when no search is active
        safe_body = display_text if search_term else transcript.replace("<", "&lt;").replace(">", "&gt;")

        st.markdown(
            f"""
            <div class="console-wrap">
                <div class="console-bar">
                    <div class="console-dots"><span class="dot-r"></span><span class="dot-y"></span><span class="dot-g"></span></div>
                    <div class="console-meta">{word_count:,} words · {char_count:,} chars · ~{reading_minutes} min read</div>
                </div>
                <div class="console-body">{safe_body}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        col_a, col_b = st.columns(2)
        with col_a:
            st.download_button(
                "⬇️  Download transcript (.txt)",
                data=transcript,
                file_name=f"{result.get('title', 'meeting')}_transcript.txt",
                mime="text/plain",
                use_container_width=True,
            )
        with col_b:
            components.html(
                f"""
                <textarea id="copy-src" style="position:absolute; left:-9999px;">{transcript}</textarea>
                <button onclick="navigator.clipboard.writeText(document.getElementById('copy-src').value);
                    this.innerText='✓ Copied!'; setTimeout(()=>this.innerText='📋 Copy Transcript', 1500);"
                    style="width:100%; padding:.6rem 1rem; border:none; border-radius:12px; cursor:pointer;
                    font-weight:600; font-family:Inter,sans-serif; font-size:.92rem; color:white;
                    background:linear-gradient(120deg,#2563EB,#6366F1,#8B5CF6);
                    box-shadow:0 8px 22px -8px rgba(99,102,241,0.55);">
                    📋 Copy Transcript
                </button>
                """,
                height=50,
            )

    # ---------------- Chat tab ----------------
    with tab_chat:
        rag_chain = result.get("rag_chain")

        chat_html = ['<div class="chat-scroll">']
        if not st.session_state.chat_history:
            chat_html.append(
                '<div style="text-align:center; color:var(--text-faint); padding:2rem 0;">'
                "Ask anything about this video — try “what were the key decisions?”</div>"
            )
        for q, a in st.session_state.chat_history:
            q_safe = q.replace("<", "&lt;").replace(">", "&gt;")
            a_safe = a.replace("<", "&lt;").replace(">", "&gt;")
            chat_html.append(
                f"""
                <div class="chat-row user">
                    <div class="avatar user">🧑</div>
                    <div class="bubble user">{q_safe}</div>
                </div>
                <div class="chat-row bot">
                    <div class="avatar bot">🤖</div>
                    <div class="bubble bot">{a_safe}</div>
                </div>
                """
            )
        chat_html.append("</div>")
        st.markdown("".join(chat_html), unsafe_allow_html=True)

        question = st.chat_input("Ask something about this video...")
        if question:
            with st.spinner("🤖 Thinking..."):
                try:
                    from core.rag_engine import ask_question

                    answer = ask_question(rag_chain, question)
                except Exception as e:
                    answer = f"⚠️ Error answering question: {e}"
            st.session_state.chat_history.append((question, answer))
            st.rerun()