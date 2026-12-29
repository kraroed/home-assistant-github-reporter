> **Current design checkpoint — 2026-12-29:** The implemented pipeline remains schema v1 and has one independently verified live upload. A reviewed schema-v2 design baseline is documented in [`docs/REPORT_SCHEMA_V2_DESIGN.md`](docs/REPORT_SCHEMA_V2_DESIGN.md), with a proposed structural schema at [`docs/schemas/report-v2.schema.json`](docs/schemas/report-v2.schema.json). V2 is **not implemented**. The design selects v2 for all newly generated reports, with entity-health collection disabled by default per report; only four aggregate counts are proposed, and no entity-level metadata is accessed or emitted. Existing v1 reports and `/v1/` paths must remain compatible. The proposed 20,000-state cap is provisional pending benchmarks on both supported HA Core versions. Latest verified `main` head is `f1950da76c4594c7cc05e88c6a55a72046c85a50`; exact-head CI [52447147709](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52447147709) passed all four jobs (HACS, Home Assistant validation, and both Python Core-version test legs). The v2 schema artifact was parsed as JSON, but current CI does not load it or validate Draft 2020-12 schema semantics. No v2 implementation, live collection, HA runtime change, or additional upload is authorized by this design checkpoint.

> **Current design checkpoint — 2026-12-29:** The implemented pipeline remains schema v1 and has one independently verified live upload. A reviewed schema-v2 design baseline is now documented in [`docs/REPORT_SCHEMA_V2_DESIGN.md`](docs/REPORT_SCHEMA_V2_DESIGN.md), with a proposed structural schema at [`docs/schemas/report-v2.schema.json`](docs/schemas/report-v2.schema.json). V2 is **not implemented**. The design selects v2 for all newly generated reports, with entity-health collection disabled by default per report; only four aggregate counts are proposed, and no entity-level metadata is accessed or emitted. Existing v1 reports and `/v1/` paths must remain compatible. The proposed 20,000-state cap is provisional pending benchmarks on both supported HA Core versions. Current `main` head before this documentation reconciliation was `cfaf8aee2085d00234020ea9996c3e83a1eb075f`, whose exact-head CI run [52446183839](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52446183839) passed all four jobs. No v2 implementation, live collection, HA runtime change, or additional upload is authorized by this design checkpoint.

> **Verified end-to-end live upload — 2026-12-29 (latest; supersedes older no-upload statements below):** The user explicitly approved one real report upload from Home Assistant. Marketplace installation and private destination configuration were already user-confirmed. The user generated schema-v1 report `108cc0dd-5e00-4120-92c1-3100c979bab4` at `2026-12-29T03:46:52Z` on HA Core `2026.12.3`, reporter `0.1.0`; its only source was `core_metadata` (collected), with `omissions: []`. The user invoked `github_reporter.upload_report` once for `kraroed/home-assistant-reports`, branch `main`, creating `home-assistant-reports/v1/2026/12/29/108cc0dd-5e00-4120-92c1-3100c979bab4.json`. HA returned content SHA `ffecfecadcb432561ad5202536309c80a4b7f32c` and commit `80f64635bf5b990d808f58e31d6579cb74504b53`. Independent GitHub retrieval confirmed the exact file bytes/blob SHA and commit diff. This verifies the complete Marketplace install → configuration → local generation → manual upload → independent GitHub verification flow, including actual token Contents write access. It does **not** validate broad diagnostic collection: schema v1 still contains only Core metadata. The one-time upload approval has been used; **no further upload is authorized without fresh explicit approval**. No further Home Assistant changes/restart, release, catalog submission, PR merge, or private-repository changes are authorized. Live reporter repository: public `main` head `b2422260d2e1e144bbcf08ea3f0e48cac7327ba3`; PRs #1–#7 merged. Exact-head CI run [52444121666](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52444121666) passed all four jobs: Home Assistant validation, HA Core 2026.11.0 tests, HA Core 2026.12.4 tests, and HACS validation.

