# B2B Order Assistant

[![CI](https://github.com/serjikcod4/order-assistant/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/serjikcod4/order-assistant/actions/workflows/ci.yml)

A FastAPI service that turns a request for quotation (RFQ) into an order draft.
It explains why each inventory item passed or failed, requires a person to approve
the draft and handles uncertain ERP writes without blindly repeating them.

**Portfolio project** · Python 3.14 · FastAPI · Pydantic · SQLAlchemy · PostgreSQL · Ollama

[Try the demo](docs/demo-script.md) · [Read the case study](docs/case-study.md) · [Explore the architecture](docs/architecture.md)

## One request, four possible items

A buyer needs 500 SKF 6204 bearings by August 17 at 09:00, at most 250 UAH each.
FAG is an approved alternative. The [demo catalog](order_assistant/infrastructure/demo_data.py)
has a cheaper NSK option. Should it win?

| Item | Brand | In stock | UAH per unit | Decision |
| --- | --- | ---: | ---: | --- |
| SKU-21 | SKF | 300 | 230 | Insufficient stock |
| SKU-22 | SKF | 400 | 270 | Insufficient stock and over budget |
| **SKU-23** | **FAG** | **600** | **240** | **Selected for a draft of 120,000 UAH** |
| SKU-24 | NSK | 1,000 | 190 | Buyer did not authorize this brand |

The [matcher](order_assistant/application/matching.py) checks each item against
every constraint. It prefers the cheapest eligible item from the primary brand,
then the cheapest allowed fallback. Each item must cover the full quantity.

## Where AI fits

```mermaid
flowchart LR
    A[Structured request] --> C[Business rules]
    B[Free text] --> L[Local extraction]
    L --> G[Check against source]
    G -->|Review mode| C
    G -->|Shadow mode| H[Audit only]
    C -->|Missing details| Q[Ask buyer]
    C -->|Match| D[Draft]
    D --> E[Human approval]
    E --> F[Operator submits]
    F --> I[ERP simulator]
```

The model cannot choose a SKU, inspect inventory, approve a draft or call the ERP.
The optional local model extracts fields. Python checks the evidence for each field
and asks for clarification when information is missing or ambiguous.

## Run locally

Use Python 3.14. CI uses 3.14.7. The default demo runs in memory with a fake
ERP and text extraction disabled. It needs no API keys, database or model.

```sh
git clone https://github.com/serjikcod4/order-assistant.git
cd order-assistant
python -m venv .venv
```

Activate the environment with `.\.venv\Scripts\Activate.ps1` in PowerShell
or `source .venv/bin/activate` in Bash. Then run

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m uvicorn order_assistant.api.app:app
```

Open [Swagger UI](http://127.0.0.1:8000/docs) and run
`POST /api/v1/order-requests` with this body. The dates refer to a fixed catalog snapshot.

```json
{
  "model": "6204",
  "quantity": 500,
  "primary_brand": "SKF",
  "fallback_brands": ["FAG"],
  "max_unit_price": "250",
  "delivery_deadline": "2026-08-17T09:00:00"
}
```

Expect HTTP `201`, `processing.status = draft_ready`, `processing.selected_item.sku = SKU-23`
and a `draft_id`. Follow the [HTTP examples](examples/order-assistant.http) to approve
and submit the draft. Restarting the default server clears its state.

## What happens if the ERP times out?

In the **timeout-after-creation** test, the ERP stores an order and the response
is lost. The application records an uncertain outcome. An operator looks up the
original idempotency key and recovers the order ID. The test counts one creation.

[Recovery walkthrough](docs/recovery.md) · [Executable test](tests/test_package_architecture.py) · [ERP contract](docs/contracts/erp-v1.openapi.yaml)

## Evidence and limits

- **Synthetic holdout** — 36 multilingual RFQs across three runs. The historical
  evaluation measured 88.9% semantic accuracy before grounding and 100% after.
  This small sample cannot predict real customer accuracy.
- **Runtime benchmark** — eight requests per concurrency level. All eight
  completed at concurrency two. At four, two timed out in the queue.
  [Method, results and limitations](docs/case-study.md)
- **CI** runs offline tests, PostgreSQL migrations, Docker image and Compose
  checks, and a loopback HTTP integration test against a local ERP stub.

This is an independent project developed with AI coding assistance, including
Codex for refactoring, testing and documentation. Inventory is synthetic.
The HTTP adapter has been exercised against a simulator. There is no live vendor
integration. Demo identity headers are forgeable. Keep the demo on localhost.

## Further reading

- [Architecture and decisions](docs/architecture.md) explains the layers and transaction boundaries.
- [Operations](docs/operations.md) covers persistence, Docker, local inference and evaluation.
- [Threat model](docs/threat-model.md) and [release checklist](docs/release-readiness.md) describe remaining risks.

[MIT license](LICENSE)
