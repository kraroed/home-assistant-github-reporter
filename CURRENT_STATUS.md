## Current verified checkpoint — schema v2 design only (2026-12-29)

- [x] Refresh live `main`: `cfaf8aee2085d00234020ea9996c3e83a1eb075f`.
- [x] Verify exact-head push CI run [52446183839](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52446183839): all four jobs passed (HACS, Home Assistant validation, HA Core 2026.11.0 tests, HA Core 2026.12.4 tests).
- [x] Consolidate schema-v2 envelope, exact identity/version dispatch, v1 compatibility, per-report opt-in, aggregate-only privacy boundary, conditional payload/omission semantics, collector failure behavior, uploader path mapping, and acceptance tests in [`docs/REPORT_SCHEMA_V2_DESIGN.md`](docs/REPORT_SCHEMA_V2_DESIGN.md).
- [x] Add proposed structural schema `docs/schemas/report-v2.schema.json`; it is a design artifact, not wired into runtime validation.
- [x] Reconcile source/schema/security/data-source/testing documentation with the design-only status.
- [ ] Benchmark the proposed 20,000-state cap on HA Core 2026.11.0 and 2026.12.4 before accepting it as an implementation bound.
- [ ] Obtain design sign-off before starting implementation; preserve v1 validation, serialization, and `/v1/` upload behavior.
- [ ] Implement v2 dispatch, builder/service/collector, tests, and `/v2/` upload path only after design approval.
- [ ] Obtain separate user approval before live HA collection/runtime changes or any additional private report upload.

The prior v1 end-to-end upload remains independently verified. Its one-time authorization is consumed; no further upload, retry, test write, or publication is authorized without fresh explicit approval. No HA configuration change/restart, release, or merge is authorized.

