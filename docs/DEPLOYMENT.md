# Deployment notes

The included Compose stack runs the API, frontend, and PostgreSQL. Set a unique secret in `.env`; the sample database password must also be replaced before exposing the service. Keep the upload volume private and backed up according to policy. Put a TLS reverse proxy in front of both web services for production and set the allowed frontend origin to the deployed URL.

Before real candidate data is used, add database migrations, rate limiting, malware scanning, monitored backups, account recovery, retention and deletion controls, observability, and a security review. Restrict API docs if appropriate. Uploaded resumes are private files; no endpoint exposes the stored file directly. Delete jobs to remove their associated resume files and records.

`docker compose up --build` is the development deployment. It is not a hardened production deployment.
