"""
Professional Streamlit UI for the Resume Screening & HR Assistant.
Run the backend first:  uvicorn app:app --reload
Then run this:           streamlit run frontend_streamlit.py
"""

import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="TalentLens — Resume Intelligence",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# Custom CSS — professional "TalentLens" dashboard theme
# ============================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@500;600;700;800&family=Inter:wght@400;500;600&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    .stApp { background: #f5f7fa; }

    /* ---- Force readable text in main content, regardless of browser/OS dark mode ----
       Streamlit's default text-color variable can turn light/white under dark mode,
       which becomes invisible against our light cards/chat bubbles. This guarantees
       plain text stays dark; specific colored elements below use !important to win
       over this rule where a different color is intentional (chips, badges, etc). */
    [data-testid="stAppViewContainer"] .main p,
    [data-testid="stAppViewContainer"] .main span,
    [data-testid="stAppViewContainer"] .main li,
    [data-testid="stAppViewContainer"] .main label,
    [data-testid="stMain"] p,
    [data-testid="stMain"] span,
    [data-testid="stMain"] li,
    [data-testid="stMain"] label,
    [data-testid="stChatMessage"] p,
    [data-testid="stChatMessage"] span,
    [data-testid="stChatMessage"] div {
        color: #1e293b !important;
    }

    /* ---- Chat message bubbles ---- */
    [data-testid="stChatMessage"] {
        background: #ffffff;
        border: 1px solid #e5e9f0;
        border-radius: 12px;
        padding: 6px 10px;
        margin-bottom: 10px;
    }

    /* ---- Sidebar ---- */
    section[data-testid="stSidebar"] {
        background: #0f172a;
    }
    section[data-testid="stSidebar"] * { color: #e2e8f0 !important; }

    .sidebar-brand {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 18px 4px 22px;
        border-bottom: 1px solid #1e293b;
        margin-bottom: 12px;
    }
    .sidebar-brand-icon {
        width: 34px; height: 34px;
        background: #0d9488;
        border-radius: 8px;
        display: flex; align-items: center; justify-content: center;
        font-size: 17px;
        flex-shrink: 0;
    }
    .sidebar-brand-text {
        font-family: 'Manrope', sans-serif;
        font-weight: 800;
        font-size: 18px;
        color: #f8fafc !important;
        letter-spacing: -0.01em;
    }
    .sidebar-brand-sub {
        font-size: 11px;
        color: #94a3b8 !important;
        margin-top: -2px;
    }

    section[data-testid="stSidebar"] .stRadio > label { display: none; }
    section[data-testid="stSidebar"] div[role="radiogroup"] label {
        background: transparent;
        border-radius: 8px;
        padding: 10px 12px;
        margin-bottom: 4px;
        transition: background 0.15s ease;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
        background: #1e293b;
    }

    /* ---- Main content header ---- */
    .page-header {
        margin-bottom: 6px;
    }
    .page-title {
        font-family: 'Manrope', sans-serif;
        font-weight: 800;
        font-size: 28px;
        color: #0f172a !important;
        margin: 0;
    }
    .page-sub {
        color: #64748b !important;
        font-size: 14px;
        margin-top: 2px;
        margin-bottom: 22px;
    }

    /* ---- Cards ---- */
    .card {
        background: #ffffff;
        border: 1px solid #e5e9f0;
        border-radius: 14px;
        padding: 24px 26px;
        box-shadow: 0 1px 3px rgba(15,23,42,0.04);
        margin-bottom: 18px;
    }
    .card-label {
        font-family: 'Manrope', sans-serif;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        color: #0d9488 !important;
        margin-bottom: 14px;
    }

    /* ---- Stat tiles (dashboard) ---- */
    .stat-tile {
        background: #ffffff;
        border: 1px solid #e5e9f0;
        border-radius: 14px;
        padding: 20px 22px;
        text-align: left;
    }
    .stat-num {
        font-family: 'Manrope', sans-serif;
        font-size: 30px;
        font-weight: 800;
        color: #0f172a !important;
    }
    .stat-label {
        font-size: 12.5px;
        color: #64748b !important;
        margin-top: 2px;
    }

    /* ---- Buttons ---- */
    div.stButton > button {
        background: #0d9488;
        color: #ffffff !important;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        font-size: 14.5px;
        padding: 11px 0;
        transition: background 0.15s ease, transform 0.08s ease;
    }
    div.stButton > button:hover { background: #0b7a70; }
    div.stButton > button:active { transform: scale(0.99); }

    /* ---- File uploader ---- */
    [data-testid="stFileUploaderDropzone"] {
        background: #f8fafc !important;
        border: 1.5px dashed #cbd5e1 !important;
        border-radius: 10px !important;
    }

    /* ---- Text areas ---- */
    .stTextArea textarea {
        background: #f8fafc !important;
        border: 1px solid #e2e8f0 !important;
        border-radius: 8px !important;
        color: #0f172a !important;
    }
    .stTextArea textarea:focus { border-color: #0d9488 !important; }

    /* ---- Result elements ---- */
    .result-headline {
        font-family: 'Manrope', sans-serif;
        font-size: 22px;
        font-weight: 800;
        color: #0f172a !important;
        margin: 0 0 4px;
    }
    .confidence-badge {
        display: inline-block;
        background: #ecfdf5;
        color: #0d9488 !important;
        border: 1px solid #a7f3d0;
        border-radius: 999px;
        padding: 4px 12px;
        font-size: 12.5px;
        font-weight: 700;
    }

    .progress-track {
        background: #eef1f6;
        border-radius: 999px;
        height: 10px;
        width: 100%;
        overflow: hidden;
        margin-top: 6px;
    }
    .progress-fill {
        height: 100%;
        border-radius: 999px;
        background: linear-gradient(90deg, #0d9488, #14b8a6);
    }

    .chip {
        display: inline-block;
        padding: 5px 13px;
        margin: 3px 5px 3px 0;
        border-radius: 999px;
        font-size: 12.5px;
        font-weight: 600;
        background: #f0fdfa;
        color: #0d9488 !important;
        border: 1px solid #ccfbf1;
    }

    .section-label {
        font-size: 11.5px;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #64748b !important;
        margin: 4px 0 10px;
    }

    hr { border-color: #e5e9f0; }
</style>
""", unsafe_allow_html=True)


# ============================================================
# Sidebar navigation
# ============================================================
with st.sidebar:
    st.markdown("""
    <div class="sidebar-brand">
        <div class="sidebar-brand-icon">🧭</div>
        <div>
            <div class="sidebar-brand-text">TalentLens</div>
            <div class="sidebar-brand-sub">Resume Intelligence Suite</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    page = st.radio(
        "Navigation",
        ["🏠 Dashboard", "📂 Predict Category", "📊 Score Resume", "💬 HR Assistant"],
        label_visibility="collapsed",
    )

    st.markdown("<hr>", unsafe_allow_html=True)
    st.caption("Powered by LangChain + Mistral")
    st.caption("ML · NLP · RAG · FastAPI")


def progress_bar(pct: float, color_ok=True):
    pct = max(0, min(100, pct))
    st.markdown(f"""
    <div class="progress-track">
        <div class="progress-fill" style="width:{pct}%;"></div>
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# Page: Dashboard
# ============================================================
if page == "🏠 Dashboard":
    st.markdown('<div class="page-header"><p class="page-title">Dashboard</p></div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">An end-to-end AI pipeline for screening resumes and answering HR questions.</div>', unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("""
        <div class="stat-tile">
            <div class="stat-num">5</div>
            <div class="stat-label">Job categories classified</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown("""
        <div class="stat-tile">
            <div class="stat-num">40+</div>
            <div class="stat-label">Skills recognized by NLP scoring</div>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown("""
        <div class="stat-tile">
            <div class="stat-num">RAG</div>
            <div class="stat-label">HR chatbot grounded in policy docs</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div class="card">
        <div class="card-label">How it works</div>
        <p style="color:#334155; font-size:14.5px; line-height:1.7; margin:0;">
        1. <b>Predict Category</b> — upload a resume PDF and the trained ML classifier
        predicts the most likely job category with a confidence score.<br>
        2. <b>Score Resume</b> — upload a resume PDF and paste a job description to see
        skill overlap, similarity score, and an overall resume quality score.<br>
        3. <b>HR Assistant</b> — ask questions about recruitment, onboarding, leave, or
        performance policy. Answers are retrieved from your company's HR documents (RAG),
        not guessed from general knowledge.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.info("Use the navigation on the left to get started.", icon="👈")


# ============================================================
# Page: Predict Category
# ============================================================
elif page == "📂 Predict Category":
    st.markdown('<div class="page-header"><p class="page-title">Predict Job Category</p></div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Upload a resume PDF to classify it into a job category using the trained ML model.</div>', unsafe_allow_html=True)

    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-label">Upload Resume</div>', unsafe_allow_html=True)
    pdf_file_1 = st.file_uploader("Resume PDF", type=["pdf"], key="pdf1", label_visibility="collapsed")
    run_predict = st.button("Predict Category", type="primary", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    if run_predict:
        if pdf_file_1 is None:
            st.warning("Upload a resume PDF first.")
        else:
            with st.spinner("Reading resume and running the classifier..."):
                try:
                    files = {"file": (pdf_file_1.name, pdf_file_1.getvalue(), "application/pdf")}
                    res = requests.post(f"{API_URL}/predict-category-pdf", files=files)
                    res.raise_for_status()
                    data = res.json()

                    st.markdown('<div class="card">', unsafe_allow_html=True)
                    st.markdown(f'<div class="result-headline">{data["predicted_category"]}</div>', unsafe_allow_html=True)
                    conf_pct = data["confidence"] * 100
                    st.markdown(f'<span class="confidence-badge">Confidence: {conf_pct:.1f}%</span>', unsafe_allow_html=True)
                    progress_bar(conf_pct)
                    st.markdown('</div>', unsafe_allow_html=True)

                    with st.expander("📄 Extracted text preview"):
                        st.write(data["extracted_text_preview"] + "...")
                except requests.exceptions.HTTPError as e:
                    st.error(f"Error: {e.response.json().get('detail', str(e))}")
                except Exception as e:
                    st.error(f"Error reaching backend: {e}")


# ============================================================
# Page: Score Resume
# ============================================================
elif page == "📊 Score Resume":
    st.markdown('<div class="page-header"><p class="page-title">Score Resume Against Job Description</p></div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">See skill overlap, similarity, and overall resume quality.</div>', unsafe_allow_html=True)

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="card-label">Resume</div>', unsafe_allow_html=True)
        pdf_file_2 = st.file_uploader("Resume PDF", type=["pdf"], key="pdf2", label_visibility="collapsed")
        st.markdown('</div>', unsafe_allow_html=True)
    with col_b:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="card-label">Job Description</div>', unsafe_allow_html=True)
        jd_text = st.text_area("JD", height=160, key="jd", label_visibility="collapsed",
                                placeholder="Paste the job description here...")
        st.markdown('</div>', unsafe_allow_html=True)

    run_score = st.button("Score Resume", type="primary", use_container_width=True)

    if run_score:
        if pdf_file_2 is None or not jd_text.strip():
            st.warning("Upload a resume PDF and fill in the job description.")
        else:
            with st.spinner("Analyzing resume against job description..."):
                try:
                    files = {"file": (pdf_file_2.name, pdf_file_2.getvalue(), "application/pdf")}
                    data_payload = {"job_description": jd_text}
                    res = requests.post(f"{API_URL}/score-resume-pdf", files=files, data=data_payload)
                    res.raise_for_status()
                    data = res.json()

                    st.markdown("<br>", unsafe_allow_html=True)
                    c1, c2 = st.columns(2)
                    with c1:
                        st.markdown('<div class="card">', unsafe_allow_html=True)
                        st.markdown('<div class="card-label">JD Similarity</div>', unsafe_allow_html=True)
                        sim_pct = data["jd_similarity_score"] * 100
                        st.markdown(f'<div class="result-headline">{sim_pct:.1f}%</div>', unsafe_allow_html=True)
                        progress_bar(sim_pct)
                        st.markdown('</div>', unsafe_allow_html=True)
                    with c2:
                        st.markdown('<div class="card">', unsafe_allow_html=True)
                        st.markdown('<div class="card-label">Resume Quality</div>', unsafe_allow_html=True)
                        qual_pct = data["resume_quality_score"] * 100
                        st.markdown(f'<div class="result-headline">{qual_pct:.1f}%</div>', unsafe_allow_html=True)
                        progress_bar(qual_pct)
                        st.markdown('</div>', unsafe_allow_html=True)

                    st.markdown('<div class="card">', unsafe_allow_html=True)
                    st.markdown('<div class="card-label">Skills Found</div>', unsafe_allow_html=True)
                    if data["skills_found"]:
                        st.markdown("".join(f'<span class="chip">{s}</span>' for s in data["skills_found"]), unsafe_allow_html=True)
                    else:
                        st.caption("No recognized skills found.")
                    st.markdown('</div>', unsafe_allow_html=True)

                    with st.expander("📄 Extracted text preview"):
                        st.write(data["extracted_text_preview"] + "...")
                except requests.exceptions.HTTPError as e:
                    st.error(f"Error: {e.response.json().get('detail', str(e))}")
                except Exception as e:
                    st.error(f"Error reaching backend: {e}")


# ============================================================
# Page: HR Assistant (RAG chatbot)
# ============================================================
elif page == "💬 HR Assistant":
    st.markdown('<div class="page-header"><p class="page-title">HR Assistant</p></div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Ask about recruitment, onboarding, leave, or performance policy. Answers are grounded in your HR documents (RAG).</div>', unsafe_allow_html=True)

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    chat_container = st.container()
    with chat_container:
        for role, msg in st.session_state.chat_history:
            with st.chat_message(role):
                st.write(msg)

    user_msg = st.chat_input("Ask about recruitment policy, onboarding, leave, etc.")
    if user_msg:
        st.session_state.chat_history.append(("user", user_msg))
        with chat_container:
            with st.chat_message("user"):
                st.write(user_msg)

        try:
            res = requests.post(f"{API_URL}/chat", json={"message": user_msg})
            res.raise_for_status()
            reply = res.json()["reply"]
        except Exception as e:
            reply = f"Error reaching backend: {e}"

        st.session_state.chat_history.append(("assistant", reply))
        with chat_container:
            with st.chat_message("assistant"):
                st.write(reply)