# Incident report: pay-api certificate expired (drill, 29 Dec 2026)

## Summary
The TLS certificate on **pay-api** expired. The server stayed reachable ("UP"), but clients rejected every connection ("Customers can connect: NO"), so payments through pay-api would have failed until the certificate was renewed. auth-api and merchant-portal were not affected.

![Dashboard during the outage](dashboard.png)

## Timeline (UTC, from `logs/drill.log` and the Prometheus Alerts page)
| Time | Event |
|---|---|
| 16:40:29 | Early warning test: pay-api certificate set to expire in 2 days (`simulate.sh expiring`) |
| 16:40:44 | `CertificateExpiresWithin3Days` fired for pay-api, **15 seconds later**. Customers still unaffected |
| 16:50:52 | First outage test: pay-api certificate expired (`simulate.sh expired`) |
| — | The Codespace went to sleep. After waking up, Prometheus, Blackbox and Grafana failed to start ("container with given ID already exists"); only nginx was running |
| 19:17:29 | Outage repeated: pay-api certificate expired |
| ~19:19 | Monitoring stack rebuilt (`docker compose down` / `up -d`). Dashboard showed Server reachable **UP**, Customers can connect **NO**, soonest expiry **-1.0 days**, **2 alerts** (`CertificateExpired`, `CustomersCannotConnect`) |
| — | Root cause confirmed: `check_certs.sh` showed **EXPIRED pay-api**; `curl` failed with "certificate has expired" |
| 19:20:28 | Fix: pay-api certificate renewed for 90 days and nginx reloaded without downtime (`simulate.sh fix`) |
| 19:20:53 | Fix applied again to confirm |
| 19:36 | Verified: Customers can connect **YES**, pay-api **90 days**, **0 alerts firing** |

## Impact
- Endpoint: pay-api only
- Duration of the second outage: about **3 minutes** (19:17:29 to 19:20:28)
- What clients saw: a TLS error ("certificate has expired") before any request reached the service

## Root cause
The certificate reached its expiry date and was not renewed in time. The 3-day warning fired, but in a real setup nobody may act on a dashboard alert alone.

## What went well
- The early warning fired 15 seconds after the certificate entered the 3-day window, while customers were still unaffected.
- The "Server reachable" and "Customers can connect" panels showed straight away that the server was fine but the certificate was not.
- The fix (renew + `nginx -s reload`) restored service with no restart.

## What went wrong
- **The monitoring itself went down.** When the Codespace slept, three of the four containers did not come back. If this were production, an expired certificate during that time would have gone unnoticed.

## What to improve
| Action | Owner | Priority |
|---|---|---|
| Monitor the monitoring: alert if Prometheus or Blackbox stops sending data ("dead man's switch") | Support | High |
| Send the 14-day and 3-day warnings to a ticket queue, not only a dashboard | Support | High |
| Automate certificate renewal (for example ACME) | Platform | High |
| Add a certificate check to the change checklist for every new endpoint | Support | Medium |
