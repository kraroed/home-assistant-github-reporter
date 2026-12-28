# Task checklist

Update this checklist in the same work cycle as implementation, tests, CI, and live validation. Do not mark a task complete based on plans alone.

## Repository and handbook
- [x] Create standalone private GitHub repository.
- [x] Establish `main` as default branch.
- [ ] Merge initial living handbook after review.
- [x] Add MIT license file.
- [ ] Add contribution guidance and issue templates where useful.
- [x] Add HACS metadata and a single integration directory.
- [ ] Submit Home Assistant Brands icon/branding after an approved asset is ready.

## Architecture and threat model
- [ ] Confirm supported HA/Core/Python versions.
- [x] Select provisional fine-grained PAT authentication and document token scope.
- [x] Define one-config-entry-per-private-repository destination model.
- [ ] Define versioned report schema and deterministic naming.
- [ ] Define explicit source/field allowlists and record/payload limits.
- [ ] Define redaction policy and adversarial tests.
- [x] Add initial GitHub owner/repository and path validation.
- [ ] Define API rate-limit, retry/backoff, idempotency, and upload-history behavior.
- [ ] Define runtime unload and future event-listener lifecycle.

## Integration foundation
- [x] Create custom integration scaffold and manifest.
- [x] Add initial config flow and options flow.
- [x] Add password-masked token entry and config-entry credential storage.
- [x] Validate private repository visibility and push access without writing.
- [x] Ensure startup does not contact GitHub or upload data.
- [ ] Add token reauthentication/reconfiguration when runtime operations need it.
- [ ] Add integration diagnostics with secrets redacted.
- [ ] Add services/entities only where they improve usability.

## Reporting engine
- [ ] Define schema-versioned JSON envelope.
- [ ] Implement bounded collection interface and provider contracts.
- [ ] Implement redaction before serialization.
- [ ] Implement Markdown summary renderer.
- [ ] Implement payload and record caps with omission metadata.
- [ ] Implement deterministic paths and idempotent upload.
- [ ] Verify uploaded content without exposing credentials.
- [ ] Implement local delivery history and retention.

## Home Assistant data providers
- [ ] Core version and minimal platform metadata.
- [ ] Config-entry/integration setup summaries.
- [ ] Entity availability aggregates and explicit allowlisted metadata.
- [ ] Automation/script status summaries.
- [ ] Device/service summaries.
- [ ] Backup/recorder signals through supported interfaces.
- [ ] Startup/restart/recovery events.
- [ ] Optional Health Manager adapter, independently testable.

## Quality and release
- [x] Add initial unit/config-flow tests for the integration foundation.
- [x] Add CI workflow for Python tests, hassfest, and HACS validation.
- [ ] Pass Python tests on exact head `ca0c7d51beb3256d76e7160c7b3ab47c20e7fad9` (run `52380728107` currently running).\n- [x] Pass hassfest on exact head `ca0c7d51beb3256d76e7160c7b3ab47c20e7fad9` (run `52380728107`).
- [ ] Run HACS validation after the repository becomes public; do not change repository visibility just to satisfy CI.
- [ ] Expand privacy and GitHub API failure tests.
- [ ] Install on user's HA OS and validate initial disabled/no-upload behavior.
- [ ] Validate private test-repository report upload after implementation and explicit approval.
- [ ] Prepare release notes and exact tag/manifest version check.
- [ ] Obtain explicit approval before merge and release.
