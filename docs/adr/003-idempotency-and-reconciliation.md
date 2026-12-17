# ADR 003 · Recover uncertain writes by key

Accepted for the v1 candidate

## Context

An ERP may store a purchase and lose the response. Retrying with a new key can place the same order twice.

## Decision

Derive one key from the draft ID. Save intent before calling the ERP. Record uncertain outcomes and support a separate lookup by key. Reuse the original key for explicit retries.

## Consequences

Recovery depends on provider key retention and stable payload semantics. Operators need a way to investigate unresolved records.

## Alternatives considered

Blind retries can duplicate orders. Treating every timeout as a permanent failure can leave a real order unaccounted for.

[Architecture and decisions](../architecture.md)
