#!/usr/bin/env bash
# simulate.sh - runs the incident drill on the pay-api certificate.
#
#   ./scripts/simulate.sh expiring   pay-api certificate expires in 2 days (early warning)
#   ./scripts/simulate.sh expired    pay-api certificate already expired (the outage)
#   ./scripts/simulate.sh fix        renew pay-api for 90 days (the fix)
set -e
cd "$(dirname "$0")/.."

case "$1" in
  expiring) days=2 ;;
  expired)  days=-1 ;;
  fix)      days=90 ;;
  *) echo "usage: $0 expiring|expired|fix"; exit 1 ;;
esac

python3 scripts/make_cert.py pay-api "$days"
docker compose exec -T nginx nginx -s reload   # nginx starts serving the new certificate
echo "$(date '+%Y-%m-%d %H:%M:%S') simulate $1 (pay-api, $days days)" >> logs/drill.log
echo "Done. Watch the dashboard: alerts update within about a minute."
