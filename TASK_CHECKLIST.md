# Task checklist

Update this checklist in the same work cycle as implementation, tests, CI, and live validation. Do not mark a task complete based on plans alone.

## Repository and handbook
- [x] Create standalone private GitHub repository.
- [x] Establish `main` as default branch.
- [ ] Merge initial living handbook after review.
- [x] Add MIT license file.
- [ ] Add contribution guidance and issue templates where useful.
- [ ] Add repository topics and HACS metadata after integration scaffold exists.

## Architecture and threat model
- [ ] Confirm supported HA/Core/Python versions.
- [ ] Decide authentication model and document token lifecycle/revocation.
- [ ] Define destination/profile/config-entry model.
- [ ] Define versioned report schema and deterministic naming.
- [ ] Define explicit source/field allowlists and record/payload limits.
- [ ] Define redaction policy and adversarial tests.
- [ ] Define API-host/path validation and GitHub rate-limit behavior.
- [ ] Define retry/backoff, idempotency, duplicate suppression, and local upload history.
- [ ] Define startup/unload and event-listener lifecycle.

## Integration foundation
- [ ] Create valid HACS custom integration scaffold and manifest.
- [ ] Add config flow and options flow.
- [ ] Implement secure credential handling and connection test.
- [ ] Implement destination CRUD without accidental report upload.
- [ ] Add diagnostics with secrets redacted.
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
- [ ] Core/Supervisor/OS version and status.
- [ ] Config-entry/integration setup summaries.
- [ ] Entity availability aggregates and explicit allowlisted metadata.
- [ ] Automation/script status summaries.
- [ ] Device/service summaries.
- [ ] Backup/recorder signals through supported interfaces.
- [ ] Startup/restart/recovery events.
- [ ] Optional Health Manager adapter, independently testable.

## Quality and release
- [ ] Unit tests for schema, allowlists, redaction, bounds, and malformed data.
- [ ] API client tests for auth errors, rate limits, network failures, and retries.
- [ ] Integration tests for config flow, unload, scheduling, and failure isolation.
- [ ] CI for syntax/tests, hassfest, and HACS validation.
- [ ] Documentation and privacy review.
- [ ] Install on user's HA OS and validate without unintended upload.
- [ ] Validate private test-repository upload after explicit configuration.
- [ ] Validate public-destination warning/acknowledgement if public repos are supported.
- [ ] Prepare release notes and exact tag/manifest version check.
- [ ] Obtain explicit approval before merge and release.
