# Contributing to WASP

Thanks for contributing. This project prioritizes clear, evidence-backed data engineering practices.

## Development setup

```bash
make bootstrap
make ingest-sample
make run-etl
make build-kpis
```

Optional:

```bash
make benchmark
```

## Contribution workflow

1. Create a focused branch from the active development branch.
2. Keep changes scoped to one concern (pipeline, docs, quality, ops, or release).
3. Update or regenerate metrics artifacts when behavior changes affect measured outputs.
4. Run local smoke commands before opening a PR.
5. Open a PR using the repository template and describe evidence for any metric claims.

## Coding guidelines

- Prefer small, readable modules over large multi-purpose scripts.
- Keep pipeline behavior idempotent and retry-safe.
- Do not invent production-scale claims; use committed metrics or clearly mark demos.
- Keep public metadata under the `kov` identity convention for this repository.

## Pull request expectations

- Clear summary of what changed and why
- Commands used to validate changes
- Links to updated docs/metrics when relevant
- No secrets or private personal identifiers in committed content
