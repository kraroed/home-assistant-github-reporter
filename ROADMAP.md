# Roadmap

This is a quality-gated roadmap, not a deadline commitment. Each phase advances only after its acceptance checks pass.

## Phase 0 — Project handbook and scope
**Goal:** establish a durable, accurate project contract.

- Repository documentation, boundaries, workflow, status, checklist, and architecture/security/data-source/testing plans.
- Acceptance: docs are internally consistent, Home Assistant-only scope is explicit, no implementation is falsely claimed.

## Phase 1 — Architecture and security decisions
**Goal:** resolve design choices before credentials or outbound requests exist.

- Supported HA/Python versions and integration structure.
- Authentication approach and least-privilege permissions.
- Destination/profile model, report schema, provider interface.
- Data allowlists, limits, redaction, public repository warning, credential lifecycle.
- Acceptance: threat model and data catalog reviewed; API and privacy failure cases testable.

## Phase 2 — Integration foundation
**Goal:** install/configure safely with reporting disabled.

- HACS-compatible custom integration, manifest, config flow/options flow.
- Store credentials securely; validate connection and repository write capability without uploading diagnostic data.
- Load/unload behavior and redacted diagnostics.
- Acceptance: install/uninstall/configure/reconfigure/unload tests; no outbound reporting before explicit enablement.

## Phase 3 — Minimal reporting pipeline
**Goal:** publish one minimal, sanitized Home Assistant system report to a private test repository.

- Versioned JSON envelope and Markdown summary.
- First bounded source provider, explicit field allowlist, redaction and size caps.
- GitHub Contents API upload, deterministic path, verification and bounded local history.
- Acceptance: positive and negative API tests, privacy fixtures, exact-commit CI, explicit user validation in HA.

## Phase 4 — Reliability and multiple profiles
**Goal:** make reporting robust and manageable.

- Multiple destinations/profiles, schedule, manual trigger, event triggers, change detection, retries/backoff.
- Rate limits, API failures, offline startup, unload cancellation, idempotency.
- Acceptance: failure injection and restart/unload tests; no duplicate uncontrolled uploads.

## Phase 5 — Home Assistant source expansion
**Goal:** add useful sources one at a time.

- Integration/config-entry summary, entity availability aggregates, automation/script/device/backup/recorder signals only where stable supported APIs and privacy review permit.
- Optional Health Manager adapter.
- Acceptance: every source has documented data contract, caps, omission behavior, privacy tests, and source-specific coverage reporting.

## Phase 6 — Usability and operations
**Goal:** make status and control clear without increasing risk.

- HA entities/services, diagnostics, upload history and optional Lovelace card if justified.
- Acceptance: mobile-friendly live validation and accessibility/usability review.

## Phase 7 — Release readiness
**Goal:** publish only after reproducible quality and privacy gates.

- HACS/hassfest, CI, documentation, license, changelog, tag/manifest guard, upgrade/uninstall tests.
- Acceptance: exact commit and release tag verified, installation test completed, privacy review complete, explicit user approval to merge/release.
