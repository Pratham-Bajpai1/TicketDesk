## Summary

Describe what this pull request changes and why.

- **Related issue(s)**: Closes #

## Type of Change

- [ ] `feat`: New feature
- [ ] `fix`: Bug fix
- [ ] `docs`: Documentation update
- [ ] `test`: Adding or updating tests
- [ ] `ci`: CI/CD or workflow change
- [ ] `refactor`: Code refactoring without behavior change
- [ ] `chore`: Maintenance, dependencies, or tooling

## Checklist

### Testing & Code Quality
- [ ] Unit tests pass locally (`pytest -v`) without live AWS credentials or RDS.
- [ ] Added/updated tests covering the new or modified behavior.
- [ ] Python syntax and lint checks pass (`python -m compileall`, `ruff check app tests`).

### Database (Alembic)
- [ ] Not applicable (no schema changes).
- [ ] Added an Alembic migration in `alembic/versions/` and tested both `upgrade` and `downgrade`.

### Infrastructure (Terraform)
- [ ] Not applicable (no Terraform changes).
- [ ] Verified formatting (`terraform fmt -check -recursive terraform/`).
- [ ] Verified validation (`terraform -chdir=terraform/ticketdesk-terraform validate -no-color`).

### Security & Hygiene
- [ ] No secrets, `.env` files, `*.tfstate*` files, or `ticketdesk.db` committed.
- [ ] Changes follow least-privilege permissions (IAM roles, GitHub Actions `permissions:`, CORS).
- [ ] Checked for dependency or static analysis issues (`bandit`, `pip-audit`).

### Documentation
- [ ] Updated `README.md`, `CHANGELOG.md`, `.env.example`, or docstrings where relevant.
