# ADR 001 · Limit the model to extraction

Accepted for the v1 candidate

## Context

Free-form requests mix product data with instructions. A buyer can write “choose SKU-24” even if that item violates the quote.

## Decision

Give the model an extraction schema and the request text. Keep inventory, permissions and ERP methods out of its tools. Route extracted fields through the same business rules as structured input.

## Consequences

A catalog change needs no prompt update. New fields require schema, validation and evaluation work.

## Alternatives considered

An agent with buying tools would enlarge the effect of a prompt injection. A rules-only parser remains an option for narrower input formats.

[Architecture and decisions](../architecture.md)
