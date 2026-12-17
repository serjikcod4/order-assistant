# How a request becomes an order

[Walkthrough](demo-script.md) · [Recovery](recovery.md) · [Threat model](threat-model.md)

## Entry points

The [order routes](../order_assistant/api/routers/order_requests.py) accept two inputs.

- `POST /api/v1/order-requests` accepts an explicit set of fields. A complete request can go straight to matching, even with Ollama disabled.
- `POST /api/v1/order-requests/from-text` uses a configured extractor. In shadow mode it records an extraction audit and stops. In review mode the result can enter the same matching workflow as structured input.

Both paths separate a draft from the authority to order. A missing field triggers
clarification. A complete request can still have no eligible inventory.

## Code map

| Layer | Responsibility | Start here |
| --- | --- | --- |
| [Domain](../order_assistant/domain/) | Types, valid states, exceptions and business data | `OrderRequirements`, `OrderDraft`, `OrderSubmission` |
| [Application](../order_assistant/application/) | Policy and use cases | [Workflow](../order_assistant/application/workflow.py), [ports](../order_assistant/application/ports.py) |
| [Infrastructure](../order_assistant/infrastructure/) | Storage, model transport and ERP clients | [HTTP client](../order_assistant/infrastructure/http_erp.py) |
| [API](../order_assistant/api/) | Validation at the HTTP boundary, actor resolution and dependency wiring | [Container](../order_assistant/api/container.py) |
| [Evaluation](../order_assistant/evaluation/) | Dataset loading, scoring and release checks | [Release metrics](../order_assistant/evaluation/release.py) |

Dependencies point inward. The application calls interfaces defined by its ports.
The API composes concrete adapters. Domain models have no dependency on the HTTP
transport or persistence layer.

## From text to a match

1. The optional extractor returns fields constrained by the `ExtractedOrder` schema.
2. [Grounding](../order_assistant/application/grounding.py) checks what the source actually supports. A plausible value can still lack evidence. The service can remove a field and ask the buyer to supply it.
3. [Requirement building](../order_assistant/application/extraction.py) collects missing fields and avoids duplicate questions.
4. [Matching](../order_assistant/application/matching.py) records every failed constraint. It compares prices using decimal values and ranks eligible items by brand preference and price.
5. A successful match can produce a draft. A manager reviews the proposed purchase. An operator submits an approved draft. See the [permission map](../order_assistant/application/authorization.py) for role details.

## Durability and side effects

```mermaid
sequenceDiagram
    participant User as Operator
    participant App as Submission service
    participant DB as Storage
    participant ERP as ERP adapter
    User->>App: Submit approved draft
    App->>DB: Save pending intent and commit
    App->>ERP: Create with stable key
    alt Confirmed
        ERP-->>App: Order ID
        App->>DB: Save success and update draft
    else Uncertain
        App->>DB: Record unknown outcome
        User->>App: Reconcile
        App->>ERP: Look up original key
        ERP-->>App: Order ID if found
        App->>DB: Record observation or success
    end
```

External calls run outside database transactions. A crash can leave a pending
record. The [transaction tests](../tests/application/test_uow_transactions.py)
exercise these boundaries. The [operator guide](recovery.md) explains when a
second write is appropriate.

## Decision records

1. [Limit model access to extraction](adr/001-llm-only-for-extraction.md)
2. [Require human approval](adr/002-human-approval.md)
3. [Reuse submission keys and reconcile](adr/003-idempotency-and-reconciliation.md)
4. [Check source evidence and measure extraction](adr/004-grounding-and-evals.md)
5. [Keep database transactions short](adr/005-uow-around-external-calls.md)
6. [Run optional inference locally](adr/006-local-ollama.md)
7. [Separate observation from draft creation](adr/007-staged-rollout.md)
