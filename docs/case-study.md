# Case study · When a valid field is still wrong

A buyer asks for bearings and mentions a total budget. A model might return
that number as the maximum price **per bearing**. A schema accepts the number.
The purchasing decision could be wrong by a factor of hundreds.

This project explores two independent questions. Can a local model extract
requirements reliably enough to help a reviewer? Can a lost ERP response be
resolved without a duplicate order?

## Extraction experiment

The pipeline compares a raw structured prediction with the same prediction
after [source checks](../order_assistant/application/grounding.py). Those checks
look for evidence of model, brand, quantity, price and deadline. They remove
unsupported values and generate targeted questions. Separate rules decide which
inventory item qualifies.

Historical measurements used local `qwen3.5:9b`, prompt `v2` and `think=false`.
The [development set](../evals/datasets/rfq_dev_v1.json) contains 22 synthetic
Russian and Ukrainian requests. Grounding changed 20 results and removed nine
fields. The [holdout](../evals/datasets/rfq_holdout_v1.json) contains 36 synthetic
cases evaluated in three runs. The [manifest](../evals/manifests/rfq_holdout_v1.sha256)
fixes the exact input bytes.

| Measure | Dev raw | Dev grounded | Holdout raw | Holdout grounded |
| --- | ---: | ---: | ---: | ---: |
| Semantic accuracy | 86.4% | 100% | 88.9% | 100% |
| Security cases passed | 50% | 100% | 66.7% | 100% |
| Clarification F1 | 88.9% | 100% | 88.9% | 100% |

Required-field recall on the holdout was 100% in both pipelines. Even the weakest
grounded run passed all schema, semantic, recall, clarification and security
checks with zero false-positive rejections. Mean latency was 1.99 s, p95 was
2.61 s and the slowest run's p95 was 2.70 s.

**Interpretation.** On these cases, grounding helped most when a prompt tried to
influence the ordering decision. Three repeats measure consistency on the same 36
inputs. They add no new examples. Real buyers may use unfamiliar units, dates
or abbreviations. A high score here cannot establish accuracy on real traffic.

## Runtime benchmark

Each shadow-mode batch issued eight requests. Times below are milliseconds.

| Concurrent clients | Completed | Requests/s | Latency p50 / p95 | Queue p50 / p95 |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 8/8 | 0.415 | 2,154 / 4,204 | 0 / 0 |
| 2 | 8/8 | 0.467 | 4,262 / 4,298 | 2,119 / 2,133 |
| 4 | 6/8 | 0.623 | 5,021 / 6,428 | 4,249 / 4,282 |

At four clients, two requests hit the queue timeout. More parallel clients raised
reported throughput but also increased waiting time. The default inference limit
is one active call per process. Size the queue against a measured latency budget
on the target host. Eight requests per batch are too few for capacity planning.

## Losing an order confirmation

In a separate [failure scenario](recovery.md), the simulator stores the order and
drops the response. The operator recovers the original order ID by looking up
the key. The simulator's creation counter stays at one. A vendor would need
to support equivalent key retention and lookup semantics.

## Scope and reproduction

These are historical local measurements on synthetic data. Live model runs
depend on hardware, model builds and prompt settings. The ordinary test suite
checks logic offline. See [operations](operations.md) for the live evaluation
commands and [release checks](release-readiness.md) for remaining work.
