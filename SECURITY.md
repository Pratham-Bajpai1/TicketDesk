# Security Policy

## Supported Versions

Security updates are applied to the latest release line on the `main` branch.

| Version | Supported |
| :--- | :--- |
| `1.1.x` | :white_check_mark: |
| `1.0.x` | :white_check_mark: (critical security fixes only) |
| `< 1.0.0` | :x: |

---

## Reporting a Vulnerability

**Please do not report security vulnerabilities through public GitHub issues, discussions, or pull requests.**

To report a vulnerability privately:

1. Open a private report using **GitHub Security Advisories**:
   [https://github.com/Pratham-Bajpai1/TicketDesk/security/advisories/new](https://github.com/Pratham-Bajpai1/TicketDesk/security/advisories/new)
2. Include as much detail as possible to help reproduce and triage the issue:
   - Affected component(s) (e.g., FastAPI endpoint, S3 presign service, Terraform module, Lambda thumbnail handler, GitHub Actions workflow)
   - Version or commit SHA tested
   - Step-by-step reproduction instructions or proof of concept
   - Potential impact and suggested remediation (if known)

---

## Response Timeline

We follow a coordinated vulnerability disclosure process:

| Milestone | Target SLA |
| :--- | :--- |
| Initial acknowledgement | Within **3 business days** |
| Triage & severity assessment | Within **7 business days** |
| Fix development & validation | Within **14–30 days** (critical issues prioritized faster) |
| Public disclosure & release | Coordinated with the reporter after a fix is released |

---

## Disclosure Policy

- Please allow the maintainers a reasonable opportunity to investigate and remediate the issue before disclosing it publicly.
- Once a patch is released, we will publish a GitHub Security Advisory (where appropriate) and credit the reporter unless anonymity is requested.
- Good-faith security research conducted in accordance with this policy is appreciated.

---

## Security Practices in TicketDesk

- **Secretless CI/CD**: Production deployments use **GitHub Actions OIDC** (`aws-actions/configure-aws-credentials`) to assume a scoped IAM role instead of storing static AWS access keys.
- **Least-Privilege Workflows**: GitHub Actions workflows default to `contents: read` permissions and elevate `id-token: write` only in the deployment job.
- **Private Infrastructure**: RDS PostgreSQL and ECS Fargate tasks run in private VPC subnets behind an Application Load Balancer and CloudFront distribution.
- **Encrypted Storage & Secrets**: S3 buckets enforce server-side encryption (`AES256`), frontend S3 blocks all public access via Origin Access Control (OAC), RDS storage is encrypted, and database credentials are managed through AWS Secrets Manager.
- **Non-Root Containers**: The runtime Docker image executes as the unprivileged `ticketdesk` user.
- **Automated Scanning**: CI runs secret scanning (TruffleHog), static analysis (`bandit`), and dependency auditing (`pip-audit`).
