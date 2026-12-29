#!/usr/bin/env bash
# check_certs.sh - connects to each endpoint like a customer would,
# reads its live certificate and logs how many days are left.
# Exit code: 0 = all OK, 1 = warning, 2 = critical, expired or unreachable.

WARN_DAYS=14
CRIT_DAYS=3
LOG_FILE="$(dirname "$0")/../logs/cert_check.log"
ENDPOINTS="pay-api:8443 auth-api:8444 merchant-portal:8445"

now=$(date +%s)
worst=0

for ep in $ENDPOINTS; do
  name=${ep%%:*}
  port=${ep##*:}
  end=$(echo | openssl s_client -connect "localhost:$port" -servername localhost 2>/dev/null \
        | openssl x509 -noout -enddate 2>/dev/null | cut -d= -f2)

  if [ -z "$end" ]; then
    level="UNREACHABLE"; days_left="?"; worst=2
  else
    days_left=$(( ( $(date -d "$end" +%s) - now ) / 86400 ))
    if   [ "$days_left" -lt 0 ];            then level="EXPIRED";  worst=2
    elif [ "$days_left" -le "$CRIT_DAYS" ]; then level="CRITICAL"; worst=2
    elif [ "$days_left" -le "$WARN_DAYS" ]; then level="WARNING";  [ $worst -lt 1 ] && worst=1
    else                                         level="OK"
    fi
  fi

  line="$(date '+%Y-%m-%d %H:%M:%S') $level $name (port $port) days_left=$days_left"
  echo "$line"
  echo "$line" >> "$LOG_FILE"
done

exit $worst
