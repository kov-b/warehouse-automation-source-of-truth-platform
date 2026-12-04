# Release Process

This repository follows Semantic Versioning (`MAJOR.MINOR.PATCH`).

## Preconditions

1. Active branch is clean and pushed.
2. README/CHANGELOG claims match committed metrics artifacts.
3. Local smoke commands succeed:
   - `make bootstrap`
   - `make ingest-sample`
   - `make run-etl`
   - `make build-kpis`
4. CI smoke workflow is green for the release commit (when available).

## Versioning rules

- **MAJOR**: incompatible changes to contracts, KPI definitions, or pipeline semantics
- **MINOR**: backward-compatible feature additions
- **PATCH**: bug fixes, docs, and operational polish

## Release steps

1. Update `CHANGELOG.md` with the release section and date.
2. Ensure release notes draft exists under `docs/releases/`.
3. Commit release-ready changes.
4. Create an annotated tag:
   ```bash
   git tag -a vX.Y.Z -m "Release vX.Y.Z"
   git push origin vX.Y.Z
   ```
5. Create the GitHub release from the draft notes:
   ```bash
   gh release create vX.Y.Z \
     --title "vX.Y.Z" \
     --notes-file docs/releases/vX.Y.Z-draft.md
   ```
6. Verify release URL and update delivery docs with final links.

## Notes

- Do not fabricate production claims in release notes.
- Keep public commit metadata under the `kov` identity convention for this project.
