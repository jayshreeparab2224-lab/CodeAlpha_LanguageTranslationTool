
import streamlit as st
import requests
from datetime import datetime
import html

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="LingoAI | Smart Translator",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- CUSTOM DESIGN ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

* { font-family: 'Inter', sans-serif; }

.stApp {
    background: #0b1020;
    color: #f8fafc;
}

[data-testid="stHeader"] { background: transparent; }

.main .block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    background: #111a30;
    border-right: 1px solid #26314c;
}

.hero {
    background: linear-gradient(120deg, #312e81, #6d28d9, #9333ea);
    border: 1px solid #8b5cf6;
    border-radius: 22px;
    padding: 35px;
    margin-bottom: 30px;
    box-shadow: 0 15px 45px rgba(109,40,217,.20);
}

.hero h1 {
    color: white;
    font-size: 42px;
    font-weight: 800;
    margin: 0;
}

.hero p {
    color: #e9d5ff;
    font-size: 15px;
    margin-top: 10px;
}

.section-title {
    color: #f1f5f9;
    font-size: 23px;
    font-weight: 700;
    margin: 25px 0 12px;
}

.panel {
    background: #151f35;
    border: 1px solid #34415d;
    border-radius: 16px;
    padding: 18px;
    min-height: 150px;
    margin-bottom: 15px;
}

.panel-label {
    color: #a78bfa;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1px;
    margin-bottom: 12px;
}

.result {
    color: #f8fafc;
    font-size: 17px;
    line-height: 1.8;
    overflow-wrap: anywhere;
    white-space: pre-wrap;
}

.metric-card {
    background: #151f35;
    border: 1px solid #34415d;
    border-radius: 14px;
    padding: 17px;
}

.metric-label {
    color: #94a3b8;
    font-size: 12px;
}

.metric-value {
    color: #c4b5fd;
    font-size: 25px;
    font-weight: 800;
}

div.stButton > button {
    background: linear-gradient(110deg,#7c3aed,#9333ea);
    color: white;
    border: 1px solid #a78bfa;
    border-radius: 11px;
    font-weight: 700;
    min-height: 43px;
}

div.stButton > button:hover {
    background: #6d28d9;
    color: white;
    border-color: #c4b5fd;
}

div.stDownloadButton > button {
    background: #1e293b;
    color: white;
    border: 1px solid #475569;
    border-radius: 10px;
}

.stTextArea textarea {
    background: #151f35 !important;
    color: white !important;
    border: 1px solid #475569 !important;
    border-radius: 12px !important;
}

.stTextArea textarea::placeholder {
    color: #94a3b8 !important;
}

.stSelectbox div[data-baseweb="select"] > div {
    background: #151f35;
    border-color: #475569;
    color: white;
    border-radius: 10px;
}

.stApp,
.stApp p,
.stApp span,
.stApp label,
.stApp small,
.stMarkdown,
.stMarkdown p {
    color: #e2e8f0;
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] small,
[data-testid="stSidebar"] .stMarkdown {
    color: #e2e8f0 !important;
}

[data-testid="stWidgetLabel"] p,
.stCaption,
[data-testid="stCaptionContainer"] {
    color: #cbd5e1 !important;
}

.stSelectbox div[data-baseweb="select"] *,
[data-baseweb="popover"] li {
    color: #f8fafc !important;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #f8fafc !important;
}

.footer {
    text-align: center;
    color: #64748b;
    padding: 35px 0 10px;
    font-size: 12px;
}

hr { border-color: #26314c; }
</style>
""", unsafe_allow_html=True)

# ---------------- SESSION STATE ----------------
defaults = {
    "history": [],
    "translated_text": "",
    "source_text": "",
    "source_language": "Auto Detect",
    "target_language": "hindi"
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ---------------- LANGUAGE DATA ----------------
@st.cache_data(ttl=3600)
def get_languages():
    from deep_translator import GoogleTranslator
    return GoogleTranslator().get_supported_languages(as_dict=True)

try:
    languages = get_languages()
    language_names = sorted(languages.keys())
except Exception:
    languages = {}
    language_names = []

# ---------------- MYMEMORY TRANSLATION ----------------
def translate_text(text, source_code, target_code):

    if len(text.encode("utf-8")) > 500:
        raise ValueError(
            "Text is too long for one free API request. "
            "Please use a shorter text (maximum 500 bytes)."
        )

    url = "https://api.mymemory.translated.net/get"

    langpair = (
        f"autodetect|{target_code}"
        if source_code == "auto"
        else f"{source_code}|{target_code}"
    )

    response = requests.get(
        url,
        params={
            "q": text,
            "langpair": langpair
        },
        timeout=25
    )

    response.raise_for_status()
    data = response.json()

    if data.get("responseStatus") != 200:
        raise RuntimeError(
            data.get("responseDetails", "Translation request failed.")
        )

    translated = data.get("responseData", {}).get(
        "translatedText", ""
    )

    if not translated:
        raise RuntimeError("No translated text was returned.")

    return html.unescape(translated)

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown("## 🌐 LingoAI")
    st.caption("SMART LANGUAGE TRANSLATOR")
    st.divider()

    st.markdown("### Navigation")
    st.markdown("""
    🏠 **Translator**

    🕘 Translation History

    🌍 Language Explorer
    """)

    st.divider()

    st.markdown("### Your Activity")
    st.metric("Total translations", len(st.session_state.history))
    st.metric("Languages available", len(language_names))

    if st.button("🗑️ Clear History", use_container_width=True):
        st.session_state.history = []
        st.rerun()

    st.divider()
    st.caption("Powered by Python + Streamlit")

# ---------------- HERO ----------------
st.markdown("""
<div class="hero">
    <h1>🌐 LingoAI</h1>
    <p>Words connect people. Languages connect worlds.</p>
    <p>✨ Your intelligent multilingual translation workspace.</p>
</div>
""", unsafe_allow_html=True)

# ---------------- METRICS ----------------
m1, m2, m3 = st.columns(3)

with m1:
    st.markdown("""
    <div class="metric-card">
        <div class="metric-label">PLATFORM</div>
        <div class="metric-value">AI Powered</div>
    </div>
    """, unsafe_allow_html=True)

with m2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">SUPPORTED LANGUAGES</div>
        <div class="metric-value">{len(language_names)}+</div>
    </div>
    """, unsafe_allow_html=True)

with m3:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">TRANSLATIONS</div>
        <div class="metric-value">{len(st.session_state.history)}</div>
    </div>
    """, unsafe_allow_html=True)

# ---------------- TRANSLATOR ----------------
st.markdown(
    '<div class="section-title">✦ Translation Workspace</div>',
    unsafe_allow_html=True
)

if not language_names:
    st.error("Language list could not be loaded. Check your internet connection.")

else:
    source_options = ["Auto Detect"] + language_names

    if st.session_state.source_language not in source_options:
        st.session_state.source_language = "Auto Detect"

    if st.session_state.target_language not in language_names:
        st.session_state.target_language = (
            "hindi" if "hindi" in language_names else language_names[0]
        )

    # SWAP LANGUAGES
    if st.button("⇄  Swap Languages"):
        old_source = st.session_state.source_language
        old_target = st.session_state.target_language

        st.session_state.source_language = (
            old_target if old_source == "Auto Detect" else old_target
        )

        st.session_state.target_language = (
            "english" if old_source == "Auto Detect" else old_source
        )

        st.session_state.translated_text = ""
        st.rerun()

    left, right = st.columns(2, gap="large")

    with left:
        st.markdown(
            '<div class="panel-label">✍️ SOURCE LANGUAGE</div>',
            unsafe_allow_html=True
        )

        source_language = st.selectbox(
            "Source language",
            source_options,
            key="source_language",
            label_visibility="collapsed"
        )

        source_text = st.text_area(
            "Enter your text",
            placeholder="Start typing or paste your text here...",
            height=220,
            max_chars=5000,
            key="source_text"
        )

        st.caption(f"Characters: {len(source_text)} / 5000")

    with right:
        st.markdown(
            '<div class="panel-label">🌍 TARGET LANGUAGE</div>',
            unsafe_allow_html=True
        )

        target_language = st.selectbox(
            "Target language",
            language_names,
            key="target_language",
            label_visibility="collapsed"
        )

        if st.session_state.translated_text:
            st.markdown(
                f'<div class="panel"><div class="result">{html.escape(st.session_state.translated_text)}</div></div>',
                unsafe_allow_html=True
            )
        else:
            st.markdown("""
            <div class="panel">
                <div class="result" style="color:#64748b">
                    Your translated text will appear here...
                </div>
            </div>
            """, unsafe_allow_html=True)

    # ---------------- BUTTONS ----------------
    translate_col, clear_col = st.columns([3, 1])

    with translate_col:
        translate_clicked = st.button(
            "✨ Translate Text",
            type="primary",
            use_container_width=True
        )

    with clear_col:
        clear_clicked = st.button(
            "Clear Text",
            use_container_width=True
        )

    if clear_clicked:
        st.session_state.source_text = ""
        st.session_state.translated_text = ""
        st.rerun()

    # ---------------- TRANSLATE ACTION ----------------
    if translate_clicked:
        text = st.session_state.source_text.strip()

        if not text:
            st.warning("Please enter text before translating.")

        else:
            try:
                source_code = (
                    "auto" if source_language == "Auto Detect"
                    else languages[source_language]
                )

                target_code = languages[target_language]

                if source_code == target_code:
                    result = text

                else:
                    with st.spinner("✨ Translating your text..."):
                        result = translate_text(
                            text,
                            source_code,
                            target_code
                        )

                st.session_state.translated_text = result

                st.session_state.history.insert(0, {
                    "time": datetime.now().strftime("%d %b %Y, %I:%M %p"),
                    "source": source_language,
                    "target": target_language,
                    "original": text,
                    "translated": result
                })

                st.rerun()

            except Exception as error:
                st.error(f"Translation failed: {error}")

    # ---------------- RESULT ACTIONS ----------------
    if st.session_state.translated_text:
        st.markdown("### Translation Actions")

        action1, action2 = st.columns(2)

        with action1:
            st.code(
                st.session_state.translated_text,
                language=None
            )

        with action2:
            st.download_button(
                "⬇️ Download Translation",
                data=st.session_state.translated_text,
                file_name="LingoAI_Translation.txt",
                mime="text/plain",
                use_container_width=True
            )

# ---------------- HISTORY ----------------
st.divider()

st.markdown(
    '<div class="section-title">🕘 Recent Translations</div>',
    unsafe_allow_html=True
)

if st.session_state.history:
    for item in st.session_state.history[:10]:
        with st.expander(
            f"🌐 {item['source'].title()} → "
            f"{item['target'].title()} | {item['time']}"
        ):
            st.markdown("**Original Text**")
            st.write(item["original"])

            st.markdown("**Translated Text**")
            st.write(item["translated"])

else:
    st.info(
        "Your translation history will appear here "
        "after your first successful translation."
    )

# ---------------- FOOTER ----------------
st.markdown("""
<div class="footer">
    <h3>🌐 LingoAI</h3>
    Breaking language barriers through technology.<br><br>
    Built with Python | Streamlit | MyMemory API
</div>
""", unsafe_allow_html=True)
