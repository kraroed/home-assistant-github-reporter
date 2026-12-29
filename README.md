# Home Assistant GitHub Reporter

A privacy-first Home Assistant custom integration for generating validated diagnostic reports and manually publishing them to a private GitHub repository.

## Current release candidate

The `main` branch contains the schema-v2 implementation and integration version **0.2.0**. The manifest version bump is committed as `c328cc20cce6e08431fbf85657f976b522e87df3`; exact-head push CI run [52543739281](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52543739281) passed all four required jobs.

The v0.2.0 release has not yet been created. A GitHub release/tag is required before HACS/Marketplace can offer this version as a release.

## Features

### Versioned report schemas

- New reports use schema v2.
- Existing schema-v1 reports remain supported and retain their existing serialization and `/v1/` upload path.
- Validated v2 reports use the fixed `/v2/` upload path.
- Unknown or mismatched schema identities fail closed.

### Optional aggregate entity-health summary

The `github_reporter.generate_report` action accepts the optional boolean `include_entity_health_summary` input, defaulting to false.

When explicitly enabled for an individual report, the summary contains only:
- `total_entities`
- `unavailable_entities`
- `unknown_entities`
- `other_entities`

Collection is limited to 20,000 tracked states per invocation. Above the limit, collection fails closed without enumerating states or returning partial counts. Entity IDs, names, domains, attributes, timestamps, context, and individual state values are not included.

### Explicit generation and upload

Report generation is an administrator-invoked local action. It does not upload or persist reports. Upload remains a separate, manual administrator action. No background collection, scheduled reporting, or automatic upload is introduced.

The user previously confirmed Marketplace installation, destination configuration, schema-v1 generation, and one successful schema-v1 upload. That upload contained only Core metadata and validated the publishing pipeline, not broad diagnostic collection. No further upload is authorized without fresh explicit approval.

## Documentation

- [Report schema contract](docs/REPORT_SCHEMA.md)
- [Normative schema v2 design](docs/REPORT_SCHEMA_V2_DESIGN.md)
- [Machine-readable v1 schema](docs/schemas/report-v1.schema.json)
- [Machine-readable v2 schema](docs/schemas/report-v2.schema.json)
- [Manual report generation](docs/MANUAL_REPORT_GENERATION.md)
- [Manual GitHub upload](docs/MANUAL_GITHUB_UPLOAD.md)
- [Security and privacy model](docs/SECURITY_AND_PRIVACY.md)
- [Data-source catalog](docs/DATA_SOURCES.md)
- [Release process](docs/RELEASE_PROCESS.md)
- [Current verified status](CURRENT_STATUS.md)

## Validation

The v2 implementation passed exact-head PR CI before merge. The two-Core aggregate collection benchmark passed on Home Assistant Core 2026.11.0 and 2026.12.4. The manifest version bump on main also passed all four standard CI jobs (Home Assistant validation, HACS validation, and Python tests on both supported Core versions). See [CURRENT_STATUS.md](CURRENT_STATUS.md) for commit-specific evidence.

## Project scope

This repository reports Home Assistant data only. It is not a generic reporting platform for unrelated software projects. Future sources require an explicit data contract, privacy review, user control, resource limits, adversarial tests, and documented compatibility behavior.

## Safety

Do not share GitHub tokens in chat. Do not enable a new data source or upload a report without reviewing the exact data and obtaining explicit approval. Do not enable automatic uploads or background collection.
