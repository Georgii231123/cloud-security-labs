# Security Policy

## Supported version

This portfolio repository tracks the `main` branch only.

## Reporting a vulnerability

Please do not open a public issue for a suspected vulnerability. Use GitHub's private
vulnerability reporting feature when enabled for the repository.

Include:
- affected file or component;
- reproducible steps;
- expected security impact;
- suggested remediation, if known.

## Security gates

Pull requests are expected to pass:
- tests and Ruff;
- Bandit SAST;
- pip-audit dependency audit;
- Gitleaks secret scanning;
- Trivy repository/IaC and image scans;
- OWASP ZAP baseline scan.
