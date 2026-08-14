#!/usr/bin/env bash
set -euo pipefail

python -m ruff check .
python -m pytest -q --cov=app --cov-report=term-missing --cov-fail-under=85
python -m bandit -r app -q -ll
python -m pip_audit -r requirements.txt

echo
echo "Local Python checks passed."
echo "Container/IaC/secret/DAST scans are executed in GitHub Actions."
