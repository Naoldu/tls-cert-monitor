# Status updates for the drill

Short, factual and on a fixed schedule. Replace the `[…]` parts with the real times from your drill.

## 1. Investigating

> **[Investigating] Payment API – connection failures**
> Start: [HH:MM UTC]
> Impact: Clients calling the pay-api endpoint cannot connect, so payments through this endpoint are failing. auth-api and merchant-portal are not affected.
> Current status: We are investigating a certificate problem on pay-api.
> Next update: [HH:MM UTC] (in 30 minutes, or sooner if anything changes).

## 2. Identified

> **[Identified] Payment API – connection failures**
> Cause: The TLS certificate on pay-api expired at [HH:MM UTC], so client systems reject the connection.
> Action: A renewed certificate is being installed under an emergency change.
> Next update: [HH:MM UTC].

## 3. Resolved

> **[Resolved] Payment API – connection failures**
> Start: [HH:MM UTC] · End: [HH:MM UTC] · Duration: [X] minutes
> Resolution: The certificate on pay-api was renewed and the service reloaded without downtime. Connections and payments are back to normal.
> Next steps: An incident report will follow, including actions to make sure expiring certificates are renewed before they affect clients.
