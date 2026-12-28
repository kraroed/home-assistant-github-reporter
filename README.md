# Home Assistant GitHub Reporter

A standalone, privacy-first Home Assistant custom integration for publishing selected Home Assistant diagnostic and operational reports to GitHub.

**Development status:** the integration foundation, strict schema-v1 validator/serializer, and isolated typed Core metadata report builder/adapter are implemented on open draft PRs. The last passing PR #5 CI run (`52386923886`) validated head `92235b2e6f2c928e85299abca5473266fcda1d95`; Python tests and Home Assistant validation passed, while HACS was skipped because the repository is private. The branch now includes a migration to the official version-matched `pytest-homeassistant` package and a minimum/current HA test matrix; that newer head is pending CI. The first attempted matrix also revealed that no stable `pytest-homeassistant==2026.8.0` package exists, so the minimum was raised to the first stable official package release, 2026.11.0. General collection, a report-generation service, and upload are not implemented.

## Scope

This project reports Home Assistant data only. Multiple GitHub destinations may be configured, but they remain Home Assistant reporting destinations. It is not a general software-project reporting tool.

## Current foundation

- Home Assistant config flow for one private GitHub repository destination.
- Read-only GitHub API validation during the user-initiated setup flow.
- Requires the authenticated GitHub account to have push access to the selected private repository. GitHub's read-only repository metadata response does not prove that the fine-grained token has Contents: write; the first actual upload will verify that token scope.
- Stores the token in config-entry data and destination preferences in options.
- Does not make a GitHub request on Home Assistant startup.
- An isolated adapter can construct a minimal report containing only Core and reporter integration version strings. It is not called during startup, does not collect other HA data, and is not wired to a service or upload path.

## Report contract

A strict, minimal JSON report schema v1 is documented in [docs/REPORT_SCHEMA.md](docs/REPORT_SCHEMA.md), with a machine-readable [JSON Schema](docs/schemas/report-v1.schema.json). The isolated standard-library runtime validator and deterministic serializer are implemented on draft PR #4, with independent Draft 2020-12 schema tests. The typed factory and narrow HA metadata adapter are implemented on draft PR #5. No general Home Assistant data collector, explicit report-generation service, or upload path is implemented. Version 1 contains only minimal version metadata, source coverage, and bounded omission metadata.

## Installation for development

The integration is not released through HACS yet. For development testing, copy the integration folder from custom_components/github_reporter into Home Assistant's custom_components directory and restart Home Assistant only when you choose to test this development build.

## GitHub token

Create a fine-grained personal access token restricted to the one private destination repository. Grant only **Contents: Read and write**. Do not grant Actions/workflows, administration, issues, pull requests, or other permissions.

The initial config flow only reads repository metadata to verify private visibility and push access. It does not create a test file or upload a report.

## Next milestone

An explicit local-only report-generation service is designed in [docs/MANUAL_REPORT_GENERATION.md](docs/MANUAL_REPORT_GENERATION.md), but is not implemented. The proposed minimum runtime is HA Core 2026.11.0 / Python 3.14.2; CI is being expanded to test 2026.11.0 and 2026.12.4 using the official version-matched `pytest-homeassistant` package. It would return one minimal Core-metadata report only when explicitly invoked; no file persistence, startup collection, scheduling, or GitHub upload is part of that milestone.

## Documentation

- Project scope: PROJECT_SCOPE.md
- Architecture: docs/ARCHITECTURE.md
- Report schema: docs/REPORT_SCHEMA.md
- Architecture decisions: docs/DECISIONS.md
- Manual local report generation design: docs/MANUAL_REPORT_GENERATION.md
- Security and privacy: docs/SECURITY_AND_PRIVACY.md
- Data sources: docs/DATA_SOURCES.md
- Testing: docs/TESTING.md
- Current status: CURRENT_STATUS.md

## Safety

Report generation and upload are not yet implemented as user-facing actions. The isolated metadata builder is not invoked during setup or startup. The proposed manual generation service is design-only; it would not upload or persist reports. No Home Assistant configuration or devices are modified.
