# Current verified status — schema v2 design review (2026-12-29)

## Repository and CI

- Repository: public, default branch `main`.
- Latest refreshed `main` head: `83afef092482f783323f4ead12df5ed37c206f05`.
- Exact-head push CI run [52448096527](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52448096527) was queued at the time of this update. Do not mark this head validated until all four jobs complete successfully.
- Earlier exact-head run [52447926867](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52447926867) passed all four jobs on `5a681c781d32be8ef61b7230ddc43fe66ba12521`.
- Exact-head run [52447601847](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52447601847) passed all four jobs on `a9cfd210353a2c0af1c553f6602dba2fa6a070ed`.

## Implemented and live-confirmed v1

- PRs #1–#7 are merged; the integrated implementation passed all four CI jobs.
- The integration is available through Home Assistant Marketplace → Add from link. The user confirmed installation and configuration.
- The user confirmed local schema-v1 report generation.
- One manual schema-v1 report upload to private repository `kraroed/home-assistant-reports` was independently verified by retrieving the exact file and matching its blob SHA and commit.
- That report included only `core_metadata`; this validates the end-to-end pipeline, not broad diagnostic collection.
- The one-time upload authorization is consumed. Any additional upload, retry, private-repository write, or publication requires fresh explicit approval.

## Schema v2 — design only

- Normative baseline: [`docs/REPORT_SCHEMA_V2_DESIGN.md`](docs/REPORT_SCHEMA_V2_DESIGN.md).
- Proposed structural artifact: [`docs/schemas/report-v2.schema.json`](docs/schemas/report-v2.schema.json).
- Aggregate source proposal: [`docs/ENTITY_HEALTH_SUMMARY_SOURCE.md`](docs/ENTITY_HEALTH_SUMMARY_SOURCE.md).
- V2 is not implemented. The current validator, builder, service, and uploader remain v1-only; uploader uses `/v1/`.
- The proposed source is per-report opt-in, default false, and exposes only four aggregate counts. No entity identifiers, names, domains, attributes, or individual state values may be read or emitted.
- Proposed 20,000-state cap remains provisional pending benchmark evidence on HA Core 2026.11.0 and 2026.12.4.
- Structural review now explicitly distinguishes schema-level integral-number acceptance from stricter runtime integer validation, including omission `count`.

- The latest schema review added concrete positive/negative v2 instance vectors in `docs/TESTING.md` and a reproducible benchmark protocol in `docs/REPORT_SCHEMA_V2_DESIGN.md`. Structural schema validation, runtime arithmetic/failure-cause validation, and performance benchmarking remain unexecuted gates.
- Required before implementation: Draft 2020-12 schema meta-validation; positive/negative schema-instance tests with `FormatChecker`; runtime parity tests for numeric edge cases, arithmetic, and omission reason/status; benchmark; explicit design sign-off.

## Approval and safety boundaries

- No v2 implementation is authorized until explicit design sign-off.
- No Home Assistant configuration/runtime changes or restart without explicit approval.
- No additional report upload or private destination write without fresh explicit approval.
- No release, visibility change, merge, or destructive action without explicit approval.
- Keep design, implementation, automated tests, exact-head CI, Marketplace installation, live HA validation, and live GitHub publication as separate evidence categories.
