# 🎯 AI Career Copilot

An end-to-end AI-powered career assistant for students: resume parsing, ATS
scoring, job-description matching, AI career coaching, learning roadmaps,
interview prep, cover-letter generation, and GitHub portfolio analysis —
built with **Streamlit + Google Gemini**.

---

## ✨ Features

| Module | What it does |
|---|---|
| **Resume Analysis** | Upload a PDF, extract text, detect sections, extract skills, view structured data |
| **ATS Score** | Transparent, weighted rubric scoring resume structure, skills, projects, experience, etc. |
| **JD Matching** | Compares your resume to a pasted job description using skill overlap + embedding-based semantic similarity |
| **Career Coach** | Gemini-generated strengths, weaknesses, and recommendations |
| **Learning Roadmap** | 30/60/90-day upskilling plan with topics, resources, and project ideas |
| **Interview Preparation** | Technical, behavioral, project-based, and follow-up interview questions |
| **Application Assistant** | Resume tips + a tailored, AI-generated cover letter |
| **GitHub Analyzer** | Analyzes a public GitHub profile: languages, top repos, portfolio suggestions |

---

## 🏗️ Architecture

The project follows a simple **layered architecture** — easy to explain,
easy to extend:

```
Presentation Layer   → Streamlit pages (pages/, main.py)
Business Layer       → Services (app/services/)      — all the logic
Domain Layer         → Pydantic models (app/models/)  — structured data contracts
Utility Layer        → Helpers (app/utils/)           — regex, text cleaning, parsing helpers
Data Layer           → Skills DB + prompt templates (data/, app/prompts/)
```

**Why this matters for an interview:** each layer has one job. Pages never
touch regexes or call Gemini directly — they call a service function and
render a Pydantic model. That means you can swap the ATS scoring rubric,
change the LLM provider, or redesign the UI without touching the other
layers.

### Resume Processing Pipeline

```
Upload PDF → Extract Text (pypdf) → Clean Text → Detect Sections
→ Parse into ResumeData → Compute Metrics → ATS Scoring / AI Modules
```

Every downstream module (ATS score, JD matching, career coach, etc.)
consumes the same structured `ResumeData` object — never raw text directly.
This is the same "extract once, reuse everywhere" pattern real data
pipelines use.

### Key techniques on display

- **Rule-based NLP parsing** — regex + section-header heuristics to turn
  unstructured resume text into structured data (`app/services/parser_service.py`)
- **Hybrid skill extraction** — curated skills database + alias mapping +
  spaCy `PhraseMatcher`, with a regex fallback if spaCy isn't available
  (`app/services/skill_service.py`)
- **Embedding-based semantic similarity** — Sentence-Transformers +
  cosine similarity to catch paraphrased skills a keyword match would miss
  (`app/services/semantic_matching_service.py`)
- **Prompt engineering with structured outputs** — every Gemini call is
  instructed to return strict JSON, which is parsed straight into a
  Pydantic model (`app/prompts/`, `app/services/gemini_service.py`)
- **Graceful degradation** — if Gemini/spaCy/sentence-transformers aren't
  reachable (e.g. no API key or no internet), the app falls back to
  simpler logic instead of crashing

---

## 📁 Folder Structure

```
AI_Career_Copilot/
├── main.py                     # Streamlit entry point (Home / resume upload)
├── requirements.txt
├── .env.example
│
├── app/
│   ├── models/                 # Pydantic domain models
│   ├── services/                # Business logic (one file per feature)
│   ├── prompts/                 # Gemini prompt templates
│   ├── utils/                   # Regex, text cleaning, helpers
│   └── config/settings.py       # Centralized env-var configuration
│
├── data/skills/skills_master.json   # Curated skills database
│
└── pages/                       # One Streamlit page per module
    ├── 1_Resume_Analysis.py
    ├── 2_JD_Matching.py
    ├── 3_Career_Coach.py
    ├── 4_Learning_Roadmap.py
    ├── 5_Interview_Preparation.py
    ├── 6_Application_Assistant.py
    └── 7_GitHub_Analyzer.py
```

---

## 🚀 Setup & Run Locally

```bash
# 1. Clone and enter the project
cd AI_Career_Copilot

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. (Optional but recommended) download the spaCy English model
python -m spacy download en_core_web_sm

# 5. Configure your API key
cp .env.example .env
# then edit .env and add your GEMINI_API_KEY
# (free key: https://aistudio.google.com/app/apikey)

# 6. Run the app
streamlit run main.py
```

The app will open at `http://localhost:8501`. Upload a PDF resume on the
Home page, then use the sidebar to navigate between modules.

> **Note:** If `GEMINI_API_KEY` isn't set, the Resume Analysis and JD
> Matching pages still work fully (they don't need an LLM). The AI-powered
> pages (Career Coach, Roadmap, Interview Prep, Application Assistant)
> will show a clear error asking you to add your key.

---

## ☁️ Deploying on Streamlit Cloud

1. Push this repo to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) and create a new app pointing at `main.py`.
3. In **App Settings → Secrets**, add:
   ```toml
   GEMINI_API_KEY = "your_key_here"
   ```
4. Deploy. No database or file storage is required — everything runs
   in-memory per session (see **Privacy** below).

---

## 🔒 Privacy

- No user authentication required.
- Resumes are processed **entirely in memory** for the duration of the
  Streamlit session (`st.session_state`) — nothing is written to disk or
  a database.
- Closing the tab / ending the session discards all uploaded data.

---

## 🎓 What This Project Demonstrates

- Python programming & object-oriented design
- Modular, layered software architecture
- Rule-based resume/text parsing
- Hybrid NLP (regex + spaCy PhraseMatcher)
- Semantic similarity with sentence embeddings
- LLM integration & prompt engineering (structured JSON outputs)
- REST API integration (GitHub API)
- Streamlit application development
- Clean separation of concerns for maintainability

---

## 🧪 Tech Stack

Python 3.11+ · Streamlit · Google Gemini API · spaCy · Sentence
Transformers · Scikit-learn · Pandas · NumPy · PyPDF · Pydantic
