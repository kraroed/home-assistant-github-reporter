# Home Assistant GitHub Reporter

A privacy-first Home Assistant custom integration for generating validated diagnostic reports and manually publishing them to a private GitHub repository.

## Current status

The implemented pipeline is schema v1. It includes local report generation, strict validation and deterministic serialization, and a separate manual GitHub upload service. The integration is available through Home Assistant Marketplace → **Add from link**:

https://github.com/kraroed/home-assistant-github-reporter

The user has confirmed Marketplace installation, destination configuration, local report generation, and one successful schema-v1 upload to a private repository. The uploaded report was independently retrieved from GitHub and its content SHA and commit were verified. That report contained only Core metadata; this confirms the end-to-end publishing path, not broad Home Assistant diagnostic collection.

**No additional upload is authorized by the earlier one-time approval.** Any further upload, retry, private-repository write, or publication requires fresh explicit approval.

## Schema v1

Schema v1 is the only implemented report format. It contains fixed schema metadata, a per-report UUID, generation timestamp, Home Assistant Core and integration versions, bounded source coverage, and controlled omission metadata. The initial source is `core_metadata`.

- [Report schema contract](docs/REPORT_SCHEMA.md)
- [Machine-readable v1 schema](docs/schemas/report-v1.schema.json)
- [Manual report generation](docs/MANUAL_REPORT_GENERATION.md)
- [Manual GitHub upload](docs/MANUAL_GITHUB_UPLOAD.md)

Report generation is explicitly invoked and does not upload or persist reports. Upload is a separate administrator-initiated action. The destination is a private GitHub repository; the token should be fine-grained and limited to that repository with Contents: Read and write.

## Schema v2 implementation — in progress

A reviewed design proposes schema v2 for future reports, with a per-report opt-in (default off) for an aggregate `entity_health_summary`. If enabled, it would expose only total, unavailable, unknown, and other counts. It must not access or emit entity IDs, names, domains, attributes, context, timestamps, or individual state values.

- [Normative schema v2 design](docs/REPORT_SCHEMA_V2_DESIGN.md)
- [Proposed v2 JSON Schema](docs/schemas/report-v2.schema.json)
- [Entity-health source proposal](docs/ENTITY_HEALTH_SUMMARY_SOURCE.md)
- [Testing and acceptance gates](docs/TESTING.md)
- [Security and privacy model](docs/SECURITY_AND_PRIVACY.md)
- [Data-source catalog](docs/DATA_SOURCES.md)

The 20,000-state cap has been benchmark-validated on HA Core 2026.11.0 and 2026.12.4; the measured results and environment are recorded in `docs/REPORT_SCHEMA_V2_DESIGN.md` and `docs/TESTING.md`. Structural schema validation, runtime validation, the typed aggregate collector, strict per-report opt-in, and fixed v1/v2 upload routing are implemented on PR #8. Existing v1 validation, serialization, and `/v1/` upload behavior remain covered by regression tests.

The user approved the consolidated design. Structural schema validation, runtime schema dispatch/validation, the separate v2 report builder, typed aggregate collector, strict per-report opt-in service, and fixed v1/v2 upload routing are implemented on draft PR #8. Exact-head CI and the two-Core benchmark passed; see CURRENT_STATUS.md.

## CI and current repository checkpoint

The v2 implementation and benchmark-result documentation are under review on draft PR #8. The last verified exact-head CI passed all four required jobs on `f9ffce096cfcda573699298b442896939cd17a61`; the latest branch checkpoint is tracked in `CURRENT_STATUS.md`. The branch has not been merged.

The supported Python test matrix covers Home Assistant Core 2026.11.0 and 2026.12.4, alongside Home Assistant validation and HACS validation.

## Project scope

This repository reports Home Assistant data only. It is not a generic reporting platform for unrelated software projects. Future sources require an explicit data contract, privacy review, user control, resource limits, adversarial tests, and documented compatibility behavior.

## Safety

No report upload occurs automatically on startup or during report generation. Do not share GitHub tokens in chat. Do not enable a new data source or upload a report without reviewing the exact data and obtaining explicit approval.


### Reproducible v2 collection benchmark
A separate manual job in the existing GitHub Actions CI workflow benchmarks the real Home Assistant StateMachine at 0, 1,000, 10,000, and 20,000 states on both supported Core versions. It records raw timings and memory as artifacts and checks that 20,001 states are rejected without enumeration. The benchmark completed in run [52452660412](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52452660412); both JSON artifacts were reviewed and support retaining the 20,000 cap. To reproduce it, open GitHub Actions → **CI** → **Run workflow**, select the `feature/schema-v2-validation` branch, and start the run. It is not part of the ordinary Python test job.
