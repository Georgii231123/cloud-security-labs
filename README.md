# Secure FastAPI DevSecOps Pipeline

![Python](https://img.shields.io/badge/Python-3.13-informational)
![FastAPI](https://img.shields.io/badge/FastAPI-API-informational)
![Docker](https://img.shields.io/badge/Docker-non--root-informational)
![Security](https://img.shields.io/badge/DevSecOps-security%20gates-success)

A compact portfolio project that demonstrates how security checks can be embedded into a
CI/CD pipeline instead of being performed only at the end of development.

The application is intentionally small. The interesting part of the repository is the
**security pipeline around it**.

## What this project demonstrates

- FastAPI service with tests and basic HTTP hardening
- GitHub Actions CI/CD security pipeline
- SAST with Bandit
- dependency/SCA scanning with pip-audit
- secret scanning with Gitleaks
- filesystem, IaC and container scanning with Trivy
- CycloneDX SBOM generation
- OWASP ZAP baseline DAST
- hardened Docker image running as a non-root user
- hardened Kubernetes manifests
- Dependabot for dependency and Actions updates
- a lightweight threat model

## Pipeline

```mermaid
flowchart LR
    A[Push / Pull Request] --> B[Tests + Ruff]
    B --> C[Bandit SAST]
    B --> D[pip-audit SCA]
    A --> E[Gitleaks]
    A --> F[Trivy repo + IaC]
    C --> G[Docker Build]
    D --> G
    E --> G
    F --> G
    G --> H[Trivy Image Scan]
    H --> I[CycloneDX SBOM]
    I --> J[OWASP ZAP Baseline]
    J --> K[Security Gates Passed]
```

High and critical findings in the repository/image scan fail the pipeline.
ZAP is configured so selected HTTP-hardening findings are blocking while unrelated warnings
remain visible in the report.

## Repository structure

```text
.
├── app/                       # FastAPI application
├── tests/                     # pytest tests
├── infra/k8s/                 # hardened Kubernetes manifests
├── docs/threat-model.md       # lightweight threat model
├── scripts/run_security.sh    # local Python security checks
├── .github/workflows/         # DevSecOps pipeline
├── .github/dependabot.yml
├── .zap/rules.tsv             # DAST gate rules
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── requirements-dev.txt
└── SECURITY.md
```

## Run locally

### Python

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

On Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Open:

- API: `http://127.0.0.1:8000`
- Swagger: `http://127.0.0.1:8000/docs`
- Health: `http://127.0.0.1:8000/healthz`

### Docker

```bash
docker compose up --build
```

## Run local checks

```bash
pip install -r requirements-dev.txt
ruff check .
pytest -q --cov=app --cov-report=term-missing
bandit -r app -q -ll
pip-audit -r requirements.txt
```

Or on Linux/macOS:

```bash
chmod +x scripts/run_security.sh
./scripts/run_security.sh
```

The remaining checks (Gitleaks, Trivy image/IaC and ZAP) are run automatically in GitHub Actions.

## Example API request

```bash
curl -X POST http://127.0.0.1:8000/v1/hash \
  -H "Content-Type: application/json" \
  -d '{"text":"devsecops"}'
```

Response:

```json
{
  "algorithm": "sha256",
  "digest": "da0a67a1d01482326c00ceb65117d8d56b031030bdcaf7e098b923b658b23fc2"
}
```

## Security decisions

The container uses a dedicated UID/GID, drops Linux capabilities, has no server version
header, and can run with a read-only root filesystem. Kubernetes additionally disables
service-account token automount, uses `RuntimeDefault` seccomp, resource limits, probes and
a restrictive NetworkPolicy.

See [docs/threat-model.md](docs/threat-model.md) for the scope, trust boundaries and residual risk.

## Why this is a DevSecOps project

The goal is not to collect scanners. The pipeline has ordering and gates:

1. code quality and application-level checks run first;
2. secrets and repository/IaC checks run in parallel;
3. an image is built only after those gates pass;
4. the image is scanned and an SBOM is produced;
5. DAST runs against a live instance only after the earlier gates pass.

This structure keeps fast checks early and more expensive checks later.

## Suggested interview explanation

> I built a small FastAPI service and treated the CI pipeline as the main product. Every pull
> request goes through tests, SAST, dependency audit, secret scanning and IaC scanning.
> Only then is the container built. The image is scanned, a CycloneDX SBOM is generated, and
> a ZAP baseline scan checks the running service. High/critical findings block the pipeline.

## Possible next improvements

- sign container images and SBOMs with Cosign;
- publish the image to GHCR with provenance;
- add OPA/Kyverno admission policies;
- add Terraform and cloud deployment;
- export security findings to a central dashboard;
- add authenticated DAST for a larger service.
