# Intelligent Resume Screening System

A runnable B.Tech final-year project starter for recruiter-led resume screening. It includes a React dashboard, FastAPI API, secure upload validation, PDF/DOCX text extraction, explainable skill and semantic matching, ranking, CSV/PDF exports, and Docker Compose deployment.

## Quick start (Docker)

1. Copy `.env.example` to `.env` and set a private `JWT_SECRET`.
2. Run `docker compose up --build` from this folder.
3. Open http://localhost:5173. Register a recruiter account, create a job, and upload PDF/DOCX resumes.

The API documentation is at http://localhost:8000/docs. Local development instructions are in [`docs/DEVELOPMENT.md`](docs/DEVELOPMENT.md).

## What the scoring means

The score uses the supplied weighted formula: required skill coverage (40%), text similarity (30%), experience match (20%), and education evidence (10%). The API returns each component, matched and missing skills, and parsed evidence. It is a decision-support aid, not a hiring decision. Protected characteristics are not used. Recruiters must review the original resume and make final decisions.

The default semantic component uses TF-IDF cosine similarity so it works without downloading a model. An optional Sentence Transformers adapter is provided. Tune weights and validate parsing and ranking against a labelled, representative dataset before real use.

## Implemented modules

- Recruiter registration/login with bcrypt password hashes and JWT authentication.
- Job create, list, edit and delete with input limits.
- Multi-file PDF/DOCX upload (up to 20 files; 10 KB–5 MB each; up to 10 PDF pages), content checks, per-job SHA-256 duplicate detection, randomized private storage names, and cleanup of rejected uploads. A resume can be screened for multiple jobs.
- PDF/DOCX extraction, basic skill/entity extraction, matching, filters, candidate detail, and screening history.
- CSV and PDF screening exports.
- Admin role support at the data/API layer; first account is recruiter. Promote an account by setting its role to `admin` in the database.
- PostgreSQL in Docker; SQLite is available for lightweight local development.

## Current boundaries

OCR is an integration point, not bundled: scanned PDFs are reported as unreadable and need Tesseract plus an OCR adapter. This starter does not claim validated ML accuracy, production-grade tenant isolation, or legal compliance. Configure HTTPS, retention/deletion policies, backups, secrets, access logging, malware scanning, and fairness review before deployment with real candidate data.

See [`docs/PROJECT_REPORT.md`](docs/PROJECT_REPORT.md), [`docs/TESTING_AND_EVALUATION.md`](docs/TESTING_AND_EVALUATION.md), and [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md) for final-year submission materials.
