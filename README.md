# Intelligent Resume Screening & HR Assistant

An end-to-end AI/ML system that chains together every module of the AI/ML
internship learning plan into a single working product:

```
Data Handling → ML Classification → NLP Scoring → LLM Chatbot → RAG → Backend API
```

## What it does

1. **Predicts a resume's job category** (Data Scientist, Web Developer, HR,
   Business Analyst, Software Engineer) using a tuned ML classifier.
2. **Scores a resume against a job description** — extracts recognizable
   skills, computes a similarity score, and a resume quality score.
3. **Answers HR questions via a chatbot** that retrieves relevant company
   policy text before answering (RAG), instead of guessing from general
   knowledge.

All three are exposed through one FastAPI backend and one Streamlit frontend.

## Module → Code mapping

| Module | Where it lives |
|---|---|
| 1. Data Handling & Preprocessing | `data/generate_synthetic_data.py`, `src/preprocessing.py` |
| 2. Machine Learning Foundations | `src/train_model.py` (GridSearchCV tuning + metrics) |
| 3. NLP | `src/nlp_scoring.py` (skill extraction, TF-IDF similarity) |
| 4. LLMs / Prompt Engineering | `src/rag_chatbot.py` (ChatMistralAI + prompt template) |
| 5. AI Application Development | `src/rag_chatbot.py` (RAG retrieval), `app.py` (`/chat`) |
| 6. Model Deployment | `app.py` (FastAPI), `frontend_streamlit.py` (UI) |

## Setup

```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add your Mistral API key:
```
MISTRAL_API_KEY=your_actual_key
```

## Run order

**1. Generate the sample dataset** (or replace with a real resume dataset later):
```bash
python data/generate_synthetic_data.py
```

**2. Train and tune the ML classifier:**
```bash
python src/train_model.py
```
This prints cross-validated tuning results, test-set accuracy/precision/recall/F1,
and a confusion matrix, then saves the model to `models/`.

**3. Start the backend:**
```bash
uvicorn app:app --reload
```
Visit `http://127.0.0.1:8000/docs` for interactive API docs.

**4. Start the frontend** (in a second terminal, same venv):
```bash
streamlit run frontend_streamlit.py
```

## API endpoints

| Method | Path | Purpose |
|---|---|---|
| POST | `/predict-category` | ML classification of a resume |
| POST | `/score-resume` | NLP skill match + similarity + quality score |
| POST | `/chat` | RAG-powered HR chatbot |

## Swapping in a real dataset

Replace `data/resumes.csv` with any CSV that has `resume_text` and `category`
columns (e.g. Kaggle's "Resume Dataset"), then re-run `train_model.py`. No
other code changes needed.

## Extending the RAG knowledge base

Drop more `.txt` files into `knowledge_base/` (job descriptions, employee
handbooks, FAQs) — `rag_chatbot.py` automatically picks up and indexes every
`.txt` file in that folder, chunked on blank lines.

## Deploying

- **Backend:** any host that runs FastAPI/uvicorn (Render, Railway, a VM, etc.)
- **Frontend:** Streamlit Community Cloud — just update `API_URL` in
  `frontend_streamlit.py` to your deployed backend's URL instead of localhost.
