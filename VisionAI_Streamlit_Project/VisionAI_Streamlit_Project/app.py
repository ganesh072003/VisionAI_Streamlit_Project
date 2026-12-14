import os
import io
import base64
from pathlib import Path
import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError
from PIL import Image
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

st.set_page_config(
    page_title="VisionAI • Image Intelligence",
    page_icon="👁️",
    layout="wide",
    initial_sidebar_state="expanded",
)

def get_client():
    key = os.getenv("GROQ_API_KEY", "").strip()
    if not key:
        try:
            key = st.secrets.get("GROQ_API_KEY", "").strip()
        except StreamlitSecretNotFoundError:
            pass
    if not key:
        return None
    return Groq(api_key=key)

def resize_image(image: Image.Image, max_side: int = 1600) -> Image.Image:
    image = image.convert("RGB")
    image.thumbnail((max_side, max_side))
    return image

def encode_image(image: Image.Image) -> str:
    image_buffer = io.BytesIO()
    resize_image(image).save(image_buffer, format="JPEG", quality=85, optimize=True)
    encoded_image = base64.b64encode(image_buffer.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{encoded_image}"

def analyze_image(image_data_url: str, question: str, detail: str, language: str):
    client = get_client()
    if client is None:
        raise RuntimeError("GROQ_API_KEY nahi mila. Project ke .env file me apni Groq API key add karein.")
    prompt = f"""
You are VisionAI, a careful visual assistant. Analyze the provided image.
Respond in {language}. Detail level: {detail}.
User's question or focus: {question or 'Explain what is visible in this image.'}

Use clear headings:
1. What is in the image?
2. Important details and visual evidence
3. Useful context / how it works / possible purpose
4. Practical takeaways
5. Uncertainty and safety note (if relevant)

Be accurate. Do not invent text, identity, brand, location, medical diagnosis, or hidden details.
If text is visible, quote only what is legible. If the image is unclear, say so.
For medical, legal, financial, or safety-critical images, provide general information only and recommend a qualified professional where appropriate.
"""
    response = client.chat.completions.create(
        model=os.getenv("GROQ_MODEL", "qwen/qwen3.8-27b"),
        messages=[{
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {
                    "type": "image_url",
                    "image_url": {"url": image_data_url},
                },
            ],
        }],
        temperature=0.35,
        max_completion_tokens=1400,
    )
    return response.choices[0].message.content or "Model ne koi text response nahi diya."

