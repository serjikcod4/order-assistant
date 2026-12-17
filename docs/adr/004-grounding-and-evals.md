# ADR 004 · Check extracted fields against the source

Accepted for the v1 candidate

## Context

A schema-valid prediction may invent a brand or confuse a budget with a unit price.

## Decision

Check field evidence against the request. Remove unsupported values and request clarification. Score raw and grounded predictions separately on development data and a frozen synthetic holdout.

## Consequences

Conservative checks may ask unnecessary questions. Track recall and false rejections alongside semantic accuracy, clarification F1 and injection cases.

## Alternatives considered

Prompt tuning alone leaves the same model responsible for both prediction and verification. Schema checks alone cannot verify meaning.

[Architecture and decisions](../architecture.md)
