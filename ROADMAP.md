# Roadmap

This is a quality-gated roadmap, not a deadline commitment. Each phase advances only after its acceptance checks pass.

## Phase 0 — Project handbook and scope
**Status:** documentation foundation prepared in draft PR #1.

## Phase 1 — Architecture and security decisions
**Status:** initial decisions recorded; version support, schema, and full threat model remain open.

## Phase 2 — Integration foundation
**Status:** implementation in progress on `feature/integration-foundation`.

- Custom integration manifest and config flow.
- Password-masked fine-grained token input.
- Read-only private repository metadata and push-access validation.
- Options for branch and dedicated report directory.
- No startup request and no report upload.
- Tests, hassfest, and HACS CI are being established.

**Acceptance:** exact-head tests, hassfest, and HACS validation pass; setup, options, and unload are tested; live HA setup can be checked without an unintended report upload.

## Phase 3 — Minimal reporting pipeline
**Goal:** publish one minimal, sanitized Home Assistant system report to a private test repository.

- Versioned JSON envelope and Markdown summary.
- First bounded source provider and field allowlist.
- Redaction and size caps.
- GitHub Contents API upload, deterministic path, verification and bounded local history.

**Acceptance:** positive and negative API tests, privacy fixtures, exact-commit CI, and explicit user validation in HA.

## Phase 4 — Reliability and multiple profiles
**Goal:** make reporting robust and manageable.

- Multiple destinations/profiles, manual trigger, later schedule/event triggers.
- Rate limits, API failures, offline startup, unload cancellation, idempotency.

## Phase 5 — Home Assistant source expansion
**Goal:** add useful sources one at a time with documented API and privacy contracts.

## Phase 6 — Usability and operations
**Goal:** clear status, diagnostics, upload history, and optional Lovelace companion only if justified.

## Phase 7 — Release readiness
**Goal:** publish only after reproducible quality and privacy gates, live installation tests, and explicit user approval.
