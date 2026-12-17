# ADR 007 · Separate observation from draft creation

Accepted for the v1 candidate

## Context

An offline score provides limited evidence about the effect of extraction on a real review workflow.

## Decision

Use three modes. `disabled` skips inference. `shadow` records an audit without a draft. `review` allows a grounded match to produce a draft that still requires approval.

## Consequences

Configuration can stop new model activity. Shadow traffic measures extraction behavior but cannot measure the complete approval process.

## Alternatives considered

A single on/off switch would combine observation and draft creation. Autonomous ordering would bypass the required review step.

[Architecture and decisions](../architecture.md)