> **Current live status — 2026-12-29 (supersedes contradictory historical status below):** All seven stacked PRs (#1–#7) are merged into the public default branch `main`. Integrated implementation head: `794945eb1e6690f652507804bb9b0e49a00be15a`. Exact-head post-merge CI run [52424648781](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52424648781) passed all four jobs: Home Assistant validation, Python tests on HA Core 2026.11.0, Python tests on HA Core 2026.12.4, and HACS validation. The integration is available through Home Assistant Marketplace → **Add from link**; the user has reported installing it. No full catalog submission, GitHub release, or real report upload has occurred. The config flow intentionally accepts **private GitHub repositories only**. The user has no existing private Home Assistant repository and has been advised to create a dedicated private repository named `home-assistant-reports`; creation is not yet confirmed. Once created, configure the integration with that repository, then proceed to mobile service-editor validation of the destination selector and JSON report input. Do not invoke `github_reporter.upload_report`. The user may run `github_reporter.generate_report` locally; that service does not upload or persist data. No Home Assistant configuration change or restart is authorized on the user's behalf.

> **Distribution checkpoint — 2026-12-29:** PRs #1–#7 are merged into `main`; the complete integration tree, root `hacs.json`, `info.md`, local brand assets, and MIT license are now on the public default branch. Final post-merge CI run [52424648781](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52424648781) passed all four jobs, including HACS validation, on integrated head `794945eb1e6690f652507804bb9b0e49a00be15a`. The repository is ready to be added through Home Assistant Marketplace → Add from link. This is not a full catalog submission or a GitHub release. No live HA installation/configuration change or real report upload has occurred.

> **Repository metadata confirmed — 2026-12-28:** GitHub now reports the repository description and seven relevant topics as configured. The earlier HACS run still logged the previous missing-description/topics state, so a fresh HACS run is required; brand validation itself completed successfully. GitHub license recognition remains unresolved because default `main` does not yet include the MIT LICENSE file.

> **Brand assets added — 2026-12-28:** Original local integration icons are now present at `custom_components/github_reporter/brand/icon.png` (256×256) and `icon@2x.png` (512×512), added in commit `965c6c6292ce0833000aba0d7aa1e0f7c8264106`. HACS validation is being rerun. Repository description and topics remain to be set; GitHub does not recognize the MIT license yet because the default `main` branch still lacks the LICENSE file. PRs #1–#7 remain open, draft, and unmerged.

> **Public Marketplace readiness — 2026-12-28:** Repository visibility is public. Latest PR #7 implementation head `3f9076a1e7ce04d5e1a25ceea43cc7e77436a61e` passed Home Assistant validation and Python tests on Core 2026.11.0 and 2026.12.4 in run [52422499882](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52422499882); HACS ran and reported four outstanding requirements (repository description, GitHub-recognized license metadata, valid topics, and local integration brand icon). Follow-up documentation commits record these findings; they are not yet covered by CI. PRs #1–#7 remain open, draft, and unmerged. The default `main` branch still does not contain the integration, so Marketplace installation is not yet available. No live Home Assistant installation or report upload has occurred.

> **Latest PR #7 exact-head CI — 2026-12-28:** Current head `4e6ae7f85a25fe6b1bf21c6284fef30a71195864` completed run [52416765401](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52416765401): Home Assistant validation and Python tests on HA Core 2026.11.0 and 2026.12.4 passed. HACS validation was skipped in this run and is not counted as passed. The repository is now public; a fresh HACS validation is still required. PRs #1–#7 remain open, draft, and unmerged. This does not establish Marketplace installability or live Home Assistant behavior.

> **PR #6 implementation validation:** Exact-head run [52391237345](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52391237345) passed on implementation head `7b7179926204229faef159b19e79122967228c1f`: Home Assistant validation and both Python test legs passed; HACS was skipped because the repository is private. Later PR #6 documentation-only commits are not covered by that run.

A standalone, privacy-first Home Assistant custom integration for publishing selected Home Assistant diagnostic and operational reports to GitHub.

**Development status:** The integration foundation, strict schema-v1 validator/serializer, typed Core metadata report builder/adapter, and explicit local-only report service are implemented on open draft PRs. PR #5 and PR #6 implementation milestones have passed their recorded exact-head CI gates. The separate manual `github_reporter.upload_report` service is implemented on PR #7. The latest completed PR #7 exact-head CI run `52416191683` validated current head `d83f304437da7d2e43a65c5d1b8a4fe26fe1a2a3` (Home Assistant validation and both supported Core test legs passed; HACS skipped because private). General HA data collection remains out of scope for schema v1.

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

A strict, minimal JSON report schema v1 is documented in [docs/REPORT_SCHEMA.md](docs/REPORT_SCHEMA.md), with a machine-readable [JSON Schema](docs/schemas/report-v1.schema.json). The isolated standard-library runtime validator and deterministic serializer are implemented on draft PR #4, with independent Draft 2020-12 schema tests. The typed factory and narrow HA metadata adapter are implemented on draft PR #5. The local-only report-generation service is implemented on draft PR #6. No general Home Assistant data collector is implemented. The initial manual upload path is implemented on PR #7; see [docs/MANUAL_GITHUB_UPLOAD.md](docs/MANUAL_GITHUB_UPLOAD.md). Version 1 contains only minimal version metadata, source coverage, and bounded omission metadata.

## Installation for development

The integration is not released through HACS yet. For development testing, copy the integration folder from custom_components/github_reporter into Home Assistant's custom_components directory and restart Home Assistant only when you choose to test this development build.

## GitHub token

Create a fine-grained personal access token restricted to the one private destination repository. Grant only **Contents: Read and write**. Do not grant Actions/workflows, administration, issues, pull requests, or other permissions.

The initial config flow only reads repository metadata to verify private visibility and push access. It does not create a test file or upload a report.

## Manual GitHub upload implementation

The separate `github_reporter.upload_report` service is implemented on PR #7. It accepts a supplied schema-v1 JSON object and one explicitly selected configured destination, enforces authenticated administrator context, revalidates destination settings, and performs at most one create-only GitHub Contents PUT with at most one exact-byte verification GET. It never generates a report, overwrites a path, retries automatically, or uploads during startup. See [docs/MANUAL_GITHUB_UPLOAD.md](docs/MANUAL_GITHUB_UPLOAD.md). The latest completed exact-head CI run `52412006324` validated head `3ffbf53442f3f7bc868b24f74120a564f9a04dda`; HACS was skipped because the repository is private. The latest branch head and its run are recorded above. Mobile service-editor validation and live use remain separate gates.

## Next milestone

The implemented local-only report-generation service is documented in [docs/LOCAL_REPORT_SERVICE.md](docs/LOCAL_REPORT_SERVICE.md) and [docs/MANUAL_REPORT_GENERATION.md](docs/MANUAL_REPORT_GENERATION.md). The supported test matrix is HA Core 2026.11.0 (minimum) and 2026.12.4, using the official version-matched `pytest-homeassistant` package on Python 3.14 (the runner-selected patch satisfies Core's >=3.14.2 requirement). The service returns one minimal Core-metadata report only when explicitly invoked; no file persistence, startup collection, or scheduling is part of this milestone. GitHub upload is a separate manual service documented in `docs/MANUAL_GITHUB_UPLOAD.md`. PR #6's corrected lifecycle test passed exact-head CI run `52391237345`; HACS was skipped because the repository is private.

## Documentation

- Project scope: PROJECT_SCOPE.md
- Architecture: docs/ARCHITECTURE.md
- Report schema: docs/REPORT_SCHEMA.md
- Architecture decisions: docs/DECISIONS.md
- Manual local report generation design: docs/MANUAL_REPORT_GENERATION.md
- Manual GitHub report upload: docs/MANUAL_GITHUB_UPLOAD.md
- Security and privacy: docs/SECURITY_AND_PRIVACY.md
- Data sources: docs/DATA_SOURCES.md
- Testing: docs/TESTING.md
- Current status: CURRENT_STATUS.md
- Development workflow and mandatory response handoff: DEVELOPMENT_WORKFLOW.md

## Marketplace installation status

The integration is not yet installable through Home Assistant Marketplace. The repository is now public, but its default `main` branch still contains only the original README; the complete integration and HACS metadata remain on the stacked feature branch. Marketplace readiness requirements and the approval-gated distribution sequence are tracked in [docs/MARKETPLACE_READINESS.md](docs/MARKETPLACE_READINESS.md). Do not ask the user to validate the mobile service editor until Marketplace installation is available.

## Safety

Report generation is available only through explicit invocation of the local service; the isolated metadata builder is not invoked during setup/startup. The service does not upload or persist reports. GitHub upload is available only through the separate manual `github_reporter.upload_report` service. Real uploads remain gated by separate explicit approval. No Home Assistant configuration or devices are modified.


> **Latest PR #7 CI reconciliation — 2026-12-28:** Run [52416191683](https://github.com/kraroed/home-assistant-github-reporter/actions/runs/52416191683) completed successfully on validated head `d83f304437da7d2e43a65c5d1b8a4fe26fe1a2a3`; subsequent documentation-only commits advanced the branch, and no workflow run is associated with the latest documentation-only head yet. Home Assistant validation and Python tests on HA Core 2026.11.0 and 2026.12.4 passed. HACS validation was skipped in that run; it did not pass. PRs #1–#7 remain open, draft, and unmerged.
