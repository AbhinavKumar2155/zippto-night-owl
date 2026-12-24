# Build and acceptance plan

Finance needs a decision on overnight coverage and Growth needs a decision on the fee waiver. Operators need the same metrics at city, store and weekly level. Use the delivered order for operations, the enabled store-night for fixed cost, and the assigned customer for inference.

| Stage | Implementation | Acceptance criterion |
|---|---|---|
| Ingest and audit | Profile v1.1 CSVs, validate keys, reconcile statuses, refunds, timestamps and dimensions | Every raw row is accounted for and the order grain is unique |
| Model costs | Build a complete calendar, allocate active store costs and retain idle nights | Total allocated cost equals calendar cost |
| Answer questions | Execute 12 SQL queries over a local SQLite database | Publish answers alongside SQL |
| Evaluate experiment | Include all assigned users, measure balance, uncertainty and weekly persistence | User-level estimands, assumptions and intervals visible |
| Build dashboard | Publish a browser-based dashboard backed by precomputed aggregates | Filtered rates use scoped denominators and drill to store |
| Verify and publish | Reconcile key metrics, test interactions and package a decision memo | Traceability matrix, reproducible build and public links |

Assume a half-open midnight window ending at 04:00 and a complete eight-week post-launch observation period. Use the explicit net revenue definition in the cost sheet. Validate these assumptions against the archive before reporting.
