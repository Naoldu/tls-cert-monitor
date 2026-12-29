#!/usr/bin/env bash
# setup.sh - one-time setup: installs the Python library, creates the test CA
# and three healthy certificates with different expiry dates.
set -e
cd "$(dirname "$0")/.."

python3 -c "import cryptography" 2>/dev/null || pip install --quiet cryptography

mkdir -p certs logs
python3 scripts/make_cert.py --ca
python3 scripts/make_cert.py pay-api 60
python3 scripts/make_cert.py auth-api 45
python3 scripts/make_cert.py merchant-portal 30

echo "Setup done. Next: docker compose up -d"
