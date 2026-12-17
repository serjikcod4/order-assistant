# ADR 002 · Require a human decision before submission

Accepted for the v1 candidate

## Context

A valid match can still reflect a misunderstood deadline or an unintended fallback. A purchase creates an external obligation.

## Decision

Create a draft for review. Check permission and approval state before submission. The demo separates manager approval from operator submission and gives the administrator all permissions.

## Consequences

Review adds a step. The current header simulation cannot prove who approved a draft or guarantee distinct people acted.

## Alternatives considered

Automatic submission above a confidence threshold would require calibrated confidence and an agreed risk budget. Neither exists in this demo.

[Architecture and decisions](../architecture.md)
