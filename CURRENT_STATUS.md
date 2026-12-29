## Current verified checkpoint — schema v2 design only (2026-12-29)

- [x] Refresh live `main`: `f1950da76c4594c7cc05e88c6a55a72046c85a50`.
- [x] Verify exact-head push CI run [52447147709](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52447147709): all four jobs passed — HACS validation, Home Assistant validation, Python tests on HA Core 2026.11.0, and Python tests on HA Core 2026.12.4.
- [x] Consolidate schema-v2 contract in [`docs/REPORT_SCHEMA_V2_DESIGN.md`](docs/REPORT_SCHEMA_V2_DESIGN.md) and add proposed [`docs/schemas/report-v2.schema.json`](docs/schemas/report-v2.schema.json).
- [x] Reconcile source/schema/security/data-source/testing documentation and current project status.
- [x] Fetch and parse the proposed v2 schema JSON successfully. This is only JSON syntax validation; current CI does not load the v2 artifact or establish JSON Schema meta-validation/instance behavior.
- [ ] Add Draft 2020-12 meta-validation and comprehensive v2 positive/negative schema tests before implementation acceptance.
- [ ] Benchmark the proposed 20,000-state cap on HA Core 2026.11.0 and 2026.12.4 before accepting it as an implementation bound.
- [ ] Obtain explicit design sign-off before starting implementation; preserve v1 validation, serialization, and `/v1/` upload behavior.
- [ ] Implement v2 dispatch, builder/service/collector, tests, and `/v2/` upload path only after design approval.
- [ ] Obtain separate user approval before live HA collection/runtime changes or any additional private report upload.

The prior v1 end-to-end upload remains independently verified. Its one-time authorization is consumed; no further upload, retry, test write, or publication is authorized without fresh explicit approval. No HA configuration change/restart, release, or merge is authorized.
