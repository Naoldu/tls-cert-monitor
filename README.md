# TLS Certificate Expiry Monitor – incident drill for payment APIs

**A server can be "UP" while every customer connection fails.**
An expired TLS certificate doesn't stop the server. It stops the clients from trusting it, so payments fail before they reach the system.
I built this lab to practise detecting that early, confirming the root cause, fixing it and communicating it like a real incident.

**The outage:** the server is UP, but customers cannot connect.

![Dashboard during the outage](docs/dashboard.png)

**The early warning:** the 3-day alert fired before customers were affected.

![Prometheus alert firing](docs/alerts.png)

## What it does
- **Three pretend payment services** (pay-api, auth-api, merchant-portal) served by nginx over HTTPS, each with its own certificate.
- **Two kinds of check** with Prometheus Blackbox Exporter:
  - *Customer view*: a full HTTPS request that must trust the certificate.
  - *Engineer view*: connects even when the certificate is bad, to read its expiry date.
- **Alerts** in Prometheus: 14 days left (warning), 3 days left (critical), expired, and customers cannot connect.
- **A Grafana dashboard** showing whether each server is reachable, whether customers can connect, days until expiry and the alerts firing.
- **A Bash checker** (`scripts/check_certs.sh`) that reads each live certificate with `openssl`, logs the result and returns an exit code (0 OK, 1 warning, 2 critical) for monitoring or cron.
- **Incident documents**: a runbook, status updates and an incident report.

```
 nginx (3 HTTPS endpoints) <── Blackbox Exporter ──> Prometheus (alerts) ──> Grafana (dashboard)
         ▲
         └── scripts/check_certs.sh  (openssl s_client, Bash)
```

## Run it (GitHub Codespaces or any Linux machine with Docker)
```bash
./scripts/setup.sh          # creates a test CA and three healthy certificates
docker compose up -d        # starts nginx, blackbox, prometheus, grafana
./scripts/check_certs.sh    # all three endpoints should be OK
```
Open Grafana on port **3000** and Prometheus alerts on port **9090** → *Alerts*.

## The drill
```bash
./scripts/simulate.sh expiring   # pay-api expires in 2 days  -> early-warning alert, customers still fine
./scripts/simulate.sh expired    # pay-api has expired        -> customers cannot connect, server still UP
./scripts/simulate.sh fix        # renew for 90 days          -> alerts clear
```
Then follow `docs/runbook.md`, write the updates in `docs/status-updates.md` and fill in `docs/incident-report.md`.

## What I learned
- Check what the **customer** experiences, not only whether the server is up.
- Alert **weeks before** expiry. An alert at day 0 is already an outage.
- One endpoint failing points to its certificate. All endpoints failing at once points to the CA, the clock or the network.

## Tools
Linux · Bash · OpenSSL · Python · Docker Compose · nginx · Prometheus · Blackbox Exporter · Grafana

*Built with help from Claude. All data and certificates are simulated test data.*
