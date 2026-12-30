# Contributing to TicketDesk

Thank you for your interest in contributing to **TicketDesk**! Contributions of all kinds—bug fixes, new features, tests, documentation improvements, and infrastructure hardening—are welcome.

Please also review our [Code of Conduct](CODE_OF_CONDUCT.md) and [Security Policy](SECURITY.md) before getting started.

---

## Local Development Setup

### 1. Prerequisites

- **Python** 3.10+
- **Git**
- **Docker** (optional, for containerized builds and testing)
- **PostgreSQL** 15+ (optional; TicketDesk falls back to local SQLite automatically when no PostgreSQL configuration is supplied)
- **Terraform** 1.5+ (optional, only needed when modifying files under `terraform/`)

### 2. Clone and Create a Virtual Environment

```bash
git clone https://github.com/Pratham-Bajpai1/TicketDesk.git
cd TicketDesk

python -m venv .venv

# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1

# Linux / macOS
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install pytest httpx ruff bandit
```

### 4. Configure Environment Variables

Copy the example environment file and adjust values as needed for your local setup:

```bash
cp .env.example .env
```

Never commit `.env` or real credentials. See [`.env.example`](.env.example) for all supported variables:

| Variable | Description | Default |
| :--- | :--- | :--- |
| `ENVIRONMENT` | Runtime environment (`development`, `staging`, `production`) | `development` |
| `PORT` | Server port | `8000` |
| `DATABASE_URL` | Full SQLAlchemy connection URI (overrides `DB_*` settings) | `sqlite:///./ticketdesk.db` |
| `DB_HOST` | PostgreSQL host | *(unset — uses SQLite fallback)* |
| `DB_PORT` | PostgreSQL port | `5432` |
| `DB_NAME` | PostgreSQL database name | *(unset)* |
| `DB_USER` | PostgreSQL username | *(unset)* |
| `DB_PASSWORD` | PostgreSQL password | *(unset)* |
| `AWS_REGION` | AWS region for S3 operations | `ap-southeast-1` |
| `ATTACHMENTS_BUCKET` | Primary S3 bucket name for ticket attachments | *(unset)* |
| `AWS_S3_BUCKET_NAME` | Fallback S3 bucket name variable | *(unset)* |
| `ALLOWED_ORIGINS` | Comma-separated list of CORS origins | `*` |

### 5. Run Database Migrations (Alembic)

Apply existing schema migrations to your configured database:

```bash
alembic upgrade head
```

If you modify SQLAlchemy models in `app/models.py`, generate and inspect a new migration:

```bash
alembic revision --autogenerate -m "describe your schema change"
```

Always review generated migration scripts carefully and verify both `upgrade` and `downgrade` paths:

```bash
alembic upgrade head
alembic downgrade -1
alembic upgrade head
```

### 6. Start the Application

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- Web SPA: `http://localhost:8000/`
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- Health Probe: `http://localhost:8000/health` (also available at `/api/health`)

### 7. Running with Docker

```bash
docker build -t ticketdesk:local .
docker run --rm -p 8000:8000 --env-file .env ticketdesk:local
```

---

## Branching & Commit Workflow

1. Fork the repository and create a branch from `main`:
   ```bash
   git checkout -b feat/short-descriptive-name
   ```
   Use descriptive prefixes such as `feat/`, `fix/`, `docs/`, `test/`, `ci/`, `refactor/`, or `chore/`.

2. Follow **Conventional Commits** for all commit messages:
   - `feat:` — new feature
   - `fix:` — bug fix
   - `docs:` — documentation-only changes
   - `test:` — adding or updating tests
   - `ci:` — GitHub Actions or CI/CD configuration changes
   - `refactor:` — code changes that neither fix a bug nor add a feature
   - `chore:` — maintenance, tooling, dependency, or repo metadata updates

   Example: `fix(attachments): validate empty filename before presigning`

3. Keep commits small, atomic, and focused on a single logical change.

---

## Testing & Linting Before Opening a PR

Run all relevant checks locally before pushing:

```bash
# Python syntax compilation check
python -m compileall -q app tests alembic terraform/ticketdesk-terraform/lambda_src

# Linting
ruff check app tests

# Unit & API tests (uses isolated in-memory SQLite; no AWS credentials required)
pytest -v

# Security static analysis (optional but recommended)
bandit -r app -ll
```

If you modified Terraform files under `terraform/`:

```bash
terraform fmt -check -recursive terraform/
terraform -chdir=terraform/ticketdesk-terraform init -backend=false
terraform -chdir=terraform/ticketdesk-terraform validate -no-color
```

---

## Pull Request Checklist

Before submitting your Pull Request, verify that:

- [ ] Your branch is up to date with `main` and contains clean, Conventional Commit messages.
- [ ] All unit tests pass locally (`pytest -v`) without requiring live AWS credentials.
- [ ] New or changed behavior is covered by tests in `tests/`.
- [ ] Code passes linting and syntax checks (`ruff check`, `python -m compileall`).
- [ ] Database schema changes include a reviewed Alembic migration (both `upgrade` and `downgrade`).
- [ ] Terraform changes pass `terraform fmt -check -recursive` and `terraform validate`.
- [ ] Documentation (`README.md`, `CHANGELOG.md`, `.env.example`, or docstrings) is updated as needed.
- [ ] No secrets, `.env` files, `*.tfstate*` files, or local database artifacts (`ticketdesk.db`) are included.
