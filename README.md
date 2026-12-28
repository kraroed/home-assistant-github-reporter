# Home Assistant GitHub Reporter

> **Latest exact-head validation (2026-12-28):** PR #7 documentation head `c76a4b0fd68a9446f01f18f6768a3f63005aaeef` passed [run 52400837276](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52400837276): Home Assistant validation and Python tests on HA Core 2026.11.0 and 2026.12.4 passed; HACS was skipped because the repository is private. Documentation-only reconciliation then advanced PR #7 to `d215d62a63bc2a7b6ca5fd555ae1768279804137`; exact-head CI for this newer head is pending. PR #7 remains design-only; mobile UI validation and design approval remain outstanding. No uploader or live GitHub write is authorized.

> **PR #6 implementation validation:** Exact-head run [52391237345](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52391237345) passed on implementation head `7b7179926204229faef159b19e79122967228c1f`: Home Assistant validation and both Python test legs passed; HACS was skipped because the repository is private. Later PR #6 documentation-only commits are not covered by that run.

A standalone, privacy-first Home Assistant custom integration for publishing selected Home Assistant diagnostic and operational reports to GitHub.

**Development status:** the integration foundation, strict schema-v1 validator/serializer, typed Core metadata report builder/adapter, and explicit local-only report service are implemented on open draft PRs. PR #5 exact-head CI passed both HA test matrix legs and Home Assistant validation on head `f7239778b1d8f311b8a4639fc86e2304c834e6d3` (run `52389135692`); HACS was skipped because the repository is private. PR #6's first exact-head run `52390079083` passed Home Assistant validation but both Python test legs exposed a lifecycle-test setup-order issue. The test has been corrected by commit `6ab6eb35a451faa592940d87c155e329cdfa6383`. Exact-head run `52391077992` is in progress on the subsequent reconciled documentation head `c2ad03729756d3474f4cae070d8988d8ece39f67`. General HA data collection and GitHub upload are not implemented.

## Scope

This project reports Home Assistant data only. Multiple GitHub destinations may be configured, but they remain Home Assistant reporting destinations. It is not a general software-project reporting tool.

## Current foundation

- Home Assistant config flow for one private GitHub repository destination.
- Read-only GitHub API validation during the user-initiated setup flow.
- Requires the authenticated GitHub account to have push access to the selected private repository. GitHub's read-only repository metadata response does not prove that the fine-grained token has Contents: write; the first actual upload will verify that token scope.
- Stores the token in config-entry data and destination preferences in options.
- Does not make a GitHub request on Home Assistant startup.
- The explicit `github_reporter.generate_report` service returns a validated, JSON-native schema-v1 report containing only the approved Core metadata. It is not called during startup and does not upload, write files, persist history, or schedule work.

## Report contract

A strict, minimal JSON report schema v1 is documented in [docs/REPORT_SCHEMA.md](docs/REPORT_SCHEMA.md), with a machine-readable [JSON Schema](docs/schemas/report-v1.schema.json). The isolated standard-library runtime validator and deterministic serializer are implemented on draft PR #4, with independent Draft 2020-12 schema tests. The typed factory and narrow HA metadata adapter are implemented on draft PR #5. The local-only report-generation service is implemented on draft PR #6. No general Home Assistant data collector or GitHub upload path is implemented. Version 1 contains only minimal version metadata, source coverage, and bounded omission metadata.

## Installation for development

The integration is not released through HACS yet. For development testing, copy the integration folder from custom_components/github_reporter into Home Assistant's custom_components directory and restart Home Assistant only when you choose to test this development build.

## GitHub token

Create a fine-grained personal access token restricted to the one private destination repository. Grant only **Contents: Read and write**. Do not grant Actions/workflows, administration, issues, pull requests, or other permissions.

The initial config flow only reads repository metadata to verify private visibility and push access. It does not create a test file or upload a report.

## Manual GitHub upload design status

PR #7 remains design-only and open/draft/unmerged. Exact-head run [52400837276](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52400837276) passed Home Assistant validation and both Python matrix legs on head `c76a4b0fd68a9446f01f18f6768a3f63005aaeef`; HACS was skipped because the repository is private. The design records Core config-entry/object selector behavior, authenticated administrator-context requirements, script context propagation, a mocked create-only Contents API acceptance matrix, selected-destination revalidation, and the no-browser-URL/parsed-object size contract. Mobile UI validation remains outstanding. Authorization/context, selected-destination revalidation, and mocked API tests remain implementation gates after design approval. No uploader or real GitHub write is authorized.

## Next milestone

The implemented local-only report-generation service is documented in [docs/LOCAL_REPORT_SERVICE.md](docs/LOCAL_REPORT_SERVICE.md) and [docs/MANUAL_REPORT_GENERATION.md](docs/MANUAL_REPORT_GENERATION.md). The supported test matrix is HA Core 2026.11.0 (minimum) and 2026.12.4, using the official version-matched `pytest-homeassistant` package on Python 3.14 (the runner-selected patch satisfies Core's >=3.14.2 requirement). The service returns one minimal Core-metadata report only when explicitly invoked; no file persistence, startup collection, scheduling, or GitHub upload is part of this milestone. PR #6's corrected lifecycle test passed exact-head CI run `52391237345`; HACS was skipped because the repository is private.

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

Report generation is available only through explicit invocation of the local service; the isolated metadata builder is not invoked during setup/startup. The service does not upload or persist reports. GitHub upload remains unimplemented and requires a separate design and approval. No Home Assistant configuration or devices are modified.
