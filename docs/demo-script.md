# Walk through an order

Start the API using the [quick start](../README.md#run-locally). Open
[the request collection](../examples/order-assistant.http) in an HTTP client
or use [Swagger UI](http://127.0.0.1:8000/docs). Use synthetic data throughout.

## 1. Request a quote

Check `GET /health/live` and `GET /health/ready`. Send the structured request
in the collection. Copy the returned `draft_id` into `@draftId`.

Look at `processing.evaluations`. SKU-22 fails **two** checks. SKU-24 has the
lowest price but its brand is outside the buyer's list. SKU-23 covers 500 units
with an allowed fallback. The ERP has received no order.

## 2. Review the proposed order

Read `GET /api/v1/drafts/{draftId}` as the viewer. Check the quantity, unit price,
deadline and fallback permission. Use these headers for the approval request.

```http
POST /api/v1/drafts/{draftId}/approve
X-Demo-Actor-Id: demo-manager
X-Demo-Actor-Role: manager
```

The draft now has status `approved`. Try submitting as the manager using the
collection's forbidden request. Expect `403` and error code `permission_denied`.

## 3. Submit as an operator

```http
POST /api/v1/drafts/{draftId}/submit
Content-Type: application/json
X-Demo-Actor-Id: demo-operator
X-Demo-Actor-Role: operator

{}
```

Copy `submission_id` into `@submissionId`. Repeat this successful request.
Compare the submission and order IDs. Both responses refer to the same order.
To explore a lost response, follow the [recovery walkthrough](recovery.md).

## 4. Optional text extraction

Enable [shadow mode](operations.md#local-extraction) and send the text request.
Copy `audit_id` into `@auditId` and read the audit as the demo admin. Shadow
mode lets you examine extraction without creating a draft. Restart with rollout
disabled after the experiment.

These headers simulate roles. Anyone who can reach the service can set them.
