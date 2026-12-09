# Testing and evaluation plan

Do not treat a successful upload or a high score as proof of model quality. Build a labelled synthetic or consented dataset and evaluate extraction and ranking separately.

| Area | Measure | Suggested method |
|---|---|---|
| Parsing | Field accuracy | Compare detected name, email, skills, education, experience with reviewed labels |
| Skill extraction | Precision, recall, F1 | Per-skill and aggregate score against labelled annotations |
| Matching | Precision/recall | Compare shortlisted candidates to recruiter relevance labels |
| Ranking | NDCG, Precision@K | Evaluate ordering against independent relevance judgments |
| Reliability | Rejection accuracy | Test corrupt, encrypted, empty, oversized, wrong-type, duplicate, and over-page-limit documents |
| Performance | Time per resume | Record median and p95 over batches up to 20 files |
| Security | Access control | Verify one recruiter cannot read another recruiter's jobs or candidates |
| Fairness | Group impact | Only with lawful, consented evaluation data; inspect outcomes and investigate disparities |

## Manual acceptance checklist

- Register, sign in, and verify invalid credentials are rejected.
- Create, edit, list, and delete jobs with boundary values.
- Upload valid text PDF/DOCX and check extracted evidence.
- Check duplicate, mislabeled, encrypted, corrupt, small/large, and excessive-page files produce clear errors.
- Confirm candidate ranking is descending; filters and search return expected results.
- Export CSV and PDF and inspect the downloaded files.
- Verify records are private to their recruiter account.
- Confirm deletion removes resume files and database records.

The repository provides the application scaffold; execute this checklist and record results on the target environment before claiming acceptance.
