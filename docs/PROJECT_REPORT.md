# Project report: Intelligent Resume Screening and Candidate Ranking System

## Abstract

This project implements a recruiter-facing application that extracts text from PDF and DOCX resumes, identifies job-related evidence, compares candidate profiles against structured job requirements, and ranks candidates with an explainable weighted score. The system is intended to reduce repetitive initial review while leaving hiring decisions with people.

## Problem and objectives

Manual resume review is slow and can be inconsistent across large applicant pools. The prototype provides secure upload, structured role management, candidate search, an explainable matching score, and screening exports. It excludes protected characteristics from ranking.

## Architecture

React/Vite presents the recruiter workspace. FastAPI validates requests, authenticates users using bcrypt and JWT, and enforces recruiter ownership. SQLAlchemy stores users, jobs, resume metadata, screening results, and audit events in PostgreSQL (SQLite for local use). Private resume files live in a separate mounted storage volume. The AI engine extracts text, parses basic profile fields, detects skills from a transparent vocabulary, and calculates match components.

## Method

For a resume and job, skill coverage is the fraction of required skills detected. Text relevance is TF-IDF cosine similarity over resume text and the job description. Experience is capped at 100% of the requested years. Education is a simple text-evidence check. The total is `0.40K + 0.30M + 0.20E + 0.10Q`; each term is normalized to 0–100. The UI and API expose component scores, matched skills, missing skills, and a plain-language explanation.

## Security and fairness

The application hashes passwords, issues expiring tokens, scopes records to their owner, validates content signatures and file limits, stores uploads under random names, detects duplicate content with SHA-256, and does not expose resume file paths. Age, gender, caste, religion, photos, and similar protected attributes are not scoring inputs. Parsing is heuristic and may be inaccurate; human review remains necessary.

## Limitations and future work

Scanned PDFs currently need an OCR adapter. Skill vocabulary and regular-expression extraction need broader domain coverage. TF-IDF is lexical and does not understand meaning reliably; optional sentence embeddings can improve semantic matching after evaluation. Add labelled validation data, ranking-quality measurements, database migrations, deletion workflows, accessibility review, and production security controls before real deployment.

## Conclusion

The prototype demonstrates a complete recruiter workflow from job creation through resume screening, ranking, explanation, and export. Its scores are a transparent triage aid and require validation before operational use.
