# Home Assistant GitHub Reporter

A standalone, privacy-first Home Assistant custom integration for publishing selected Home Assistant diagnostic and operational reports to GitHub.

**Development status:** early foundation plus isolated report schema v1 validation/serialization. Report collection and upload are not implemented.

## Scope

This project reports Home Assistant data only. Multiple GitHub destinations may be configured, but they remain Home Assistant reporting destinations. It is not a general software-project reporting tool.

## Current foundation

- Home Assistant config flow for one private GitHub repository destination.
- Read-only GitHub API validation during the user-initiated setup flow.
- Requires the authenticated GitHub account to have push access to the selected private repository. GitHub's read-only repository metadata response does not prove that the fine-grained token has Contents: write; the first actual upload will verify that token scope.
- Stores the token in config-entry data and destination preferences in options.
- Does not make a GitHub request on Home Assistant startup.
- Does not collect or upload Home Assistant data. The standalone schema validator/serializer is not wired into startup or an upload path.

## Report contract

A strict, minimal JSON report schema v1 is documented in [docs/REPORT_SCHEMA.md](docs/REPORT_SCHEMA.md), with a machine-readable [JSON Schema](docs/schemas/report-v1.schema.json). The isolated standard-library runtime validator and deterministic serializer are implemented on draft PR #4, with independent Draft 2020-12 schema tests. No Home Assistant data collector or upload path is implemented. Version 1 contains only minimal version metadata, source coverage, and bounded omission metadata.

## Installation for development

The integration is not released through HACS yet. For development testing, copy the integration folder from custom_components/github_reporter into Home Assistant's custom_components directory and restart Home Assistant only when you choose to test this development build.

## GitHub token

Create a fine-grained personal access token restricted to the one private destination repository. Grant only **Contents: Read and write**. Do not grant Actions/workflows, administration, issues, pull requests, or other permissions.

The initial config flow only reads repository metadata to verify private visibility and push access. It does not create a test file or upload a report.

## Documentation

- Project scope: PROJECT_SCOPE.md
- Architecture: docs/ARCHITECTURE.md
- Report schema: docs/REPORT_SCHEMA.md
- Architecture decisions: docs/DECISIONS.md
- Security and privacy: docs/SECURITY_AND_PRIVACY.md
- Data sources: docs/DATA_SOURCES.md
- Testing: docs/TESTING.md
- Current status: CURRENT_STATUS.md

## Safety

Reporting is not implemented. Setup only validates the selected repository. No report is sent on setup, startup, restart, or options changes. No Home Assistant configuration or devices are modified.
