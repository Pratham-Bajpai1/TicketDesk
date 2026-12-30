# TicketDesk

**Cloud-native IT Support Ticket Tracking System built with FastAPI, SQLAlchemy, Alembic, Terraform, and AWS ECS Fargate.**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![CI Checks](https://github.com/Pratham-Bajpai1/TicketDesk/actions/workflows/ci.yml/badge.svg)](https://github.com/Pratham-Bajpai1/TicketDesk/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Terraform](https://img.shields.io/badge/Terraform-%3E%3D1.5-7B42BC?logo=terraform&logoColor=white)](https://www.terraform.io/)
[![AWS](https://img.shields.io/badge/AWS-ECS%20%7C%20RDS%20%7C%20S3%20%7C%20CloudFront-FF9900?logo=amazonaws&logoColor=white)](https://aws.amazon.com/)
[![Release](https://img.shields.io/badge/Release-v1.1.0-brightgreen)](CHANGELOG.md)

---

## Overview

TicketDesk is an open-source, container-ready IT support ticket management system combining a RESTful **FastAPI** backend, an embedded single-page web UI, versioned **Alembic** database migrations, event-driven image thumbnailing on **AWS Lambda**, and full **Terraform** infrastructure deployed via secretless **GitHub Actions OIDC**.

### Key Features

- **Full Ticket Lifecycle Management**: Create, list, inspect, filter (by `status`, `priority`, `category`), and transition tickets (`OPEN` -> `IN_PROGRESS` -> `RESOLVED` -> `CLOSED`).
- **Threaded Discussions**: Chronological comments per ticket with cascading relational integrity.
- **Direct-to-S3 Attachments**: Generates SigV4 presigned `PUT` URLs via `boto3` (using IAM Task Roles in production) so clients upload directly to Amazon S3 without routing file bytes through the API container.
- **Serverless Thumbnail Pipeline**: S3 `ObjectCreated` notifications under `attachments/` trigger an AWS Lambda (`python3.10`) function using Pillow to generate `200x200` thumbnails under `thumbnails/`.
- **Dashboard Analytics**: Aggregated real-time ticket metrics grouped by status and priority.
- **Zero-Friction Local Dev**: Works out of the box with SQLite fallback when PostgreSQL variables are unset, and ships with a multi-stage, non-root `Dockerfile`.
- **Production Cloud Architecture**: Private VPC networking, RDS PostgreSQL 15 with Secrets Manager, CloudFront OAC, least-privilege IAM roles, and secretless OIDC deployments.

---

## Architecture

The architecture below reflects the Terraform infrastructure defined in [`terraform/`](terraform/) and the CI/CD pipeline in [`.github/workflows/`](.github/workflows/).

```mermaid
flowchart LR
    User["End User / Browser"]
    CF["Amazon CloudFront<br/>(HTTPS / CDN)"]

    subgraph AWS["AWS Region: ap-southeast-1 (VPC 10.0.0.0/16)"]
        subgraph Pub["Public Subnets (2 AZs)"]
            ALB["Application Load Balancer<br/>(/health, /api/*)"]
            NAT["NAT Gateway"]
        end

        subgraph Priv["Private Subnets (2 AZs)"]
            ECS["ECS Fargate Service<br/>(FastAPI / Uvicorn :8000)"]
            RDS[("RDS PostgreSQL 15<br/>(Encrypted)")]
        end

        S3FE[("S3 Frontend Bucket<br/>(Private + OAC)")]
        S3ATT[("S3 Attachments Bucket<br/>(AES-256 + CORS)")]
        Lambda["AWS Lambda (Python 3.10)<br/>Thumbnail Generator"]
        SM["AWS Secrets Manager<br/>(DB Credentials)"]
        SSM["SSM Parameter Store"]
        CW["CloudWatch Logs<br/>(/ecs/tkt-pb)"]
        ECR["Amazon ECR"]
    end

    GHA["GitHub Actions<br/>(OIDC Auth)"]

    User --> CF
    CF -->|"Default /* (OAC)"| S3FE
    CF -->|"/api/*"| ALB
    ALB --> ECS
    ECS --> RDS
    ECS --> SM
    ECS --> SSM
    ECS --> CW
    ECS -->|"Presigned PUT URL"| S3ATT
    User -.->|"Direct Upload (PUT)"| S3ATT
    S3ATT -->|"s3:ObjectCreated:*"| Lambda
    Lambda -->|"Write thumbnails/"| S3ATT
    ECS -.->|"Outbound via"| NAT

    GHA -->|"AssumeRoleWithWebIdentity"| ECR
    GHA -->|"Deploy Task Definition"| ECS
    GHA -->|"Smoke Test /api/health"| CF
```

---

## Repository Structure

```text
TicketDesk/
├── .github/
│   ├── ISSUE_TEMPLATE/          # Structured YAML bug/feature forms & config
│   ├── workflows/
│   │   ├── ci.yml               # Secretless PR & push checks (lint, tests, TF, security)
│   │   └── deploy.yml           # Production AWS OIDC CI/CD pipeline
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── dependabot.yml           # Weekly updates (pip, actions, docker, terraform)
├── alembic/                     # Database migrations (Alembic)
│   └── versions/
│       └── 001_initial_schema.py
├── app/
│   ├── main.py                  # FastAPI entrypoint, CORS, /health probes, SPA mount
│   ├── config.py                # Pydantic v2 BaseSettings configuration
│   ├── db.py                    # SQLAlchemy engine, sessionmaker, get_db dependency
│   ├── models.py                # ORM models (Ticket, Comment, Attachment)
│   ├── schemas.py               # Pydantic request/response schemas
│   ├── routers/                 # tickets, comments, attachments, dashboard
│   └── services/                # s3.py presigned URL helper
├── frontend/
│   └── index.html               # Single-page UI (Tailwind CSS)
├── terraform/
│   ├── oidc.tf                  # GitHub Actions OIDC provider & IAM role
│   └── ticketdesk-terraform/    # VPC, ALB, ECS, RDS, S3, CloudFront, Lambda, SSM
│       └── lambda_src/
│           └── handler.py       # S3-triggered image thumbnail generator
├── tests/                       # Isolated pytest unit & API tests (no AWS required)
├── .dockerignore
├── .env.example                 # Safe placeholder environment variables
├── Dockerfile                   # Multi-stage python:3.10-slim non-root image
├── alembic.ini
├── requirements.txt
├── CHANGELOG.md
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── LICENSE
└── SECURITY.md
```

---

## Quick Start (Local Development)

### 1. Clone and Set Up Virtual Environment

```bash
git clone https://github.com/Pratham-Bajpai1/TicketDesk.git
cd TicketDesk

python -m venv .venv

# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1

# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
```

By default, TicketDesk uses SQLite (`sqlite:///./ticketdesk.db`) when PostgreSQL parameters are not set. To connect to PostgreSQL, either set `DATABASE_URL` or provide `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, and `DB_PASSWORD`.

### 3. Apply Database Migrations (Alembic)

```bash
alembic upgrade head
```

*(Note: `Base.metadata.create_all()` also runs on application startup for convenience during local development.)*

### 4. Start the Server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

| Endpoint | URL |
| :--- | :--- |
| Web UI (SPA) | `http://localhost:8000/` |
| Interactive API Docs (Swagger) | `http://localhost:8000/docs` |
| ReDoc API Reference | `http://localhost:8000/redoc` |
| Health Probe | `http://localhost:8000/health` (or `/api/health`) |

### 5. Run with Docker

The multi-stage [`Dockerfile`](Dockerfile) builds a slim `python:3.10-slim` image and runs as the unprivileged `ticketdesk` user:

```bash
docker build -t ticketdesk:local .
docker run --rm -p 8000:8000 --env-file .env ticketdesk:local
```

---

## API Overview

| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` | `/health`, `/api/health` | Database connectivity health probe (`SELECT 1`) |
| `POST` | `/api/tickets` | Create a new support ticket |
| `GET` | `/api/tickets` | List tickets (filters: `status`, `priority`, `category`) |
| `GET` | `/api/tickets/{ticket_id}` | Fetch ticket details with comments and attachments |
| `PATCH` | `/api/tickets/{ticket_id}/status` | Update ticket workflow status |
| `POST` | `/api/tickets/{ticket_id}/comments` | Add a threaded comment to a ticket |
| `GET` | `/api/tickets/{ticket_id}/comments` | List comments chronologically |
| `POST` | `/api/attachments/presigned-url` | Generate an S3 presigned `PUT` URL & save metadata |
| `POST` | `/api/tickets/{ticket_id}/attachments/presign` | Alternative presigned `PUT` endpoint scoped by path |
| `GET` | `/api/attachments/{ticket_id}` | List attachment metadata for a ticket |
| `GET` | `/api/tickets/{ticket_id}/attachments` | Alternative attachment listing route |
| `GET` | `/api/dashboard/stats` | Aggregated ticket counts by status and priority |

---

## Testing & Code Quality

The test suite runs completely offline using an isolated in-memory SQLite database and mocked AWS S3 calls—no AWS credentials or PostgreSQL server are required.

```bash
pip install pytest httpx ruff bandit pip-audit

# Syntax check
python -m compileall -q app tests alembic terraform/ticketdesk-terraform/lambda_src

# Run tests
pytest -v

# Lint & security checks
ruff check app tests
bandit -r app -ll
pip-audit -r requirements.txt
```

---

## Infrastructure Deployment (Terraform + GitHub Actions OIDC)

1. **Bootstrap OIDC** ([`terraform/oidc.tf`](terraform/oidc.tf)): Creates the GitHub Actions OIDC identity provider and scoped IAM role (`tkt-<initials>-github-actions-role`). Store its output ARN in the repository secret `AWS_ROLE_TO_ASSUME`.
2. **Provision Application Infrastructure** ([`terraform/ticketdesk-terraform/`](terraform/ticketdesk-terraform/)):
   ```bash
   cd terraform/ticketdesk-terraform
   terraform init
   terraform plan -var-file="terraform.tfvars"
   terraform apply -var-file="terraform.tfvars"
   ```
   *(Ensure `lambda_thumbnail.zip` is packaged from `lambda_src/` before applying.)*
3. **Automated CI/CD**:
   - Pull requests and pushes trigger [`.github/workflows/ci.yml`](.github/workflows/ci.yml) (`contents: read` only) for linting, syntax checks, `pytest`, Terraform validation, `bandit`, and `pip-audit`.
   - Pushes to `main` trigger [`.github/workflows/deploy.yml`](.github/workflows/deploy.yml), which runs tests + TruffleHog secret scanning, assumes the AWS role via OIDC, builds/pushes to ECR, updates the ECS Fargate service, and smoke-tests the CloudFront `/api/health` endpoint.

---

## Maintainer Roadmap

Planned enhancements and areas open for contributions:

- [ ] **Automated Security & Dependency Hardening**: Enforce blocking `pip-audit` and `ruff` gates after resolving legacy style warnings and pinning hashes.
- [ ] **Expanded Test Coverage**: Add Alembic migration round-trip tests (`upgrade`/`downgrade`), Lambda thumbnail handler unit tests, and frontend smoke tests.
- [ ] **Observability & Alerting**: Add CloudWatch alarms (ALB 5xx rate, ECS CPU/memory, RDS storage) and structured JSON request logging with correlation IDs.
- [ ] **Multi-Environment Terraform Modules**: Refactor `terraform/ticketdesk-terraform/` into reusable modules supporting `dev`, `staging`, and `prod` workspaces with remote S3 + DynamoDB state locking.
- [ ] **Authentication & RBAC**: Add optional JWT/OIDC authentication and role-based access control for agent vs. requester actions.
- [ ] **Pagination & Search**: Support cursor/offset pagination and keyword search on `GET /api/tickets`.

---

## Community & Governance

- [Contributing Guide](CONTRIBUTING.md) — local setup, branching, Conventional Commits, and PR checklist
- [Security Policy](SECURITY.md) — private vulnerability reporting via GitHub Security Advisories
- [Code of Conduct](CODE_OF_CONDUCT.md) — Contributor Covenant v2.1
- [Changelog](CHANGELOG.md) — release history following Keep a Changelog

## License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE) for details.
