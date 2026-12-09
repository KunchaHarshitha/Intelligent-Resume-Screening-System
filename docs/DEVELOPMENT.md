# Development guide

## Requirements

- Docker Desktop for the full stack, or Python 3.12 and Node.js 22 for local development.
- A modern browser. No GPU is required for the baseline TF-IDF matcher.

## Local API

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:JWT_SECRET = "use-a-long-random-development-secret"
$env:UPLOAD_DIR = "..\private_uploads"
$env:PYTHONPATH = (Resolve-Path ..).Path
uvicorn app.main:app --reload
```

The default local database is SQLite. The first registered account is a recruiter. Use the interactive API at `/docs` or the frontend.

Keep this terminal open while using the app. If the browser says `Failed to fetch`, confirm the API is running at http://localhost:8000 and the frontend at http://localhost:5173. From the project root, `backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt` installs the API dependencies if needed.

## Local frontend

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. The frontend expects the API at http://localhost:8000.

## Sample data

See `dataset/job_descriptions/data_analyst.json` and `dataset/sample_resumes/README.md`. Create a job from that sample and upload synthetic resumes you create yourself. Never commit real candidate resumes.
