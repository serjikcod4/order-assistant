# ADR 005 · Keep network calls outside database transactions

Accepted for the v1 candidate

## Context

Inference and ERP requests can take seconds. Holding a transaction during that wait ties up connections and prolongs locks.

## Decision

Use short units of work. Commit submission intent, perform the external call, then open a new unit of work to record the result. Run inference outside the transaction as well.

## Consequences

A crash between commits can leave a pending record. Reconciliation and stable keys provide a recovery path.

## Alternatives considered

A single local transaction cannot roll back a remote purchase. An outbox and worker would add delivery infrastructure that this synchronous demo does not require.

[Architecture and decisions](../architecture.md)
