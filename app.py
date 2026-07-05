"""
Module 6: Model Deployment (Basic) -- Backend Integration
--------------------------------------------------------------
FastAPI backend that ties every module together into one API:

  POST /predict-category   -> Module 2 (ML classifier)
  POST /score-resume        -> Module 3 (NLP skill extraction + similarity)
  POST /chat                 -> Module 4 + 5 (LLM chatbot + RAG)
  GET  /                      -> health check

Run:
    uvicorn app:app --reload
Then open http://127.0.0.1:8000/docs for interactive API docs.
"""

import os
import sys
from dotenv import load_dotenv

load_dotenv()

sys.path.append(os.path.join(os.path.dirname(__file__), "src"))

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
import joblib

from nlp_scoring import extract_skills, resume_jd_similarity, resume_quality_score  # noqa: E402
from rag_chatbot import RAGChatbot  # noqa: E402
from preprocessing import clean_text  # noqa: E402
from pdf_utils import extract_text_from_pdf  # noqa: E402

app = FastAPI(title="Intelligent Resume Screening & HR Assistant")

MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")
MODEL_PATH = os.path.join(MODEL_DIR, "resume_classifier.pkl")
VECTORIZER_PATH = os.path.join(MODEL_DIR, "tfidf_vectorizer.pkl")

model = None
vectorizer = None
chatbot = None


@app.on_event("startup")
def load_resources():
    global model, vectorizer, chatbot

    if os.path.exists(MODEL_PATH) and os.path.exists(VECTORIZER_PATH):
        model = joblib.load(MODEL_PATH)
        vectorizer = joblib.load(VECTORIZER_PATH)
        print("Loaded ML classifier + vectorizer.")
    else:
        print("WARNING: no trained model found. Run `python src/train_model.py` first.")

    chatbot = RAGChatbot()
    print("RAG chatbot ready.")


# ---------- Request schemas (text-based) ----------
class ResumeRequest(BaseModel):
    resume_text: str


class ScoreRequest(BaseModel):
    resume_text: str
    job_description: str


class ChatRequest(BaseModel):
    message: str
    candidate_context: str = ""


# ---------- Shared helper ----------
def _read_pdf_or_raise(file_bytes: bytes) -> str:
    text = extract_text_from_pdf(file_bytes)
    if not text.strip():
        raise HTTPException(
            status_code=400,
            detail="Could not extract text from this PDF. It may be a scanned image "
                   "with no text layer -- try a text-based PDF export instead.",
        )
    return text


# ---------- Health check ----------
@app.get("/")
def root():
    return {"status": "ok", "message": "Resume Screening & HR Assistant API is running"}


# ---------- Text-based endpoints ----------
@app.post("/predict-category")
def predict_category(req: ResumeRequest):
    if model is None or vectorizer is None:
        raise HTTPException(status_code=503, detail="Model not loaded. Run train_model.py first.")

    cleaned = clean_text(req.resume_text)
    X = vectorizer.transform([cleaned])
    pred = model.predict(X)[0]
    proba = model.predict_proba(X)[0]
    confidence = float(max(proba))
    return {"predicted_category": pred, "confidence": round(confidence, 3)}


@app.post("/score-resume")
def score_resume(req: ScoreRequest):
    skills_found = extract_skills(req.resume_text)
    similarity = resume_jd_similarity(req.resume_text, req.job_description)
    quality = resume_quality_score(req.resume_text, skills_found)
    return {
        "skills_found": skills_found,
        "jd_similarity_score": round(similarity, 3),
        "resume_quality_score": round(quality, 3),
    }


# ---------- PDF-based endpoints ----------
@app.post("/predict-category-pdf")
async def predict_category_pdf(file: UploadFile = File(...)):
    if model is None or vectorizer is None:
        raise HTTPException(status_code=503, detail="Model not loaded. Run train_model.py first.")

    file_bytes = await file.read()
    text = _read_pdf_or_raise(file_bytes)

    cleaned = clean_text(text)
    X = vectorizer.transform([cleaned])
    pred = model.predict(X)[0]
    proba = model.predict_proba(X)[0]
    confidence = float(max(proba))
    return {
        "extracted_text_preview": text[:400],
        "predicted_category": pred,
        "confidence": round(confidence, 3),
    }


@app.post("/score-resume-pdf")
async def score_resume_pdf(file: UploadFile = File(...), job_description: str = Form(...)):
    file_bytes = await file.read()
    text = _read_pdf_or_raise(file_bytes)

    skills_found = extract_skills(text)
    similarity = resume_jd_similarity(text, job_description)
    quality = resume_quality_score(text, skills_found)
    return {
        "extracted_text_preview": text[:400],
        "skills_found": skills_found,
        "jd_similarity_score": round(similarity, 3),
        "resume_quality_score": round(quality, 3),
    }


# ---------- Chatbot ----------
@app.post("/chat")
def chat(req: ChatRequest):
    if chatbot is None:
        raise HTTPException(status_code=503, detail="Chatbot not initialized yet.")
    reply = chatbot.chat(req.message, req.candidate_context)
    return {"reply": reply}
