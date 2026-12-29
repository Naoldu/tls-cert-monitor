# Runbook: TLS certificate alert

Use this when `CustomersCannotConnect`, `CertificateExpired`, `CertificateExpiresWithin3Days`
or `CertificateExpiresWithin14Days` fires.

## 1. Assess the impact (first 5 minutes)

| Question | Where to look |
|---|---|
| Which endpoint? | Alert label `endpoint`, dashboard "Days until certificate expires" |
| Are customers affected now? | Dashboard "Customers can connect". **NO** means a live outage |
| One endpoint or all of them? | One endpoint: that certificate. All of them: check the CA, the clock or the network first |

- **Expired, or customers cannot connect** → Severity 1. Open a bridge and send the first status update (see `status-updates.md`) within 15 minutes.
- **Expires within 3 days** → high priority. Renew today.
- **Expires within 14 days** → plan the renewal through a normal change.

## 2. Confirm the root cause

Read the live certificate the way a customer gets it:

```bash
echo | openssl s_client -connect localhost:8443 -servername localhost 2>/dev/null \
  | openssl x509 -noout -subject -issuer -enddate
```

- `notAfter` is in the past → the certificate has expired.
- The date is fine but customers still fail → check the **system clock** on the server (`date`; NTP) and whether the CA certificate is trusted.

Run the checker for all endpoints:

```bash
./scripts/check_certs.sh; echo "exit code: $?"
```

## 3. Fix

1. Get a renewed certificate. In this lab: `./scripts/simulate.sh fix`. In production: request it from the certificate team or your ACME/CA process, following the change procedure (an emergency change if customers are down).
2. Reload the web server without downtime: `docker compose exec nginx nginx -s reload`.
3. Escalate to the platform or security team if you can't get a certificate within 30 minutes.

## 4. Verify

- `./scripts/check_certs.sh` shows **OK** and exits with code `0`.
- Dashboard: "Customers can connect" = **YES** and "Alerts firing" = **0**.
- A customer-style test succeeds: `curl --cacert certs/ca.crt https://localhost:8443/`.

## 5. Close

- Send the "Resolved" status update.
- Write the incident report (`incident-report.md`), covering why the 14-day warning was missed and who owns renewals.
