# Incident report: pay-api certificate expired (drill)

> Fill this in **after** you run the drill, using the real times from Grafana, Prometheus (Alerts page) and `logs/drill.log`.

## Summary
The TLS certificate on **pay-api** expired. The server stayed reachable, but clients rejected every connection, so payments through pay-api failed for **[X] minutes**. The two other endpoints were not affected.

## Timeline (UTC)
| Time | Event |
|---|---|
| [HH:MM] | Early warning: `CertificateExpiresWithin3Days` fired for pay-api (`simulate.sh expiring`) |
| [HH:MM] | The certificate expired (`simulate.sh expired`) |
| [HH:MM] | `CustomersCannotConnect` and `CertificateExpired` fired |
| [HH:MM] | Root cause confirmed with `openssl s_client` (notAfter in the past) |
| [HH:MM] | Renewed certificate installed and nginx reloaded (`simulate.sh fix`) |
| [HH:MM] | Alerts cleared; "Customers can connect" back to YES |

## Impact
- Endpoint: pay-api
- Duration: [X] minutes
- What clients saw: a TLS error ("certificate has expired") before any payment request reached the service

## Root cause
The certificate reached its expiry date and was not renewed in time. The early warning fired, but nobody acted on it.

## What went well
- Alerts fired within about [X] seconds of the expiry.
- The "Server reachable" vs "Customers can connect" panels showed straight away that this was a certificate problem, not an outage of the server itself.

## What to improve
| Action | Owner | Priority |
|---|---|---|
| Route the 14-day and 3-day warnings to a ticket queue, not just a dashboard | Support | High |
| Automate certificate renewal (for example ACME) | Platform | High |
| Add certificate checks to the change checklist for new endpoints | Support | Medium |
