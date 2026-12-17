# Recover a missing ERP response

A timeout can occur after an order has been stored. A second order with a fresh
idempotency key could then duplicate a real purchase.

## Reproduce the ambiguous write

From the project root, run the fake ERP scenario offline.

```sh
python -m pytest -q tests/test_package_architecture.py::test_timeout_after_creation_reconciles_without_duplicate
```

1. A manager approves the draft. The application saves the submission as `PENDING`.
2. The ERP creates an order and simulates losing the response. The application records `UNKNOWN`.
3. Reconciliation looks up the original key, finds the order and records `SUCCEEDED`.
4. The test checks `actual_creation_count == 1`. This counts ERP writes independently of HTTP responses.

## Operator procedure

Keep the original submission ID. Use the operator headers in the
[request collection](../examples/order-assistant.http). Routes below are relative to
`/api/v1/submissions/{submissionId}`.

| Situation | Action |
| --- | --- |
| `UNKNOWN` or a stale `PENDING` | Check for an active request first. Use `POST /reconcile` for a lookup. |
| Lookup finds the order | Confirm the stored order ID and the draft's `ORDER_CREATED` state. Stop. |
| No match or lookup failed | The outcome remains unresolved. Check provider availability, record visibility and key retention before deciding to retry. |
| A retry is justified | `POST /retry` accepts only `PENDING` or `UNKNOWN`. It can write to the ERP and reuses the existing key. |
| `PERMANENTLY_FAILED` | Investigate the rejection, credentials or payload conflict. Escalate before making another purchase. |

**Do not re-submit to check status.** The submit path can initiate another create
for an unknown outcome. Reconciliation is lookup-only.

The [submission service](../order_assistant/application/submissions.py) commits
intent before the network call and records the outcome separately. A crash between
these steps can leave a pending submission. Durable recovery requires a persistent
store and an ERP that honors the [idempotency contract](contracts/erp-v1.openapi.yaml).
The in-memory demo loses state on restart.
