# AI Resume Analyzer

A Flask app that compares a PDF or DOCX resume against a job description, calculates an ATS-style skill match score, generates review feedback, and exports a PDF report.

## Features

- PDF and DOCX resume parsing
- Job-description skill matching
- ATS score with matched and missing skills
- Gemini-powered feedback when `GEMINI_API_KEY` is configured
- Local fallback feedback when no API key is available
- Downloadable PDF analysis report

## Setup

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `GEMINI_API_KEY` in `.env` if you want live Gemini feedback. The app still works without it by using local feedback.

## Run

```powershell
.venv\Scripts\python.exe app.py
```

Open `http://127.0.0.1:5000`.

## Configuration

Environment variables:

- `SECRET_KEY`: Flask secret key
- `GEMINI_API_KEY`: optional Gemini API key
- `GEMINI_MODEL`: optional Gemini model name, defaults to `gemini-2.5-flash`
- `UPLOAD_FOLDER`: defaults to `uploads`
- `REPORT_FOLDER`: defaults to `reports`
- `HOST`: defaults to `127.0.0.1`
- `PORT`: defaults to `5000`
- `FLASK_DEBUG`: set to `1` to enable Flask debug mode
