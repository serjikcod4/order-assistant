# Threat model

The service accepts untrusted buyer text, optional model output, HTTP requests
and ERP responses. It handles purchase intent, approval records, audit metadata
and credentials. A fabricated order and an accidental duplicate can both cost money.

**Identity warning** — never use demo headers in production. Anyone who can
reach this demo can claim an administrator role. Keep it on a trusted local machine.

## Input and authorization

| Threat | Current control | Remaining work |
| --- | --- | --- |
| Prompt injection | Extraction has a fixed schema and no ERP or inventory tools. | Expand adversarial cases and monitor unexpected input. |
| Hallucinated fields | Grounding checks source evidence and asks for clarification. | Review ambiguous units, date conventions and new languages. |
| Client-supplied identity | Demo headers map requests to a role for testing. | Authenticate callers and derive roles from a trusted identity provider. |
| Forged approval | Role and draft state checks gate submission. | Enforce real identities, separation of duties and tamper-resistant audit history. |

## ERP boundary

| Threat | Current control | Remaining work |
| --- | --- | --- |
| Leaked ERP token | The HTTP adapter takes a configured bearer token. Plain HTTP requires explicit local configuration. | Use a secret manager, rotate credentials and restrict egress. |
| Replayed HTTP create | The server derives a stable key from the draft ID. | Verify retention, concurrency and replay behavior with a vendor. |
| Idempotency conflict | Conflicting keys and provider conflicts are handled explicitly. | Investigate payload differences before resubmitting. |
| Malicious ERP response | The adapter validates response fields and reports contract errors. | Validate the upstream trust chain and monitor contract drift. |
| Oversized ERP response | A 64 KiB limit rejects oversized buffered content. | Cap bytes during streaming or at the gateway to bound memory before buffering. |
| Timeout uncertainty | Uncertain writes can be reconciled by key. | Monitor old pending records and assign an operator to investigate. |

## Availability and privacy

| Threat | Current control | Remaining work |
| --- | --- | --- |
| DoS | Inference concurrency, queue waits and circuit-breaker behavior are bounded per process. | Add ingress limits and quotas across workers. |
| Sensitive source text | Audit records use a keyed fingerprint of the source. Local extraction still processes the input. | Review metadata, access logs, exports and retention before using customer data. |
| Database exposure | In-memory defaults and explicit SQL configuration limit accidental persistence. | Restrict network access, encrypt backups and test restore procedures. |

Review the [HTTP adapter](../order_assistant/infrastructure/http_erp.py),
[authorization rules](../order_assistant/application/authorization.py) and
[recovery procedure](recovery.md) alongside this document.
