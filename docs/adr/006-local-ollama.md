# ADR 006 · Make local inference optional

Accepted for the v1 candidate

## Context

The demo should be usable without cloud credentials. Testing extraction must be possible on a machine without a model.

## Decision

Use an Ollama adapter behind the extractor interface. Disable it by default and exercise the offline suite with controlled responses. Run live evaluation separately.

## Consequences

The operator controls the host and model. Latency, memory use and prediction quality depend on the chosen build and hardware. Local inference still needs access controls.

## Alternatives considered

A hosted model would introduce a service dependency and a separate data-handling boundary. Embedding a model in the API would couple its resource use to each worker.

[Architecture and decisions](../architecture.md)
