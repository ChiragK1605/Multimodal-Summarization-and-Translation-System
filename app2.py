import streamlit as st
import os
from main import video_to_summary
from transcriber import extract_audio, transcribe_audio
from translator import translate_text, translate_timestamps
from utils import language_mapping

# ─── Page config (must be first Streamlit call) ───────────────────────────────
st.set_page_config(
    page_title="Multimodal Summarizer",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─── Global CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:ital,wght@0,300;0,400;0,500;1,300&display=swap');

/* ── Reset & Base ──────────────────────────────────────────────────────────── */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body, [data-testid="stAppViewContainer"] {
    background: #0a0a0f !important;
    font-family: 'DM Sans', sans-serif;
    color: #e8e4dc;
}

[data-testid="stAppViewContainer"] > .main {
    background: transparent !important;
}

[data-testid="stHeader"] { display: none !important; }
[data-testid="stSidebar"] { display: none !important; }
.block-container { padding: 0 !important; max-width: 100% !important; }

/* ── Hero Banner ────────────────────────────────────────────────────────────── */
.hero {
    background: linear-gradient(135deg, #0d0d1a 0%, #111128 40%, #0a0a15 100%);
    border-bottom: 1px solid rgba(120, 80, 255, 0.2);
    padding: 56px 64px 40px;
    position: relative;
    overflow: hidden;
}
.hero::before {
    content: '';
    position: absolute;
    top: -80px; left: -80px;
    width: 420px; height: 420px;
    background: radial-gradient(circle, rgba(120,80,255,0.18) 0%, transparent 70%);
    pointer-events: none;
}
.hero::after {
    content: '';
    position: absolute;
    bottom: -60px; right: 60px;
    width: 300px; height: 300px;
    background: radial-gradient(circle, rgba(0,200,180,0.12) 0%, transparent 70%);
    pointer-events: none;
}
.hero-badge {
    display: inline-block;
    background: rgba(120,80,255,0.15);
    border: 1px solid rgba(120,80,255,0.4);
    color: #a07cff;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    padding: 5px 14px;
    border-radius: 100px;
    margin-bottom: 20px;
}
.hero h1 {
    font-family: 'Syne', sans-serif;
    font-size: clamp(2.2rem, 4vw, 3.4rem);
    font-weight: 800;
    line-height: 1.1;
    background: linear-gradient(135deg, #ffffff 0%, #c0b0ff 50%, #00c8b4 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 14px;
}
.hero p {
    color: rgba(232,228,220,0.55);
    font-size: 1rem;
    font-weight: 300;
    max-width: 520px;
    line-height: 1.7;
}

/* ── Main Content Area ───────────────────────────────────────────────────────── */
.content-area {
    padding: 40px 64px 80px;
}

/* ── Section Labels ─────────────────────────────────────────────────────────── */
.section-label {
    font-family: 'Syne', sans-serif;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: rgba(160,124,255,0.8);
    margin-bottom: 14px;
    margin-top: 36px;
    display: flex;
    align-items: center;
    gap: 10px;
}
.section-label::after {
    content: '';
    flex: 1;
    height: 1px;
    background: linear-gradient(90deg, rgba(120,80,255,0.3), transparent);
}

/* ── Radio Buttons (Format / Model selectors) ────────────────────────────────── */
[data-testid="stRadio"] > label {
    display: none !important;
}
[data-testid="stRadio"] > div {
    display: flex !important;
    flex-direction: row !important;
    gap: 12px !important;
    flex-wrap: wrap;
}
[data-testid="stRadio"] > div > label {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 10px !important;
    padding: 12px 24px !important;
    cursor: pointer !important;
    transition: all 0.2s ease !important;
    font-size: 0.92rem !important;
    font-weight: 500 !important;
    color: rgba(232,228,220,0.7) !important;
}
[data-testid="stRadio"] > div > label:hover {
    border-color: rgba(120,80,255,0.5) !important;
    background: rgba(120,80,255,0.08) !important;
    color: #e8e4dc !important;
}
[data-testid="stRadio"] > div > label[data-baseweb="radio"] input:checked + div,
[data-testid="stRadio"] div[aria-checked="true"] {
    border-color: #7850ff !important;
    background: rgba(120,80,255,0.18) !important;
    color: #fff !important;
}

/* ── File Uploader ────────────────────────────────────────────────────────── */
[data-testid="stFileUploader"] {
    background: rgba(255,255,255,0.03) !important;
    border: 1.5px dashed rgba(120,80,255,0.35) !important;
    border-radius: 14px !important;
    padding: 24px !important;
    transition: border-color 0.2s;
}
[data-testid="stFileUploader"]:hover {
    border-color: rgba(120,80,255,0.6) !important;
}
[data-testid="stFileUploaderDropzone"] { background: transparent !important; }

/* ── Tabs ─────────────────────────────────────────────────────────────────── */
[data-testid="stTabs"] {
    background: rgba(255,255,255,0.025);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 14px;
    overflow: hidden;
    margin-top: 8px;
}
[data-testid="stTabsHeader"] {
    background: rgba(0,0,0,0.3) !important;
    border-bottom: 1px solid rgba(255,255,255,0.07) !important;
    padding: 0 16px !important;
    gap: 4px !important;
}
button[data-baseweb="tab"] {
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.85rem !important;
    font-weight: 500 !important;
    color: rgba(232,228,220,0.5) !important;
    border-radius: 8px 8px 0 0 !important;
    padding: 10px 18px !important;
    transition: color 0.2s !important;
}
button[data-baseweb="tab"][aria-selected="true"] {
    color: #c0b0ff !important;
    border-bottom: 2px solid #7850ff !important;
    background: rgba(120,80,255,0.08) !important;
}
[data-testid="stTabsContent"] { padding: 24px !important; }

/* ── Buttons ─────────────────────────────────────────────────────────────── */
.stButton > button, [data-testid="stDownloadButton"] > button {
    background: linear-gradient(135deg, #6a3fff, #4a2fbf) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 10px 24px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 500 !important;
    font-size: 0.9rem !important;
    letter-spacing: 0.02em !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 4px 20px rgba(106,63,255,0.3) !important;
}
.stButton > button:hover, [data-testid="stDownloadButton"] > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 28px rgba(106,63,255,0.45) !important;
}

/* ── Text Area ────────────────────────────────────────────────────────────── */
[data-testid="stTextArea"] textarea {
    background: rgba(255,255,255,0.04) !important;
    border: 1.5px solid rgba(255,255,255,0.1) !important;
    border-radius: 12px !important;
    color: #e8e4dc !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.92rem !important;
    line-height: 1.7 !important;
    padding: 16px !important;
    resize: vertical !important;
    transition: border-color 0.2s;
}
[data-testid="stTextArea"] textarea:focus {
    border-color: rgba(120,80,255,0.6) !important;
    box-shadow: 0 0 0 3px rgba(120,80,255,0.12) !important;
    outline: none !important;
}

/* ── Selectbox ────────────────────────────────────────────────────────────── */
[data-testid="stSelectbox"] > div > div {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 10px !important;
    color: #e8e4dc !important;
}

/* ── Info / Result Cards ────────────────────────────────────────────────────── */
.result-card {
    background: rgba(255,255,255,0.035);
    border: 1px solid rgba(255,255,255,0.08);
    border-left: 3px solid #7850ff;
    border-radius: 12px;
    padding: 20px 24px;
    margin: 12px 0;
    line-height: 1.75;
    font-size: 0.93rem;
    color: rgba(232,228,220,0.85);
}
.summary-card {
    background: linear-gradient(135deg, rgba(120,80,255,0.08), rgba(0,200,180,0.05));
    border: 1px solid rgba(120,80,255,0.2);
    border-radius: 14px;
    padding: 28px;
    margin: 12px 0;
    line-height: 1.8;
    font-size: 0.95rem;
}

/* ── Translate-summary banner ───────────────────────────────────────────── */
.translate-summary-banner {
    background: rgba(0,200,180,0.07);
    border: 1px solid rgba(0,200,180,0.25);
    border-radius: 12px;
    padding: 18px 24px;
    margin: 20px 0 8px;
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: 0.9rem;
    color: rgba(232,228,220,0.75);
}
.translate-summary-banner span.icon {
    font-size: 1.3rem;
    flex-shrink: 0;
}

/* ── Status / Processing msg ─────────────────────────────────────────────── */
.status-pill {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(0,200,180,0.1);
    border: 1px solid rgba(0,200,180,0.3);
    border-radius: 100px;
    padding: 6px 16px;
    font-size: 0.82rem;
    color: #00c8b4;
    font-weight: 500;
    margin-bottom: 16px;
}
.status-pill::before {
    content: '';
    width: 7px; height: 7px;
    border-radius: 50%;
    background: #00c8b4;
    animation: pulse 1.5s infinite;
}
@keyframes pulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.4; transform: scale(0.8); }
}

/* ── Subheaders ─────────────────────────────────────────────────────────── */
h2, h3, [data-testid="stSubheader"] h3 {
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    color: #e8e4dc !important;
    margin-bottom: 8px !important;
}

/* ── Streamlit "write" text ─────────────────────────────────────────────── */
[data-testid="stText"], p, .stMarkdown p {
    color: rgba(232,228,220,0.75) !important;
    line-height: 1.7 !important;
}

/* ── Divider ────────────────────────────────────────────────────────────── */
hr { border-color: rgba(255,255,255,0.07) !important; }

/* ── Spinner ────────────────────────────────────────────────────────────── */
[data-testid="stSpinner"] { color: #7850ff !important; }

/* ── Audio player ───────────────────────────────────────────────────────── */
audio { border-radius: 10px !important; width: 100% !important; margin: 8px 0 !important; }

/* ── Scrollbar ──────────────────────────────────────────────────────────── */
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(120,80,255,0.4); border-radius: 99px; }
</style>
""", unsafe_allow_html=True)


# ─── Helper: render post-summary translation UI ───────────────────────────────
def render_summary_translation(summary: str, key_prefix: str):
    """
    Shows a translate-the-summary block beneath any generated summary.
    key_prefix must be unique per call site (e.g. 'vid', 'aud', 'txt').
    """
    st.markdown("""
    <div class="translate-summary-banner">
        <span class="icon">🌍</span>
        <span>Want this summary in another language? Pick a target language below.</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-label">Translate Summary</div>', unsafe_allow_html=True)
    target_lang = st.selectbox(
        "Select target language for summary",
        list(language_mapping.keys()),
        index=None,
        placeholder="Choose a language…",
        label_visibility="collapsed",
        key=f"{key_prefix}_summary_lang",
    )
    target_lang_code = language_mapping.get(target_lang)
    if target_lang_code:
        with st.spinner("Translating summary…"):
            translated_summary = translate_text(summary, target_lang=target_lang_code)
        st.markdown('<div class="section-label">Translated Summary</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="summary-card">{translated_summary}</div>', unsafe_allow_html=True)
        st.download_button(
            "⬇ Download Translated Summary",
            translated_summary,
            file_name=f"summary_{target_lang_code}.txt",
            key=f"{key_prefix}_summary_dl",
        )


# ─── Hero ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="hero-badge">🎙️ AI-Powered</div>
    <h1>Multimodal<br>Summarization</h1>
    <p>Transcribe, translate, and summarize video, audio, or text content — powered by Whisper & BART.</p>
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="content-area">', unsafe_allow_html=True)

# ─── Format Selector ──────────────────────────────────────────────────────────
st.markdown('<div class="section-label">01 — Choose Format</div>', unsafe_allow_html=True)
choice = st.radio("Select one Format:", ["📹 Video", "🎵 Audio", "📝 Text"], index=None, label_visibility="collapsed")

# Normalise label (strip emoji prefix for logic)
choice_clean = choice.split(" ", 1)[-1].strip() if choice else None

st.markdown("---")


# ══════════════════════════════════════════════════════════════════════════════
#  VIDEO
# ══════════════════════════════════════════════════════════════════════════════
if choice_clean == "Video":
    if "transcript" not in st.session_state:
        st.session_state.transcript = None

    st.markdown('<div class="section-label">02 — Upload Video</div>', unsafe_allow_html=True)
    uploaded_file = st.file_uploader("Upload a video file", type=["mp4", "avi", "mkv"], label_visibility="collapsed")

    if uploaded_file is not None and st.session_state.transcript is None:
        with open("uploaded_video.mp4", "wb") as f:
            f.write(uploaded_file.read())

        st.markdown('<div class="status-pill">Processing video…</div>', unsafe_allow_html=True)

        with st.spinner("Extracting audio & transcribing…"):
            extract_audio(video_path="uploaded_video.mp4", audio_path="temp_audio.wav")
            transcript, language, timestamps = transcribe_audio("temp_audio.wav", model_size="base")

        tab1, tab2, tab3 = st.tabs(["📄 Transcript", "🌐 Language", "🕐 Timestamps"])
        with tab1:
            st.markdown(f'<div class="result-card">{transcript}</div>', unsafe_allow_html=True)
            st.download_button("⬇ Download Transcript", transcript, file_name="transcript.txt")
        with tab2:
            st.markdown(f'<div class="result-card"><strong>Detected:</strong> {language}</div>', unsafe_allow_html=True)
        with tab3:
            st.markdown('<div class="result-card">' + "<br>".join(timestamps) + '</div>', unsafe_allow_html=True)
            st.download_button("⬇ Download Timestamps", "\n".join(timestamps), file_name="timestamps.txt")

        st.session_state.transcript = transcript
        st.session_state.language = language
        st.session_state.timestamps = timestamps

    if st.session_state.transcript:
        st.markdown("---")
        st.markdown('<div class="section-label">03 — Choose Action</div>', unsafe_allow_html=True)
        choice1 = st.radio("Select one Model:", ["✨ Summarizer", "🌍 Translator"], index=None, label_visibility="collapsed")
        choice1_clean = choice1.split(" ", 1)[-1].strip() if choice1 else None

        if choice1_clean == "Summarizer":
            with st.spinner("Generating summary…"):
                summary = video_to_summary(transcript=st.session_state.transcript, use_chunking=True)
            st.markdown('<div class="section-label">Summary</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="summary-card">{summary}</div>', unsafe_allow_html=True)
            # ── Post-summary translation ──────────────────────────────────────
            render_summary_translation(summary, key_prefix="vid")
            if os.path.exists("uploaded_video.mp4"):
                os.remove("uploaded_video.mp4")

        if choice1_clean == "Translator":
            st.markdown('<div class="section-label">Target Language</div>', unsafe_allow_html=True)
            target_lang = st.selectbox("Select target language", list(language_mapping.keys()), index=None, label_visibility="collapsed")
            target_lang_code = language_mapping.get(target_lang)
            if target_lang_code:
                with st.spinner("Translating…"):
                    translated_text = translate_text(st.session_state.transcript, target_lang=target_lang_code)
                    translated_timestamps = translate_timestamps(st.session_state.timestamps, target=target_lang_code)

                tab1, tab2 = st.tabs(["📄 Translated Transcript", "🕐 Translated Timestamps"])
                with tab1:
                    st.markdown(f'<div class="result-card">{translated_text}</div>', unsafe_allow_html=True)
                    st.download_button("⬇ Download Translation", translated_text, file_name="translated_transcript.txt")
                with tab2:
                    st.markdown('<div class="result-card">' + "<br>".join(translated_timestamps) + '</div>', unsafe_allow_html=True)
                    st.download_button("⬇ Download Translated Timestamps", "\n".join(translated_timestamps), file_name="translated_timestamps.txt")
            if os.path.exists("uploaded_video.mp4"):
                os.remove("uploaded_video.mp4")


# ══════════════════════════════════════════════════════════════════════════════
#  AUDIO
# ══════════════════════════════════════════════════════════════════════════════
elif choice_clean == "Audio":
    if "transcript1" not in st.session_state:
        st.session_state.transcript1 = None

    st.markdown('<div class="section-label">02 — Input Method</div>', unsafe_allow_html=True)
    input_type = st.radio("Choose Input Method", ["📁 Upload Audio", "🎤 Microphone"], label_visibility="collapsed")
    input_clean = input_type.split(" ", 1)[-1].strip() if input_type else None
    audio_path = None

    if input_clean == "Upload Audio":
        uploaded_file = st.file_uploader("Upload an audio file", type=["mp3", "wav", "aac"], label_visibility="collapsed")
        if uploaded_file is not None:
            st.audio(uploaded_file)
            with open("uploaded_audio.wav", "wb") as f:
                f.write(uploaded_file.read())
            audio_path = "uploaded_audio.wav"

    elif input_clean == "Microphone":
        audio = st.audio_input("Record your voice")
        if audio is not None:
            st.audio(audio)
            with open("mic_audio.wav", "wb") as f:
                f.write(audio.read())
            audio_path = "mic_audio.wav"

    if audio_path is not None and st.session_state.transcript1 is None:
        st.markdown('<div class="status-pill">Processing audio…</div>', unsafe_allow_html=True)
        with st.spinner("Transcribing audio…"):
            transcript1, language1, timestamps1 = transcribe_audio(audio_path=audio_path, model_size="base")

        tab1, tab2, tab3 = st.tabs(["📄 Transcript", "🌐 Language", "🕐 Timestamps"])
        with tab1:
            st.markdown(f'<div class="result-card">{transcript1}</div>', unsafe_allow_html=True)
            st.download_button("⬇ Download Transcript", transcript1, file_name="transcript.txt")
        with tab2:
            st.markdown(f'<div class="result-card"><strong>Detected:</strong> {language1}</div>', unsafe_allow_html=True)
        with tab3:
            st.markdown('<div class="result-card">' + "<br>".join(timestamps1) + '</div>', unsafe_allow_html=True)
            st.download_button("⬇ Download Timestamps", "\n".join(timestamps1), file_name="timestamps.txt")

        st.session_state.transcript1 = transcript1
        st.session_state.language1 = language1
        st.session_state.timestamps1 = timestamps1

        if os.path.exists(audio_path):
            os.remove(audio_path)

    if st.session_state.transcript1:
        st.markdown("---")
        st.markdown('<div class="section-label">03 — Choose Action</div>', unsafe_allow_html=True)
        choice1 = st.radio("Select one Model:", ["✨ Summarizer", "🌍 Translator"], index=None, label_visibility="collapsed", key="audio_model")
        choice1_clean = choice1.split(" ", 1)[-1].strip() if choice1 else None

        if choice1_clean == "Summarizer":
            with st.spinner("Generating summary…"):
                summary = video_to_summary(transcript=st.session_state.transcript1, use_chunking=True)
            st.markdown('<div class="section-label">Summary</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="summary-card">{summary}</div>', unsafe_allow_html=True)
            # ── Post-summary translation ──────────────────────────────────────
            render_summary_translation(summary, key_prefix="aud")

        if choice1_clean == "Translator":
            st.markdown('<div class="section-label">Target Language</div>', unsafe_allow_html=True)
            target_lang = st.selectbox("Select target language", list(language_mapping.keys()), index=None, label_visibility="collapsed", key="audio_lang")
            target_lang_code = language_mapping.get(target_lang)
            if target_lang_code:
                with st.spinner("Translating…"):
                    translated_text = translate_text(st.session_state.transcript1, target_lang=target_lang_code)
                    translated_timestamps = translate_timestamps(st.session_state.timestamps1, target=target_lang_code)

                tab1, tab2 = st.tabs(["📄 Translated Transcript", "🕐 Translated Timestamps"])
                with tab1:
                    st.markdown(f'<div class="result-card">{translated_text}</div>', unsafe_allow_html=True)
                    st.download_button("⬇ Download Translation", translated_text, file_name="translated_transcript.txt")
                with tab2:
                    st.markdown('<div class="result-card">' + "<br>".join(translated_timestamps) + '</div>', unsafe_allow_html=True)
                    st.download_button("⬇ Download Translated Timestamps", "\n".join(translated_timestamps), file_name="translated_timestamps.txt")

# ══════════════════════════════════════════════════════════════════════════════
#  TEXT
# ══════════════════════════════════════════════════════════════════════════════
elif choice_clean == "Text":
    st.markdown('<div class="section-label">02 — Paste Your Text</div>', unsafe_allow_html=True)
    user_text = st.text_area("Enter text", height=200, placeholder="Paste or type your content here…", label_visibility="collapsed")

    if user_text:
        st.markdown("---")
        st.markdown('<div class="section-label">03 — Choose Action</div>', unsafe_allow_html=True)
        choice1 = st.radio("Select one Model:", ["✨ Summarizer", "🌍 Translator"], index=None, label_visibility="collapsed", key="text_model")
        choice1_clean = choice1.split(" ", 1)[-1].strip() if choice1 else None

        if choice1_clean == "Summarizer":
            with st.spinner("Generating summary…"):
                summary = video_to_summary(transcript=user_text, use_chunking=True)
            st.markdown('<div class="section-label">Summary</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="summary-card">{summary}</div>', unsafe_allow_html=True)
            # ── Post-summary translation ──────────────────────────────────────
            render_summary_translation(summary, key_prefix="txt")

        if choice1_clean == "Translator":
            st.markdown('<div class="section-label">Target Language</div>', unsafe_allow_html=True)
            target_lang = st.selectbox("Select target language", list(language_mapping.keys()), index=None, label_visibility="collapsed", key="text_lang")
            target_lang_code = language_mapping.get(target_lang)
            if target_lang_code:
                with st.spinner("Translating…"):
                    translated_text = translate_text(user_text, target_lang=target_lang_code)
                st.markdown(f'<div class="result-card">{translated_text}</div>', unsafe_allow_html=True)
                st.download_button("⬇ Download Translation", translated_text, file_name="translated_text.txt")

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("</div>", unsafe_allow_html=True)  # close .content-area

st.markdown("""
<div style="text-align:center; padding: 32px; color: rgba(232,228,220,0.2); font-size: 0.8rem; border-top: 1px solid rgba(255,255,255,0.05); margin-top: 40px;">
    Multimodal Summarization App &nbsp;·&nbsp; Whisper + BART
</div>
""", unsafe_allow_html=True)