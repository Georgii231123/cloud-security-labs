# Threat model

## Scope

The demo exposes a small HTTP API with a health endpoint and a SHA-256 hashing endpoint.
It stores no user data and has no database or authentication layer. The project focuses on
the software supply chain and deployment controls around a deliberately small application.

## Assets

- Source code and Git history
- CI credentials and GitHub token
- Python dependency graph
- Container image and SBOM
- Kubernetes deployment configuration
- Availability and integrity of the API

## Trust boundaries

1. Developer workstation → GitHub repository
2. GitHub repository → GitHub-hosted CI runner
3. CI runner → package/container registries
4. Container runtime → application process
5. Kubernetes network → application pod

## Main threats and controls

| Threat | Control |
|---|---|
| Hard-coded secret committed to Git | Gitleaks on full Git history |
| Vulnerable Python dependency | pip-audit |
| Insecure Python construct | Bandit |
| Supply-chain vulnerability in image | Trivy image scan |
| Misconfigured Docker/Kubernetes files | Trivy filesystem/misconfiguration scan |
| Unreviewed dependency drift | Dependabot |
| Privileged container | Non-root UID, drop capabilities, no-new-privileges |
| Writable container filesystem | Read-only filesystem and tmpfs |
| Excessive Kubernetes credentials | Service-account token automount disabled |
| Excessive pod network access | NetworkPolicy with no egress |
| Missing basic HTTP hardening | Security headers + ZAP baseline gate |
| Broken code reaches image stage | Unit tests, lint and coverage gate before image scan |

## Residual risk

This is a portfolio project, not a production platform. It intentionally omits authentication,
rate limiting, centralized logging, signed releases, admission control, runtime detection and
production secrets management. Those are suitable extensions for a larger project.
