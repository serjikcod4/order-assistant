# Release checklist

Scope the release to a local portfolio demo. Use the [CI run for the exact commit](https://github.com/serjikcod4/order-assistant/actions/workflows/ci.yml)
as the source of test status. A successful demo run cannot certify a vendor integration.

## Before publishing a change

Run these commands in a clean Python 3.14 environment after installing the development requirements.

```sh
python -m pip check
python -m pytest -q -rs
python scripts/check_markdown_links.py
python -m alembic heads
```

- Check test failures, skips and warnings separately. The offline suite uses local test clients, mocked transports and loopback services.
- Expect a single Alembic head, `0004_http_erp_metadata`. Exercise upgrade, downgrade to base and upgrade again on a disposable database.
- Verify the holdout hash. Treat the manifest as an independent check. A formatting change must not silently redefine an evaluation.
- Review the staged diff for credentials, private customer text, local reports, databases and unrelated files.
- Follow the [demo](demo-script.md) and reproduce [recovery after a lost response](recovery.md).

## CI checks

The [workflow](../.github/workflows/ci.yml) exercises the Python suite,
PostgreSQL migrations, container build, disabled Compose stack and HTTP ERP
loopback. Inspect each job. The HTTP service in this check is a simulator.

When extraction behavior changes, repeat the [live evaluation](operations.md#reproducing-measurements)
on the target model and record model version, hardware, prompt, failures and
latency. The benchmark is separate from offline CI.

## Before handling customer orders

- Replace demo headers with authenticated identity and server-side role assignment.
- Review key rotation, audit retention, access control, redaction, backups and recovery.
- Validate catalog freshness, price units, time zones and business approval limits.
- Verify the vendor's replay semantics, key retention, lookup consistency and conflict handling.
- Test representative redacted inputs, sustained load, alerting and operator escalation.
- Review the [threat model](threat-model.md) with the deployment owner.
