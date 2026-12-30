# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2026-12-30

### Added

- **Open-Source Governance**: Added `LICENSE` (MIT), `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md` (Contributor Covenant v2.1), and `CHANGELOG.md`.
- **GitHub Community Templates**: Added structured YAML issue forms (`.github/ISSUE_TEMPLATE/bug_report.yml`, `feature_request.yml`, `config.yml`) and `.github/PULL_REQUEST_TEMPLATE.md`.
- **Dependabot Automation**: Added `.github/dependabot.yml` with weekly updates for `pip`, `github-actions`, `terraform` (both `/terraform` and `/terraform/ticketdesk-terraform`), and `docker`.
- **PR & Push CI Workflow**: Added `.github/workflows/ci.yml` covering Python syntax compilation, `ruff` linting, isolated `pytest` runs, Terraform formatting/validation, `bandit` static security scanning, and `pip-audit` dependency auditing without requiring AWS credentials.
- **Environment & Docker Tooling**: Added `.env.example` with safe placeholder values aligned with `app/config.py`, and `.dockerignore` for leaner, cleaner container builds.
- **Expanded Automated Test Suite**: Added isolated in-memory SQLite fixtures (`tests/conftest.py`) and comprehensive tests covering configuration resolution, health probes, ticket CRUD/filtering, threaded comments, attachment presign endpoints, mocked S3 service behavior, and dashboard analytics.
- **Documentation**: Overhauled `README.md` with badges, Mermaid architecture diagram matching deployed Terraform infrastructure, quick start & Docker instructions, API reference table, and maintainer roadmap.

### Changed

- **CI/CD Least-Privilege Hardening**: Updated `.github/workflows/deploy.yml` to default to `permissions: contents: read` at the workflow level and scope `id-token: write` strictly to the `build-and-deploy` job.
- **Repository Hygiene**: Tightened `.gitignore` to cover `*.tfstate*`, `.terraform/`, virtualenvs (`env/`, `ENV/`), and `.env` while keeping `.env.example` tracked.

### Security

- Established private vulnerability reporting instructions via GitHub Security Advisories in `SECURITY.md`.
- Added automated static analysis (`bandit`) and dependency vulnerability auditing (`pip-audit`) in CI.

## [1.0.0] - 2026-08-16

### Added

- **FastAPI Backend API (`app/`)**:
  - Ticket CRUD and multi-field filtering (`status`, `priority`, `category`) via `/api/tickets`.
  - Threaded comments via `/api/tickets/{ticket_id}/comments`.
  - Direct-to-S3 browser upload presigned `PUT` URLs and attachment metadata via `/api/attachments/presigned-url` and `/api/tickets/{ticket_id}/attachments/presign`.
  - Aggregated dashboard metrics via `/api/dashboard/stats`.
  - Database-backed ALB health probe at `/health` and `/api/health`.
  - Pydantic v2 `BaseSettings` configuration supporting `DATABASE_URL`, individual `DB_*` settings, local SQLite fallback, `ATTACHMENTS_BUCKET` / `AWS_S3_BUCKET_NAME`, and configurable CORS origins.
- **Database Layer (`alembic/`, `app/models.py`)**:
  - SQLAlchemy ORM models (`Ticket`, `Comment`, `Attachment`) with UUID primary keys and cascading deletes.
  - Initial Alembic schema migration (`001_initial_schema.py`).
- **Frontend SPA (`frontend/index.html`)**:
  - Single-page web UI styled with Tailwind CSS, served both locally by FastAPI and via S3 + CloudFront in production.
- **Multi-Stage Container (`Dockerfile`)**:
  - `python:3.10-slim` builder/runtime image running as the non-root `ticketdesk` user on port `8000`.
- **Terraform AWS Infrastructure (`terraform/`)**:
  - Custom VPC (`10.0.0.0/16`) with public and private subnets across two AZs, Internet Gateway, and NAT Gateway.
  - Application Load Balancer (`ALB`) routing traffic to private **ECS Fargate** service with CloudWatch Logs.
  - Private **RDS PostgreSQL 15** instance with encrypted storage and credentials stored in **AWS Secrets Manager**.
  - **SSM Parameter Store** entries for runtime configuration.
  - **S3** buckets for frontend hosting (private with CloudFront **OAC**) and attachments (CORS + AES-256 encryption).
  - **CloudFront** distribution unifying frontend assets and `/api/*` ALB routing.
  - Event-driven **AWS Lambda** (`python3.10`) thumbnail generator triggered by S3 `ObjectCreated` events under `attachments/`.
  - **GitHub Actions OIDC** IAM provider and role (`terraform/oidc.tf`) for secretless deployments.
- **Production CI/CD Pipeline (`.github/workflows/deploy.yml`)**:
  - Unit tests (`pytest`), secret scanning (TruffleHog), Docker build & ECR push, ECS Fargate task deployment via AWS OIDC, and CloudFront health smoke test.

[1.1.0]: https://github.com/Pratham-Bajpai1/TicketDesk/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/Pratham-Bajpai1/TicketDesk/releases/tag/v1.0.0
