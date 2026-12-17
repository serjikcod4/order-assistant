# Local operations

Start with the [default demo](../README.md#run-locally). Use a fresh shell for
each variant below. The commands assume an activated virtual environment in
the repository root. Keep credentials, databases and reports outside Git.

## SQLite persistence

PowerShell example for a new local database

```powershell
$env:ORDER_ASSISTANT_PERSISTENCE_BACKEND = 'sqlalchemy'
$env:ORDER_ASSISTANT_DATABASE_URL = 'sqlite:///./order_assistant.db'
python -m alembic upgrade head
python -m alembic current
python -m uvicorn order_assistant.api.app:app
```

The API does not migrate at startup. Expect a single head, `0004_http_erp_metadata`.
Persistent drafts do not make the fake ERP durable. Use a disposable database
for any downgrade test. Downgrading to base removes application tables.

## Docker Compose and PostgreSQL

Copy [the Docker example](../.env.docker.example) to a private `.env`. Replace
every credential placeholder. Generate independent random values for the database,
the audit HMAC key and the stub token. Keep the HMAC key at least 32 characters
long. Use URL-safe characters in the database password. Avoid sharing rendered
Compose output because it can contain secrets.

```sh
docker compose config --quiet
docker compose up --build --detach --wait
docker compose ps
docker compose down
```

The API and optional HTTP stub bind to host loopback only.
The migration service runs before the API. Check `/health/live` and
`/health/ready` before stopping the stack. The named database volume survives
`docker compose down`. The Compose environment setting does not make the
demo identity provider suitable for public access.

Use the optional HTTP simulator to exercise the [ERP contract](contracts/erp-v1.openapi.yaml).

```sh
docker compose -f compose.yaml -f compose.erp-stub.yaml up --build --detach --wait
docker compose -f compose.yaml -f compose.erp-stub.yaml down
```

For an automated walkthrough, supply the same credentials as process environment
variables in a private PowerShell session. Compose reads `.env` independently of
PowerShell. The scripts take explicit arguments.

```powershell
.\scripts\smoke_docker.ps1 -Mode Disabled -PostgresPassword $env:POSTGRES_PASSWORD -AuditHmacKey $env:ORDER_ASSISTANT_AUDIT_HMAC_KEY -VerifyPersistence -StopAfter
.\scripts\smoke_http_erp.ps1 -PostgresPassword $env:POSTGRES_PASSWORD -AuditHmacKey $env:ORDER_ASSISTANT_AUDIT_HMAC_KEY -ErpStubToken $env:ERP_STUB_TOKEN -StopAfter
```

## Local extraction

Run Ollama on the host with `qwen3.5:9b` installed. Use synthetic input. The
following PowerShell example generates an ephemeral audit key for a single
in-memory session. Store a stable private key for persistent experiments.

```powershell
$env:ORDER_ASSISTANT_EXTRACTOR_BACKEND = 'ollama'
$env:ORDER_ASSISTANT_LLM_ROLLOUT_MODE = 'shadow'
$env:ORDER_ASSISTANT_AUDIT_HMAC_KEY = python -c "import secrets; print(secrets.token_hex(32))"
$env:ORDER_ASSISTANT_OLLAMA_BASE_URL = 'http://localhost:11434'
$env:ORDER_ASSISTANT_OLLAMA_MODEL = 'qwen3.5:9b'
$env:ORDER_ASSISTANT_OLLAMA_PROMPT_VERSION = 'v2'
$env:ORDER_ASSISTANT_OLLAMA_THINK = 'false'
python -m uvicorn order_assistant.api.app:app
```

Send the [text example](../examples/order-assistant.http) and inspect the audit
and runtime summaries. Switch to `review` only when draft creation is intended.
To stop inference, set the rollout mode and extractor backend to `disabled` and
restart the server. For Compose with host inference use
`docker compose -f compose.yaml -f compose.ollama-shadow.yaml up --build --detach --wait`.
Use the same files with `down` to stop it.

## Reproducing measurements

Live evaluation requires the local model and may take several minutes. Keep
reports private. For the [case study](case-study.md), compare raw and grounded
results and verify the holdout manifest.

```sh
python scripts/evaluate_ollama_extractor.py --dataset dev --prompt-version v2 --think false --runs 1 --model qwen3.5:9b --pipeline both --output eval_reports/dev.json
python scripts/evaluate_ollama_extractor.py --release --verify-manifest --dataset all --prompt-version v2 --think false --runs 3 --model qwen3.5:9b --pipeline guarded --output eval_reports/rfq_release_v1.json
```

To measure the running shadow API, issue one batch from another terminal.
Repeat with concurrency 2 and 4, using distinct output files.

```sh
python scripts/benchmark_ollama_concurrency.py --requests 8 --concurrency 1 --output eval_reports/shadow-1.json
```

The default test suite runs without Ollama. See the [release checklist](release-readiness.md).
