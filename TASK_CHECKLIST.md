## Schema v2 design baseline — 2026-12-29
- [x] Refresh live `main` head `cfaf8aee2085d00234020ea9996c3e83a1eb075f` and exact-head CI run `52446183839` (all four jobs passed).
- [x] Consolidate normative design in `docs/REPORT_SCHEMA_V2_DESIGN.md` and add proposed structural artifact `docs/schemas/report-v2.schema.json`.
- [x] Select v2 for all newly generated reports, including opt-out reports with `entity_health_summary: disabled`.
- [x] Specify exact `(schema_id, schema_version)` dispatch and preserve v1 validation/serialization and `/v1/` upload paths.
- [x] Specify strict per-report opt-in default false, conditional payload/omission rules, arithmetic invariant, aggregate-only collection, and fail-closed behavior.
- [ ] Benchmark 20,000-state cap on both supported HA Core versions; retain provisional status until measured.
- [ ] Review/sign off the consolidated design before implementation.
- [ ] Implement v2 validator/serializer dispatch and maintain byte/behavior-compatible v1 regression tests.
- [ ] Implement v2 report builder/service option and aggregate collector with privacy/resource adversarial tests.
- [ ] Implement validated fixed version-to-path mapping; verify v1 `/v1/` and v2 `/v2/` paths with zero-network invalid-input tests.
- [ ] Run full tests on HA Core 2026.11.0 and 2026.12.4, hassfest, HACS, and exact-head CI.
- [ ] Obtain separate approval before live HA collection/runtime changes and any additional report upload.

