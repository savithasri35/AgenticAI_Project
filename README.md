# SkillBridge AI

A full-stack AI-powered career guidance platform that analyzes resumes, detects skill gaps against target roles, and generates personalized learning roadmaps.

## Features
- Student registration/login (JWT auth)
- Resume upload (PDF/DOCX) and NLP skill extraction
- Career role selection and skill gap analysis
- Personalized learning roadmap with progress tracking
- Course and project recommendations
- Skill quiz and history
- Downloadable PDF career report
- Modern React + Tailwind dashboard

## Tech Stack
- Frontend: React (Vite), Tailwind CSS, React Router, Axios, Recharts, Lucide React
- Backend: Python Flask, Flask-CORS, SQLAlchemy, JWT
- Database: SQLite
- AI/NLP: spaCy (optional) + rule-based/TF-IDF matching via scikit-learn utilities
- Resume parsing: PyMuPDF, python-docx
- Reports: ReportLab

## Project Structure
```text
skillbridge-ai/
  frontend/        # React + Vite app
  backend/         # Flask API
    app/
      models/
      routes/
      services/
      utils/
    app.py
    requirements.txt
  database/        # SQLite DB and uploads (created at runtime)
  tests/           # Backend tests
  README.md
  .env.example
```

## Prerequisites
- Python 3.10+ (recommended)
- Node.js 18+ and npm (for frontend)

## Backend Setup (Windows PowerShell)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
# Optional (better NLP tokenization):
# python -m spacy download en_core_web_sm
python app.py
```
Backend runs at `http://localhost:5000`.

## Frontend Setup
```powershell
cd frontend
npm install
npm run dev
```
Frontend runs at `http://localhost:5173`.

## Run in VS Code
1. Open the `OpenCodeProject` folder in VS Code.
2. Open two terminals.
3. Terminal 1: run backend commands above.
4. Terminal 2: run frontend commands above.
5. Visit `http://localhost:5173`.

## Tests
From the project root (with backend venv activated or using its python):
```powershell
cd backend
.\.venv\Scripts\Activate.ps1
cd ..
python -m pytest -q tests
```

## Notes
- Uses only free/open-source libraries. No paid AI API keys required.
- Skill match percentage is based on selected role skill requirements only (not a hiring prediction).
- Course links are curated static links (no fake generation).
- Uploaded resumes are stored locally in `database/uploads/`.