# ---------- Styling ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
:root { --ink:#edf2ff; --muted:#9aa8c7; --panel:rgba(18,27,51,.78); --line:rgba(150,170,220,.18); }
.stApp { background: radial-gradient(ellipse at 15% 0%, #1c315b 0%, #0a1020 42%, #070b16 100%); color:var(--ink); font-family:'DM Sans',sans-serif; }
h1,h2,h3 { font-family:'Space Grotesk',sans-serif !important; }
.block-container { max-width: 1250px; padding-top: 2rem; padding-bottom: 3rem; }
.hero { padding: 1.7rem 1.9rem; border:1px solid var(--line); border-radius:24px; background:linear-gradient(120deg,rgba(39,66,116,.65),rgba(18,27,51,.75)); box-shadow:0 18px 60px rgba(0,0,0,.22); }
.eyebrow { color:#8ddcff; letter-spacing:.16em; font-size:.72rem; font-weight:700; text-transform:uppercase; }
.hero h1 { font-size:clamp(2.1rem,5vw,3.6rem); line-height:1.05; margin:.55rem 0; }
.hero p { color:#b8c6e4; font-size:1.02rem; max-width:760px; }
.panel { background:var(--panel); border:1px solid var(--line); border-radius:20px; padding:1.2rem; }
.metric { background:rgba(44,67,111,.34); border:1px solid var(--line); padding:1rem; border-radius:16px; }
.metric small { color:var(--muted); }
.creator-profile { position:relative; overflow:hidden; padding:1.05rem .85rem .9rem; border:1px solid rgba(141,220,255,.28); border-radius:20px; background:linear-gradient(145deg,rgba(37,62,107,.82),rgba(15,23,43,.96)); box-shadow:0 12px 32px rgba(0,0,0,.2); text-align:center; }
.creator-avatar { width:104px; height:104px; object-fit:cover; border-radius:50%; border:3px solid #8ddcff; box-shadow:0 0 0 5px rgba(141,220,255,.1),0 10px 24px rgba(0,0,0,.28); }
.creator-eyebrow { margin-top:.8rem; color:#8ddcff; font-size:.65rem; font-weight:700; letter-spacing:.18em; }
.creator-name { margin-top:.2rem; color:#f3f6ff; font-family:'Space Grotesk',sans-serif; font-size:1.35rem; font-weight:700; }
.creator-role { margin:.12rem 0 .85rem; color:#aebcda; font-size:.78rem; }
.creator-profile a { color:#e8efff !important; text-decoration:none !important; }
.creator-portfolio { display:flex; align-items:center; justify-content:center; gap:.5rem; padding:.7rem .65rem; border:1px solid rgba(141,220,255,.34); border-radius:12px; background:linear-gradient(90deg,rgba(91,140,255,.34),rgba(140,107,255,.3)); font-size:.8rem; font-weight:700; transition:filter .15s ease,transform .15s ease; }
.creator-portfolio:hover,.creator-link:hover { filter:brightness(1.16); transform:translateY(-1px); }
.creator-social-grid { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:.4rem; margin-top:.55rem; }
.creator-link { display:flex; align-items:center; justify-content:center; gap:.28rem; min-width:0; padding:.55rem .2rem; border:1px solid var(--line); border-radius:11px; background:rgba(13,21,39,.62); font-size:.62rem; font-weight:600; transition:filter .15s ease,transform .15s ease; }
.creator-icon { display:inline-flex; flex:0 0 21px; align-items:center; justify-content:center; width:21px; height:21px; border:1px solid rgba(141,220,255,.24); border-radius:7px; background:linear-gradient(145deg,rgba(91,140,255,.2),rgba(140,107,255,.18)); color:#8ddcff; }
.creator-icon svg { display:block; width:13px; height:13px; }
.creator-contact-list { display:grid; gap:.42rem; margin-top:.55rem; text-align:left; }
.creator-contact { display:flex; align-items:center; gap:.55rem; min-width:0; padding:.45rem .55rem; border-radius:10px; color:#c8d4ed !important; font-size:.72rem; overflow-wrap:anywhere; }
.creator-contact:hover { background:rgba(141,220,255,.08); }
.sidebar-brand { display:flex; align-items:center; gap:.75rem; padding:.8rem .75rem; border:1px solid rgba(141,220,255,.22); border-radius:17px; background:linear-gradient(130deg,rgba(40,67,118,.72),rgba(17,26,47,.88)); box-shadow:0 10px 24px rgba(0,0,0,.16); }
.sidebar-brand-icon,.sidebar-section-icon { display:grid; flex:0 0 42px; place-items:center; width:42px; height:42px; border:1px solid rgba(141,220,255,.3); border-radius:13px; background:linear-gradient(145deg,rgba(91,140,255,.3),rgba(140,107,255,.25)); color:#9ce7ff; box-shadow:inset 0 1px rgba(255,255,255,.08); }
.sidebar-brand-icon svg { width:25px; height:25px; }
.sidebar-brand-copy { display:grid; gap:.08rem; min-width:0; }
.sidebar-brand-name { color:#f3f6ff; font-family:'Space Grotesk',sans-serif; font-size:1.16rem; font-weight:700; letter-spacing:.01em; }
.sidebar-brand-subtitle { color:#aebcda; font-size:.68rem; line-height:1.35; }
.sidebar-section-heading { display:flex; align-items:center; gap:.65rem; margin:.1rem 0 .45rem; color:#eef3ff; font-family:'Space Grotesk',sans-serif; font-size:1rem; font-weight:700; }
.sidebar-section-icon { flex-basis:34px; width:34px; height:34px; border-radius:11px; }
.sidebar-section-icon svg { width:18px; height:18px; }
div[data-testid="stFileUploader"], div[data-testid="stCameraInput"] { background:linear-gradient(145deg,rgba(26,42,76,.78),rgba(12,20,39,.88)); border:1px solid rgba(141,220,255,.2); border-radius:18px; padding:.8rem; box-shadow:0 12px 30px rgba(0,0,0,.14); }
div[data-testid="stFileUploaderDropzone"] { min-height:170px; border:1px dashed rgba(141,220,255,.42); border-radius:14px; background:linear-gradient(140deg,rgba(61,94,153,.16),rgba(17,27,51,.56)); transition:border-color .18s ease,background .18s ease; }
div[data-testid="stFileUploaderDropzone"]:hover { border-color:rgba(141,220,255,.78); background:linear-gradient(140deg,rgba(61,94,153,.24),rgba(17,27,51,.72)); }
div[data-testid="stFileUploader"] button { border-radius:10px; border:1px solid rgba(141,220,255,.3); background:linear-gradient(120deg,rgba(91,140,255,.3),rgba(140,107,255,.25)); color:#edf2ff; transition:filter .18s ease,transform .18s ease; }
div[data-testid="stFileUploader"] button:hover { filter:brightness(1.16); transform:translateY(-1px); }
div[data-testid="stRadio"] [role="radiogroup"] { gap:.55rem !important; }
div[data-testid="stRadio"] label[data-baseweb="radio"] { min-height:2.7rem; padding:.55rem .85rem; border:1px solid rgba(150,170,220,.2); border-radius:13px; background:linear-gradient(145deg,rgba(25,39,69,.82),rgba(14,22,42,.86)); transition:border-color .18s ease,background .18s ease,transform .18s ease; }
div[data-testid="stRadio"] label[data-baseweb="radio"]:hover { border-color:rgba(141,220,255,.52); background:rgba(41,63,106,.72); transform:translateY(-1px); }
div[data-testid="stTextArea"] textarea { min-height:112px; border:1px solid rgba(150,170,220,.22); border-radius:15px; background:linear-gradient(145deg,rgba(17,27,51,.88),rgba(12,20,39,.92)); color:var(--ink); transition:border-color .18s ease,box-shadow .18s ease; }
div[data-testid="stTextArea"] textarea:focus { border-color:rgba(141,220,255,.65); box-shadow:0 0 0 3px rgba(91,140,255,.12); }
.workspace-section-heading { display:flex; align-items:center; gap:.85rem; margin:.15rem 0 1rem; padding:.85rem 1rem; border:1px solid rgba(141,220,255,.2); border-radius:18px; background:linear-gradient(125deg,rgba(39,66,116,.58),rgba(18,27,51,.76)); box-shadow:0 12px 30px rgba(0,0,0,.16); }
.workspace-heading-icon { display:grid; flex:0 0 44px; place-items:center; width:44px; height:44px; border:1px solid rgba(141,220,255,.32); border-radius:14px; background:linear-gradient(145deg,rgba(91,140,255,.3),rgba(140,107,255,.25)); color:#9ce7ff; box-shadow:inset 0 1px rgba(255,255,255,.08); }
.workspace-heading-icon svg { width:22px; height:22px; }
.workspace-heading-copy { display:grid; gap:.12rem; min-width:0; }
.workspace-kicker { color:#8ddcff; font-size:.62rem; font-weight:700; letter-spacing:.15em; text-transform:uppercase; }
.workspace-title { color:#f3f6ff; font-family:'Space Grotesk',sans-serif; font-size:1.04rem; font-weight:700; line-height:1.25; }
.workspace-description { margin-top:.08rem; color:#aebcda; font-size:.72rem; line-height:1.45; }
.workspace-step { margin-left:auto; padding:.38rem .55rem; border:1px solid rgba(141,220,255,.2); border-radius:999px; background:rgba(11,19,37,.55); color:#b9c9e8; font-size:.58rem; font-weight:700; letter-spacing:.1em; white-space:nowrap; }
.preview-empty { position:relative; isolation:isolate; display:flex; min-height:330px; flex-direction:column; align-items:center; justify-content:center; overflow:hidden; padding:2rem 1.4rem; border:1px solid rgba(141,220,255,.25); border-radius:22px; background:radial-gradient(ellipse at 50% 35%,rgba(72,113,190,.2),transparent 55%),linear-gradient(145deg,rgba(22,36,66,.86),rgba(10,17,33,.96)); box-shadow:0 18px 42px rgba(0,0,0,.2); text-align:center; }
.preview-empty::before,.preview-empty::after { position:absolute; z-index:-1; width:220px; height:220px; border:1px solid rgba(141,220,255,.08); border-radius:50%; content:""; }
.preview-empty::before { top:-125px; right:-70px; box-shadow:0 0 0 22px rgba(141,220,255,.025),0 0 0 48px rgba(141,220,255,.02); }
.preview-empty::after { bottom:-165px; left:-80px; box-shadow:0 0 0 24px rgba(140,107,255,.025),0 0 0 52px rgba(140,107,255,.02); }
.preview-icon { display:grid; width:76px; height:76px; place-items:center; border:1px solid rgba(141,220,255,.3); border-radius:24px; background:linear-gradient(145deg,rgba(91,140,255,.25),rgba(140,107,255,.2)); color:#a6eaff; box-shadow:0 12px 32px rgba(57,111,205,.18),inset 0 1px rgba(255,255,255,.1); }
.preview-icon svg { width:38px; height:38px; }
.preview-status { display:inline-flex; align-items:center; gap:.42rem; margin-top:1.05rem; padding:.35rem .65rem; border:1px solid rgba(141,220,255,.18); border-radius:999px; background:rgba(8,16,31,.42); color:#a8c0e8; font-size:.59rem; font-weight:700; letter-spacing:.12em; }
.preview-status-dot { width:7px; height:7px; border-radius:50%; background:#73e0c3; box-shadow:0 0 12px rgba(115,224,195,.8); }
.preview-title { margin:.75rem 0 .35rem; color:#f3f6ff; font-family:'Space Grotesk',sans-serif; font-size:1.18rem; font-weight:700; }
.preview-description { max-width:310px; margin:0; color:#aebcda; font-size:.83rem; line-height:1.55; }
.preview-formats { margin-top:1.1rem; color:#8295b8; font-size:.66rem; letter-spacing:.04em; }
div[data-testid="stImage"] img { overflow:hidden; border:1px solid rgba(141,220,255,.24); border-radius:19px; background:rgba(11,18,34,.8); box-shadow:0 16px 38px rgba(0,0,0,.24); }
.stButton>button { border:1px solid rgba(183,202,255,.2); border-radius:13px; font-weight:700; min-height:2.9rem; background:linear-gradient(105deg,#4f8dff,#765fff 58%,#9a65f5); color:white; box-shadow:0 10px 24px rgba(91,110,255,.24); transition:filter .18s ease,transform .18s ease,box-shadow .18s ease; }
.stButton>button:hover { filter:brightness(1.12); color:white; border:1px solid rgba(220,230,255,.3); transform:translateY(-1px); box-shadow:0 14px 30px rgba(91,110,255,.34); }
.stButton>button:disabled { filter:saturate(.6); opacity:.58; box-shadow:none; }
div[data-testid="stChatInput"] { border:1px solid rgba(141,220,255,.28); border-radius:16px; background:rgba(17,27,51,.88); }
div[data-testid="stChatInput"] textarea { color:var(--ink); }
div[data-testid="stTabs"] button { color:#dce6ff; }
@media (max-width: 700px) {
  .block-container { padding:1.1rem .8rem 2rem; }
  .hero { padding:1.25rem 1rem; border-radius:18px; }
  .hero h1 { font-size:clamp(2rem,9vw,2.8rem); }
  .hero p { font-size:.94rem; }
  .workspace-section-heading { gap:.65rem; padding:.75rem; border-radius:15px; }
  .workspace-heading-icon { flex-basis:38px; width:38px; height:38px; border-radius:12px; }
  .workspace-description { font-size:.68rem; }
  .workspace-step { padding:.32rem .42rem; font-size:.52rem; }
  .preview-empty { min-height:280px; padding:1.5rem 1rem; }
  div[data-testid="stHorizontalBlock"] { flex-wrap:wrap !important; gap:1rem !important; }
  div[data-testid="stHorizontalBlock"] > div[data-testid="column"] { flex:1 1 100% !important; width:100% !important; min-width:100% !important; }
}
footer {visibility:hidden;}
</style>
""", unsafe_allow_html=True)

def answer_follow_up(
    image_data_url: str,
    initial_answer: str,
    history: list[dict[str, str]],
    question: str,
    language: str,
) -> str:
    client = get_client()
    if client is None:
        raise RuntimeError("GROQ_API_KEY nahi mila. Project ke .env file me apni Groq API key add karein.")
    messages = [
        {
            "role": "system",
            "content": (
                f"You are VisionAI. Answer follow-up questions using the image and conversation. "
                f"Respond in {language}. Be accurate, do not invent details, and state uncertainty "
                "when the image does not support an answer."
            ),
        },
        {
            "role": "user",
            "content": [
                {"type": "text", "text": "Use this image as context for my questions."},
                {"type": "image_url", "image_url": {"url": image_data_url}},
            ],
        },
        {"role": "assistant", "content": initial_answer},
    ]
    for turn in history:
        messages.append({"role": "user", "content": turn["question"]})
        messages.append({"role": "assistant", "content": turn["answer"]})
    messages.append({"role": "user", "content": question})
    response = client.chat.completions.create(
        model=os.getenv("GROQ_MODEL", "qwen/qwen3.8-27b"),
        messages=messages,
        temperature=0.35,
        max_completion_tokens=1000,
    )
    return response.choices[0].message.content or "Model ne koi text response nahi diya."

# ---------- Header ----------
st.markdown("""
<div class="hero">
  <div class="eyebrow">MULTIMODAL AI • IMAGE UNDERSTANDING</div>
  <h1>See it. Understand it. <span style="color:#8ddcff">Ask anything.</span></h1>
  <p>Upload a photo or capture one with your camera. VisionAI explains objects, scenes, documents, diagrams, products and more in simple language.</p>
</div>
""", unsafe_allow_html=True)

profile_image_data = base64.b64encode(
    (Path(__file__).parent / "assets" / "ganesh-gole-profile.jpeg").read_bytes()
).decode("ascii")

with st.sidebar:
    st.markdown("""
    <div class="sidebar-brand">
      <span class="sidebar-brand-icon">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M2.5 12s3.3-6 9.5-6 9.5 6 9.5 6-3.3 6-9.5 6-9.5-6-9.5-6Z"/>
          <circle cx="12" cy="12" r="2.8"/>
        </svg>
      </span>
      <span class="sidebar-brand-copy">
        <span class="sidebar-brand-name">VisionAI</span>
        <span class="sidebar-brand-subtitle">Image intelligence workspace</span>
      </span>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("""
    <div class="sidebar-section-heading">
      <span class="sidebar-section-icon">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true">
          <path d="M4 6h6m4 0h6M4 12h2m4 0h10M4 18h10m4 0h2"/>
          <circle cx="12" cy="6" r="2"/><circle cx="8" cy="12" r="2"/><circle cx="16" cy="18" r="2"/>
        </svg>
      </span>
      <span>Analysis settings</span>
    </div>
    """, unsafe_allow_html=True)
    language = st.selectbox("Response language", ["Simple English", "Hindi", "Hinglish", "Marathi", "Telugu", "Odia"])
    detail = st.select_slider("Explanation detail", options=["Short", "Balanced", "Detailed"], value="Detailed")
    st.markdown("---")
    st.markdown(f"""
    <div class="creator-profile">
      <img class="creator-avatar" src="data:image/jpeg;base64,{profile_image_data}" alt="Ganesh Gole">
      <div class="creator-eyebrow">CREATED BY</div>
      <div class="creator-name">Ganesh Gole</div>
      <div class="creator-role">Creator of VisionAI</div>
      <a class="creator-portfolio" href="https://ganesh-gole-portfolio.netlify.app" target="_blank" rel="noopener noreferrer">
        <span>🌐</span><span>Visit my portfolio</span><span>↗</span>
      </a>
      <div class="creator-social-grid">
        <a class="creator-link" href="https://www.linkedin.com/in/ganeshgole7/" target="_blank" rel="noopener noreferrer" aria-label="LinkedIn">
          <span class="creator-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="5" cy="5" r="1.5" fill="currentColor" stroke="none"/><path d="M5 10v9M10 10v9m0-5a4 4 0 0 1 8 0v5"/></svg></span>LinkedIn
        </a>
        <a class="creator-link" href="https://github.com/ganesh072003" target="_blank" rel="noopener noreferrer" aria-label="GitHub">
          <span class="creator-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m8 7-5 5 5 5M16 7l5 5-5 5m-2-12-4 14"/></svg></span>GitHub
        </a>
        <a class="creator-link" href="https://www.instagram.com/ganesh_gole7?evlk=bW5wMDdqMnpqbWpm" target="_blank" rel="noopener noreferrer" aria-label="Instagram">
          <span class="creator-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".7" fill="currentColor" stroke="none"/></svg></span>Insta
        </a>
      </div>
      <div class="creator-contact-list">
        <a class="creator-contact" href="mailto:ganeshgole2004@gmail.com">
          <span class="creator-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m4 7 8 6 8-6"/></svg></span><span>ganeshgole2004@gmail.com</span>
        </a>
        <a class="creator-contact" href="tel:7276752836">
          <span class="creator-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 3.8 5.3 4.5a2 2 0 0 0-1.2 2.2c1.3 6.7 6.5 11.9 13.2 13.2a2 2 0 0 0 2.2-1.2l.7-1.7a2 2 0 0 0-.8-2.5l-2.8-1.7a2 2 0 0 0-2.4.3l-1.1 1.1a14 14 0 0 1-4.5-4.5l1.1-1.1a2 2 0 0 0 .3-2.4L9.3 4.6a2 2 0 0 0-2.3-.8Z"/></svg></span><span>7276752836</span>
        </a>
      </div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")
    st.caption("Tip: Use a clear, well-lit image for better results.")

left, right = st.columns([1.05, .95], gap="large")
with left:
    st.markdown("""
    <div class="workspace-section-heading">
      <span class="workspace-heading-icon">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M4 7.5h3l1.5-2h7l1.5 2h3A1.5 1.5 0 0 1 21.5 9v9A1.5 1.5 0 0 1 20 19.5H4A1.5 1.5 0 0 1 2.5 18V9A1.5 1.5 0 0 1 4 7.5Z"/>
          <circle cx="12" cy="13" r="3.5"/>
        </svg>
      </span>
      <span class="workspace-heading-copy">
        <span class="workspace-kicker">STEP 01 · INPUT</span>
        <span class="workspace-title">Choose image source</span>
        <span class="workspace-description">Upload or capture a photo to get started.</span>
      </span>
      <span class="workspace-step">IMAGE</span>
    </div>
    """, unsafe_allow_html=True)
    source = st.radio("Input method", ["Upload image", "Use camera"], horizontal=True, label_visibility="collapsed")
    uploaded = None
    if source == "Upload image":
        uploaded = st.file_uploader("Drop an image here or browse", type=["png", "jpg", "jpeg", "webp"], help="Supported: PNG, JPG, JPEG, WEBP")
    else:
        uploaded = st.camera_input("Take a picture", help="Allow browser camera permission when asked.")

    question = st.text_area(
        "What do you want to know? (optional)",
        placeholder="Example: Identify the object, explain this diagram, read the visible text, or tell me how this works...",
        height=105,
    )
    run = st.button("✨ Analyze image", type="primary", use_container_width=True, disabled=uploaded is None)

with right:
    st.markdown("""
    <div class="workspace-section-heading">
      <span class="workspace-heading-icon">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <rect x="3" y="4" width="18" height="16" rx="3"/>
          <circle cx="8.5" cy="9" r="1.5"/>
          <path d="m4 17 5-5 3.5 3 2.5-2 5 5"/>
        </svg>
      </span>
      <span class="workspace-heading-copy">
        <span class="workspace-kicker">STEP 02 · PREVIEW</span>
        <span class="workspace-title">Image preview</span>
        <span class="workspace-description">Your selected image will appear here.</span>
      </span>
      <span class="workspace-step">PREVIEW</span>
    </div>
    """, unsafe_allow_html=True)
    if uploaded is not None:
        try:
            image = Image.open(io.BytesIO(uploaded.getvalue()))
            st.image(image, use_container_width=True)
            st.caption(f"{uploaded.name if hasattr(uploaded, 'name') else 'Camera capture'} • {image.width} × {image.height}px")
        except Exception:
            st.error("Image read nahi ho payi. Please another image try karein.")
            image = None
    else:
        image = None
        st.markdown("""
        <div class="preview-empty">
          <div class="preview-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <rect x="3" y="4" width="18" height="16" rx="3"/>
              <circle cx="8.5" cy="9" r="1.5"/>
              <path d="m4 17 5-5 3.5 3 2.5-2 5 5"/>
            </svg>
          </div>
          <div class="preview-status"><span class="preview-status-dot"></span> READY WHEN YOU ARE</div>
          <h3 class="preview-title">Preview will appear here</h3>
          <p class="preview-description">Upload an image or capture a photo to get started.</p>
          <div class="preview-formats">PNG · JPG · JPEG · WEBP</div>
        </div>
        """, unsafe_allow_html=True)

if run and image is not None:
    with st.spinner("🔍 AI image analysis in progress..."):
        try:
            image_data_url = encode_image(image)
            answer = analyze_image(image_data_url, question, detail, language)
            st.session_state["last_answer"] = answer
            st.session_state["last_question"] = question
            st.session_state["last_image_data_url"] = image_data_url
            st.session_state["follow_up_messages"] = []
        except Exception as e:
            st.error(f"Analysis failed: {e}")
            st.info("Check your Groq API key, internet connection, model availability and account limits.")

if st.session_state.get("last_answer"):
    st.markdown("---")
    st.markdown("## 🧠 AI Analysis")
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown(st.session_state["last_answer"])
    st.markdown("</div>", unsafe_allow_html=True)
    st.download_button(
        "⬇️ Download analysis as TXT",
        data=st.session_state["last_answer"],
        file_name="visionai_analysis.txt",
        mime="text/plain",
    )
    st.markdown("### 💬 Ask a follow-up")
    if not st.session_state.get("last_image_data_url"):
        st.info("Analyze an image again to enable follow-up questions.")
    else:
        follow_up_messages = st.session_state.setdefault("follow_up_messages", [])
        for turn in follow_up_messages:
            with st.chat_message("user"):
                st.markdown(turn["question"])
            with st.chat_message("assistant"):
                st.markdown(turn["answer"])

        follow_up_question = st.chat_input(
            "Ask a question about this image...",
            key="image_follow_up",
        )
        if follow_up_question:
            try:
                with st.spinner("💬 Answering your question..."):
                    follow_up_answer = answer_follow_up(
                        st.session_state["last_image_data_url"],
                        st.session_state["last_answer"],
                        follow_up_messages,
                        follow_up_question,
                        language,
                    )
                follow_up_messages.append({
                    "question": follow_up_question,
                    "answer": follow_up_answer,
                })
                st.rerun()
            except Exception as e:
                st.error(f"Follow-up failed: {e}")
                st.info("Check your Groq API key, internet connection, model availability and account limits.")

st.markdown("---")
st.markdown("""
<div style="display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap;color:#8292b5;font-size:.82rem">
<span>VISIONAI • Built with Python + Streamlit + Groq</span>
<span>AI can make mistakes — verify important information.</span>
</div>
""", unsafe_allow_html=True)
